# Platform Roadmap — how the foundry improves itself

The `_platform` team (highest dispatcher priority) works this list one small,
reversible increment per iteration, keeping `tests/` green. Seeded from the
`ralph` and `ai-brownfield-practices` skills and the repolens build. The PM
re-orders by value each iteration; ship-order is a suggestion, not a contract.

## Roadmap file contract (added iter 122)

This file is the terse LIVE index. Per-iteration history lives VERBATIM in
`PLATFORM_ROADMAP_ARCHIVE.md`, which no role reads. Two suite tests enforce the split, so keep it:
`roadmap_size_verdict` fails if this file exceeds `ROADMAP_SIZE_WARN_CHARS` (60,000; this file was
312,487 chars before the split and 88.8% of it was done history), and `roadmap_archive_gaps` fails
if any iteration named in the Done ledger has no bullet in the archive. Therefore: **a new Done
ledger row and its verbatim archive bullet must land in the SAME commit**, the row must be one line
of at most 120 chars, and no archived bullet may ever be re-worded, re-wrapped or re-ordered. When
the index approaches the budget, archive more; do not raise the constant without a measurement.

WHO WRITES THE RECORD (changed iter 124, was the cause of two permanently lost iterations): each
iteration's PM writes its OWN record -- the one-line `- iter N ` Done-ledger row in THIS file AND the
verbatim `- **iter N ` bullet in `PLATFORM_ROADMAP_ARCHIVE.md` -- in the very commit that ships that
iteration. It is NOT deferred to a later iteration's PM. That deferral is exactly what silently lost
iterations 64 and 122: the record was owed by a successor, and a reverted successor drops it forever
(iteration 123 ended PENDING and took 122's record with it). A THIRD suite brake now enforces this
from GIT ship-truth (`roadmap_ledger_gaps`, iter 124): every iteration whose commit subject carries a
`(foundry iter N)` tag must have a ledger row here OR a bullet in the archive, with NO grace window --
because under this contract a shipped iteration is already recorded, so an exemption could only hide
the failure it is meant to catch.

STATUS (iter 458): ledger and archive current through 458 (193/194/199/201/203/205/221-225/241 never shipped,
none owes a row; 230 re-landed as 231, keeps its row).
STILL OPEN:
(d), (j), (k), and (o).
NEXT UP, in value order: (a) Only the OPTIONAL 25-guard
CONSOLIDATION remains, and it does NOT unblock strangler steps 2/3 (one guard still freezes
`dispatcher.py` and the meta-test requires it to); (c) CLOSED -- CONSUMER HALF SHIPPED iter 230 (measurement half, 229): `doctor`'s fifth never-blocking drift line. Read the archive's `- **iter 230` bullet BEFORE proposing any further wiring of this measurement; (d) relax `roles/tester.md`'s
prose discipline around the two gate tokens, which iteration 127 makes safe but which MUST NOT ship in
the same iteration as 127 itself (a live loop holds the pre-127 `foundry.py` in memory). (f) SHIPPED iter 133 -- record in the archive. (g) **candidates half SHIPPED iter 131; `parse_triage_winner` half SHIPPED iter 324 (32 of 38 unparsed bodies healed, 0 regressions).** STILL OPEN: rendering "present but unparsed" distinctly from "absent". (i) **DE-LISTED by iteration 130's scout A -- do NOT re-propose:** detail in the archive. ALSO STILL OPEN: the iteration-121 RETRY (its 51,824-byte
`products/_platform/state/iter-121/REVERTED_IMPLEMENTATION.patch` is preserved and its FINAL lesson
authorises the retry, plus the dispatcher restart that lesson demands). Scout A's per-product
`fast_test_cmd` for the build stages was DE-LISTED by iteration 126's spec -- detail in the archive
(iteration 126's bullet); do NOT re-propose.
(j) ACTIVATE-ON-LAG and (k) the parallel-suite bite are both OPEN; iteration 136's evidence and both bites' constraints are in the archive.
(l) SHIPPED iter 160 -- detail in the archive.
(o) OPEN and the PREREQUISITE for any dispatcher-side change -- re-scope the 26 control-path freeze guards to an AST/symbol invariant; TEST-OWNED, own iteration. Detail in the archive.
(p) SHIPPED iters 169/174/175 -- detail in the archive.
(q) OPEN -- iter 584 folds the scan-family count group (15 copies); the exit_code x2 + total x3 groups remain (iter 530 AST census); ONE subset group per iteration behind golden output, never a blanket collapse. Detail in the archive.
(r) DE-LISTED (iter 154) -- detail in the archive; do NOT re-propose.
(s) OPEN -- a repo-wide guard over tests/ banning ambient-tree COUNT preconditions (the iter-154 post-release break); owes two-sided calibration. Detail in the archive.
(t) SHIPPED iter 156 -- detail in the archive.
(u) SHIPPED iter 181 -- detail in the archive.
(v) SHIPPED iter 163 -- detail in the archive.
(w) OPEN -- iteration 165's scout measurements: the company-verdict hoist's obvious shape is KNOWN-RED, plus three DE-LISTINGS (do NOT re-measure). Detail in the archive.
(x) OPEN -- rank duplication by STATEMENTS, never lines; NEXT BITE is the render triplet on the three test-quality Summary classes, golden-captured. Detail in the archive.
(y) OPEN, DOWN-RANKED at 201 -- then scout A's deadtail report (12.0 min/iteration of wall clock after the artifact stops growing); report only, never a kill. Detail in the archive.
(z) NEW (iter 186) -- 4th test-quality lens. CLI SHIPPED iter 323 (`unfailable-asserts`). STILL OPEN:
the `TestQualitySummary` fold and a `company-unfailable-asserts` roll-up. Detail in the archive.
(aa) OPEN but its OBVIOUS shape is KNOWN-RED (do NOT re-propose as a one-iteration bite): the prompt learnings tail is MIS-TUNED, and every route that changes it edits prior tests on the fleet-wide build_prompt path. Detail in the archive.
(bb) NEW (iter 227) -- DEFERRED bites of the gate-eval corpus; detail in the archive.
INDEX BUDGET (a scheduling item, never a competitive candidate): the binding wall is now ONE constant,
`ROADMAP_INDEX_HARD_CHARS` (54,000) -- NOT the 60,000 `ROADMAP_SIZE_WARN_CHARS` -- and the two live tests that
read this file derive it from that constant, so crossing it turns the suite RED and REVERTS the iteration for a
docs-only reason. Since iter 145 `foundry doctor` prints a `roadmap-index:` line that WARNs within 3,000 chars
of the wall: ASK IT rather than measuring by hand. GROWTH, re-derived iter 166 with window+method (the figure
it replaces reproduced under none): the mean of the six per-ship deltas over iterations 159-165, paydowns excluded, is +594/iteration; worst ship seen is 165's +1,434, which left 222 chars of headroom at iter 166. Three rules that do not change: measure `len(text)`, never `wc -c`
(multibyte dashes read ~163 bytes high); NEVER delete an old `- iter N ` ledger row
(`tests/test_iter122_behavior.py:179` pins 98 frozen numbers, each needing exactly one row HERE)
or a frozen `- **iter N ` archive bullet; a move must DELETE the lines from this file, never copy them (iter
140's `## Item 16` brake). The only safe paydown is moving COMPLETED item prose and spent STATUS paragraphs
verbatim, and iter 166 UNBLOCKED it: behavior 8's `headings[-1]` pin is now an append-only PREFIX freeze, so a
NEW `## Compacted from the index by iter NNN` archive heading is legal. PAYDOWN DONE at 167 CLOSED blocks (f)/(l)/(t)/(v). SECOND legal paydown (iter 228): DELETE a Done row the archive ALREADY covers and no test pins -- `roadmap_redundant_rows` names them, `pinned` is caller-supplied, and 28 of the 67 rows in 126-198 are pinned by a live behavior module, so the "an old row" rule above means a PINNED row.

| # | Increment | Why | Done when |
|---|---|---|---|
| 1 | `prd.json`-style machine roadmap per product (id/title/criteria/passes) | Deterministic global stop + progress, vs parsing prose | dispatcher can report "N/M stories pass" via a jq-able file — **[iter 11, bite 1/3 = pure `prd_status(prd_text)` parser + frozen `PrdStatus` + on-demand `foundry prd --config <cfg>` CLI (dormant); iter 12, bite 2a/3 = wire `prd_status` into the dispatcher as a DIAGNOSTIC per-shift "N/M stories pass" log line via pure `dispatch_progress_line(cfg)` (dormant-until-data: no product has a `prd.json` yet); bite 2c = iter 143 ships the PRODUCER (`prd-init`), so the file is MAKEABLE; still unfed by design; bite 2b (future) = automatic global stop when a prd is complete → touches loop-termination/resume semantics, own iter + migration note → COMPLETES item 1]** |
| 2 | Consolidate LEARNINGS into a pinned `## Patterns` head section | COMPLETED | SHIPPED iter 08 -- prose in the archive (iter 204) |
| 3 | Emit an `AGENTS.md` into each product repo from its learnings | Fresh agents auto-read house rules; less re-learning | product repo has an up-to-date AGENTS.md — **[shipping iter 09, bite 1/2 = pure `render_agents_md` helper + on-demand `foundry agents` CLI; bite 2 (future) = auto-refresh AGENTS.md at ship time]** |
| 4 | Risk-split the final gate (test-only diff = light gate) | Cut gate latency ~half for coverage-only iterations | gate detects "no src/ change" and runs the light path — **[iter 15, bite 1/2 = pure `classify_gate_scope` + frozen `GateScope` + patchable `GATE_TEST_DIR_NAMES`/`GATE_DOC_SUFFIXES` + on-demand `foundry gate-scope` CLI (DORMANT; the final gate does NOT consult it, §3 full-suite-rerun invariant untouched); bite 2 (future) = wire the light path into the final gate while preserving the §3 invariant → COMPLETES item 4]** |
| 5 | Task-size guard: PM must confirm a feature fits <50% context | COMPLETED | SHIPPED iter 10 -- prose in the archive (iter 204) |
| 6 | Mutation-testing gate (mutmut) as a deterministic weak-assertion check | Agents emit assertions that pass without validating behavior | gate can optionally run mutation testing |
| 7 | Per-iteration suite wall-time in the log + auto-parallelize story when slow | COMPLETED | SHIPPED iter 14 -- prose in the archive (iter 204) |
| 8 | `scheduled` watchdog that relaunches the dispatcher if PID gone & no STOP | Survive reboots / crashes truly 24/7 | a documented, tested watchdog exists — **[shipping iter 06]** |
| 9 | `foundry.py doctor` preflight (AC power, agent CLI, uv, remote reachable) | Fail fast before burning a shift on a broken env | `doctor` subcommand returns actionable checks — **[shipping iter 01]** |
| 10 | Structured JSON event log alongside the markdown NIGHT_LOG | Machine-readable status for dashboards / the reporter | events.jsonl written per stage — **[shipping iter 05]** (retry; iter 04 was reverted by an external public-release STOP, not a feature defect) |
| 11 | **Post-release verification gate** (fresh-clone) + conventional revertable commit contract | COMPLETED | SHIPPED iters 02+03 -- prose in the archive (iter 243) |
| 12 | Read-only `foundry status` company-health probe | COMPLETED | SHIPPED iter 16 -- prose in the archive (iter 204) |
| 13 | Read-only `foundry history` multi-iteration ship ledger | COMPLETED | SHIPPED iter 17 -- prose in the archive (iter 204) |
| 14 | Single-brain launch preflight (`foundry single-brain`) | COMPLETED | SHIPPED iter 24 -- prose in the archive (iter 243); successor `--json` open |

## Ship order (PM re-orders by value each iteration)

### Done ledger -- one line per shipped iteration

Full per-iteration detail lives VERBATIM in `PLATFORM_ROADMAP_ARCHIVE.md`; it is never
summarised and never read by a role. Keep this index terse: two suite tests fail this file at
`ROADMAP_INDEX_HARD_CHARS` (54,000 -- the BINDING wall, see INDEX BUDGET above), a third warns at
`ROADMAP_SIZE_WARN_CHARS` (60,000), and a fourth fails if any iteration named here has no bullet
in the archive.

- iter 1 -- item 9 (`foundry doctor`).
- iter 2 -- item 11, bite 1 of 2 (SPLIT as instructed above).
- iter 3 -- item 11, bite 2 of 2 (DONE — completes item 11).
- iter 5 -- item 10 (structured JSON event log `events.jsonl`) — RETRY.
- iter 6 -- item 8 (`scheduled` watchdog to resurrect the dispatcher).
- iter 7 -- item 2, bite 1 of 2 (SPLIT — the pre-declared next-highest-value item).
- iter 8 -- item 2, bite 2 of 2 (DONE — completes item 2).
- iter 9 -- item 3, bite 1 of 2 (SPLIT — the pre-declared next-highest-value item).
- iter 10 -- item 5 (Task-size guard) — DONE, COMPLETES item 5.
- iter 11 -- item 1, bite 1 of 2 (SPLIT — the roadmap's #1-value item, deferred every iteration until now because its...
- iter 12 -- item 1, bite 2a of (now) 3 — the reporting half of the iter-11 "bite 2".
- iter 13 -- item 7, bite 1 of 2 (SPLIT — chosen OVER the pre-declared item 1 bite 2b on the standing value×safety×si...
- iter 14 -- item 7, bite 2 of 2 (DONE — COMPLETES item 7).
- iter 15 -- item 4, bite 1 of 2 (SPLIT — the remaining safe additive item, chosen OVER the pre-declared item 1 bite...
- iter 16 -- item 12 (NEW — read-only `foundry status` company-health probe; DONE, COMPLETES item 12).
- iter 17 -- item 13 (NEW — read-only `foundry history` multi-iteration ship ledger; DONE, COMPLETES item 13).
- iter 18 -- NEW read-only `foundry timing` per-iteration suite wall-time digest (the successor iter 17 pre-declared).
- iter 19 -- NEW `foundry status --json` machine-readable health output (the alerting-grade complement of the iter-16...
- iter 20 -- NEW `foundry history --json` machine-readable ship-ledger output (the ledger half of the iter-19 pre-dec...
- iter 21 -- NEW `foundry timing --json` machine-readable throughput digest (the symmetric successor iter 20 pre-decl...
- iter 22 -- NEW `foundry weak-tests` — an offline, deterministic assertion-free-test detector (the offline slice of...
- iter 23 -- NEW `foundry weak-tests --json` — the machine-readable successor iter 22 pre-declared (completes the rea...
- iter 24 -- NEW `foundry single-brain` launch preflight (item 14 — the highest value × safety × size increment avail...
- iter 25 -- NEW `foundry single-brain --json` machine-readable launch-preflight verdict (the successor iter 24 pre-d...
- iter 26 -- NEW typed `events.jsonl` `kind` classifier (completes item 10's half-delivered "machine-readable status...
- iter 27 -- NEW read-only `foundry events` reader/digest over the typed `events.jsonl` (completes item 10's READ hal...
- iter 28 -- NEW `foundry preflight` composite LAUNCH gate (unifies the `doctor` (iter 01) + `single-brain` (iter 24)...
- iter 30 -- RETRY of iter 29 (`foundry company-status`) — infra-stalled, NOT a feature defect.
- iter 31 -- NEW `foundry company-history` — the company-wide roll-up of the iter-17 ship LEDGER (the symmetric TREND...
- iter 32 -- HOTFIX (post-release BROKEN from iter 31) — make the fresh-clone suite green; NO roadmap feature.
- iter 39 -- `foundry company-timing` BITE 1 of 2 — the pure foundation; SPLIT to break a 6-iteration tester-stall de...
- iter 40 -- `foundry company-timing` BITE 2 of 2 (COMPLETES the feature) — the company-wide roll-up CLI on top of th...
- iter 42 -- `foundry company-weak-tests` BITE 1 of 2 — the pure `gather_weak_tests` foundation; SPLIT to break an in...
- iter 43 -- `foundry company-weak-tests` BITE 2 of 2 (COMPLETES the feature) — the company-wide roll-up CLI on top o...
- iter 44 -- `foundry company-events` BITE 1 of 2 — the pure `gather_events` foundation; the last `company-*` member,...
- iter 46 -- `foundry company-events` BITE 2 of 2 (COMPLETES the feature AND the 5-member `company-*` family) — RETRY...
- iter 47 -- NEW pure `find_constant_assert_tests` offline weak-assertion detector (item 6 offline slice, BITE 1 of 2...
- iter 48 -- item 6 offline slice, BITE 2 of 2 (COMPLETES the offline slice) — NEW read-only `foundry constant-assert...
- iter 49 -- item 16, BITE 1 of 3 — NEW committed, portable, offline leak-guard CORE (`scripts/leak_guard.py`) + a SE...
- iter 50 -- item 16, BITE 2 of 3 — make the committed leak-guard RUNNABLE: a `main()` CLI + a single monkeypatchable...
- iter 51 -- item 16, BITE 2b of 3 — NEW `scripts/install_hooks.sh`: a portable, one-command pre-push hook installer...
- iter 52 -- item 16, BITE 3 of 3 (COMPLETES item 16) — final-gate integration: the `final` role runs the committed l...
- iter 54 -- RETRY of iter 53 (reverted for an ENVIRONMENTAL tester stall, NOT a review defect) -- NEW read-only `fou...
- iter 55 -- NEW pure `find_always_skipped_tests` offline always-skipped-test detector -- extends the item-6 offline...
- iter 56 -- NEW read-only `foundry skipped-tests` CLI (item 6 offline slice, BITE 2 of 2 -- surfaces the iter-55 dor...
- iter 57 -- NEW read-only `foundry company-skipped-tests` -- the company-wide roll-up of the per-product iter-56 `sk...
- iter 58 -- NEW read-only `foundry test-quality` -- a per-product COMPOSITE quality gate that folds all THREE offlin...
- iter 59 -- NEW read-only `foundry company-test-quality` -- the company-wide roll-up of the iter-58 per-product `tes...
- iter 60 -- NEW read-only `foundry lint-config --config <cfg> [--json]` -- an offline, deterministic PRODUCT-config...
- iter 61 -- NEW read-only `foundry company-lint-config --config <dispatch> [--json]` -- the company-wide roll-up of...
- iter 63 -- item 17 `foundry lint-bench [--dir <path>] [--json]` (RE-SPEC of the environmentally-interrupted iter 62...
- iter 65 -- item 18, bite 2 of 3 -- mint the missing core-seat bench card `roles/bench/reviewer.md` + ship the examp...
- iter 66 -- item 18, bite 3 of 3 (COMPLETES item 18) -- ship `docs/TRIGGER_RUBRIC.md`, the static committed trigger-...
- iter 67 -- item 19, bite 1 of 2 -- add a DORMANT pure `derive_stage_sequence(manifest)` (+ a frozen `StageSpec` dat...
- iter 68 -- item 19, bite 2 of 3 (item 19 RE-SPLIT to 3 bites for safety) -- wire the staffing-manifest READ into th...
- iter 69 -- item 19, bite 3a of 3 (bite 3 RE-SPLIT into 3a + 3b for safety) -- add a DORMANT pure `derive_execution_...
- iter 70 -- item 19, bite 3b-i of (now) 2 (bite 3b RE-SPLIT into 3b-i + 3b-ii for safety) -- add a DORMANT module-le...
- iter 72 -- item 19, bite 3b-ii of 2 (COMPLETES item 19) -- WIRE the dormant manifest-driven executor into `run_iter...
- iter 73 -- item 20, bite 1 of ~4 (SPLIT -- item 20 is a MEDIUM item bundling four distinct pieces: the deterministi...
- iter 74 -- item 20, bite 2 of ~4 -- a DORMANT pure verdict-AGGREGATION core for the tri-perspective product gate: `...
- iter 75 -- item 20, bite 3 of ~4 -- a DORMANT pure per-role MODEL-OVERRIDE resolver `resolve_role_model_argv(base_a...
- iter 76 -- item 20, bite 4a of ~5 (item 20 RE-SPLIT: bite 4 = the composite decision core THIS iter; the STAGE wiri...
- iter 77 -- item 21, bite 1 of ~2 (SPLIT -- ORG_DESIGN section 9 / org-design implementation-order step 5: CEO escal...
- iter 78 -- **iter 78 = item 22, bite 1 of ~3 (SPLIT -- ORG_DESIGN section 7 / section 10 / implementation-order ste...
- iter 79 -- item 22, bite 2 of ~3 (ORG_DESIGN section 10: bounded re-staffing hysteresis DIFF core).
- iter 80 -- NEW dual-PM-scout PHASE PLANNER (docs/DUAL_PM_SCOUT_SPEC.md, bite 1 of ~3 -- the pure DORMANT core).
- iter 81 -- dual-PM-scout feature (docs/DUAL_PM_SCOUT_SPEC.md), bite 2 of ~3 (additive-dormant prerequisites).
- iter 82 -- dual-PM-scout feature (docs/DUAL_PM_SCOUT_SPEC.md), bite 3a of ~4 (bite 3 RE-SPLIT into 3a + 3b for safe...
- iter 83 -- dual-PM-scout feature (docs/DUAL_PM_SCOUT_SPEC.md), bite 3b-i of ~4 (bite 3b RE-SPLIT into 3b-i + 3b-ii...
- iter 84 -- dual-PM-scout feature (docs/DUAL_PM_SCOUT_SPEC.md), bite 3b-ii-prep of ~4 (the LAST dormant slice before...
- iter 87 -- RE-SHIP `foundry escalation-check --json` VERBATIM from the reverted iter-85 design (now UNBLOCKED by th...
- iter 88 -- NEW `foundry cadence-review --json` -- the SECOND flat CLI in the org-design `--json` cadence, the direc...
- iter 89 -- NEW `foundry restaffing-review --json` -- the THIRD CLI in the org-design decision-CLI `--json` cadence...
- iter 90 -- NEW `foundry scout-plan --json` -- the FOURTH `--json` CLI in the org-design decision-CLI cadence and th...
- iter 91 -- NEW `foundry gate-verdict --json` -- the FIFTH `--json` CLI in the org-design decision-CLI observability...
- iter 92 -- NEW `foundry gate-precheck --json` -- the SIXTH `--json` CLI in the org-design decision-CLI observabilit...
- iter 93 -- NEW `foundry role-model --json` -- the SEVENTH `--json` CLI in the org-design decision-CLI observability...
- iter 94 -- NEW `foundry product-gate --json` -- the EIGHTH and LAST `--json` CLI in the org-design decision-CLI obs...
- iter 95 -- NEW `foundry prd --json` -- a machine-readable JSON payload for the read-only `prd` story-progress CLI (...
- iter 96 -- NEW `foundry lint-spec --json` -- the TENTH `--json` observability CLI and the THIRD NEW read-only incre...
- iter 97 -- NEW `foundry gate-scope --json` -- the ELEVENTH `--json` observability CLI overall and the FOURTH NEW re...
- iter 98 -- NEW `foundry learnings --json` -- the TWELFTH `--json` observability CLI overall and the FIFTH NEW read-...
- iter 99 -- NEW `foundry agents --json` -- the THIRTEENTH `--json` observability CLI; COMPLETES `--json` coverage of...
- iter 100 -- NEW read-only `foundry outcomes` per-iteration GATE-OUTCOME ledger (reviewer VERDICT + tester RESULT +...
- iter 101 -- NEW `foundry outcomes --json` -- the pre-declared bite 2 of the iter-100 `outcomes` per-iteration gate-...
- iter 104 -- HARDENING of item 2 -- give the inlined `learnings_digest` a real CHARACTER budget (operator-MEASURED h...
- iter 105 -- NEW `foundry novelty-check [--config C] [--limit N] [--json]` -- discovery bite 3 (docs/DISCOVERY_LOOP_...
- iter 106 -- discovery bite 3b (DISCOVERY_LOOP_PLAN.md section 5 "Then USE it") -- WIRE the novelty verdict into the...
- iter 107 -- discovery bite 2 (DISCOVERY_LOOP_PLAN.md sec 4, lens-rotation pool) -- BITE 1 of 2, the DORMANT foundat...
- iter 110 -- NEW reliability item R1 (IPC-self-healing), bite 1 of 2 = the DORMANT connect-probe resolver -- a VERBA...
- iter 112 -- reliability hardening (operator's declared #1 leverage) -- add the WRITE-EARLY (checkpoint-first) rule...
- iter 113 -- discovery bite 2 of 2 (DISCOVERY_LOOP_PLAN.md sec 4) -- WIRE the live scout-lens rotation into the runn...
- iter 114 -- reliability item R1 (IPC-self-healing), bite 2 of 2 = WIRE `resolve_agent_endpoint` into `run_stage`; C...
- iter 115 -- discovery bite 4a (DISCOVERY_LOOP_PLAN.md sec 6) — NEW read-only `foundry directions` decision-log rend...
- iter 116 -- discovery bite 4b (DISCOVERY_LOOP_PLAN.md sec 6) — SHIPPED: the live, TRACKED `DIRECTIONS.md` decision...
- iter 117 -- reliability observability (operator fix #2 of 3) -- NEW read-only `foundry stage-times` per-stage attem...
- iter 118 -- HARDENING of item 2, the SECOND and last half of the digest char budget -- close the `## Patterns` HEAD...
- iter 119 -- reliability: ATTEMPT-AWARE RETRY -- the retry loop stops re-sending a byte-identical prompt (attacks th...
- iter 122 -- roadmap index/archive split + `ROADMAP_SIZE_WARN_CHARS` + 2 pure suite-enforced brakes.
- iter 124 -- third roadmap brake from GIT ship-truth; recovered the lost 64/122 records; PM self-records.
- iters 126-198 -- 39 of the 67 Done rows in this span were archive-covered AND unpinned, so iter 228 COMPACTED them; full per-iteration detail is in `PLATFORM_ROADMAP_ARCHIVE.md`. The other 28 are pinned by a live behavior test and stay below.
- iter 130 -- read-only live-lag report + doctor WARN: names shipped iterations the running brain cannot execute.
- iter 131 -- decision log reads the id-first candidate headings scouts write; heals 5 of 27 committed blocks.
- iter 132 -- freeze-guard meta-test selects by BEHAVIOR, not one name: 12 -> 26 guards policed, 4 pathspec sets.
- iter 133 -- all 6 scout lenses DEFINED in the card, 3 docs de-hardcoded, suite brake on pool/card drift.
- iter 137 -- NEW `foundry new-product` scaffolder + immediate lint; fixes the `USAGE.md` cp on-ramp that exits 1.
- iter 140 -- lint-config NAMES a dispatcher roster and exits 2, instead of advising the `_` prefix that empties it.
- iter 141 -- RESTART_NEEDED.md flag + auto-clear, SHIPPED DORMANT: 26 freeze guards block the dispatcher call site.
- iter 142 -- roles/pm.md gets a RUNNABLE lint-spec invocation; two-sided brake on bare `foundry <verb>` in any card.
- iter 143 -- prd-init renders a schema-valid prd.json from EXPLICIT stories; producer for the live shift-loop meter.
- iter 145 -- one roadmap-index wall constant + pure headroom verdict + a `doctor` WARN line.
- iter 154 -- the read-only-CLI tree guard reads git-visible state, not 6574 files of bytes; 3.7s + a live flake gone.
- iter 157 -- every stage prompt names this product's own config path, name-verified, so card --config verbs run.
- iter 158 -- five spent blurbs + two tombstones leave the index (verbatim to archive); pure roadmap_spent_blocks.
- iter 164 -- doctor's 4th drift line prices the worst stage median vs the HARD 600s cap; engineer sat at 0.0s.
- iter 166 -- iter-158's last-heading archive pin becomes an append-only PREFIX freeze; index paydown unblocked.
- iter 167 -- the spent (l)/(t)/(v) bodies move VERBATIM to a new archive compaction; index drops below 52,000.
- iter 169 -- iter-167's three frozen index-size pins gain a derived per-row allowance; the brake had 8 chars left.
- iter 170 -- weak-test scans scope to the repo's own tests/ dir; 195 of 345 gathered files were gitignored state.
- iter 172 -- rescues rows gain kill_rate (kills/attempts); pm shows a 100% rescue rate while killed on 60 of 186.
- iter 173 -- re-lands iter 172; new losses verb splits no-output attempts by CAUSE; rescues saw 9 of 64.
- iter 174 -- lands the lost 172+173 patch; the README index pin drops POSITION; 5th team config ignored.
- iter 183 -- three gather_* test-quality scanners collapse onto ONE shared body; 26 redundant statements gone.
- iter 185 -- roadmap CLI-verb figure becomes DERIVED; two frozen 48-verb pins retire; spent (p) archived.
- iter 186 -- 4th test-quality lens detects an assert that CANNOT fail; tests/ pinned at 0; iter-152 site repaired.
- iter 195 -- re-land iter 194: ship_decision wired at the live final gate; a cap-killed round RETRIES, not reverts.
- iter 196 -- an expired session gets its own `auth` failure kind, ordered before `timeout` and priced identically.
- iter 197 -- gap-radar phase 2's missing half: `roles/pm.md` now REQUIRES the `GAP:` line; dormant verdict core.
- iter 198 -- preship discloses the sha it verified and the worktree it is blind to; report-only, verdict frozen.
- iter 200 -- re-land iter 199: `running_dispatchers` counts real python brains, not prompt-text mentions.
- iter 202 -- the tree-snapshot guard stops blaming lint-config for a concurrent worker's .pyc; iter 201 re-lands.
- iter 204 -- re-land 203's company-stops; the frozen newest-ness pin class that reverted it is retired.
- iter 206 -- authoritative_tester_report REFUSES a bare str/bytes instead of silently answering "no report present".
- iter 207 -- the exit_code x4 hand-copy in the Company* roll-ups collapses onto ONE shared fn; item (q) next bite.
- iter 208 -- README 38/40 stop denying call sites run_iteration/build_prompt HAVE; dormancy_claim_gaps brake.
- iter 209 -- live-lag's verdict becomes a frozen status + `--json`; exit code stops scanning its own printed line.
- iter 210 -- ONE brake leak-scans every *.py under tests/ ON DISK, armed matcher; per-module self-check had decayed.
- iter 211 -- roles/reviewer.md runs test-quality --files on the iteration's own test module, advisory [NIT] only.
- iter 212 -- test_quality_cli composes via the gather_test_quality seam; the 2nd copy of that policy is deleted.
- iter 213 -- run_stage persists the exact per-attempt prompt as <stage>.attemptN.prompt, written BEFORE the spawn.
- iter 214 -- ONE brake leak-scans the whole `git add -A` shipping set, not just tests/*.py; pins the skip set.
- iter 215 -- `recoverable`: 3-state apply verdict (applies/three-way/blocked) per preserved patch, with the base.
- iter 216 -- the UNFINISHED checkpoint marker must START a line; a report only DISCUSSING it stops buying 2 rounds.
- iter 217 -- gather_status composes the live-lag verdict; status --json reports a stale brain, exit codes unmoved.
- iter 218 -- pm_recoverable_block puts a recent abort's preserved patches in the PM prompt; report-only.
- iter 219 -- the leak brake tells a vanished UNTRACKED population member from an unreadable tracked one.
- iter 220 -- the UNFINISHED tester retry prompt READs the killed round's checkpoint and KEEPs its test file.
- iter 226 -- the `auth` kind learns the agent CLI's current `auth failed` wording; the fast ladder it owns fires.
- iter 227 -- `evals/gate/` ships 4 REAL `final.md` artifacts + a pure replay runner; the ship gate gets tracked inputs.
- iter 228 -- pure `roadmap_redundant_rows`/`roadmap_rows_removed`; 39 archive-covered Done rows shed, +4,486 chars.
- iter 229 -- pure `test_touch_line` + `probe_test_touch` + dormant `test-touch`: 186/186 test-touch is now code.
- iter 230 -- `doctor` grows a FIFTH drift line: iter 229's dormant test-touch measurement gets its first reader.
- iter 231 -- pure `prose_stripped_source` disarms the self-referential count brake; iter 230's work re-lands.
- iter 232 -- role-scoped lesson tail: 4 of the 10 digest slots go to the stage's OWN role's newest lessons.
- iter 320 -- `dual_pm_scouts` defaults TRUE: a scaffolded product gets the two-scout PM leg with no hand edit.
- iter 321 -- the decision log LABELS write-early placeholder candidates: `stubs: k of n`, not a silent over-count.
- iter 322 -- the Resilience invariant's per-loop cooldown is SCOPED to `run_continuous`; supported path has none.
- iter 323 -- `foundry unfailable-asserts`: the 4th test-quality detector gets its CLI after 137 dormant iterations.
- iter 324 -- `parse_triage_winner` reads scout-qualified winner ids: 32 of 38 unparsed bodies heal, 0 regressions.
- iter 325 -- `foundry leak-check`: the fail-CLOSED leak gate gets a machine-readable verdict, not shell exit plumbing.
- iter 326 -- `symbol_dormancy_class`: a dormancy census that tells TEST-ONLY from dead; 4 false findings this iter.
- iter 334 -- `pm_practice_block`: the practice-register digest reaches the PM prompt; iter 333's seam re-lands.
- iter 335 -- doc_anchor_gaps: DISCOVERY_LOOP_PLAN's 10 rotting line-number citations become resolvable symbol anchors.
- iter 336 -- auth-loss: doctor's SIXTH drift line reads #51 losses.
- iter 337 -- learnings-head WARNs NEAR the wall: the steering head reports 221 chars of headroom before it is elided.
- iter 338 -- dormancy: iter 326's unreachable classifier gets a caller -- a read-only census verb.
- iter 360 -- the auth needle's THIRD decay: 162 no-output attempts stop reading as cap timeouts; census 88.5%->97.4%.
- iter 361 -- doctor's auth-loss WARN learns TENSE: a healed window names the iteration it cleared at, not a human.
- iter 362 -- scout-plan gains an optional --config: the preview's verdict finally matches the live scout phase.
- iter 363 -- gather_losses and gather_auth_recency stop walking the attempt logs twice: one shared record-builder.
- iter 364 -- roadmap-index WARNs when the index cannot absorb one mandatory ledger row.
- iter 365 -- index paydown: 8 spent item-detail blocks archived verbatim, ledger-row runway restored
- iter 366 -- weak-tests: same-module delegation; 9 of 24 non-actionable cleared.
- iter 368 -- PM/scout prompts gain doctor's drift WARNs; learnings-head excluded and pinned.
- iter 369 -- stage-budget medians drop credential-loss attempts.
- iter 370 -- README + roles/pm.md name STAGE_BUDGET_EXCLUDED_KINDS.
- iter 371 -- foundry stop writes a reason-bearing STOP sentinel: the WRITE half the shipped reader round-trips.
- iter 372 -- iter 131's frozen <= 2 zero-parse ceiling becomes the per-file heading implication: 0 of 1343 fail.
- iter 373 -- foundry watchdog-arm: the framework's only resilience path gets its first armed-or-not gauge.
- iter 374 -- the nine company roll-up constructors fold onto ONE shared packer: 174 lines, 9 contracts -> 1.
- iter 375 -- b15 stops taxing each iteration a literal row: an ADDED test path leaves its measured set.
- iter 376 -- ARCHITECTURE §3 holds the FIVE invariants VISION and README name; a pure rule reports count drift.
- iter 377 -- directions' winner: column splits blank into pending / unparsed (pm.md present) / absent.
- iter 378 -- watchdog-arm: "no crontab for" -> no-schedule; other read errors -> UNKNOWN.
- iter 379 -- roles/pm_scout.md teaches dormancy; role_card_verb_gaps: card-verb liveness check.
- iter 380 -- gather_rescues onto iter-363 _walk_attempt_logs: one walk, two consumers.
- iter 381 -- head_unowned_lines: doctor names headless bullet bodies.
- iter 382 -- scout card: first checkpoint is a valid 2-3 heading slate; directions labels zero-heading seats.
- iter 411 -- run_stage: ONE auth attempt then a 30-min STOP-aware hold.
- iter 412 -- auth_hold_claim_gaps: ONE auth attempt then 30-min hold.
- iter 413 -- parse_triage_winner Rule 0: PICK label outranks first id.
- iter 414 -- directions --topic TERM: filter slates by candidate text + archive bullets; exit 2 on no hit.
- iter 415 -- staged-check: names paths staged as the EMPTY blob over a non-empty worktree file; exit 0/1/2.
- iter 416 -- _list_item_around: one pure scoper under both claim guards; spent RETRY-205 archived.
- iter 417 -- tests/_shared.py source_segment: O(1) get_source_segment; 3 slow tests 16.3→<0.1 s.
- iter 418 -- dual_scout_default_claim_gaps: docs say scouts default ON since 320.
- iter 419 -- final.md VERIFIED: ledger (2-segment key, retry reuse); final_ledger_claim_gaps dormant.
- iter 420 -- ledger-key verb: one pinned VERIFIED: key recipe + --check.
- iter 421 -- tester.md duty 1b runs test-quality --files on its own module; reviewer PRECONDITION.
- iter 422 -- USAGE status row -> live verb (+history); ARCH reporter caveat; dormant row guard.
- iter 423 -- lru_cache dormancy_reference_names (129s -> 1s).
- iter 430 -- ARCHITECTURE.md stale recovery -> past tense; dormant gate gaps.
- iter 431 -- restore reflect-mcp + graphql configs from 429 revert.
- iter 432 -- graphql config: setup_cmd npm ci, test_cmd sh -c wrapper for shlex.
- iter 433 -- status last-ship: fields, render line, JSON keys.
- iter 434 -- launch.sh preflight gate (GO/NO-GO/CAUTION).
- iter 446 -- doctor: wire watchdog-arm drift probe.
- iter 447 -- archive Item 23 body (headroom).
- iter 448 -- cache _guard_nodes by resolved path (9.4s saving).
- iter 449 -- changelog verb: per-product ship list.
- iter 450 -- notify_cmd hold-notification.
- iter 457 -- STATUS currency + dormant guard.
- iter 458 -- consolidate `_snapshot_tree` into `_shared.py`.
- iter 460 -- session-scoped conftest smoke fixture.
- iter 464 -- retire periodic reporter concept.
- iter 465 -- cache drift_prompt_block per cfg.name.
- iter 466 -- launch recipe: docstring+README -> launch.sh.
- iter 467 -- company-changelog: fleet-wide ship roll-up.
- iter 468 -- per-product reverts verb with keyword classification.
- iter 469 -- consolidate _co_names_deep into tests/_shared.py.
- iter 483 -- add test/ to WEAK_TEST_ROOT_DIRS for Node.js repos.
- iter 484 -- add awsCredentialExport auth needle to ATTEMPT_FAILURE_MARKERS.
- iter 485 -- fix preflight dispatch to accept dispatcher configs.
- iter 486 -- OPERATOR-pin priority rule written into pm.md 1b and pm_scout.md lens section.
- iter 487 -- re-scope iter-469 EB5/EB6 to commit d9c40f7; add unscoped git-diff guard.
- iter 488 -- opt-in auth_resume_max: run_stage re-runs the stage after the auth hold (default 0).
- iter 489 -- fold the 4 test-scan Summary classes onto one _TestScanSummary base.
- iter 490 -- load_config merges a gitignored config.local.json overlay over the product config.
- iter 492 -- refresh_directions_file keeps committed DIRECTIONS.md candidate lines verbatim.
- iter 493 -- new `resume` event kind: auth resume k/M log lines leave `info`.
- iter 494 -- events/company-events --reclassify re-derive info-stamped kinds at read time.
- iter 495 -- find_assertionless_tests builds the delegation table lazily (weak-tests ~-30%).
- iter 496 -- USAGE.md Product config reference table (field/default/meaning) + drift test.
- iter 497 -- `resume` verb lifts a team/global STOP sentinel, reporting its reason before deleting it.
- iter 498 -- malformed config.local.json raises ConfigOverlayError naming the overlay file.
- iter 499 -- lint-config reports a wrongly-typed config value as an error instead of passing or crashing.
- iter 500 -- `status` prints a `stop:` line (scope, reason, resume lift verb) when a STOP is in effect.
- iter 502 -- nested suite pytest run passes `-n 0` (no xdist oversubscription) + AST brake (retry of 501).
- iter 503 -- `overlay` verb: validated, atomic config.local.json --set/--unset; never rewrites a broken file.
- iter 504 -- overlay can't turn push on or re-point repo/allowed_push_repo; lint-config flags it.
- iter 505 -- load_config drops overlay push escalations (stderr: --unset hint).
- iter 506 -- per-product verbs print one `cannot read config` line, not a traceback (exit 1).
- iter 507 -- _test_function_nodes walks only stmt-bearing nodes (test-hygiene verbs ~-40%).
- iter 508 -- USAGE/README document the overlay push guard (push off ok, never on) + drift test.
- iter 509 -- status reads post-release from the last PUSHED iter's dir, not the in-flight one.
- iter 510 -- HOTFIX: post-release + HOTFIX_NEEDED.md list the suite's FAILED/ERROR lines.
- iter 511 -- tests/conftest.py never collects a foundry/dispatcher `test_*` re-export as a test.
- iter 512 -- abort rescue + next_iteration share iteration_numbers' iter-<digits> rule.
- iter 514 -- 7 run-path docstrings stop claiming ZERO call site/DORMANT; closure drift test.
- iter 515 -- dispatcher drains on SIGUSR1: finishes the shift in flight, then exits 0.
- iter 516 -- HOTFIX: SRC_DEEP fixtures deepen to 200000 so they fail to parse on cpython 3.14.
- iter 517 -- preship: PARENT fails the identical set -> INCOMPLETE (2), not BROKEN.
- iter 518 -- doctor drain-arm: line: ARMED <pid> / NOT ARMED / UNKNOWN from the log.
- iter 519 -- one dispatcher.out reader: 5 lenses share a path seam + errors=replace read.
- iter 520 -- final.md + README #50: preship exit 2 also = PARENT fails the identical set.
- iter 521 -- optional `goal` config field -> one Operator goal Context line for PM seats.
- iter 522 -- lint-config warns when `goal` is blank or over GOAL_MAX_CHARS once collapsed.
- iter 523 -- preflight/stop/resume --config: one `cannot read config` line, not a traceback.
- iter 524 -- one failing-line predicate: vitest ` FAIL ` + TAP `not ok` lines feed both extractors.
- iter 525 -- preship empty-set BROKEN says `no failing names parsed from <runner>`; final.md: re-run never overturns 1.
- iter 526 -- CONTINUOUS.md + launch.sh: `touch STOP` abandons; `kill -USR1 <pid>` drains.
- iter 528 -- re-land 527: `inflight` shows a backoff/auth hold as a HOLD row (+ JSON `holds`).
- iter 529 -- attempt walker: only a stage-run's newest attempt counts as `produced`.
- iter 530 -- item (q): the 3 scanner Company* roll-ups share one module-level to_dict (JSON byte-identical).
- iter 531 -- OPERATOR pin: connect failure -> `unreachable` kind; 5-min hold re-runs the same stage (cap 12).
- iter 532 -- `find_constant_assert_tests` stops a function's walk at its first real signal (output identical).
- iter 533 -- `changelog --since 7d|YYYY-MM-DD`: the weekly what-shipped report (git `--since` argv).
- iter 534 -- stamp walkers: a Dec-31 -> Jan-01 span is measured (was 0 / hold skipped); month-scoped guard.
- iter 535 -- OPERATOR pin: `head_of_branch` takes only a 40-hex sha (retry, else `?`); gates never ship on `?`.
- iter 536 -- pin bite 2: a `?` start head holds before any stage.
- iter 537 -- one `_yearless_span_s` owns the span rule the 3 stamp walkers pasted (output identical).
- iter 538 -- OPERATOR pin: tester/reviewer cards name 3 ship hazards for a NEW test; reviewer: BLOCKING.
- iter 539 -- `events --since 7d|YYYY-MM-DD`: event stream cut to a local-midnight window.
- iter 540 -- OPERATOR pin bite 1: `resumable` lists approved+tested reverted trees; `--write` flags them.
- iter 541 -- OPERATOR pin bite 2: pm.md duty 0a re-lands the lowest OPEN `resumable` row before any feature.
- iter 542 -- OPERATOR pin (P): an operator `PARKED.md` parks a `resumable` row; never open, never flagged.
- iter 543 -- OPERATOR pin bite 3: `revert_repo` auto-writes RESUMABLE.md for an approved+tested tree.
- iter 544 -- speed: test_iter541 b9 `_defs` slices via `_shared.source_segment`, memoized (~79 s CPU -> <1 s).
- iter 545 -- docs: ARCHITECTURE §3 says a revert keeps approved work (capture -> RESUMABLE flag -> reset).
- iter 546 -- DX: `reverts` classifies a bare-sentinel revert from its reviewer/tester verdicts.
- iter 547 -- OPERATOR pin: `reverts` says `gate` when final.md names a failed gate item, not `environmental`.
- iter 548 -- HOTFIX (OPERATOR pin): test_iter154 b3 counts git spawns, not seconds; postrelease.md logs load_avg.
- iter 550 -- OPERATOR pin: preship BROKEN lists its failing test ids in text and --json (`failing_tests`).
- iter 551 -- OPERATOR pin: `commit-check` runs the suite on the worktree committed in a throwaway clone.
- iter 552 -- OPERATOR pin bite 1: commit-check sizes its budget per product and reports the tree key.
- iter 553 -- OPERATOR pin bite 2: preship sizes its budget per product; final.md cites STAGE_TIMEOUT 1800.
- iter 554 -- OPERATOR pin 11-21c: a tsc `error TS<n>` line names itself in the failing-test lists (display only).
- iter 556 -- item (q): 5 scan Company* roll-ups share one `verdict` fn (re-landed from aborted 555).
- iter 557 -- DX: the PM preserved-work feed omits a patch already landed in HEAD (`git apply -R --check`).
- iter 558 -- OPERATOR pin 11-27: `test-quality --files` lists a non-`.py` file as `not applicable:`, exit 0.
- iter 559 -- live-lag reads ship commits from the brain's checkout (`FOUNDRY`), not the product repo.
- iter 560 -- OPERATOR pin 11-28: tester prompts drop current-iteration ENG/REV/FIX/FINAL lessons.
- iter 561 -- OPERATOR pin 11-28c: `TESTER_ISOLATED_STAGES` derives from the retry table (`tester-retry2`).
- iter 562 -- OPERATOR pin 11-28b: a post-release suite timeout with no failure line is INCOMPLETE, not BROKEN.
- iter 563 -- post-release fires `notify_cmd` (kind `hotfix`) when it newly raises HOTFIX_NEEDED.md.
- iter 564 -- DX: `notify-test` verb dry-fires `notify_cmd` once and reports exit/stdout/stderr (exit 0/1/2).
- iter 565 -- DX: `lint-config` WARNs when `auth_resume_max > 0` and `notify_cmd` is empty (pages no one).
- iter 566 -- item (q): 4 info Company* roll-ups share one `verdict`, 3 share one errors-first `exit_code`.
- iter 567 -- one `_ship_action_remainder` reader behind parse_ship_action/sha + `reverts` reason.
- iter 568 -- docs: ARCHITECTURE documents `notify_cmd` triggers; `notify_doc_gaps` drift-checks.
- iter 569 -- DX: `company-changelog --since Nd|YYYY-MM-DD` scopes the fleet roll-up to a date window.
- iter 570 -- tests: test_iter447 EB3/EB4 pin the index as 447 shipped it (hidden 45819 cap gone).
- iter 571 -- hardening: `single-brain` counts only an interpreter whose SCRIPT is dispatcher.py.
- iter 572 -- simplify: `build_prompt` + `foundry prompt` share ONE digest fn; `digest_embedded` true.
- iter 573 -- speed: 8 test CLI spawners import pyc-cached foundry via `_shared._foundry_argv`.
- iter 574 -- speed: test_iter365/447 find ledger row N's commit by one `git log -S`, not a walk.
- iter 575 -- hardening: `--pattern` takes an exact script basename; path/glob/empty -> exit 2.
- iter 576 -- hardening: `watchdog-arm` armed line counts entries run without `uv run`.
- iter 577 -- DX: `record-check` runs both ledger brakes on the worktree + in-flight `--iter N`.
- iter 578 -- cards: record-check step guarded to repos whose tests call `roadmap_ledger_gaps(`.
- iter 579 -- speed: 5 test-only AST oracles share one size-gated 2-tree foundry.py parse memo.
- iter 580 -- docs: ARCHITECTURE tester-isolation bullet names its prompt-channel half + drift test.
- iter 581 -- feat: `history --since Nd|DATE` windows the outcome ledger by each iteration's begin event.
- iter 582 -- fix: history/company-history rollups add an `N no-ship` term so the terms sum to the total.
- iter 583 -- fix: a non-object product config (`[]`, `"x"`, `null`) gets one-line `must hold a JSON object`.
- iter 584 -- refactor: item (q) scan-family counts (15 copies in 4 Company* roll-ups) -> 4 `_company_scan_*` fns.
- iter 585 -- speed: 7 test files route 53 full foundry.py parses through the iter-579 `_oracle_parse` memo.
- iter 586 -- docs: final.md + `ship_decision` name the gate's real reader (`contains`) and its RETRY round.
- iter 587 -- feat: `undo --iter N` read-only back-out plan: CLEAN + commands, or CONFLICT + blocking files.
- iter 588 -- fix: undo CLEAN recipe = one `git show | git apply -R --index` per commit; exits 0 under `sh -e`.
- iter 590 -- fix: undo CLEAN recipe pins every `git` as `git -C <repo>` (re-lands 589); cwd-proof.
- iter 591 -- speed: test_iter574's reference walk reads all roadmap blobs in ONE `git cat-file --batch`.
- iter 593 -- docs: final card names `undo --iter NN` for an older ship (re-lands aborted 592).
- iter 594 -- fix: undo reads DIRTY (exit 2, no recipe) when a tracked file has uncommitted changes.
- iter 595 -- feat: changelog marks undo-backed-out iterations; undo status probe takes --no-optional-locks.
- iter 596 -- simplify: stage-budget drops its inert warnings suppressor; 600s reads as a soft target.

### Migration notes (per §6 self-mod guardrail)
- iters 03, 14, 26, 52 — bodies ARCHIVED verbatim to `PLATFORM_ROADMAP_ARCHIVE.md` under `## Compacted from the index by iter 182`. Append NEW notes here.
- items 2, 5, 7, 12, 13 (COMPLETED table rows) — prose ARCHIVED verbatim by iter 204 under `## Compacted from the index by iter 204`; 4-column stubs remain.
- iter-242 -- `RESULT: BLOCKED` third sentinel token; additive, no migration. Detail in `PLATFORM_ROADMAP_ARCHIVE.md`.
- iter-243 -- INDEX LAYOUT note moved VERBATIM to the archive by iter 537.

## Guardrails for self-modification
- Never change iteration numbering, state layout, or the `VERDICT:`/`RESULT:`/
  `ACTION:` sentinel contract without a migration note in this file.
- Every change keeps `uv run --with pytest pytest -q` green and both modules
  importable (`python -c "import foundry, dispatcher"`).
- If an increment would touch a currently-running loop's resume behaviour,
  defer it or gate it behind a version flag.

## Item 16 (ARCHIVED by iter 140; SHIPPED: leak-guard committed, final gate step 6 runs it fail-closed)

Section moved VERBATIM to `PLATFORM_ROADMAP_ARCHIVE.md` under `## Moved from the index by iter 140`.

# Org-design track (items 17-22) -- adopted 2026-08-01

Blueprint and ship-order rules moved VERBATIM to the archive by iter 537.

## Item 17 -- role-card bench: format validator + card lint (SMALL)

SHIPPED (iters 63-66, `lint-bench`). Body moved VERBATIM to the archive by iter 488.

## Item 18 -- kickoff council: staffing manifest schema + trigger rubric (MEDIUM)

Moved VERBATIM to the archive by iter 209.

## Item 19 -- manifest-driven pipeline (MEDIUM, gated on 18)

SHIPPED (all Done-when boxes ticked). Body moved VERBATIM to the archive by iter 498.

## Item 20 -- tri-perspective product gate + decorrelated adversarial seat (MEDIUM, gated on 19)

OPEN (no Done-when box ticked). Body moved VERBATIM to the archive by iter 506.

## Item 21 -- CEO escalation predicates (SMALL-MEDIUM, pattern exists)

OPEN (no Done-when box ticked). Body moved VERBATIM to the archive by iter 518.

## Item 22 -- bounded re-staffing review + N=5 no-trigger fallback (SMALL, gated on 18/19)

OPEN (no Done-when box ticked). Body moved VERBATIM to the archive by iter 526.

---

## Epic (added 2026-08-01): extract the resilience primitives into `resilient-agent-loop-primitives`, then depend on it (strangler)

Step 1 DONE, steps 2-5 OPEN. Body moved VERBATIM to the archive by iter 545.

## Feature (added 2026-08-01): dual PM-scout candidate generation (optional, flag-gated)

Moved VERBATIM to the archive by iter 209.


---

## Item 23 -- dispatcher survives a dead stdout (SMALL, incident-driven 2026-08-03)

Moved VERBATIM to the archive by iter 447.

## Item 24 -- docs/code status-drift brakes

Moved to the archive by iter 208.
