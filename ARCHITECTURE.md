# Architecture

agent-foundry is a **synthetic startup**: a dispatcher (chief of staff), a
platform team that improves the company's tooling, and product teams that ship
software. This document is the source of truth for the design invariants; the
platform team must preserve them.

## 1. The three layers

```
L2  Dispatcher (dispatcher.py) ── decides which team works next; concurrency 1
L1  Product team loop (foundry.run_iteration) ── one small feature, fully gated
L0  Stage runner (foundry.run_stage) ── one fresh agent-CLI run + retry/backoff
```

This mirrors a proven autonomy stack
(discovery → goal loop → resilient execution); here it is packaged as a
reusable, repo-agnostic org.

## 2. The product pipeline (one iteration)

| # | Stage | Role file | Output file (success = it exists) | Can touch git? |
|---|---|---|---|---|
| 0 | Dual PM scouts (default ON since iter 320; `"dual_pm_scouts": false` in config opts out) | `pm_scout.md` x2 | `pm_scout_a.md`, `pm_scout_b.md` -- one assigned lens each, ROTATED per iteration by `select_scout_lenses` over the six-entry `PM_SCOUT_LENS_POOL` | no |
| 1 | PM / TPM (triages the scout slates when present) | `pm.md` | `pm.md` (the spec) | no |
| 2 | Engineer | `engineer.md` | `engineer.md` | no |
| 3 | Reviewer | `reviewer.md` | `reviewer.md` (`VERDICT:` line) | no |
| 3b| Fix (if CHANGES_REQUIRED) | `fix.md` | `fix_review.md` | no |
| 4 | Isolated Tester | `tester.md` | `tester.md` (`RESULT:` line -- ONE OF FIVE dispositions, see below) | no |
| 4b| Fix + re-test (only if `RED`: `RESULT: FAIL`, no checkpoint marker) | `fix.md` + `tester.md` | `fix_tests.md`, `tester2.md` | no |
| 4c| Tester retry x2 max (only if `UNFINISHED`: report carries `PROGRESS: CHECKPOINT`) | `tester.md` | `tester2.md`, `tester3.md` | no |
| 5 | Final Reviewer (gate) | `final.md` | `final.md` (`ACTION:` line) | **YES — only role** |
| 6 | Post-release verify (deterministic; **not** an agent) | — (`postrelease_step`) | `state/iter-NN/postrelease.md` (`POSTRELEASE:` line) | no — read-only clone/verify |

The loop reads the `VERDICT:` / `RESULT:` / `ACTION:` sentinel lines to branch,
plus the one mandated marker line `PROGRESS: CHECKPOINT`, which separates a tester
round cut short (`UNFINISHED`, stage 4c) from a genuinely red suite (`RED`, stage
4b) -- two of the five dispositions below, not the whole space; it never parses
free-form prose for control flow.

**The tester's `RESULT:` line is FIVE-valued.** The pure `classify_test_report`
decides it, first match wins, and the single I/O seam `read_test_disposition` is the
only place the pipeline reads that verdict off disk: `PASS` (an earned sentinel, and
it outranks a checkpoint claim), `UNFINISHED` (the mandated marker STARTING a line --
deliberately ranked ABOVE the next one, so a round the hard per-stage cap cut short
keeps buying its retries instead of being read as a considered block), `BLOCKED` (an
anchored `RESULT: BLOCKED` with no marker), `RED` (an anchored `RESULT: FAIL` with no
marker), and `NONE` (no recognizable verdict -- empty text, an unknown token, or a
`RESULT:` line that is not the last non-empty one). Only the two members of
`TEST_GATE_REPAIR_DISPOSITIONS` buy the iteration's one repair round -- `UNFINISHED`
buys 4c, `RED` buys 4b -- so the other three route straight to the gate; naming a
sixth disposition in the code without naming it here reds the suite.

**`BLOCKED` is the one non-`PASS` disposition a ship may cross, and it is
RECORD-ONLY.** It reports that the Expected Behaviors do NOT hold AND nothing is
broken: the spec was unimplementable as written, so the iteration's honest product is
a truthful record of that. `roles/final.md` admits it only under four CONJUNCTIVE
conditions -- the AUTHORITATIVE newest-round sentinel is exactly `RESULT: BLOCKED`;
the reviewer item still holds; the gate's own full-suite run is green; and every
changed path is a Markdown file at the repo ROOT (no `.py`, nothing under `roles/` or
`scripts/`, no `.gitignore`, no config file, no path containing a `/`). That last
condition is one no other verdict faces, which makes the branch STRICTLY more
demanding than a `PASS` rather than a bypass: a `BLOCKED` tree carrying a code or
role-card edit is a gate FAILURE, not a ship.

**When a sentinel is ABSENT.** An absent `ACTION:` line means two different things: "the
gate has written no verdict yet" (it was cut off) and "the gate wrote a malformed one".
Until iteration 194 the final gate collapsed both into the same answer as an explicit
`ACTION: REVERTED`, so a gate killed at the hard per-stage cap mid-verification destroyed
an otherwise-green iteration -- which happened nine times before iteration 194 closed
the gap; the attempt logs from that era are still on disk. That answer is right for a stage that RAN TO
COMPLETION (no verdict is evidence about the artifact) and lossy for one that was KILLED
(evidence about the machine). Iteration 189 shipped the successor: the pure
`ship_decision` + frozen `ShipDecision` pair, whose vocabulary `SHIP_DECISION_TOKENS` is
`SHIP` / `RETRY` / `REVERT`, and whose one divergence from the old rule is that an absent
verdict on a KILLED attempt with retries left resolves to `RETRY` instead of a revert.

**Iteration 194 WIRED it at the live final gate in `run_iteration`.** That gate is now a
bounded rounds loop: at most `FINAL_GATE_MAX_ROUNDS` rounds, each one `run_stage(...,
"final", ...)` plus one `ship_decision` verdict. The kill fact is read from the artifact
`run_stage` already writes, by `stage_attempt_killed`, which classifies the newest
`final.attempt<N>.log` through the existing `classify_attempt_failure` -- a READER of that
classifier, not a second way to know the same thing, and `run_stage`'s signature is
untouched. `action` is still sourced with `contains`, deliberately NOT with
`parse_ship_action` (which additionally demands the token be the last non-empty line and
would therefore revert iterations that ship today). The LAST round is passed
`retries_remaining=False`, so the loop provably ends in a ship or a revert and cannot
spin. `save_final_gate_round` COPIES a retried round's report and log aside for forensics
and never moves them, because a moved report would leave the next round with no output
file, which `run_iteration` answers with `infra-fail` -- and two of those cool the whole
loop. Being a control-path change, it is INERT in any already-running brain until an
operator restarts the dispatcher. `run_execution_plan`'s mirror release gate is
deliberately NOT wired: it is unreachable today, because `derive_stage_sequence` equals
`_default_stage_sequence()` for every configured product. A suite brake
(`sentinel_dormancy_gaps`) reds if these paragraphs stop citing every member of
`SHIP_DECISION_TOKENS`, or if a dormancy claim about `ship_decision` outlives its call
site.

Stage 6 runs **only after `ACTION: PUSHED`** (the ship branch); it is SKIPPED on a
no-ship iteration. It is a deterministic inline step, not an agent-CLI run
(bite 1 built the whole verify as a mechanical helper, and the quality bar demands
deterministic + offline-testable — an agent stage is neither). It never touches
git write state: its only git is the read-only clone inside `verify_fresh_clone`.

Stage 0 (dual-PM-scout pre-stage, wired 2026-08-04 with operator sign-off) is
default ON since iter 320: `dual_pm_scouts` defaults to `true` in `ProductConfig`,
and a product opts out with `"dual_pm_scouts": false` in its config.json, which
runs the single-PM pipeline (this paragraph's stated polarity is policed against
the live default by `foundry.dual_scout_default_claim_gaps`). Two scouts run
SEQUENTIALLY (single-brain concurrency preserved), each proposing 2-3 candidates
in its assigned lens; they decide nothing. The PM lead then triages the combined
slate and picks exactly ONE feature, justifying it against the strongest
alternative (see `roles/pm.md`). A failed scout maps to the PM-stage infra-fail
idiom -- no revert, since nothing is built yet. Rationale: single-PM discovery
degenerates into shape-clones once a roadmap is exhausted (observed iters
90-101); two decorrelated lenses restore candidate diversity.

As of iter 72 the stage SEQUENCE is manifest-derivable: a product may drop a
`staffing.json` to activate an extra (or reordered) seat, and `run_iteration`
delegates the whole pipeline to the manifest-driven executor
(`run_execution_plan`) ONLY when that manifest is non-default, `lint_manifest`-clean,
and ends on the ship gate. An absent / default-equivalent / lint-dirty /
release-not-last manifest -- i.e. every configured product today -- runs the five
core stages above byte-for-byte, so the default path is unchanged.

## 3. Invariants (do not regress these)

- **Output-file success.** `run_stage` returns success iff the named output file
  exists and is non-empty. Rationale: agents (and processes) report success
  unreliably; a written artifact is the only trustworthy signal.
- **Independent, pessimistic gate.** The Final Reviewer re-runs the full suite,
  checks the working tree is clean of stray files, and is the sole git-writer.
  Ship requires `ACTION: PUSHED <sha>` AND a changed remote head; otherwise the
  loop reverts to `origin/<branch>`. **A revert keeps approved work:** before its
  `reset --hard`, `revert_repo` calls `capture_abort_patch` (the uncommitted tree
  is saved as `state/iter-N/ABORTED_IMPLEMENTATION.patch`) and then
  `flag_resumable_after_revert` (an approved + tested tree with no ship decision
  is flagged `RESUMABLE.md`). Both are best-effort and wrapped at the call site,
  so neither can ever block or skip the reset. The `resumable` verb
  (`foundry resumable`) lists each OPEN tree, an operator `PARKED.md` parks one,
  and PM duty 0a re-lands the lowest OPEN patch verbatim before any new feature.
  **Post-release re-verification:** after a
  ship, `postrelease_step` re-verifies the *pushed* commit from a throwaway
  fresh clone (clone → setup → test → sha-match → optional smoke) and emits
  `POSTRELEASE: HEALTHY|BROKEN|INCOMPLETE` (a suite timeout with no failure
  line is INCOMPLETE (no hotfix flag) unless the previous post-release was also
  INCOMPLETE). This closes the gap the gate cannot: it proves
  the release is deployable from a clean checkout, not just that the working tree
  was green (catches a file never `git add`-ed, lockfile drift, dev-tree-only
  imports). A BROKEN result NEVER reverts or force-pushes the public commit — it
  raises a per-product `HOTFIX_NEEDED.md` flag that the next PM must clear by
  fixing forward; a transient network-boundary failure is treated as infra
  (skipped, HEALTHY) and never raises a false hotfix.
- **Tester isolation.** The Tester may read the spec, README, roadmap, `tests/`,
  and the product's observable output — never `src/`, notes, or diffs. Its tests
  encode the spec, not the implementation. The prompt channel is isolated too
  (OPERATOR 2026-11-28): every stage in `TESTER_ISOLATED_STAGES` receives the
  learnings digest only after `drop_current_iteration_lessons` strips this
  iteration's implementation-side lessons (`ENG`, `REV`, `FIX`, `FINAL`, ...),
  while spec-side tags (`PM`, `TEST`, every scout) and older iterations are kept.
  That stage tuple is derived from the retry table (`UNFINISHED_TEST_RETRY_STAGES`),
  not hand-listed, because iter 560's hand-listed literal missed `tester-retry2`.
- **Anti-delegation clause** is appended to every stage prompt (see
  `foundry.ANTI_DELEGATION`). Without it a general-purpose sub-agent inherits the
  heavy-work gate and recursively launches another runner instead of working.
- **Resilience.** Per stage: up to 4 attempts (`auth`: exactly ONE, see below), with
  the backoff priced by failure KIND rather than by attempt index alone
  (`foundry.retry_ladder_lines` renders these straight from `retry_delay`, so the
  LADDER FIGURES cannot drift from the code; whether a rung is WALKED is a separate
  claim, policed for `auth` by `foundry.auth_hold_claim_gaps`):
  timeout, cli-error, auth: 1 → 2 → 4 min; stalled: 1 → 5 → 20 min; service, other: 10 → 20 → 40 min.
  Since iter 411 the `auth` rung is rendered but never walked: `run_stage` makes ONE
  `auth` attempt, then holds `AUTH_HOLD_SECONDS` (30 min) through the STOP-aware
  `sleep_interruptible` seam and returns the stage failed -- so recovery after
  re-authentication takes up to 30 min, not 7.
  Opt-in `auth_resume_max` (default 0 = exactly the above) re-runs the SAME stage
  after each hold, up to that many times, naming each attempt's log with a
  monotonic `<stage>.attempt<n>.log`; a STOP during the hold still ends the stage.
  A `could not connect to the endpoint url` attempt files as `unreachable` instead: `run_stage`
  waits `UNREACHABLE_HOLD_SECONDS` (5 min) and re-runs the SAME stage, up to `UNREACHABLE_RESUME_MAX`
  (12) times, notifying no human; a plain `connection stalled` keeps the `stalled` ladder.
  Per loop, in `foundry.run_continuous` ONLY: after 2 consecutive infra-failing
  iterations, cool down 30m→1h→2h→4h. The SUPPORTED entry point has NO such
  ladder: `launch.sh` execs `dispatcher.py`, whose shift loop calls
  `foundry.run_iteration` directly and keeps no infra streak, so a supported shift
  retries per STAGE and never pauses between iterations
  (`foundry.infra_cooldown_owners` derives the owning functions from the source, so
  this scoping cannot drift from the code either). Giving the dispatcher a ladder is
  a separate, operator-gated bite. A STOP
  sentinel is honored between every stage and during every sleep. An external
  `scheduled` watchdog (`watchdog.py`) closes the one gap this cannot: if the
  dispatcher PROCESS itself dies (crash/OOM/kill/restart), the watchdog
  resurrects it -- but only IFF it is truly down AND no STOP is present, so it
  never violates single-brain (§4) or STOP-respect. It is a standalone module
  off the control path (process-scan liveness, no PID-file, no edit to
  `dispatcher.py`/`foundry.py`).

## 4. The single-brain rule (why the dispatcher exists)

Every agent-CLI run draws from ONE finite per-account model-API token budget.
Two continuous loops in parallel starve it and both stall ("Too many tokens" /
120s time-to-first-token). The dispatcher therefore runs **exactly one team
iteration at a time**, round-robin by priority, so the entire budget always
backs a single stream of model calls. Adding teams slows each team's cadence;
it never causes mutual starvation. **Never run two foundry loops (or a foundry
loop plus another continuous agent loop) against the same account concurrently.**

- **Human escalation (`notify_cmd`).** The ONLY way the loop calls a human is the
  opt-in `notify_cmd` shell command (default empty = page nobody), fired through the
  `_notify_human_hold` seam on exactly two triggers: `auth` -- before EVERY auth hold
  in `run_stage`, so one held stage can page up to `auth_resume_max` + 1 times -- and
  `hotfix` -- once, when `postrelease_step` newly raises `HOTFIX_NEEDED.md` (detail
  capped at `HOTFIX_NOTIFY_DETAIL_CHARS`). The command gets `FOUNDRY_HOLD_KIND` and
  `FOUNDRY_HOLD_DETAIL` in its env, and is fail-open with a 30 s timeout: a missing,
  failing or slow pager is logged and never changes a hold or a release verdict.
  `foundry notify-test` dry-fires it, and `lint-config` WARNs when `notify_cmd` is
  empty while `auth_resume_max > 0`. A running loop only picks up a pager change
  after a dispatcher restart (`foundry live-lag` shows the lag). The trigger list
  is derived from source by `foundry.notify_trigger_kinds` and checked against this
  bullet by `foundry.notify_doc_gaps`, so a third call site cannot ship undocumented.

## 5. Memory model

Nothing is remembered in-context across stages. Durable memory is:
- `products/<name>/state/iter-NN/*` — every stage's inputs/outputs/logs.
- **Iteration numbering** continues across restarts by scanning `state/iter-*`.
- the product repo's git history + README + roadmap file.
- `products/<name>/LEARNINGS.md` — role-tagged lessons (`- [PM iterNN] ...`).
  A pinned `## Patterns` head holds the durable curated rules; `foundry learnings
  --config <cfg> [--recent N]` renders a bounded digest (that head + the N most-recent
  lessons) so a fresh agent reads high-signal history without slurping the whole log.
  That same bounded digest (newest `PROMPT_LEARNINGS_RECENT` lessons) is ALSO inlined
  into EVERY stage prompt by `build_prompt` under the fixed banner
  `PROMPT_LEARNINGS_LABEL`, so each fresh agent receives it inline — not just on demand
  via the CLI. Of those tail slots, `PROMPT_LEARNINGS_ROLE_RESERVE` are reserved for the
  newest lessons carrying the stage's OWN role tag (item 2 bite 3, iter 232): the window
  is otherwise strictly chronological, so a seat was crowded out of its own steering
  channel at whatever rate other seats happened to write. The reservation is
  COUNT-PRESERVING — only the oldest few slots change hands, so no seat loses the
  cross-role visibility it has today — and the pinned head is NOT role-filtered, because
  that is where cross-role operator directives live. Because the prompt path pays that
  cost on every stage of every iteration, `build_prompt` — and ONLY `build_prompt` —
  also bounds the digest by CHARACTERS: each lesson line is capped at
  `PROMPT_LEARNINGS_LESSON_CHARS`, cut at the last complete SENTENCE inside that cap
  rather than mid-word (iter 243, `truncate_lesson_at_sentence`; a line with no
  sentence end in the upper half of the cap still cuts mid-word, so the worst case is
  what shipped before), and the tail admitted newest-first within
  `PROMPT_LEARNINGS_BUDGET_CHARS`, and the pinned head is bounded the same way —
  each head BULLET BLOCK capped at
  `PROMPT_LEARNINGS_HEAD_BULLET_CHARS` and blocks admitted top-down (so the
  highest-precedence leading rules survive) within `PROMPT_LEARNINGS_HEAD_BUDGET_CHARS`.
  The head was originally exempt from that bound as "curated and small"; it grew to 63%
  of the digest, so the exemption is closed. Any elision emits ONE loud
  `> [head bounded: ...]` notice line, never a silent cut. Because that notice can only
  exist once steering has ALREADY been deleted, `doctor`'s steering-head gauge also
  reports the head's remaining headroom and WARNs while the head still arrives WHOLE,
  once that headroom falls inside `PROMPT_LEARNINGS_HEAD_NEAR_WALL_CHARS` (iter 337);
  that branch is report-only and claims no elision. The `foundry learnings`
  CLI/`--json` view and the `AGENTS.md` renderer pass NONE of these caps, so operator-
  facing renderings still show the head and the lessons in FULL.
- `products/<name>/NIGHT_LOG.md` — the event timeline; `DISPATCH_LOG.md` — shifts.
  The dispatcher also surfaces prd progress ("N/M stories pass") into `DISPATCH_LOG.md`
  per shift for any product that has a `prd.json` (item 1); a no-op until one exists.
- `products/<name>/events.jsonl` — a machine-readable JSONL mirror of the
  NIGHT_LOG timeline (one `{ts, event, ...}` JSON object per line, `ts` is a
  tz-aware UTC ISO-8601 instant). Each record emitted from `log()` also carries a
  semantic `kind` (one of ship / revert / postrelease / timing / backoff / stop /
  lifecycle / fix / iteration / stage / info) derived by the pure
  `classify_event(msg)` (item 10), so the stream is FILTERABLE by event type
  without re-parsing the free-form `msg`; `event` stays `"log"` (backward
  compatible) and historical lines without `kind` remain valid JSON. Written
  best-effort alongside every NIGHT_LOG line; purely diagnostic (never read on a
  control path) and git-ignored.
- Per-ship suite wall-time (item 7): on every genuine ship `postrelease_step`
  records the fresh-clone test-suite seconds — a `fresh-clone suite wall-time:
  N.NNs` line in NIGHT_LOG/events (flagged `SLOW` past `SUITE_SLOW_SECONDS`) and
  a `suite_seconds:` body line in `state/iter-NN/postrelease.md` — so unattended
  throughput is measurable. Diagnostic only, off every control path.
  (item 7 bite 2) When that measured wall-time exceeds `SUITE_SLOW_SECONDS` on a
  genuine ship, `postrelease_step` also raises a per-product advisory
  `SPEED_STORY_NEEDED.md` flag (auto-cleared on the next genuine fast ship) so
  the next single-shot PM sees the throughput signal — ADVISORY / NON-blocking
  and subordinate to `HOTFIX_NEEDED.md`, off every control path.

## 6. Extending the foundry (platform team's charter)

Small, safe, reversible increments that keep `tests/` green and keep
`foundry.py` / `dispatcher.py` importable. Candidate work lives in
`PLATFORM_ROADMAP.md`. Never change a running loop's resume semantics
(iteration numbering, state layout, sentinel lines) without a migration note.

**Migration notes**
- *iter 03:* new diagnostic sentinel `POSTRELEASE: HEALTHY|BROKEN` (written to
  `state/iter-NN/postrelease.md`) and a new per-product `HOTFIX_NEEDED.md` flag.
  Both are ADDITIVE and off the control path — `run_iteration`/`run_continuous`
  still branch only on `VERDICT:`/`RESULT:`/`ACTION:` and `res["status"]`
  ∈ {shipped, no-ship, infra-fail, stopped}; `POSTRELEASE:` rides along as an
  additive `res["postrelease"]` key. Iteration numbering and `state/iter-NN`
  layout are unchanged, so a live loop resumes cleanly on restart.
- *iter 12:* the FIRST `dispatcher.py` edit — a per-shift diagnostic
  `foundry.dispatch_progress_line(cfg)` call whose non-`None` result is `dlog`-ged
  (item 1, bite 2a). ADDITIVE and off the control path: it introduces NO sentinel,
  does not touch the round-robin order / STOP handling / `res["status"]` branching /
  iteration numbering / `state/iter-NN` layout, and is a runtime no-op (returns
  `None`) for every product until an operator adds a `prd.json`. So the live loop
  is byte-identical today and resumes cleanly on restart. The automatic global-stop
  half (bite 2b), which WOULD touch loop-termination/resume semantics, is deferred.
- *iter 14:* item 7 bite 2 (COMPLETES item 7) — a new per-product advisory
  `SPEED_STORY_NEEDED.md` flag raised inside `postrelease_step` when a genuine
  ship's measured fresh-clone suite wall-time exceeds `SUITE_SLOW_SECONDS`
  (auto-cleared on the next genuine fast ship), plus an ADVISORY `roles/pm.md`
  duty (0b). ADDITIVE and off the control path: it introduces NO new sentinel,
  its flag write/clear is swallow-wrapped so it never changes the returned
  `PostReleaseResult` / `POSTRELEASE:` sentinel, and it does not touch the
  `VERDICT:`/`RESULT:`/`ACTION:` contract, `res["status"]` branching,
  iteration numbering, or the `state/iter-NN` layout. So a live loop is
  byte-identical today and resumes cleanly on restart — the advisory activates
  only on a clean restart.
- *iter 68:* item 19 bite 2 -- the FIRST `run_iteration` control-flow touch for
  the manifest-driven pipeline. `run_iteration` now READS the product's staffing
  manifest each iteration (`load_staffing_manifest(cfg)` -> `dict | None`,
  resolved to `<work_root>/staffing.json` by default) and derives a stage
  sequence. This bite only DETECTS a non-default team (an extra/reordered seat):
  it logs one diagnostic and still runs the existing fixed pipeline; the
  manifest-driven EXECUTOR is deferred to bite 3. ADDITIVE and a runtime no-op
  for every product today -- an absent OR default-equivalent manifest derives to
  `_default_stage_sequence()`, so the guard changes nothing until an operator
  adds a non-default `staffing.json`. It introduces NO new sentinel and NO new
  state artifact; iteration numbering, the `state/iter-NN` layout, and the
  `VERDICT:`/`RESULT:`/`ACTION:`/`POSTRELEASE:` contract are unchanged, so a live
  loop is byte-identical today and resumes cleanly on restart.

- *iter 72:* item 19 bite 3b-ii (COMPLETES item 19) -- WIRE the manifest-driven
  executor into `run_iteration`. The iter-68 detect-only guard is REPLACED: for a
  NON-default staffing manifest that `lint_manifest`-clean AND whose execution
  plan ENDS on the ship gate, `run_iteration` delegates the whole pipeline to
  `run_execution_plan(cfg, iteration, plan, base)` and returns its result
  verbatim; every other case (absent / default-equivalent / lint-dirty /
  release-not-last -- every configured product today) runs the existing fixed
  pipeline byte-for-byte. DORMANT-UNTIL-DATA and off the real control path today:
  no configured product ships a non-default `staffing.json`, so a live loop is
  byte-identical and resumes cleanly on restart; delegation activates only when an
  operator adds a valid non-default manifest. It introduces NO new sentinel and NO
  new state artifact; iteration numbering, the `state/iter-NN` layout, and the
  `VERDICT:`/`RESULT:`/`ACTION:`/`POSTRELEASE:` contract are unchanged.

## 7. Public-safety: the committed portable leak-guard

This repository is public and the dispatcher auto-pushes on every ship with no
human in the review loop, so a drifted iteration could reintroduce an internal
or personal token into a public commit. Two committed, portable, standalone
scripts guard against that, both OFF the pipeline control path (nothing imports
them, so `foundry.py` / `dispatcher.py` / `roles/` are untouched):

- `scripts/leak_guard.py` (+ a base64-encoded `scripts/leak_denylist.txt`) scans
  a git tree or an explicit file list against the denylist and exits non-zero on
  any hit (item 16 bites 1–2).
- `scripts/install_hooks.sh` arms that guard as a `.git/hooks/pre-push` hook in
  one command (`sh scripts/install_hooks.sh`) — git does NOT clone hooks, so
  each fresh checkout must arm it. Idempotent; a foreign existing hook is backed
  up first; the armed hook fails CLOSED on a finding/error and OPEN only if the
  guard script is entirely absent (item 16 bite 2b).

The armed hook blocks a leaky push locally. The **hard in-loop final-gate
pre-push check** — the `final` role running the scanner (`python3 <repo>/scripts/leak_guard.py --ref HEAD --repo <repo>`) after the commit and
before the push, so the loop self-blocks a leaky ship even without a hook — is now
**WIRED** into `roles/final.md` as a repo-agnostic gate step: it is skipped when the
product repo lacks the scanner, and a non-zero exit fails CLOSED to the revert path.
This is the belt-and-suspenders second block; the installed git `pre-push` hook is the
primary. This completes roadmap item 16 (bite 3 of 3).
