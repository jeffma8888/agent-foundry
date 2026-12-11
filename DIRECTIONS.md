# Foundry directions

foundry directions -- _platform
  iter-596
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- (OPERATOR pin 2026-12-11, ride-along) the `stage-budget`, `stage-times` cap-hit and `inflight` lines stop calling 600 s a "hard cap" and stop prescribing "shrink the bite or split the stage"
    - Candidate A2 -- `directions` (and `company-changelog`'s text render) read undo's own `revert: back out foundry iter N` subject, so a backed-out winner reads `ship: PUSHED <sha> (backed out per git)`, not done
    - Candidate A3 -- `live-lag` stops telling the operator to restart for ships that touched no module the brain imports
    - Candidate B1 -- (OPERATOR pin 2026-12-11, ride-along) the stage-budget / cap-saturation / inflight lines stop calling 600 s a "hard cap", and the WARN's "shrink the bite or split the stage; a median AT the cap only ever passed by luck" remedy clause is DELETED
    - Candidate B2 -- delete `stage_budget_line`'s self-declared INERT `warnings.catch_warnings()` suppressor and with it foundry.py's only `import warnings`
    - Candidate B3 -- the rescues/losses roll-ups share ONE `_rescue_rate`, `_kill_rate` and `_lost_exit_code`, each assigned as `x = property(_fn)` on RescueRow, RescueSummary and LossSummary
    winner: B2
    ship: pending (not yet decided)
  iter-595
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- (OPERATOR pin 2026-12-10) undo's DIRTY probe runs `git --no-optional-locks status --porcelain --untracked-files=no`, so the read-only verb leaves `.git/index` byte-identical
    - Candidate A2 -- undo's CLEAN recipe starts with a fail-closed guard `git -C <repo> diff --quiet HEAD --`, so a file staged AFTER planning cannot be swept into "revert: back out foundry iter N"
    - Candidate A3 -- undo's DIRTY list (text and `--json`) names real paths, not C-quoted ones: read the probe with `-z`
    - Candidate B1 -- (OPERATOR pin 2026-12-10, ride-along) undo's DIRTY probe is `git --no-optional-locks status --porcelain --untracked-files=no`, so the read-only verb leaves `.git/index` byte-identical
    - Candidate B2 -- `changelog` (text and `--json`) marks iter N `backed-out <sha>` when undo's own `revert: back out foundry iter N` commit is newer than N's tagged commit in the log
    - Candidate B3 -- `directions` labels a backed-out winner `ship: PUSHED e25feac (backed out per git)`, so scouts stop reading a removed feature as done
    winner: B2
    ship: PUSHED 4f0f977
  iter-594
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `undo --iter N` on CONFLICT names the later ships that block it (`blocked-by: iter 593 (tests/test_iter204_behavior.py)`) and the newest-first order that WOULD back it out cleanly
    - Candidate A2 -- `resumable` gains a `spec` row kind: an auth-aborted approved spec (pm.md + ABORTED_IMPLEMENTATION.patch, no reviewer.md, every engineer.attempt*.log tail says `auth`) is listed, OPEN until a later push
    - Candidate A3 -- `live-lag` splits its not-live list into `restart activates:` (ships touching foundry.py/dispatcher.py) and `already live:` (cards, tests, docs only, which are read fresh each stage)
    - Candidate B1 -- `undo --iter N` stops calling a dirty tree CLEAN: a pre-staged or modified tracked file gives verdict `DIRTY` (exit 2, dirty paths listed, no commands), so the recipe can never sweep it into "revert: back out foundry iter N"
    - Candidate B2 -- `undo --iter N` recognises its own finished back-out: verdict `UNDONE <sha>` (exit 2) when the log already holds `revert: back out foundry iter N` newer than N's newest tagged commit, instead of a false 6-file CONFLICT
    - Candidate B3 -- the auth-hold log line stops saying "an expired session is not retried" when `run_stage` is about to re-run the stage: with resume budget left it names `resume k/M after the hold`, and only an exhausted (or 0) budget keeps "re-authenticate to resume"
    winner: B1
    ship: PUSHED e25feac
  iter-593
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- re-land iter 592's roles/final.md undo contract (aborted on 25/25 auth failures, never on a defect), with ledger rows and comments renumbered to iter 593
    - Candidate A2 -- the auth-hold log line stops saying "an expired session is not retried" when `run_stage` is about to re-run the stage; it names the resume count instead
    - Candidate A3 -- every parenthetical "(iter N)" credit in README/ARCHITECTURE/roles names a shipped `(foundry iter N)` tag; fix README #72 "(iter 589)" -> 590 and lock the class with a test
    - Candidate B1 -- `resumable` gains a `spec` row kind: an iteration whose engineer never produced output, every attempt tailing `auth failed`, with an approved pm.md and a saved ABORTED_IMPLEMENTATION.patch is listed as an OPEN re-land, not left invisible
    - Candidate B2 -- `undo --iter N` recognises its own finished back-out: verdict `UNDONE <sha>` (exit 2) when HEAD's history holds `revert: back out foundry iter N` newer than N's commits, instead of a false CONFLICT
    - Candidate B3 -- `undo --iter N` on CONFLICT names the later ships that block it (`blocked-by: iter 591 (tests/test_iter204_behavior.py)`) and the newest-first order that WOULD back it out cleanly
    winner: A1
    ship: PUSHED 6a70c7b
  iter-592
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- an auth hold's FIRST re-run comes after a short opt-in `auth_first_hold_seconds` (e.g. 300), and only the 2nd+ holds wait the full `AUTH_HOLD_SECONDS` (1800)
    - Candidate A2 -- the live-lag WARN line, which every stage prompt carries, prints its iteration list as ranges (`556-588, 590, 591`) instead of 35 comma-separated numbers; `--json` keeps the full list
    - Candidate B1 -- roles/final.md's "single-commit-revertable" contract stops promising `git revert <sha>` and names `foundry.py undo --iter N`, locked by a test
    - Candidate B2 -- every parenthetical "(iter N)" attribution in README/ARCHITECTURE names an iteration that actually SHIPPED; fix README #72's "(iter 589)"
    - Candidate B3 -- the six WRITE-EARLY cards stop reciting a "~600s per-stage cap" that 671 produced attempts outlived; cite the named constants, locked by a test
    winner: B1
    ship: unknown
  iter-591
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- undo's reverse-apply check feeds the diff to `git apply` on stdin: delete the one temp patch file, its `finally`/unlink cleanup, and the tempdir-census oracles that exist only to police that file
    - Candidate A2 -- RescueRow, RescueSummary and LossSummary share ONE `_rescue_rate`, `_kill_rate` and `_lost_exit_code`, assigned as `x = property(_fn)`
    - Candidate A3 -- `undo_commands` loses its `repo=None` branch: one recipe shape (`git -C <repo>`), not two
    - Candidate B1 -- the suite's ~211 fresh-interpreter import probes share ONE memoized probe per worker (keyed on the sources' sha256) instead of spawning a new interpreter per test
    - Candidate B2 -- test_iter574's reference walk reads every roadmap blob with ONE `git cat-file --batch` instead of one `git show sha:PLATFORM_ROADMAP.md` per commit (its cost grows with every shipped iteration)
    - Candidate B3 -- re-pitch with new numbers: test_iter511 b6, the suite's #1 slowest test (12.05 s nested whole-suite `--collect-only`), reads the drop count from the OUTER session's own collection when that session collected the whole tree, and spawns the nested pytest only on scoped runs
    winner: B2
    ship: PUSHED a4d390f
  iter-590
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- (OPERATOR pin 2026-12-08) re-land iter 589's cwd-proof `undo` recipe (`state/iter-589/final.retry-tree.patch`) plus the test_iter588 b7 private-tempdir scoping, with the ledger rows renumbered to iter 590
    - Candidate A2 -- `changelog` (and `--json`) marks iter N `backed-out <sha>` when undo's own `revert: back out foundry iter N` commit is in the log
    - Candidate A3 -- roles/final.md's single-commit-revertable contract stops promising `git revert <sha>` and names `foundry.py undo --iter N` for an older ship, locked by a test
    - Candidate B1 -- (OPERATOR pin 2026-12-08) re-land iter 589's cwd-proof `undo` recipe, ledger rows renumbered to iter 590, test_iter588 b7's tempdir census scoped
    - Candidate B2 -- undo's reverse-apply check feeds the diff on stdin: delete the temp patch file, its `finally`/unlink cleanup and the temp-file pins (the flake class that reverted 589)
    - Candidate B3 -- the rescues/losses roll-ups share ONE `_rescue_rate`, `_kill_rate` and `_lost_exit_code`, assigned as `x = property(_fn)` on RescueRow, RescueSummary and LossSummary
    winner: A1
    ship: PUSHED dd26f5d
  iter-589
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- (OPERATOR pin 2026-12-08) undo's printed CLEAN recipe is cwd-proof: every line pinned with `git -C <repo>`
    - Candidate A2 -- undo stops lying "touched only ledger files" when the user's git config sets `diff.noprefix` / `diff.srcPrefix`
    - Candidate A3 -- undo's CLEAN recipe refuses to sweep pre-staged unrelated files into the back-out commit
    - Candidate B1 -- (OPERATOR pin 2026-12-08) undo's printed CLEAN recipe is cwd-proof: every printed `git` is `git -C <quoted resolved cfg.repo>`
    - Candidate B2 -- the final card's single-commit-revertable contract stops sending readers to `git revert <sha>` and names `foundry.py undo --iter N`, locked by a test
    - Candidate B3 -- `changelog` (and `--json`) reads undo's own `revert: back out foundry iter N` commit and marks iter N `backed-out <sha>` instead of listing it as a live ship
    winner: A1
    ship: REVERTED
  iter-588
    lenses: new-capability, hardening/DX
    - Candidate A1 -- (OPERATOR pin 2026-12-07) `undo --iter N` prints a CLEAN recipe whose every line exits 0: one `git show <sha> | git apply -R --index --exclude=<ledger>...` line per commit, then the commit
    - Candidate A2 -- `undo --iter N` on CONFLICT names the first later iteration that built on N's code (`blocked-by: iter 561`)
    - Candidate A3 -- a weekly goal that lapses by itself: optional `goal_until` (YYYY-MM-DD) makes `goal_line` render nothing after that date, and `lint-config` warns `goal expired on <date>`
    - Candidate B1 -- (OPERATOR pin 2026-12-07, listed first per the card) undo's CLEAN recipe exits 0 at every printed line, and as one `sh -e` script, for an OLDER ship
    - Candidate B2 -- undo stops reading a dirty worktree as CLEAN or CONFLICT: a `git status --porcelain --untracked-files=no` probe gives verdict `DIRTY` (exit 2, dirty paths listed, no commands), and every CLEAN recipe starts with the fail-closed guard `git diff --quiet HEAD --`
    - Candidate B3 -- undo recognises its own finished back-out: when `git log` already holds `revert: back out foundry iter N` (newer than N's commits), the verdict is `UNDONE` (exit 2) naming that sha, not a 10-file CONFLICT
    winner: A1
    ship: PUSHED 3745315
  iter-587
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- pm_scout.md's heading contract matches what `parse_scout_candidates` records: "## Candidates I dropped ..." sections stop entering the decision log as considered candidates
    - Candidate A2 -- the OPERATOR 2026-08-06 head bullet, which reaches every stage prompt, stops teaching the ship mechanics that iter 586 just corrected in roles/final.md
    - Candidate A3 -- README's company-* roll-up ordinals stop contradicting the parser: #22 says "the 6th and LAST company-* member", #20 says "a family now 10 strong", and the parser registers 11
    - Candidate B1 -- `foundry undo --config P --iter N [--json]`: a read-only plan for backing out ONE shipped iteration, which reverses its code and keeps its ledger records
    - Candidate B2 -- `timing --cycle [--json]`: each iteration's begin-to-SHIPPED wall-clock, with held time shown separately, and a median/max footer naming the slowest iteration
    - Candidate B3 -- `changelog --since Nd --markdown`: paste-ready weekly release notes grouped by commit prefix
    winner: B1
    ship: PUSHED f947f99
  iter-586
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- one fresh-interpreter `import foundry, dispatcher` probe per worker, not 308: a content-keyed memo in tests/conftest.py
    - Candidate A2 -- `gather_test_quality` builds each file's test-function list once, not three times (production `company-test-quality` 16.9 s profiled)
    - Candidate A3 -- test-side CLI spawns run `python -m foundry` (bytecode-cached), not `python foundry.py` (recompiles 33k lines each spawn)
    - Candidate B1 -- roles/final.md and `ship_decision`'s docstring name `parse_ship_action` as the live ship reader, but `run_iteration`'s gate reads a `contains` substring, and a killed round RETRIES instead of reverting
    - Candidate B2 -- `history` / `company-history` call the RUNNING iteration `no-ship`, so every mid-shift report states one false outcome; label it `in-flight`
    - Candidate B3 -- README's company-* roll-up ordinals are stale: #22 says "the 6th and LAST company-* member" and #20 says "a family now 10 strong", while the parser registers 11 `company-*` verbs; derive the count and lock it
    winner: B1
    ship: PUSHED 0b42b5f
  iter-585
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- item (q): the three scanner Company* roll-ups share ONE `render` + `_rollup` body, keyed by two class constants (verb, finding noun)
    - Candidate A2 -- the five remaining hand-copied per-product `--json` printer bodies route through the shipped `_thin_gather_cli`
    - Candidate A3 -- item (q) declared remainder: `exit_code` x2 (CompanyStatus, CompanyStops) and `total` x3 (CompanyHistory, CompanyTiming, CompanyEvents) fold onto 2 module fns
    - Candidate B1 -- cut the suite's two costliest nested-pytest spawners (test_iter502 31.2 CPU-s, test_iter511 15.6 CPU-s), the biggest single cost centre in the suite
    - Candidate B2 -- the suite parses the 33k-line foundry.py 129 times (73.8 CPU-s). Route its top callers through the iter-579 memo so it is about one parse per worker
    - Candidate B3 -- run the two PM scout seats concurrently behind a default-off `parallel_scouts` flag (scout phase is 361-890 s of each ~1200-2000 s iteration)
    winner: B2
    ship: PUSHED 72659cd
  iter-584
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `company-status` flags enabled teams the running dispatcher never loaded (and loaded teams since removed), read from the `dispatcher up; N team(s): a, b` banner it already writes
    - Candidate A2 -- `new-product`'s "Next steps" runs `preflight` before `once`, and step 4 says a running dispatcher loads `work_items` only at launch (re-pitch of 583 B3)
    - Candidate A3 -- `once` (and `run`) print a single-brain WARN on stderr when a dispatcher is already running, so the manual launch path consults the check it skips today
    - Candidate B1 -- item (q) next bite: the scan-family count properties (`files_scanned` x4, `total_findings` x4, `n_flagged` x4, `total_parse_errors` x3) collapse onto 4 module-level `_company_scan_*` fns assigned as `x = property(_fn)`
    - Candidate B2 -- delete 160 of the 161 per-iteration `import foundry, dispatcher` subprocess probe tests, keeping ONE canonical fresh-interpreter probe
    - Candidate B3 -- item (q) small bite: the attention-first `exit_code` (CompanyStatus, CompanyStops) and the summed `total` (CompanyHistory, CompanyTiming, CompanyEvents) collapse onto 2 module-level fns
    winner: B1
    ship: PUSHED 078340f
  iter-583
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- a product config whose top level is not a JSON object gets the one-line "must hold a JSON object" error that its overlay already gets, not a raw AttributeError traceback in 30 verbs
    - Candidate A2 -- an empty `history --since` window stops printing the same "no iterations yet" a brand-new product prints, and names the unwindowed total
    - Candidate A3 -- a `history --since` window older than the events log states how many iterations it could not window, instead of silently dropping them
    - Candidate B1 -- `company-history --since Nd|YYYY-MM-DD [--json]`: give the fleet ledger the window that `history` (581) and `company-changelog` already have
    - Candidate B2 -- pm_scout.md and pm.md cite `directions --topic TERM` beside `--limit 12`, so a topic that lost more than 12 iterations ago is checked before it is re-pitched
    - Candidate B3 -- `new-product`'s "Next steps" block puts `preflight --config <path>` before `once`, and says a running dispatcher reads `work_items` only at launch
    winner: A1
    ship: PUSHED 576f88c
  iter-582
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `company-history --since Nd|YYYY-MM-DD [--json]`: the fleet-wide weekly outcome scoreboard
    - Candidate A2 -- `history --since` footer counts every outcome class, including `no-ship` and `shipped/incomplete`
    - Candidate A3 -- `history --since ... --outcome reverted|no-ship|broken|shipped`: filter the windowed ledger to one outcome class
    - Candidate B1 -- the history rollup line partitions its own total: add a `N no-ship` term so `shipped + reverted + no-ship == total` (history, history --since, company-history)
    - Candidate B2 -- an empty `--since` window stops claiming "no iterations yet", and a missing events log stops reading as a quiet week
    - Candidate B3 -- a `--since` window wider than the events log stops silently dropping the iterations that predate it
    winner: B1
    ship: PUSHED 2a879c1
  iter-581
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- foundry.py's section-banner comments stop calling run-path code DORMANT: iter 514's closure brake extends from docstrings to the `# ----` banner above each def
    - Candidate A2 -- the role cards stop disagreeing about the per-stage cap: six WRITE-EARLY paragraphs say "~600s", final.md says "STAGE_TIMEOUT (1800 s)", and a check ties each card's figure to a named constant
    - Candidate A3 -- ARCHITECTURE's durable-memory bullet stops saying "`build_prompt` -- and ONLY `build_prompt` -- bounds the digest": `prompt_learnings_digest` is the one bounded source that `build_prompt` and `foundry prompt` share
    - Candidate B1 -- `history --since Nd|YYYY-MM-DD` (and `company-history --since`): the weekly OUTCOME scoreboard, with reverts, no-ships and BROKEN ships, windowed by each iteration's own "iteration N begins" event
    - Candidate B2 -- `timing --cycle [--json]`: each iteration's begin-to-SHIPPED wall-clock (the cost of one shipped increment), with a median/max footer naming the slowest iteration
    - Candidate B3 -- `changelog --markdown`: paste-ready release notes for a window (`## <product> -- since <date>` heading, then `- **feat** ... (iter N)` bullets grouped by prefix)
    winner: B1
    ship: PUSHED 03dcf8d
  iter-580
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- the test-side foundry.py-parsing helpers call the shipped `foundry._oracle_parse` instead of `ast.parse`, starting with the top 10 by measured cost (514/208/165/537/201/220/530/541/325/556)
    - Candidate A2 -- test_iter487 and test_iter375 memoize their whole-tests/-tree scan RESULT per process, so the 2+ tests that each re-walk tests/ share one walk (3,926 parses, 26.5 CPU-s)
    - Candidate A3 -- the `company-weak-tests` live smoke (test_iter43 b8) checks its human-mode exit code from the JSON run instead of a second full fleet scan, removing 3,800 of the suite's 23,348 small parses (about 25 CPU-s)
    - Candidate B1 -- ARCHITECTURE's "Tester isolation" invariant bullet names its prompt-channel half: `TESTER_ISOLATED_STAGES` stages get the learnings digest with the current iteration's lessons dropped
    - Candidate B2 -- ARCHITECTURE's durable-memory bullet stops claiming "`build_prompt` -- and ONLY `build_prompt` -- bounds the digest by CHARACTERS"
    - Candidate B3 -- ARCHITECTURE's notify bullet stops claiming a pager CONFIG change needs a dispatcher restart: a `notify_cmd` edit applies at the product's next shift, and only pager CODE waits for a restart
    winner: B1
    ship: PUSHED 70c88bf
  iter-579
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- delete the duplicate verb-count and final-card verb-tuple pins in test_iter497 b11, test_iter503 b13 and test_iter420 b11
    - Candidate A2 -- delete 40 of the 41 AST-identical `subprocess.run([sys.executable, "-c", "import foundry, dispatcher"])` probe tests, keeping one canonical probe
    - Candidate A3 -- `pm_gap_block` and `pm_practice_block` collapse onto one `_pm_feed_block(cfg, stage, gather_name, advise_name)`
    - Candidate B1 -- one memoized foundry.py parse behind the five test-only AST oracles (`call_site_count`, `tester_disposition_tokens`, `notify_trigger_kinds`, `prompt_learnings_constants`, `infra_cooldown_owners`)
    - Candidate B2 -- the suite's ~40 private foundry.py-parsing helpers share ONE `tests/_shared.py::foundry_module_ast()` (functools.cache), starting with the top 7 by count (514/165/208/201/537/220/325 = 49 parses)
    - Candidate B3 -- the ~64 whole-tests/-tree re-parses per suite run (23,749 small-source parses, 91.7 CPU-s) find their top 3 callers and route them through the existing `TEST_TREE_CACHE` / `_guard_nodes` memo
    winner: B1
    ship: PUSHED fa885fc
  iter-578
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- (OPERATOR pin 2026-12-02) guard the `record-check` sentences in roles/final.md and roles/pm.md duty 3 so only products whose suite enforces the lost-record brakes (today `_platform`) run it, locked by a test
    - Candidate A2 -- `record-check` reports its own enforcement scope: a `brakes: enforced|not-enforced` line and a `--json` key, using the same predicate as A1, so a script or card can tell a binding GAP from historical noise
    - Candidate A3 -- `foundry pins --config P [--json]` lists the OPERATOR bullets above the archive heading, splits each into SHIPPED (its own text cites a `DONE (<sha>` or a DIRECTIONS winner/PUSHED after the pin date) vs OPEN, and pm_scout.md / pm.md's pin rule cite it
    - Candidate B1 -- (OPERATOR pin 2026-12-02, listed first per the pin rule) guard the `record-check` sentences in roles/final.md:81 and roles/pm.md:103 to products whose suite enforces the lost-record brakes (today `_platform` only), locked by a test
    - Candidate B2 -- the "add one CLI verb" pin tax shrinks from 5 test edits to 2: delete the duplicate `== 70` verb-count literals in test_iter497 b11 and test_iter503 b13, and the duplicate final-card verb tuple in test_iter420 b11
    - Candidate B3 -- roadmap item (q) next bite: the four scan-family Company* roll-ups share ONE `files_scanned`, `total_findings` and `n_flagged`, and three share ONE `total_parse_errors`, via the `x = property(_fn)` shape that 207/530/556/566 already shipped
    winner: A1
    ship: PUSHED e64c34d
  iter-577
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `commit-check` tags its throwaway clone commit `(foundry iter N)`, so the git-history-keyed ledger brakes see the in-flight iteration as shipped, the way preship will
    - Candidate A2 -- foundry.py (and so dispatcher.py) refuses an interpreter older than its floor with one actionable line, instead of a `tomllib` traceback that launch.sh reports as "NO-GO -- a competing brain"
    - Candidate A3 -- `watchdog.py` run through a bare interpreter exits with one line naming `uv run`, instead of a `resilient_agent_loop` traceback mailed by cron every tick
    - Candidate B1 -- `foundry record-check --config P --iter N [--json]`: the lost-record brake `roadmap_ledger_gaps` gets its first CLI consumer, and pm.md duty 3, reviewer.md and final.md cite it, so "is THIS iteration's ledger row + archive bullet in the tree" stops being a hand grep
    - Candidate B2 -- `foundry inflight --team T --iter N --stage S` becomes the running agent's own clock: it filters to the caller's own attempt and prints elapsed/headroom, and the write-early sections of pm_scout.md / tester.md / final.md cite it
    - Candidate B3 -- `directions --topic TERM` ends with one `record:` tally (considered in K iterations, won W, lost L), and pm_scout.md's DIRECTIONS step cites `--topic` beside `--limit 12`
    winner: B1
    ship: PUSHED 98dc38e
  iter-576
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `new-product` infers `setup_cmd` and `test_cmd` from the repo's manifest and writes `setup_cmd` explicitly, so a Node repo no longer gets `uv sync` / `uv run pytest`
    - Candidate A2 -- `new-product` defaults `--branch` to the repo's actual branch (origin/HEAD, else the current branch), and reports a repo with no `origin` or no `origin/<branch>` instead of scaffolding a product that silently holds 60 minutes and never starts
    - Candidate A3 -- `new-product --like P`: copy an existing product's fleet-policy fields (`dual_pm_scouts`, `auth_resume_max`, `notify_cmd`, `postrelease_enabled`) into the scaffold, and never its identity fields
    - Candidate B1 -- `watchdog-arm` stops calling a cron entry `armed` when it runs `watchdog.py` through a bare interpreter that cannot import the watchdog's one runtime dependency
    - Candidate B2 -- `events --kind K` / `company-events --kind K` that matches zero records names the kinds that ARE in the log, instead of reading like a healthy empty feed
    - Candidate B3 -- `foundry prompt --stage pm_scout_a|pm_scout_b` previews the scout seats' real prompt, lens directive included
    winner: B1
    ship: PUSHED 3f32b26
  iter-575
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- `single-brain` / `preflight` `--pattern` help and README #13/#15 say the matcher compares the interpreter's script BASENAME exactly, not a "process-command pattern"
    - Candidate A2 -- ARCHITECTURE's durable-memory bullet stops claiming "`build_prompt` -- and ONLY `build_prompt` -- bounds the digest": since 572 the bounded digest lives in `prompt_learnings_digest`, which `foundry prompt` also reports, and it drops the current iteration's lessons for tester stages
    - Candidate A3 -- iter 574's two shipped false statements are corrected: the archive bullet's "4 git calls" becomes the measured 6, and `ledger_row_commits`'s docstring "skipped, never wrong" is scoped to the append-only ledger it relies on
    - Candidate B1 -- `foundry backout --config P --iter N [--json]`: a read-only forecast of whether a shipped iteration's CODE can be backed out cleanly on HEAD, with the conflicting files named
    - Candidate B2 -- `new-product` infers `setup_cmd` and `test_cmd` from the repo's manifests, so pointing the foundry at a Node repo stops scaffolding a config whose every clone-verification fails
    - Candidate B3 -- `foundry review-queue --config P [--json]`: for a review-only product (`push_enabled: false`, the scaffold default), list the gate-approved iterations committed locally but not yet on `origin/<branch>`, with each one's gate and post-release verdict and the one `git push` that publishes them
    winner: A1
    ship: PUSHED 0c69339
  iter-574
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- test_iter365/447 resolve "which commit added ledger row N" with ONE `git log -S` pickaxe instead of a `git show` per commit
    - Candidate A2 -- each `company-*` live smoke reuses ONE fleet scan for its human and JSON render (573 B1, re-measured)
    - Candidate A3 -- test_iter511 b6 counts collection drops from the suite's OWN collection instead of a nested whole-suite `pytest --collect-only`
    - Candidate B1 -- `single-brain` / `preflight` `--pattern` help and README #13/#15 say what the matcher really compares: the interpreter's script BASENAME, exactly, not a "process-command pattern"
    - Candidate B2 -- SPEED_STORY_NEEDED.md and ARCHITECTURE item 7 stop reporting a suite time with no load context: the flag carries the `- load_avg:` that post-release already measured, and ARCHITECTURE names every `postrelease.md` body key
    - Candidate B3 -- ARCHITECTURE's notify bullet stops claiming a pager CONFIG change needs a dispatcher restart: `notify_cmd` edits apply at the product's next shift, and only pager CODE waits for a restart
    winner: A1
    ship: PUSHED 98e53d7
  iter-573
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- one `## Patterns` head scan: `learnings_digest` and `learnings_view` both read `learnings_head_region(text)`, deleting the last two hand-copies of the head rule
    - Candidate A2 -- item (q) next bite: the three scanner Company* roll-ups share ONE `files_scanned`, `total_parse_errors` and `n_flagged`
    - Candidate A3 -- delete the `RESTART_NEEDED.md` flag family that no production path has called since iter 141
    - Candidate B1 -- the `live_smoke_result` fixture shares ONE fleet scan between the human and JSON runs of each `company-*` verb
    - Candidate B2 -- test CLI spawns go through `python -m foundry` (pyc-cached), via one `tests/_shared.py` argv helper
    - Candidate B3 -- post-release skips its fresh-clone suite re-run when a MACHINE-written preship record says VERIFIED at the identical pushed sha (default-off flag)
    winner: B2
    ship: PUSHED dbe4654
  iter-572
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the `live-lag` WARN names the drain command it already knows: "restart the dispatcher" becomes "drain it: `kill -USR1 84199` (exits at the shift boundary), then `./launch.sh`"
    - Candidate A2 -- the launch gate shows the config lint: `preflight` (which `launch.sh` runs) prints an ADVISORY `config:` row from `lint_config` / the company roll-up, naming each warning field, with GO/NO-GO unchanged
    - Candidate A3 -- the speed-story flag consults the `- load_avg:` line that post-release already writes and nothing reads: a borderline-slow suite measured under heavy contention no longer raises `SPEED_STORY_NEEDED.md`
    - Candidate B1 -- delete `build_prompt`'s inline digest copy: the stage prompt and `foundry prompt` share ONE `prompt_learnings_digest(cfg, stage, iteration)`, which ends a drift that makes `digest_embedded` report False on all 5 stages today
    - Candidate B2 -- `learnings_view` drops its private 15-line head scan and reads `learnings_head_region(text)`, so the `## Patterns` head rule has one reporting copy instead of two
    - Candidate B3 -- one `notify_cmd` spawn: `_notify_human_hold` becomes a thin fail-open wrapper over `_notify_test_fire(cfg, kind, detail)`, so the pager and its dry-fire cannot drift in env, timeout or shell mode
    winner: B1
    ship: PUSHED 43d27da
  iter-571
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `foundry single-brain` stops counting a running agent stage as a second brain: the token after the interpreter's options must BE the script `dispatcher.py`, so `-m foundry_engine -- <prompt mentioning dispatcher.py>` no longer matches
    - Candidate A2 -- a tracked `.python-version` pins the suite interpreter, so preship/post-release verify a ship on the same CPython the brain runs
    - Candidate A3 -- test_iter365/447's history walks key on the ship commit's `(foundry iter N)` subject, not on the ledger row still being in the index, so those two rows become archivable as the roadmap contract says they are
    - Candidate B1 -- the speed-story flag consults the machine load that post-release already records: a borderline-slow suite measured under heavy contention no longer raises `SPEED_STORY_NEEDED.md`
    - Candidate B2 -- `history` labels a PUSHED + `POSTRELEASE: INCOMPLETE` ship `shipped/incomplete`, so the 562 token reaches the ledger and `--json` rows that scouts and scripts read
    - Candidate B3 -- `foundry timing` rows (text and `--json`) carry each ship's recorded load per core, so "is verify-time trending up?" can tell a slow suite from a busy machine
    winner: A1
    ship: PUSHED a9a8909
  iter-570
    lenses: new-capability, hardening/DX
    - Candidate A1 -- the loop pages `notify_cmd` (`FOUNDRY_HOLD_KIND=dead-streak`) on a product's 3rd consecutive iteration that ends with no gate verdict, whatever the failure kind
    - Candidate A2 -- `company-events --since Nd|YYYY-MM-DD`: the fleet event feed gets the same calendar window that per-product `events --since` (539) and `company-changelog --since` (569) already have
    - Candidate A3 -- `foundry drain [--dry-run] [--json]`: the operator verb that makes shipped code live. It sends SIGUSR1 to the drain-armed brain only after confirming that pid's OWN argv runs `dispatcher.py`, and prints the relaunch step
    - Candidate B1 -- the roadmap index's hidden 28-char ceiling goes away: test_iter447 EB3/EB4 measure the index as iteration 447 SHIPPED it, as test_iter365 already does
    - Candidate B2 -- `foundry single-brain` counts a brain only when `dispatcher.py` is the interpreter's SCRIPT argument, so a running stage is no longer reported as a second dispatcher
    - Candidate B3 -- one shared, compaction-proof "has iteration N shipped at HEAD?" helper in tests/conftest.py, plus a forward brake, so HEAD-comparison tests stop self-invalidating on ship
    winner: B1
    ship: PUSHED 8f4de60
  iter-569
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE's notify_cmd bullet stops saying a pager change needs a dispatcher restart: a `notify_cmd` edit applies at the next shift, and only a pager CODE change waits for a restart
    - Candidate A2 -- doctor's `roadmap-index:` line reports the binding brake (test_iter447 EB3's 45819-char ceiling), not only the 54000-char wall
    - Candidate A3 -- PLATFORM_ROADMAP.md's two stale figures are restated from git: `STATUS (iter 458)` and item (q)'s "163 redundant declared lines (iter 530 AST census)"
    - Candidate B1 -- the loop pages `notify_cmd` (`FOUNDRY_HOLD_KIND=dead-streak`) when a product's 3rd consecutive iteration dies before the gate, whatever the failure kind
    - Candidate B2 -- `foundry pins --config P [--json]`: list every OPERATOR bullet above the archive heading with its ship evidence (DIRECTIONS.md winner + PUSHED sha, a matching `- RETIRED` line), so "is a pin open?" becomes one command
    - Candidate B3 -- `company-changelog --since Nd|YYYY-MM-DD` (and `company-events --since`): the fleet's "what shipped this week" in one command
    winner: B3
    ship: PUSHED 6eab072
  iter-568
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- post-release keeps the per-test timings of the suite it already runs (`PYTEST_ADDOPTS=--junitxml=<state>/postrelease_junit.xml`), and a new `foundry suite-profile --config P [--top N] [--json]` reads them, so no stage has to re-run the suite to learn where its time goes
    - Candidate A2 -- post-release leaves the shift's critical path: the next product's scouts start while the shipped product's clone suite runs, joined before that next team's engineer stage
    - Candidate A3 -- the suite schedules with `--dist worksteal` (one `addopts` token), re-measured at today's 14.7k-test size: 88.15 s -> 78.86 s wall (-10.5%) in the worktree
    - Candidate B1 -- ARCHITECTURE explains the notify_cmd pager that 563-565 shipped: its two triggers, its env contract and its page-per-hold behavior, pinned by a check that fails when a new `_notify_human_hold` call site goes undocumented
    - Candidate B2 -- the auth-hold and notify paths explain the NOT-LIVE window: README #70 / ARCHITECTURE say a pager change takes effect only after a dispatcher restart, and `notify-test` prints when the running brain predates the shipped notify code
    - Candidate B3 -- PLATFORM_ROADMAP item (q) reports a stale figure that the PM picks bites from: "163 redundant declared lines remain (iter 530 AST census)" survived two (q) bites (556, 566); restate it from a re-run census and record the census method
    winner: B1
    ship: PUSHED 35c7fdb
  iter-567
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- one `_ship_action_tokens(text)` reader replaces the three hand-copied "last non-empty line starts with `ACTION:`" parsers in `parse_ship_action`, `parse_ship_sha` and `gather_reverts`
    - Candidate A2 -- item (q) sums group: the four scan-family Company* roll-ups share ONE `files_scanned`, `total_findings`, `n_flagged` (and three share ONE `total_parse_errors`)
    - Candidate A3 -- one notify spawn: `_notify_human_hold` and `_notify_test_fire` share `_notify_spawn(cmd, kind, detail)`, and the seam's literal `timeout=30` becomes `NOTIFY_TEST_TIMEOUT_SECONDS`
    - Candidate B1 -- run the two PM scouts concurrently behind a default-off `concurrent_pm_scouts` flag: give back min(A, B) per iteration (median 419 s fleet-wide, 25% of a _platform iteration is the serial scout phase)
    - Candidate B2 -- the final gate's worktree suite run covers only what a clean clone cannot: run preship first, then run in the worktree ONLY the tests that SKIPPED in the clone (the live-smoke family that needs gitignored `foundry.config.json`)
    - Candidate B3 -- the suite's two never-proposed whole-tree re-runs become fixture-scoped: test_iter511 b6 (a nested full `--collect-only` of 14.7k tests) and test_iter448 b4 real-tree (`freeze_guards()` over all of tests/ twice)
    winner: A1
    ship: PUSHED 263d22e
  iter-566
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `doctor` prints a `pager:` NOTE line: a pure reader of 565's lint predicate that points at `foundry notify-test`
    - Candidate A2 -- every `notify_cmd` fire (the real seam and `notify-test`) also exports `FOUNDRY_HOLD_PRODUCT=<cfg.name>`
    - Candidate A3 -- `company-lint-config` text rows name the finding fields: `- _platform: 0 error(s), 1 warning(s) [WARNINGS] -- warn: notify_cmd`
    - Candidate B1 -- one notify spawn: `_notify_human_hold` fires through `_notify_test_fire`, so the pager and its dry-fire cannot drift
    - Candidate B2 -- the informational Company roll-ups share ONE `_company_info_verdict` and ONE `_company_info_exit_code` (roadmap item (q))
    - Candidate B3 -- delete `save_work_patch`, the only non-brake `test-only` symbol, whose docstring's one claim is false
    winner: B2
    ship: PUSHED ee76545
  iter-565
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `lint-config` WARNs when `auth_resume_max > 0` and `notify_cmd` is empty: "an auth outage can hold each stage up to N x 30 min and page no one"
    - Candidate A2 -- `_notify_human_hold` stops mislabelling and stops discarding its evidence: decode with `errors="replace"`, and a non-zero exit logs the command's last stderr line (capped)
    - Candidate A3 -- an auth outage pages `notify_cmd` once when a stage first holds and once when its resume budget runs out, not on every 30-minute re-hold (545 -> 58 pages on measured history)
    - Candidate B1 -- every `notify_cmd` fire (the real seam and `notify-test`) also exports `FOUNDRY_HOLD_PRODUCT=<cfg.name>` and `FOUNDRY_HOLD_ITER`, so one pager script shared by the 7-product fleet can say WHICH product is held or broken
    - Candidate B2 -- `classify_event` gives an auth-hold line its own `hold` kind (rule placed BEFORE `backoff`), so `foundry events --kind hold [--json]` becomes the human-needed feed that an existing cron or tailer can page from, with no `notify_cmd` at all
    - Candidate B3 -- `doctor` gets a `pager:` drift line (`UNSET -- auth_resume_max=24 can hold a stage up to 12 h and notify_cmd is empty: foundry overlay --config ... --set notify_cmd=...; then foundry notify-test`), so the operator's pre-launch health check finally consults the 563/564 work
    winner: A1
    ship: PUSHED 4024108
  iter-564
    lenses: new-capability, hardening/DX
    - Candidate A1 -- the loop pages `notify_cmd` (`FOUNDRY_HOLD_KIND=dead-streak`) when a product's Kth consecutive iteration dies without reaching the gate, the silent 3-day fleet outage no channel reaches today
    - Candidate A2 -- `foundry notify-test --config P [--kind K] [--json]`: fire the product's `notify_cmd` once with a synthetic hold and report its exit code, stdout and stderr, so the operator can prove the pager works BEFORE a real hold needs it
    - Candidate A3 -- every `notify_cmd` fire also exports `FOUNDRY_HOLD_PRODUCT` (cfg.name) and `FOUNDRY_HOLD_ITER`, so ONE pager script shared across the fleet can say WHICH product is held or broken
    - Candidate B1 -- an auth outage pages `notify_cmd` once when a stage first holds and once when its resume budget runs out, not on every 30-minute re-hold (544 -> 57 pages on the measured history)
    - Candidate B2 -- `lint-config` WARNs when `auth_resume_max > 0` and `notify_cmd` is empty: "an auth outage can hold each stage up to N x 30 min and page no one"
    - Candidate B3 -- `_notify_human_hold` keeps its own fail-open promise: the `notify_cmd` read moves inside the guard, and a non-zero exit logs the command's last stderr line
    winner: A2
    ship: PUSHED 526059a
  iter-563
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the third post-release token is explained wherever a reader meets it: `history` labels a PUSHED+INCOMPLETE ship `shipped/incomplete`, and the status/history docstrings and roles/pm.md duty 0 stop describing a HEALTHY|BROKEN-only world
    - Candidate A2 -- PLATFORM_ROADMAP.md's STATUS line is 104 iterations stale: rewrite it to the truth and add a never-blocking drift check keyed on git ship-truth
    - Candidate A3 -- ARCHITECTURE's tester-isolation invariant says how isolation is enforced since 560/561, not only what the tester may read
    - Candidate B1 -- post-release fires the operator's `notify_cmd` when it RAISES `HOTFIX_NEEDED.md` (`FOUNDRY_HOLD_KIND=hotfix`, detail = pushed sha + evidence), including 562's new "second INCOMPLETE in a row" route
    - Candidate B2 -- `foundry pin --config P --text "..." [--json]`: the operator writes an OPERATOR pin into the product's LEARNINGS head, at the right spot, in the right shape, with an auto-suffixed date id
    - Candidate B3 -- `foundry pins --config P [--json]`: list the OPERATOR bullets above the archive heading, each with its ship evidence from DIRECTIONS.md, so "is a pin open?" stops being re-derived from prose by every scout and PM
    winner: B1
    ship: PUSHED 6f8b201
  iter-562
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- OPERATOR 2026-11-28b pin: a post-release suite TimeoutExpired keeps its partial output; with no failure line it is INCOMPLETE (no hotfix flag), with a failure line it stays BROKEN, and a 2nd INCOMPLETE in a row for one product raises the flag
    - Candidate A2 -- the final gate stops re-running a suite the tester already ran on the same tree: refresh DIRECTIONS.md right after the PM stage, so the tester's commit-check `tree key:` still matches at the gate, and final.md item 3 accepts a same-key COMMIT-CHECK GREEN
    - Candidate A3 -- post-release skips its suite re-run when a MACHINE-written preship record says VERIFIED at the identical pushed sha (clone + sha check still run)
    - Candidate B1 -- OPERATOR 2026-11-28b pin: a post-release suite TimeoutExpired keeps its partial output; no failure line -> INCOMPLETE (no hotfix flag), failure line -> BROKEN, 2nd INCOMPLETE in a row raises the flag
    - Candidate B2 -- the docs say when DIRECTIONS.md is regenerated, and say it correctly: ARCHITECTURE §2 gains the "refresh before the gate" step, `directions_winner_label`'s false "runs BEFORE the PM" claim is corrected, and roles/final.md says a tester `tree key:` is voided by it
    - Candidate B3 -- one truthful per-stage-cap clause in all 7 role cards: six say "~600s", final.md says "STAGE_TIMEOUT (1800 s)", and the code names both caps
    winner: A1
    ship: PUSHED 1ce09cd
  iter-561
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- OPERATOR 2026-11-28c pin: derive `TESTER_ISOLATED_STAGES` from `tester`, `tester-rerun` and every label in `UNFINISHED_TEST_RETRY_STAGES`, so `tester-retry2` stops leaking `[REV iterN]`
    - Candidate A2 -- delete the "DELIBERATE DUPLICATION": `build_prompt` gets its digest from `prompt_learnings_digest(cfg, stage, iteration)` instead of its own inline copy
    - Candidate A3 -- one `_ship_action_remainder(text)` reader replaces the three hand-copied "last non-empty line starts with `ACTION:`" parsers in `parse_ship_action`, `parse_ship_sha` and `gather_reverts`
    - Candidate B1 -- OPERATOR 2026-11-28c pin: derive `TESTER_ISOLATED_STAGES` from `tester`, `tester-rerun` and every label in `UNFINISHED_TEST_RETRY_STAGES`, so `tester-retry2` stops reading `[REV iterN]`
    - Candidate B2 -- when a FRESH OPERATOR pin is open, the scout phase runs ONE scout (scout A, whose slate carries the pin) instead of two
    - Candidate B3 -- post-release leaves the critical path: `run_iteration` starts `postrelease_step` in a background thread and the dispatcher joins it before the NEXT team's engineer stage, not before its scouts
    winner: A1
    ship: PUSHED d691ac7
  iter-560
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-28 pin: tester-stage prompts drop lesson lines tagged for the CURRENT iteration unless the tag is PM, a scout tag or TEST
    - Candidate A2 -- `foundry learnings --stage S --iter N` prints exactly the digest that stage's prompt inlines
    - Candidate A3 -- `company-status` text prints ONE fleet `live-lag:` line, now that every row carries the identical one
    - Candidate B1 -- OPERATOR 2026-11-28 pin: tester-stage prompts drop lesson lines tagged for the CURRENT iteration unless the tag is PM, a scout tag or TEST
    - Candidate B2 -- collapse the "DELIBERATE DUPLICATION": `build_prompt` gets its digest from `prompt_learnings_digest(cfg, stage)` instead of its own inline copy
    - Candidate B3 -- the informational Company roll-ups share ONE `_company_info_exit_code` and ONE `_company_info_verdict`, like the scan family since 556
    winner: A1
    ship: PUSHED c18b34c
  iter-559
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `test-quality --files` reports a NONEXISTENT non-`.py` path as missing (exit 1), not as "not applicable" (exit 0)
    - Candidate B1 -- refresh DIRECTIONS.md right after the PM stage too, so the tester's same-key commit-check GREEN can stand in for the final gate's worktree suite run
    - Candidate C1 -- `foundry ship-check --config P --file final.md [--json]`: print exactly what the loop will decide from a gate file before the stage ends
    - Candidate A1 -- `live-lag` reads ship commits from the brain's own checkout (`FOUNDRY`), not from `cfg.repo`, so 5 of 6 product teams stop getting a false "restart the dispatcher" WARN about their own product-code ships
    - Candidate B1 -- `company-status` text prints the ONE fleet `live-lag:` line that its rows already carry in `--json`, so the operator's fleet command says whether the brain they all share is behind
    - Candidate C1 -- `foundry can-fail --config P --test tests/test_iterNN_behavior.py [--json]`: the hand-rolled "run the new test against a `git archive HEAD` copy" check becomes one named verb that the tester card cites
    winner: A1
    ship: PUSHED 268a440
  iter-558
    lenses: new-capability, hardening/DX
    - Candidate A1 -- OPERATOR 2026-11-27 pin: `test-quality --files` puts a non-`.py` file on a `not applicable:` line instead of counting it as a parse error, and a run with no Python file exits 0 with a verdict that says so
    - Candidate A2 -- `foundry can-fail --config P --test tests/test_iterNN_behavior.py [--json]`: run a new test module against a `git archive HEAD` copy and report how many of its tests go RED without the change
    - Candidate A3 -- `company-changelog --since Nd|YYYY-MM-DD`: the fleet's "what shipped this week" in one command
    - Candidate B1 -- OPERATOR 2026-11-27 pin: `test-quality --files` gives a non-`.py` file a `not applicable:` line, never a parse error or a false `clean`
    - Candidate B2 -- commit-check prints the suite's own tally line (`14350 passed, 62 skipped in 55.40s` / vitest `Tests 2190 passed (2190)`) in its text report
    - Candidate B3 -- `parse_scout_lens` snaps to the known lens pool, so a scout title's trailing text stops corrupting the committed DIRECTIONS.md `lenses:` field
    winner: A1
    ship: PUSHED c9ad774
  iter-557
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- commit-check's INCOMPLETE detail names the per-product SIZED budget as `sized budget Ns`, not `COMMIT_CHECK_BUDGET_SECONDS=<sized value>`
    - Candidate A2 -- the six role cards (plus pm.md:131 and README lines 287-313) stop reciting a "~600s per-stage cap" the agent CLI has not enforced since 09-27; they cite STAGE_TIMEOUT like final.md already does, and a test pins it
    - Candidate A3 -- README #50 and #69 stop describing one flat budget knob: they state the per-product `commit_check_budget` sizer shared since 552/553 and what commit-check's `tree key:` line is, with a test tied to the live constants
    - Candidate B1 -- `recoverable` learns a `landed` class: a preserved patch whose code paths already reverse-apply on HEAD is reported as consumed, not as "RECOVERABLE, prefer re-landing"
    - Candidate B2 -- `foundry can-fail --config P --test tests/test_iterNN_behavior.py [--json]`: run the new test file against a `git archive HEAD` copy and report how many of its tests go RED without the change
    - Candidate B3 -- `foundry reland --config P --iter N [--apply]`: the 4-command verbatim re-land as one checked verb (dry-run by default)
    winner: B1
    ship: PUSHED 77503e3
  iter-556
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- re-land iter 555's aborted company-scan `verdict` collapse from its saved patch instead of re-engineering it
    - Candidate A2 -- refresh DIRECTIONS.md right after the PM stage (not just before the final), so the tester's GREEN `tree key:` equals the final's key
    - Candidate A3 -- the final gate carries the tester's same-key commit-check GREEN instead of re-running the worktree suite
    - Candidate B1 -- commit-check's INCOMPLETE detail stops printing the per-product SIZED budget under the floor knob's name (`COMMIT_CHECK_BUDGET_SECONDS=362.0` while that constant is 240.0)
    - Candidate B2 -- README #50 and #69 stop describing one flat budget knob: state the per-product sizer the two clean-clone verbs have used since 552/553, plus commit-check's `tree key:` line, with a drift test tied to the constants
    - Candidate B3 -- README #68 and ARCHITECTURE §3 say where an infra-aborted, never-reviewed tree goes: iter 555's engineered patch is in no `resumable` row and in no line of `recoverable`'s text report
    winner: A1
    ship: PUSHED 4eb51ce
  iter-555
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- the 5 identical company-scan `verdict` properties become ONE `_company_scan_verdict`, assigned as `verdict = property(_company_scan_verdict)`
    - Candidate A2 -- one "last non-empty line starts with PREFIX -> remainder" reader replaces the 4 hand-copies in `_sentinel_token`, `parse_ship_action`, `parse_ship_sha` and `gather_reverts`
    - Candidate A3 -- delete test_iter502 `test_eb2_the_nested_test_passes_or_skips_with_reason`, which runs a pytest inside pytest to execute a test the suite already collects
    - Candidate B1 -- the final gate's one decisive full-suite run is `preship` (clean clone at the ship commit); the worktree suite runs only when preship is INCOMPLETE
    - Candidate B2 -- live-smoke company scans share ONE worker-session `TEST_TREE_CACHE` (conftest `_invoke_main`), so each worker parses each scanned test file once
    - Candidate B3 -- one cached fresh-interpreter import probe replaces 262 per-module `subprocess.run([sys.executable, "-c", "import foundry, dispatcher"])` spawns
    winner: A1
    ship: unknown
  iter-554
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-21c pin: `test_failure_lines` also keeps tsc `<file>(<l>,<c>): error TS<n>:` lines, so a typecheck-red suite names its failure in preship, commit-check and post-release
    - Candidate A2 -- `history` (and `--json`) show each shipped iteration's preship verdict from its final.md, so "shipped with no clean-clone check" shows in the ledger operators already run
    - Candidate A3 -- `new-product` on-ramp writes `setup_cmd` explicitly: add a `--setup-cmd CMD` flag, and when the flag is omitted infer the command from the repo's lockfile/manifest (`pyproject.toml` -> `uv sync`, `package-lock.json` -> `npm ci`, `package.json` -> `npm install`)
    - Candidate B0 -- OPERATOR 2026-11-21c pin: `test_failure_lines` also keeps tsc `<file>(<l>,<c>): error TS<n>:` lines (display helper only)
    - Candidate B1 -- `test_quality_cli` stops carrying the 9th private copy of the thin-printer body: `return _thin_gather_cli(gather_test_quality, cfg, files, as_json)`
    - Candidate B2 -- one ACTION-line reader: `parse_ship_action` and `parse_ship_sha` share a private `_ship_action_tokens(text) -> list[str]` instead of two copies of the last-non-empty-line rule
    winner: A1
    ship: PUSHED d11ec8a
  iter-553
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR 11-21b bite 2: preship sizes its budget per product with `commit_check_budget(gather_timing(cfg))`; roles/final.md says STAGE_TIMEOUT 1800 and never skip preship for stage time
    - Candidate A2 -- the budget ceiling stops claiming a "600 s stage cap": derive `COMMIT_CHECK_BUDGET_CEILING_SECONDS` from STAGE_TIMEOUT so radar's measured 531 s suite fits
    - Candidate A3 -- preship's parent-drift leg gets the same per-product budget: a flat 180 s `PRESHIP_PARENT_BUDGET_SECONDS` can never finish radar's or repolens's suite, so the iter-517 machine-vs-tree check is dead code there
    - Candidate B1 -- OPERATOR 11-21b bite 2: `preship_cli` sizes its budget with `commit_check_budget(gather_timing(cfg).measured_seconds)`; roles/final.md cites STAGE_TIMEOUT 1800 and says preship is never skipped for stage time
    - Candidate B2 -- `history` shows each ship's preship verdict from final.md, so "shipped with no clean-clone check" becomes visible in the ledger operators already run
    - Candidate B3 -- `timing` / `company-timing` print the live clean-clone budget the sizer grants, so no pin, card or final ever quotes a stale budget again
    winner: A1
    ship: PUSHED b137278
  iter-552
    lenses: new-capability, hardening/DX
    - Candidate A1 -- OPERATOR 2026-11-21b pin: commit-check reports the tree's ledger key and sizes its budget per product from post-release suite times, and a same-key GREEN replaces preship at the final gate
    - Candidate A2 -- `foundry unverified-ships --config P [--limit N] [--json]`: list the PUSHED iterations that reached origin with no clean-clone evidence
    - Candidate A3 -- `foundry gate-fit --config P [--json]`: forecast whether the final gate's clean-clone verification fits the stage cap before a ship skips it
    - Candidate B1 -- OPERATOR 2026-11-21b pin: commit-check's budget is sized per product, tester.md says INCOMPLETE is no verdict, and final.md accepts a same-key GREEN in place of preship
    - Candidate B2 -- `capture_abort_patch` reads its diff through `worktree_patch_text` instead of the stripping `git()` helper, so an abort rescue is never a corrupt patch
    - Candidate B3 -- final.md's revert path stops hand-resetting: it un-commits with `reset --soft` to the base, and the loop's own `revert_repo` then captures, flags RESUMABLE and hard-resets
    winner: A1
    ship: PUSHED 1361fef
  iter-551
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- OPERATOR 2026-11-21 pin: a verb commits the worktree, untracked files included, into a throwaway clone and runs the declared suite there, and tester.md step 2's one full-suite run becomes that run
    - Candidate A2 -- ARCHITECTURE §3's "A revert keeps approved work" is false for final-gate reverts. roles/final.md's revert path saves the tree before its own reset, and a drift test ties the card to §3
    - Candidate A3 -- README #50 and final.md's revert evidence learn the iter-550 preship output: the `failing tests:` bullets and the `--json` keys, with a drift test against `PreshipResult.as_json`
    - Candidate B1 -- OPERATOR 2026-11-21 pin: `foundry commit-check --config P [--json]` commits the worktree, untracked files included, into a throwaway clone and runs the declared suite there, and tester.md step 2's one full-suite run becomes that run
    - Candidate B2 -- `recoverable` finds a gate-reverted tree in `git reflog`: one `[reflog]` row per unreachable `(foundry iter N)` commit whose final.md ends `ACTION: REVERTED`, naming the sha to `cherry-pick -n`
    - Candidate B3 -- a weekly goal that expires: an optional `goal_until` (YYYY-MM-DD) stops `goal_line` rendering after that date, and `overlay --set goal_until=...` accepts it
    winner: A1
    ship: PUSHED 179cbf9
  iter-550
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- OPERATOR 2026-11-18c pin RETRY: preship BROKEN names its failing tests (re-apply state/iter-549/IMPLEMENTATION.patch; eb6 compares against a fixed literal, never `git show HEAD:`)
    - Candidate A2 -- the suite schedules with `--dist worksteal` (one `addopts` token in pyproject.toml)
    - Candidate A3 -- test_iter43 b8, the suite's single slowest test (10.21 s), computes `company-weak-tests` under ONE shared `TEST_TREE_CACHE` scope for its human and `--json` calls
    - Candidate B1 -- OPERATOR 2026-11-18c pin RETRY: preship BROKEN names its failing tests. Re-land it from reflog commit 89776b1 (not the tester-less IMPLEMENTATION.patch), and rewrite eb6 against a fixed literal
    - Candidate B2 -- final.md's revert path saves the doomed tree BEFORE its reset, and ARCHITECTURE §3 says so, pinned by a card-vs-code order test
    - Candidate B3 -- tester.md SHIP HAZARDS adds the two newest self-breaking shapes (H4 `git show HEAD:` baseline, H5 untracked-file census) and replaces the stale "Three tests" count with a test-checked list
    winner: B1
    ship: PUSHED c4d080c
  iter-549
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- OPERATOR 2026-11-18c pin: preship BROKEN lists its failing test ids, reusing post-release's `test_failure_lines` + `_failure_bullets`
    - Candidate A2 -- the five byte-identical "clean / ATTENTION / no enabled products" scan `verdict` properties become one `_company_scan_verdict`
    - Candidate A3 -- the four "OK / ERRORS / no enabled products" informational `verdict` properties become one `_company_info_verdict`
    - Candidate B1 -- OPERATOR 2026-11-18c pin: preship BROKEN lists its failing test ids, reusing post-release's `test_failure_lines` + `_failure_bullets`
    - Candidate B2 -- the suite schedules with `--dist worksteal`: one pyproject token, about -18% wall on every one of the 5+ suite runs per iteration
    - Candidate B3 -- delete test_iter502 eb2, a pytest-inside-pytest duplicate of a test the suite already collects directly
    winner: A1
    ship: REVERTED
  iter-548
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-18b pin (the hotfix): test_iter154 b3 asserts work done plus a CPU-seconds bound instead of wall seconds, and postrelease.md records `- load_avg:`
    - Candidate A2 -- `status` explains a BROKEN post-release: one extra text line naming the last ship's failing test(s) and its recorded load
    - Candidate A3 -- `foundry company-reverts [--config foundry.config.json] [--limit N] [--json]`: the fleet revert inventory, the first real consumer of `reverts`
    - Candidate B1 -- OPERATOR 2026-11-18b pin (the hotfix): test_iter154 b3 drops its 5.0 s wall budget for a work-done assertion (exactly 2 git spawns per snapshot), and postrelease.md records `- load_avg:`
    - Candidate B2 -- item (q) scan group: the 5 AST-identical "clean / ATTENTION / no enabled products" `verdict` properties become ONE `_company_scan_verdict(rollup)`, assigned `verdict = property(_company_scan_verdict)`
    - Candidate B3 -- item (q) informational group: History/Timing/Events' errors-first `exit_code` becomes ONE `_company_errors_first_exit_code(rollup)`, assigned `exit_code = property(...)` in each class body
    winner: B1
    ship: PUSHED c4f2616
  iter-547
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR 2026-11-18 pin: `reverts` labels a bare-sentinel APPROVE+PASS revert `gate` when final.md names a failed gate item, `environmental` only on positive kill evidence, else `unknown`
    - Candidate A2 -- `lint-config` warns when the repo is not a uv project but `setup_cmd` is still the default `uv sync`, the config that reverted graphql-rest-gateway iter 01 at preship
    - Candidate A3 -- test_iter544/545's `_pre_ship_scope_live` treats an iteration as shipped when its row is in HEAD's index OR its `- **iter N ` bullet is in HEAD's archive, so the next roadmap paydown cannot re-arm a "foundry.py == HEAD" pin
    - Candidate B1 -- OPERATOR 2026-11-18 pin: `reverts` labels a FINAL-GATE revert whose final.md names a FAILED gate item `gate` (not retry-safe), `environmental` only on positive kill/push/network evidence, else `unknown`
    - Candidate B2 -- `foundry company-reverts [--config foundry.config.json] [--limit N] [--json]`: the fleet revert inventory, so the per-product `reverts` verb gets its first real consumer and the 11-18 pin's retirement check becomes one command
    - Candidate B3 -- `new-product --setup-cmd CMD`, and the scaffold always writes `setup_cmd` explicitly, so onboarding a non-Python repo stops producing an iteration 1 that preship is guaranteed to revert
    winner: A1
    ship: PUSHED 2cb5b77
  iter-546
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `company-changelog --since` and `company-events --since` in ONE bite: the fleet's weekly "what shipped / what happened" report
    - Candidate A2 -- `foundry park --config P --iter N --reason R` (and `unpark`): the operator's resumable-row escape becomes a verb, mirroring `stop`/`resume`
    - Candidate A3 -- `new-product --vision PATH [--goal TEXT]`: point the foundry at a repo AND its intent in one command
    - Candidate B1 -- `reverts` stops reporting every revert as `unknown`: when the sentinel has no reason, classify from the iteration's on-disk reviewer/tester verdicts
    - Candidate B2 -- `capture_abort_patch` stops writing corrupt patches: restore the trailing blank context lines that `git()`'s `.strip()` deletes
    - Candidate B3 -- `revert_repo` verifies its reset actually worked and stops logging "repo reverted" over a still-dirty tree
    winner: B1
    ship: PUSHED 97af659
  iter-545
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE.md's "Independent, pessimistic gate" invariant names what a revert now PRESERVES: `capture_abort_patch` -> `flag_resumable_after_revert` -> reset, `RESUMABLE.md`, `PARKED.md`, pm.md duty 0a, plus a drift test tied to `revert_repo`'s own body
    - Candidate A2 -- roles/pm_scout.md states the PM's precedence ladder: a `HOTFIX_NEEDED.md` flag, or else an OPEN `foundry resumable` row, is candidate 1 of every slate, ahead of any OPERATOR pin. This matches pm.md duties 0/0a
    - Candidate A3 -- pm.md and pm_scout.md define an "un-retired OPERATOR pin" by its CONTENT, not its position: a bullet that asks for a product change. A standing ROLE rule ("TESTER: ...", "FINAL GATE: ...") above the archive heading is never a slate candidate
    - Candidate B1 -- `company-changelog --since 7d|YYYY-MM-DD`: one "what shipped this week across every team" report
    - Candidate B2 -- `foundry stop --config P --drain --reason R`: retire ONE team at its next iteration boundary instead of abandoning the iteration in flight
    - Candidate B3 -- a weekly goal that expires: optional `goal_until` (YYYY-MM-DD) stops `goal_line` rendering after that date
    winner: A1
    ship: PUSHED 2eca103
  iter-544
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- test_iter541's pinned-def check slices with `tests/_shared.py` and caches each source's def map once per session, so 79 s of suite CPU drops below 1 s and post-release returns to about 60-70 s
    - Candidate A2 -- suite runs with `--dist worksteal`, so a cluster of slow tests in one file stops serialising on one xdist worker
    - Candidate A3 -- a static suite brake: no test may call `ast.get_source_segment` inside a loop or comprehension over a whole module's nodes, so the iter-541 regression cannot come back
    - Candidate B1 -- ARCHITECTURE.md §3 stops saying a revert destroys the tree: the "Independent, pessimistic gate" invariant names `capture_abort_patch` -> `flag_resumable_after_revert` -> reset, `RESUMABLE.md`, `PARKED.md` and PM duty 0a, pinned by a prose-vs-AST drift test
    - Candidate B2 -- roles/pm_scout.md states the PM's full precedence ladder: a `HOTFIX_NEEDED.md` flag, or else an OPEN `foundry resumable` row, is candidate 1 of every slate ahead of any OPERATOR pin, matching pm.md duties 0/0a, pinned by a card-vs-card drift test
    - Candidate B3 -- pm.md and pm_scout.md define an "un-retired OPERATOR pin" by content, not position, so the six standing-rule `OPERATOR` bullets in the `## Patterns` head stop reading as live pins
    winner: A1
    ship: PUSHED 8597b6a
  iter-543
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- OPERATOR 2026-11-16 pin, bite 3 (the last one): `revert_repo` flags an approved + tested tree as `RESUMABLE.md` right after its capture, so no operator hand pin is ever needed again
    - Candidate A2 -- item (q) scan group: the 5 AST-identical "clean / ATTENTION / no enabled products" `verdict` properties become ONE `_company_scan_verdict(rollup)`, assigned `verdict = property(_company_scan_verdict)`
    - Candidate A3 -- item (q) informational group: History/Timing/Events' errors-first `exit_code` becomes ONE `_company_errors_first_exit_code(rollup)`, assigned `exit_code = property(...)` in each class body
    - Candidate B1 -- OPERATOR 2026-11-16 pin, bite 3 (last): the final/tester infra-fail path writes `state/iter-N/RESUMABLE.md` itself when APPROVE + PASS are on disk
    - Candidate B2 -- test_iter541's pinned-def check slices once with `tests/_shared.py` and caches each source's def map, so 81 s of suite time becomes under 1 s
    - Candidate B3 -- the company-scan live smokes run each scan once per session and derive the human-exit check from the same run, halving about 26 s of local gate time
    winner: A1
    ship: PUSHED 42241e8
  iter-542
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-16 pin, item (P): an operator-written `state/iter-N/PARKED.md` turns that resumable row `parked`, so duty 0a skips it
    - Candidate A2 -- `recoverable` (and so `pm_recoverable_block`) tags the approved + tested patch `[resumable]`, so the one tree worth re-landing stops hiding among scrap
    - Candidate A3 -- `status` / `company-status` print a `resumable:` line beside `hotfix flag:`, so the surface an operator scripts against shows a row that now outranks every pin
    - Candidate B1 -- OPERATOR 2026-11-16 pin, item (P): an operator-written `state/iter-N/PARKED.md` marks that resumable row `parked`, so duty 0a skips it
    - Candidate B2 -- item (q), informational group: History/Timing/Events' errors-first `exit_code` becomes ONE module-level `_company_errors_first_exit_code(rollup)`, assigned `exit_code = property(_company_errors_first_exit_code)` in each class body
    - Candidate B3 -- item (q), scanner group: the 5 "clean / ATTENTION / no enabled products" `verdict` properties become ONE `_company_scan_verdict(rollup)`, assigned `verdict = property(_company_scan_verdict)`
    winner: A1
    ship: PUSHED a3d9a09
  iter-541
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR 2026-11-16 pin, bite 2 of 3: roles/pm.md duty 0a "resume before feature" honors an OPEN `RESUMABLE.md` the way duty 0 honors HOTFIX_NEEDED.md
    - Candidate A2 -- `capture_abort_patch` stops writing corrupt patches: restore the trailing blank context lines that `git()`'s `.strip()` deletes
    - Candidate A3 -- a FLAGGED `resumable` row is superseded only by a later PUSHED iteration that names it (`RESUMES: iter-N`), so a hotfix ship cannot silently forgive an approved tree
    - Candidate B1 -- OPERATOR 2026-11-16 pin, bite 2 of 3: roles/pm.md gains duty 0a, which runs `foundry resumable --config PRODUCT_CONFIG` and, on exit 1, makes a verbatim re-land of the lowest OPEN row the ONLY feature
    - Candidate B2 -- `pm_resumable_block`: build_prompt hands the PM the OPEN resumable rows in-prompt (silent when none), under the same seam contract as `pm_recoverable_block`
    - Candidate B3 -- `status` and `company-status` surface OPEN resumable rows: one `resumable: N open (lowest iter-K)` line plus a `resumable_open` JSON key, with the 0/1/2 exit codes unchanged
    winner: A1
    ship: PUSHED f618a81
  iter-540
    lenses: new-capability, hardening/DX
    - Candidate A1 -- OPERATOR 2026-11-16 pin: an approved + tested iteration that infra-fails at the final gate writes `state/iter-N/RESUMABLE.md`, and the next PM re-lands it the way it honors HOTFIX_NEEDED.md
    - Candidate A2 -- `foundry stop --config P --drain --reason R`: retire ONE team at its next iteration boundary without abandoning its iteration in flight
    - Candidate A3 -- `company-events --since 7d|YYYY-MM-DD`: one weekly "what happened" report across every team
    - Candidate B1 -- OPERATOR 2026-11-16 pin: an approved + tested iteration that infra-fails at the final gate writes `state/iter-N/RESUMABLE.md`, and the next PM honors it like HOTFIX_NEEDED.md
    - Candidate B2 -- `capture_abort_patch` stops writing corrupt patches: restore the trailing blank context lines that `git()`'s `.strip()` deletes
    - Candidate B3 -- `recoverable` names a corrupt patch instead of `unparsed: the probe named no path`
    winner: A1
    ship: PUSHED edfa764
  iter-539
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- every prose list of attempt-failure kinds names `unreachable`, and one drift test ties each list to `ATTEMPT_FAILURE_MARKERS`
    - Candidate A2 -- ARCHITECTURE.md's "Independent, pessimistic gate" and "Resilience" invariants state the iter-535/536 unknown-head rules
    - Candidate A3 -- README #55 `inflight` documents the HOLD rows and `holds`/`hold_count` JSON keys, and stops saying a hold-only log exits 2
    - Candidate B1 -- `events --since 7d|YYYY-MM-DD`: the event stream narrowed to a calendar window
    - Candidate B2 -- `company-changelog --since 7d|YYYY-MM-DD`: one weekly "what shipped" report across every product
    - Candidate B3 -- a weekly goal that expires: optional `goal_until` (YYYY-MM-DD) stops the goal line after its date
    winner: B1
    ship: PUSHED 551ead3
  iter-538
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- OPERATOR 2026-11-14 pin: roles/tester.md + roles/reviewer.md forbid a NEW test that pins a sha, line number or locator of a ship-rewritten file, a wall-clock ratio inside the suite, or an optional extra without a skip-guard (reviewer: each one BLOCKING)
    - Candidate A2 -- suite CLI subprocesses run the cached `foundry` module instead of recompiling the 31,406-line foundry.py as `__main__` on each of 139 spawns
    - Candidate A3 -- the live-smoke fixture shares one parse cache across its company-scan calls, so `test_iter43::test_b8` stops parsing the same 1,321 test files twice
    - Candidate B1 -- OPERATOR 2026-11-14 pin: roles/tester.md + roles/reviewer.md forbid a NEW test that pins a sha, line number or locator of a ship-rewritten file, a wall-clock ratio inside the suite, or an optional extra without a skip-guard (reviewer: each is BLOCKING)
    - Candidate B2 -- every prose list of failure kinds names `unreachable`, and one drift test ties each list to `ATTEMPT_FAILURE_MARKERS`
    - Candidate B3 -- ARCHITECTURE.md's "Independent, pessimistic gate" and "Resilience" invariants describe the iter-535/536 unknown-head rules (`heads_moved`, `await_known_base`)
    winner: A1
    ship: PUSHED c716cf5
  iter-537
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- one `_yearless_span_s(begin, end)` replaces the three pasted copies of the "midnight +1 day, then Dec->Jan re-date" span rule in `parse_stage_attempts`, `pending_stage_starts` and `open_holds`
    - Candidate A2 -- item (q) subset group: the AST-identical `verdict` property in the FIVE scan roll-ups (`CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` / `CompanyTestQuality` / `CompanyConfigLint`) becomes ONE module-level `_company_scan_verdict(rollup)`, assigned `verdict = property(_company_scan_verdict)`
    - Candidate A3 -- one `_backoff_line(iteration, stage, seconds, kind)` writer for the `<stage> backing off N min (failure kind: K)` prefix that `_STAGE_BACKOFF_RE` parses, replacing its FOUR hand-built f-string copies (3 in `run_stage`, 1 in iter 536's `await_known_base`)
    - Candidate B1 -- the reviewer stops re-running the full suite on the engineer's byte-identical tree: it compares `foundry ledger-key` with the key engineer.md records, and re-runs only on a mismatch
    - Candidate B2 -- post-release reuses preship's same-sha VERIFIED verdict instead of re-running the suite on a byte-identical clone (re-pitch of 531 B3, with fresh numbers)
    - Candidate B3 -- one sub-second in-process "ledger headroom" check (the tightest of test_iter447 EB3/EB4 + the 124/140 history-ledger rows) replaces the 45 s, 72-file grep subset that PM and engineer are told to run every iteration
    winner: A1
    ship: PUSHED 909bcdd
  iter-536
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-12b pin, bite 2: an iteration whose start-of-run `head_of_branch` is `?` holds like `unreachable` (300 s, own cap) and re-reads the head, instead of running blind to a gate that can no longer ship it
    - Candidate A2 -- `events --kind resume` sees the iter-531 `unreachable resume k/M` re-runs, not only `auth resume`, so the event stream's consumers can tell a held-and-resumed stage from a dead one for BOTH hold kinds
    - Candidate A3 -- `live-lag` says WHICH lagging iterations actually lag: commits that touch only CLI-reachable code are live the moment they land (each `foundry <verb>` re-imports foundry.py), so only brain-path commits need the restart
    - Candidate B0 -- OPERATOR 2026-11-12b pin, bite 2 (un-retired, so it is listed first per the card): an iteration whose start-of-run `head_of_branch` is `?` holds on the EXISTING `unreachable` machinery instead of running blind to a gate that can no longer ship it
    - Candidate B1 -- one `_yearless_span_s(begin, end)` replaces the three hand-copies of the "midnight +1 day, then Dec->Jan re-date" span arithmetic in `parse_stage_attempts`, `pending_stage_starts` and `open_holds`
    - Candidate B2 -- item (q) next subset group: the AST-identical errors-first `exit_code` in `CompanyHistory` / `CompanyTiming` / `CompanyEvents` becomes ONE module-level `_company_errors_first_exit_code(rollup)`, assigned `exit_code = property(...)` in each class body
    winner: A1
    ship: PUSHED 2773e02
  iter-535
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR 2026-11-12b pin: `head_of_branch` returns a sha only for a real 40-hex ls-remote token, and the release and post-release gates never compare or clone a non-sha
    - Candidate A2 -- `revert_repo` checks that its `reset --hard` / `clean -fd` actually worked, and stops logging "repo reverted" over a still-dirty tree
    - Candidate A3 -- `novelty-check` and `changelog` stop reading git's stderr as commit subjects
    - Candidate B1 -- OPERATOR 2026-11-12b pin: `head_of_branch` accepts only a 40-hex ls-remote sha; the release and post-release gates never compare or clone a non-sha
    - Candidate B2 -- `inflight` reads only the CURRENT brain (log text after the LAST `dispatcher up` banner), so its exit code stops being a permanent 1 that no script can branch on
    - Candidate B3 -- `status` (and so `company-status`) prints one report-only `hold:` line for this team from `gather_open_holds`, whose only consumer today is `inflight`
    winner: A1
    ship: PUSHED 2a1a4a2
  iter-534
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `events --since 7d|YYYY-MM-DD`: show only what happened this week on the event stream that every ship, revert, backoff and resume already writes
    - Candidate A2 -- `company-changelog --since 7d|YYYY-MM-DD`: the weekly "what shipped" report across all 7 products in one command
    - Candidate A3 -- `changelog --dates`: each row also shows its ship date and short sha, so a `--since 7d` window says WHICH day each thing landed
    - Candidate B1 -- `--since` bad values say WHY they were rejected instead of argparse's opaque "invalid parse_since value"
    - Candidate B2 -- the three yearless-stamp walkers survive the Dec-31 -> Jan-01 crossing, 49 days before it fires (minimal guard, no new helper)
    - Candidate B3 -- an empty `changelog --since` window says "no entries since <date>" instead of the false "no entries yet"
    winner: B2
    ship: PUSHED 8357f2a
  iter-533
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- every prose list of attempt-failure kinds (README #51 `losses`, `StageAttempt.kind` and `LossRow` docstrings, the `losses` argparse comment) names the full `ATTEMPT_FAILURE_MARKERS` vocabulary, pinned by one drift test
    - Candidate A2 -- README #55 `inflight` documents the HOLD rows and `holds`/`hold_count` JSON keys that iter 528 shipped, and its exit-code sentence stops saying a hold-only log exits 2
    - Candidate A3 -- the two shared-printer docstrings stop reporting stale verb counts: `_thin_gather_cli` says "All EIGHT public verbs" (AST: 15 callers) and `_company_rollup_cli` says "All NINE" (AST: 12)
    - Candidate B1 -- `changelog --since 7d|YYYY-MM-DD`: the weekly "what shipped" report
    - Candidate B2 -- `inflight` prints an `eta:` estimate for each current-brain in-flight iteration
    - Candidate B3 -- a weekly goal that expires: optional `goal_until` (YYYY-MM-DD) stops the goal line after its date
    winner: B1
    ship: PUSHED 1c2a451
  iter-532
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- `find_constant_assert_tests` stops walking a test function at its first real assertion signal (byte-identical output, -27% on company-constant-asserts)
    - Candidate A2 -- the three test-hygiene lenses share ONE `_test_function_nodes` result per parsed file instead of re-walking it 3x (3894 -> 1298 calls)
    - Candidate A3 -- suite CLI subprocesses run the cached module (`python -c "import foundry, sys; sys.exit(foundry.main(sys.argv[1:]))"`) instead of re-compiling foundry.py as `__main__` on each of 139 spawns
    - Candidate B1 -- the failure-kind vocabulary in prose names `unreachable` (iter 531), and one check ties every enumeration to `ATTEMPT_FAILURE_MARKERS`
    - Candidate B2 -- ARCHITECTURE.md's "Independent, pessimistic gate" invariant names the three BLOCKING pre-push verbs the final gate actually runs (`staged-check`, `leak-check`, `preship`)
    - Candidate B3 -- the `live-lag` WARN that every stage prompt carries names the zero-loss restart instead of a bare "restart the dispatcher"
    winner: A1
    ship: PUSHED 4663baa
  iter-531
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- OPERATOR 2026-11-12 pin (un-retired, so it goes first per the card): the special case `kind == AUTH_HOLD_KIND` in `run_stage` becomes a general `kind in HOLD_KINDS` rule, and a new `unreachable` kind (`could not connect to the endpoint url`) holds and re-runs the SAME stage instead of walking the 26-min `stalled` ladder
    - Candidate A2 -- one `_log_span_s(begin, end) -> int` replaces the three private copies of the "`+_ONE_DAY_S` once on a midnight crossing" arithmetic in `parse_stage_attempts`, `pending_stage_starts` and `open_holds`, as a pure behaviour-preserving collapse
    - Candidate A3 -- item (q) next subset group: the AST-identical errors-first `exit_code` property in `CompanyHistory` / `CompanyTiming` / `CompanyEvents` becomes ONE module-level `_company_errors_first_exit_code(rollup)`, assigned `exit_code = property(...)` in each class body
    - Candidate B1 -- OPERATOR 2026-11-12 pin (un-retired, listed first per the card): `could not connect to the endpoint url` becomes its own `unreachable` hold kind. It re-runs the SAME stage through the auth-resume path instead of using up the 26.5-min `stalled` ladder and infra-failing the whole iteration
    - Candidate B2 -- final gate stops running the full suite twice on one tree: a VERIFIED `preship` clone-suite run of the commit satisfies checklist item 3, and the worktree suite runs only as the fallback when preship returns INCOMPLETE (exit 2)
    - Candidate B3 -- post-release reuses preship's same-sha verdict: when the pushed `origin/<branch>` sha equals the sha `preship` VERIFIED this iteration, post-release checks that the sha matches and skips its suite run
    winner: A1
    ship: PUSHED a1671da
  iter-530
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `inflight` scopes pending starts AND open holds to the CURRENT brain (log text after the LAST `dispatcher up` banner), so its exit code stops being a permanent 1 that no script can consume
    - Candidate A2 -- `foundry stop --config P` names the stage it is about to abandon: one `in flight:` line (this team's current-brain pending attempt, elapsed/headroom) plus the drain alternative, and an additive `in_flight` key in `--json`
    - Candidate A3 -- `inflight` (and `stage-times`) accept `--config P` and narrow every row, count and the exit code to that product's team, matching the per-product verb convention
    - Candidate B1 -- item (q) subset bite: the AST-IDENTICAL `to_dict` in `CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` becomes ONE module-level `_company_scan_to_dict(rollup)`, assigned `to_dict = _company_scan_to_dict` in each class body
    - Candidate B2 -- one `ACTION:` last-line reader: `parse_ship_action`, `parse_ship_sha` and `gather_reverts`' reason extraction stop carrying 3 private copies of the same rule
    - Candidate B3 -- `test_quality_cli` becomes `return _thin_gather_cli(gather_test_quality, cfg, files, as_json)`, and `_thin_gather_cli`'s stale "All EIGHT public verbs" docstring derives its real count
    winner: B1
    ship: PUSHED 82608eb
  iter-529
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `_walk_attempt_logs` marks only the stage-run's NEWEST attempt `produced`, so `losses`, `doctor auth-loss` and `rescues` stop erasing every failed retry once a later attempt succeeds
    - Candidate A2 -- one `stamp_delta_s(start, end)` used by `parse_stage_attempts`, `pending_stage_starts` AND iter 528's `open_holds`, so the Dec-31 -> Jan-01 crossing stops zeroing durations and erasing holds
    - Candidate A3 -- `retry_directive` stops telling an attempt "the plan does not fit the per-attempt budget ... CUT SCOPE" when the previous attempt died of an environmental kind (`auth` / `stalled` / `service`) in seconds
    - Candidate B1 -- `status` (and so `company-status`) prints one report-only `hold:` line from iter 528's `gather_open_holds`, filtered to this team, so the verb an operator runs first stops saying a bare OK through an 8 h auth hold
    - Candidate B2 -- `inflight` scopes pending starts to the CURRENT brain (text after the last `dispatcher up` banner, the anchor `parse_brain_launch` already trusts), so its exit code stops being a permanent 1 that nothing can script against
    - Candidate B3 -- doctor's `auth-loss:` line consults `gather_open_holds`: an OPEN `auth`-kind hold for this team vetoes the HEALED arm, so doctor can never say "no human action is owed" while a credential hold is ticking
    winner: A1
    ship: PUSHED 95137d1
  iter-528
    lenses: new-capability, hardening/DX
    - Candidate A1 -- re-land iteration 527's APPROVED `inflight` auth/backoff-hold rows verbatim from its preserved patch (environmental loss, not a defect)
    - Candidate A2 -- `foundry stop --config P --drain --reason R`: retire ONE team at its next iteration boundary instead of abandoning its iteration in flight
    - Candidate A3 -- `changelog` / `company-changelog --since YYYY-MM-DD` (or `7d`): the weekly "what shipped" report, with each row's ship date and short sha
    - Candidate B1 -- `_walk_attempt_logs` marks only the NEWEST attempt of a stage-run as `produced`, so `losses`, `doctor auth-loss` and `rescues` stop erasing every failed retry once a later attempt succeeds
    - Candidate B2 -- one `stamp_delta_s(start, end)` helper that survives the Dec-31 -> Jan-01 crossing, used by `parse_stage_attempts` and `pending_stage_starts`
    - Candidate B3 -- split `unreachable` (`could not connect to the endpoint url`) out of `stalled` in `ATTEMPT_FAILURE_MARKERS`, priced on the IDENTICAL ladder, so every loss surface names the real owner
    winner: A1
    ship: PUSHED 3e2f0ed
  iter-527
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the iter-521 `Operator goal` Context line reaches exactly the PM and both scouts, and neither `roles/pm.md` nor `roles/pm_scout.md` says what a seat should do with it
    - Candidate A2 -- ARCHITECTURE.md never names `preship`, the BLOCKING pre-push clone gate (iter 156), even though §3's "Independent, pessimistic gate" invariant is what the quality bar asks every iteration to preserve
    - Candidate A3 -- ARCHITECTURE.md has no record of the iter-515 SIGUSR1 drain, the only way to restart a brain with zero lost work, so its Resilience invariant still describes STOP as the loop's only exit
    - Candidate B1 -- `inflight` (and `status`) name an auth hold in progress: "pm_scout_b AUTH HOLD -- 16 attempts / 8h10m lost since 07:34, next re-run 16:13:28 (resume 16/24)"
    - Candidate B2 -- `foundry stop --global --drain`: the verb drains the armed brain itself (reads the armed pid, checks it is the live brain, sends SIGUSR1) or REFUSES with exit 1 and the STOP remedy
    - Candidate B3 -- `company-status` gets one `holds:` roll-up line across every product in the roster ("1 stage on auth hold: _platform iter 527 pm_scout_b, 8h10m")
    winner: B1
    ship: unknown
  iter-526
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- preship's red-path parent leg re-runs only HEAD's failing pytest node ids at HEAD^, not the whole suite (~55 s -> ~9 s)
    - Candidate A2 -- remove the suite's only live-network call: test_iter363's doctor subprocess dials `git ls-remote origin` through a gitignored dir
    - Candidate A3 -- `retry_directive` stops telling an attempt to "CUT SCOPE" when every earlier attempt died of `auth` in seconds, not of the budget
    - Candidate B1 -- CONTINUOUS.md and launch.sh still say `touch STOP` *drains* the company; dispatcher.py and README say STOP *abandons* the iteration in flight
    - Candidate B2 -- README #0 and `run_doctor_cli`'s docstring never mention `doctor`'s 8th line, `drain-arm:` (iter 518), the line that tells the operator whether a restart is safe
    - Candidate B3 -- the `live-lag` WARN that every stage prompt carries says "restart the dispatcher to activate" but never names the safe way, even though `drain_arm_status_line` (iter 518) already knows it
    winner: B1
    ship: PUSHED 9548449
  iter-525
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- OPERATOR 2026-11-10 pin, items 2+3 (still open): a red-suite BROKEN with an empty failing set says `BROKEN -- no failing names parsed from <runner>`, and roles/final.md says a passing re-run never overturns exit 1
    - Candidate A2 -- delete the `RESTART_NEEDED.md` flag family nothing has raised since iter 141 (`dispatch_restart_line`, `write_restart_flag`, `clear_restart_flag`, `restart_flag_path`, `RESTART_FLAG_NAME`; foundry.py 22382-22515, ~134 lines)
    - Candidate A3 -- `test_quality_cli` stops carrying the 9th private copy of the thin-printer body and becomes `return _thin_gather_cli(gather_test_quality, cfg, files, as_json)`
    - Candidate B1 -- OPERATOR 2026-11-10 pin, items 2+3 (un-retired, listed first per the card): exit 1 with an empty failing set prints `BROKEN -- no failing names parsed from <runner>`, and roles/final.md says a passing re-run never overturns exit 1
    - Candidate B2 -- preship's red-path parent leg re-runs only HEAD's failing pytest node ids at HEAD^, not the whole suite (about 55 s -> about 9 s)
    - Candidate B3 -- remove the suite's only live-network call: test_iter363's doctor subprocess runs a real `git ls-remote origin` against GitHub (typical 0.3-0.4 s, 30.72 s observed today, bounded only by a 120 s timeout)
    winner: A1
    ship: PUSHED 165092f
  iter-524
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR 2026-11-10 pin: `failing_summary_set` learns vitest/node summary lines, and a red BROKEN with an empty set says so by name
    - Candidate A2 -- `preship` prints the failing set it already holds: render gets a `failing tests:` block and `--json` gets a `failures` list on a red-suite BROKEN
    - Candidate A3 -- post-release's `failures` (postrelease.md, HOTFIX_NEEDED.md, `status`) reach non-pytest products through the same runner-aware predicate
    - Candidate B1 -- OPERATOR 2026-11-10 pin, delivered as one failing-line extractor: collapse `test_failure_lines` + `failing_summary_set` onto one ordered `failure_summary_lines(out)`, then teach THAT one function vitest/TAP; exit 1 + empty set prints `BROKEN -- no failing names parsed from <runner>`; roles/final.md: a passing re-run never overturns exit 1
    - Candidate B2 -- delete the never-called `RESTART_NEEDED.md` flag family (`dispatch_restart_line`, `write_restart_flag`, `clear_restart_flag`, `restart_flag_path`, `RESTART_FLAG_NAME`)
    - Candidate B3 -- one `ACTION:` sentinel reader: `parse_ship_action` and `parse_ship_sha` reuse a `_sentinel_tokens(text, prefix)` split out of `_sentinel_token` instead of carrying 2 private copies of the last-non-empty-line rule
    winner: B1
    ship: PUSHED 3aef001
  iter-523
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `preflight`, `stop --config` and `resume --config` print iter 506's one `cannot read config` line instead of a raw traceback
    - Candidate A2 -- `dormancy` says when a requested symbol is defined NOWHERE, so a typo or an already-deleted name stops reading as a dormant/prose-only deletion candidate
    - Candidate A3 -- `_read_sentinel` keeps its documented "never raising" contract on an undecodable artifact: one bad byte in one iteration's final.md stops crashing `history` / `reverts` / `outcomes` (and the scout-file read in `directions`)
    - Candidate B1 -- `status` prints a conditional report-only `goal:` line when a product has an operator goal configured
    - Candidate B2 -- `preflight`'s NO-GO on a confirmed running brain carries iter 518's `drain-arm:` line, so launch.sh's refusal names the safe way to restart
    - Candidate B3 -- `overlay --set goal=...` runs iter 522's `lint_config` check right after it writes and prints the finding, so a blank or over-cap goal is flagged when the mistake is made
    winner: A1
    ship: PUSHED 1ab983f
  iter-522
    lenses: new-capability, hardening/DX
    - Candidate A1 -- a weekly goal that expires: optional `goal_until` (YYYY-MM-DD) stops the goal line after its date
    - Candidate A2 -- `directions` records the goal that steered each iteration: a `goal:` row label read from that iteration's saved PM prompt
    - Candidate A3 -- `foundry stop --global --drain`: the operator verb that drains the armed brain safely
    - Candidate B1 -- `lint-config` warns when iter 521's `goal` is set but will not reach the prompt as written (blank after whitespace-collapse, or longer than `GOAL_MAX_CHARS`)
    - Candidate B2 -- `foundry preship` writes one stderr heartbeat line per phase (clone / setup / suite / parent re-run), so the doubled red path is never ~110 s of silence
    - Candidate B3 -- the `live-lag` WARN line, inlined into every prompt, names the safe remedy that `drain-arm` already knows instead of a bare "restart the dispatcher to activate"
    winner: B1
    ship: PUSHED 8be2bcb
  iter-521
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- CONTINUOUS.md's stop section ("Stopping is a file, not a signal"; `touch STOP` makes the company "drain"; a stop "takes effect within ~30s") is false on all three counts since iter 515
    - Candidate A2 -- `doctor` prints 8 prefixed lines, but README #0 and `run_doctor_cli`'s docstring name only 6 of the 8 prefixes: `drain-arm:` (iter 518) appears nowhere, and `learnings-head:` is documented only as "the steering-head line"
    - Candidate A3 -- the rule "no test may freeze foundry.py / README.md / roles/ with `git diff --quiet HEAD --`; only scripts/ is a freezable control path" lives only inside three meta-tests, so PMs keep speccing it and testers keep tripping it
    - Candidate B1 -- `goal`: an optional per-product config field (settable machine-locally with the existing `overlay --set goal=...`) whose text reaches the PM and both scouts as one `## Context` line, "Operator goal (steer within the vision): ..."
    - Candidate B2 -- `foundry stop --global --drain`: the operator verb that drains the company safely, sending SIGUSR1 to the armed brain pid only after it confirms that pid is a live `dispatcher.py`, and refusing (exit 1) otherwise
    - Candidate B3 -- `foundry stop --config P --drain`: retire ONE team at its next iteration boundary instead of abandoning its iteration in flight
    winner: B1
    ship: PUSHED a9347c7
  iter-520
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- the final gate stops running the full suite twice on one tree: a VERIFIED `preship` clone suite satisfies checklist item 3, and the worktree suite runs only as the fallback when preship is INCOMPLETE (exit 2) or absent
    - Candidate A2 -- the fresh-clone suite (preship + post-release, twice per ship) pays a ~85 s CPU cold-compile tax: pre-warm pytest's rewritten pycs once, serially, before the `-n auto` run
    - Candidate A3 -- retire the suite's triple-nested re-run: test_iter502 EB2 spawns a second pytest to re-run a test the suite already runs directly
    - Candidate B1 -- roles/final.md and README #50 explain preship's exit 2 only as "clone, install or budget"; since iter 517 exit 2 also means "the suite FAILED, and HEAD^ fails the identical set", and the gate card never says so
    - Candidate B2 -- CONTINUOUS.md, "the always-on operating contract", still says "Stopping is a file, not a signal" and that `touch STOP` makes the company "drain"; since iter 515 the drain IS a signal, and STOP abandons the iteration in flight
    - Candidate B3 -- ARCHITECTURE §3 says post-release "never raises a false hotfix", and iter 515 raised one
    winner: B1
    ship: PUSHED 2542d7c
  iter-519
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- one `dispatcher.out` reader: the 4 private "default path + read + swallow" copies (`gather_stage_times`, `gather_pending_stages`, `live_lag_status`, `drain_arm_status_line`) collapse onto one `read_dispatcher_log(log_path=None)` seam, so 4 decode policies become 1
    - Candidate A2 -- the pytest `FAILED `/`ERROR ` match rule is written once: `test_failure_lines` (iter 510) becomes a display cap over `failing_summary_set`'s extractor (iter 517) instead of a second copy of the predicate
    - Candidate A3 -- `parse_ship_sha` and the `gather_reverts` reason stop hand-parsing the `ACTION:` line; both read one private `_ship_action_fields(text) -> (token, rest) | None`, and `parse_ship_action` stays BYTE-UNCHANGED
    - Candidate B1 -- an `auth` failure whose tail says `(last: connect_error|timeout)` gets the short network backoff, not the 30-min auth hold
    - Candidate B2 -- post-release reuses the same-sha preship clone-suite verdict instead of re-running the suite (re-pitch of iter 496 A1, with new numbers)
    - Candidate B3 -- one session-scoped `--collect-only` result for the suite's nested whole-suite collections
    winner: A1
    ship: PUSHED e1e6357
  iter-518
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `doctor` prints a `drain-arm:` line saying whether the RUNNING brain can be drained (`ARMED -- kill -USR1 <pid>`) or not (`NOT ARMED -- launched before the drain handler; SIGUSR1 would kill it mid-shift`)
    - Candidate A2 -- post-release records the clone's interpreter in `postrelease.md` and `HOTFIX_NEEDED.md` on a BROKEN suite, reusing iter 517's `uv python find` probe
    - Candidate A3 -- the `live-lag` restart nag counts only ships that touch a module the brain holds in memory (`foundry.py` / `dispatcher.py`)
    - Candidate B1 -- one `ACTION:` sentinel reader: `parse_ship_action`, `parse_ship_sha` and the `reverts` reason stop re-implementing the last-non-empty-line rule (3 private copies -> 1)
    - Candidate B2 -- delete the `RESTART_NEEDED.md` flag family nothing has raised in 377 iterations (`dispatch_restart_line` + `write_restart_flag` / `clear_restart_flag` / `restart_flag_path` / `RESTART_FLAG_NAME`, ~135 lines of foundry.py 22158-22292)
    - Candidate B3 -- the pytest `FAILED `/`ERROR ` match rule is written twice, 7 iterations apart: `test_failure_lines` (iter 510) and `failing_summary_set` (iter 517) share one extractor
    winner: A1
    ship: PUSHED 6860684
  iter-517
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR 2026-11-08 pin, verb leg: when the clone suite fails, `foundry preship` re-runs it at HEAD^ in the same clone env; an identical, non-empty, untruncated failing set gives `PRESHIP: INCOMPLETE` (exit 2) naming the set and the interpreter, and anything else stays BROKEN (exit 1)
    - Candidate A2 -- `tests/conftest.py` gives every str/bytes parametrize value over 60 chars a short stable id (`<argname>-len<N>-<sha8>`), so no two test nodeids share a `TEST_FAILURE_LINE_MAX` prefix and A1's "identical failing set" compares unambiguous strings
    - Candidate A3 -- the "too deep to parse" SRC_DEEP fixture stops depending on the C stack size: grow the source until `ast.parse` really raises RecursionError (or `pytest.skip` with a reason), instead of a fixed `"1+" * 200000`
    - Candidate B1 -- OPERATOR 2026-11-08 pin (un-retired, listed first per the card): `preship` keeps the clone suite's failing tests and, on a red suite, re-runs at HEAD^ in the same clone env; an identical non-empty failing set gives `PRESHIP: INCOMPLETE` (exit 2) naming the set and the interpreter, anything else stays BROKEN (exit 1)
    - Candidate B2 -- the `live-lag` WARN stops telling the operator to "restart the dispatcher" blind: `doctor`/`status` add one `drain:` line saying whether the RUNNING brain can be drained (`drain: ARMED -- kill -USR1 <pid>`) or not (`drain: NOT ARMED -- brain launched before the drain handler; SIGUSR1 would kill it mid-shift; restart once with STOP between shifts`)
    - Candidate B3 -- `foundry stop --global --drain`: the operator verb that reads the armed pid itself, confirms it is the live brain, and sends SIGUSR1, or REFUSES (exit 1, STOP remedy printed) when the running brain was never armed
    winner: A1
    ship: PUSHED 57b79fe
  iter-516
    lenses: new-capability, hardening/DX
    - Candidate A1 -- OPERATOR 2026-11-08 pin, hotfix leg (owed by HOTFIX_NEEDED.md): change `SRC_DEEP` to `"x = " + "1+" * 200000 + "1"` in test_iter326 and test_iter423 so it fails to parse on every supported interpreter
    - Candidate A2 -- OPERATOR 2026-11-08 pin, verb leg: when the clone suite fails, `foundry preship` re-runs it at the parent in the same clone env; an identical failing set is `PRESHIP: INCOMPLETE` (exit 2) naming the set + interpreter, anything else stays BROKEN (exit 1)
    - Candidate A3 -- post-release and preship report the interpreter that ran the suite (`interpreter: /…/cpython-3.14…/python3.14`) in postrelease.md, HOTFIX_NEEDED.md and the preship report/JSON
    - Candidate B1 -- OPERATOR 2026-11-08 pin (un-retired): clear the 4 `SRC_DEEP` reds first, then `foundry preship` tells tree from machine itself (parent re-run in the same clone env; identical failing set -> `PRESHIP: INCOMPLETE` exit 2 naming set + interpreter, else BROKEN 1)
    - Candidate B2 -- pin the suite interpreter with a tracked root `.python-version` (`3.13`) so a fresh clone resolves the same cpython as the worktree's `.venv`
    - Candidate B3 -- `tests/conftest.py` gives every str/bytes parametrize value longer than 60 chars a short stable id (`<argname>-len<N>-<sha256[:8]>`), so no test nodeid can flood FAILED evidence or collide under `TEST_FAILURE_LINE_MAX`
    winner: A1
    ship: PUSHED c643f43
  iter-515
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE §3's post-release sentence makes two claims the code does not keep ("re-verifies the *pushed* commit", "never raises a false hotfix"), and no doc mentions iter 510's failing-tests list
    - Candidate A2 -- README's "Repo map" omits 9 tracked top-level paths and 5 of 7 `docs/*.md`; `evals/` (iter 227's committed gate-replay corpus) is described in NO doc at all
    - Candidate A3 -- docs/artifacts.md, README's "Catalog of products the foundry has produced", is v0.1 text: 1 of 3 tracked external teams, repolens figures from its 10th iteration
    - Candidate B1 -- `foundry stop --global --drain --reason R`: a one-shot DRAIN sentinel that makes the dispatcher exit at the next iteration boundary instead of abandoning the iteration in flight
    - Candidate B2 -- `notify_cmd` also fires when post-release raises `HOTFIX_NEEDED.md` (`FOUNDRY_HOLD_KIND=hotfix`, detail = sha + first failing test)
    - Candidate B3 -- `foundry recheck-release --config P [--json]`: re-verify the sha named in a raised `HOTFIX_NEEDED.md` on demand; clear the flag only on a genuine HEALTHY at that exact sha
    winner: B1
    ship: PUSHED 3061e71
  iter-514
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- pause the cyclic GC for the duration of `gather_test_quality`'s `TEST_TREE_CACHE` scope: `company-test-quality --json` 5.12 s -> 3.63 s CPU (-29%), byte-identical
    - Candidate A2 -- the session `live_smoke_result` fixture shares ONE `TEST_TREE_CACHE` (with GC paused) across its calls: test_iter43 b8, the slowest test in the suite, goes 4.59 s -> 2.54 s CPU (-45%), byte-identical
    - Candidate A3 -- conftest raises the gen-0 GC threshold for the test session (`gc.set_threshold(100000, 50, 100)`): AST-heavy subset user CPU 18.1-18.7 s -> 16.1-16.2 s (-11%), same pass count
    - Candidate B1 -- seven `foundry.py` docstrings still say "DORMANT / ZERO call site" about functions the running loop has called for 100-500 iterations, plus a drift test that reds when that claim lies
    - Candidate B2 -- ARCHITECTURE §3 says post-release "never raises a false hotfix", and pm.md duty 0 doesn't say what iter 510 now puts in the flag; both should state what a BROKEN actually tells the next PM
    - Candidate B3 -- ARCHITECTURE.md's events.jsonl kind list omits `resume`, which now stamps 125 live records across 6 teams; add a two-way drift test against `EVENT_KIND_RULES`
    winner: B1
    ship: PUSHED 55dbdc6
  iter-512
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `foundry preship` names the failing tests: `verify_local_clone` keeps the suite's `FAILED`/`ERROR` lines (via iter 510's `test_failure_lines`) instead of only `.ok`, and prints them above `PRESHIP: BROKEN`
    - Candidate A2 -- `status` / `status --json` name a BROKEN post-release's failing tests, read back from the last ship's `postrelease.md` (one conditional line)
    - Candidate A3 -- the `directions` decision log (and committed DIRECTIONS.md) marks a shipped row whose post-release went BROKEN: `ship: PUSHED 634ec8f (post-release BROKEN)`
    - Candidate B1 -- `capture_abort_patch` reuses `save_work_target` instead of carrying a verbatim copy of its "newest iter dir" loop
    - Candidate B2 -- `next_iteration` stops hand-parsing `iter-*` names and uses `iteration_numbers`, the last private parser of the dir-name rule
    - Candidate B3 -- the abort path's patch export collapses onto iter 162's `worktree_patch_text` seam, which also stops it silently losing the rescue on a non-UTF-8 file
    winner: B1
    ship: PUSHED 6cfe8cc
  iter-511
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- a failed fresh-clone test run with no `FAILED`/`ERROR` line keeps the last 5 non-empty lines of its output as `failures`
    - Candidate A2 -- conftest refuses to collect any callable defined in `foundry`/`dispatcher`, closing the `test_*` re-export hazard for all 6 names at once
    - Candidate A3 -- post-release clones the configured push branch (`git clone --branch <cfg.branch>`), not the remote's default branch
    - Candidate B1 -- `foundry preship` names the failing tests: `verify_local_clone` keeps the suite's `FAILED`/`ERROR` lines (via iter 510's `test_failure_lines`) instead of only `.ok`, and prints them above `PRESHIP: BROKEN`
    - Candidate B2 -- `status` / `company-status` (and `status --json`) name a BROKEN post-release's failing tests, read back from the last ship's `postrelease.md`
    - Candidate B3 -- the dispatcher's `iter NN post-release POSTRELEASE: BROKEN` log line (NIGHT_LOG.md + `events.jsonl`, kind `postrelease`) carries the failing-test count and first id
    winner: A2
    ship: PUSHED 77f59a3
  iter-510
    lenses: new-capability, hardening/DX
    - Candidate A1 -- post-release names the failing tests: `postrelease.md` and `HOTFIX_NEEDED.md` carry the pytest `FAILED`/`ERROR` lines that `verify_fresh_clone` already captures and then throws away
    - Candidate A2 -- `foundry recheck-release --config P [--json]`: re-run post-release verification for the last PUSHED sha on demand, keep the original verdict, and clear the hotfix flag only on a genuine HEALTHY
    - Candidate A3 -- `foundry iteration --config P --iter N [--json]`: a one-iteration dossier (winner, per-stage attempt count and last cause, review/tester/ship/post-release verdicts plus post-release suite_seconds/detail, preserved patches, flags raised)
    - Candidate B1 -- post-release stops raising a hotfix when the test command never reached the test runner (a `uv` resolve/network failure inside `test_cmd` is infra, not BROKEN)
    - Candidate B2 -- post-release verifies the PUSHED sha, not whatever origin's tip is by clone time (a later push to the same branch is infra, not a BROKEN)
    - Candidate B3 -- the suite's wall-clock budget assertions measure CPU time (`time.process_time`), so a loaded fresh-clone run cannot go red on contention alone
    winner: A1
    ship: PUSHED 7f063f2
  iter-509
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- README #9 and `gather_status`'s docstring say `status` shows "the last ship's POSTRELEASE verdict"; it reads the in-flight iteration's dir and prints `unknown` for the whole iteration
    - Candidate A2 -- iter 506's one-line `foundry <verb>: cannot read config P: ...` failure, and its exit 1 that collides with `status`'s ATTENTION code, are documented nowhere a reader looks
    - Candidate A3 -- docs/artifacts.md, README's "Catalog of products the foundry has produced", lists 1 of the 3 external product teams and quotes repolens figures from its 10th iteration
    - Candidate B1 -- `foundry overlay --config P --show [--json]`: the READ half of the shipped writer, listing each overlay key as tracked -> overlay -> effective, with `IGNORED (push guard)` marked
    - Candidate B2 -- `foundry iteration --config P --iter N [--json]`: a one-iteration dossier from the iter dir (winner, per-stage attempt count, review/tester/ship/post-release verdicts, preserved patches)
    - Candidate B3 -- `foundry company-unfailable-asserts --config DISPATCH [--json]`: the fleet roll-up of the 4th false-green lens (roadmap item (z), still OPEN)
    winner: A1
    ship: PUSHED 634ec8f
  iter-508
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- `find_constant_assert_tests` stops walking a test's subtree at its first real signal: 0.654 s -> 0.166 s per 305-file scan (4x), byte-identical
    - Candidate A2 -- test_iter179 b16's artifact-read scan skips any file whose text names no artifact: 1.95 s -> 0.11-0.21 s, provably the same findings
    - Candidate A3 -- test_iter186 b11 parses each tests/ file ONCE and hands the tree to both its census and the lens: 1.91 s -> 1.44 s (-25%), identical totals and findings
    - Candidate B1 -- USAGE.md and README #27/#67 still say a `config.local.json` key wins for ANY field, but since iters 504-505 an overlay cannot turn push on or retarget it
    - Candidate B2 -- README #9 and `gather_status`'s docstring say `status` shows "the last ship's POSTRELEASE verdict"; it actually reads the in-flight iteration's dir, so it says `unknown` for almost the whole shift
    - Candidate B3 -- ARCHITECTURE.md's `events.jsonl` kind list still omits iter 493's `resume` kind, plus a two-way drift test against `EVENT_KIND_RULES`
    winner: B1
    ship: PUSHED f2701f6
  iter-507
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- delete the `RESTART_NEEDED.md` flag family nothing ever raises: `dispatch_restart_line` (test-only) plus `write_restart_flag` / `clear_restart_flag` / `restart_flag_path` / `RESTART_FLAG_NAME`, and its `products/.gitignore:12` entry
    - Candidate A2 -- delete the test-only `DirectionsDigest._ship_label` staticmethod, a one-line alias for `directions_ship_label(entry, ())`
    - Candidate A3 -- retire roadmap item (x) from PLATFORM_ROADMAP.md's open index: its NEXT BITE (the render triplet on the test-quality Summary classes) shipped in iter 489 (`e3bd5b9`)
    - Candidate B1 -- `_test_function_nodes` walks only statement-bearing nodes: `company-test-quality` 7.10 s -> 4.02 s, `company-weak-tests` 3.02 s -> 2.03 s, byte-identical
    - Candidate B2 -- pause the cyclic GC for the duration of `gather_test_quality`'s `TEST_TREE_CACHE` scope: composite parse cost 2.53 s -> 1.50 s
    - Candidate B3 -- the constant-assert lens stops walking a test's subtree once it holds a real signal: `company-constant-asserts` 2.99 s -> 2.17 s, byte-identical
    winner: B1
    ship: PUSHED 684f847
  iter-506
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `company-lint-config` consults iter 504's overlay push-escalation guard, so the fleet roll-up stops saying `verdict: clean`, exit 0, over a team whose own `lint-config` exits 1
    - Candidate A2 -- the overlay unknown-key `ConfigKeyError` names the shipped repair verb, `foundry overlay --config P --unset <key>`, so every surface that prints it (dispatcher skip line, `lint-config` exit 2, `company-*` ERROR rows, status/doctor) teaches the writer instead of the hand edit
    - Candidate A3 -- the ~33 per-product verbs that load through `main()`'s bare `cfg = load_config(args.config)` (foundry.py:30374) print ONE `foundry <verb>: cannot read config P: <Exc>: <msg>` line instead of a 16-line Python traceback when the config or overlay is unreadable
    - Candidate B1 -- delete the test-only `DirectionsDigest._ship_label` staticmethod; it is by its own docstring "exactly `directions_ship_label(entry, ())`"
    - Candidate B2 -- one module-level `company_rollup_head(rollup)` for the 8-line JSON prefix that 7 `Company*.to_dict` bodies hand-copy (item (q), one subset group)
    - Candidate B3 -- `test_quality_cli`'s hand-copied print/JSON/exit body collapses onto `_thin_gather_cli(gather_test_quality, cfg, files, as_json)`
    winner: A3
    ship: PUSHED 04b1705
  iter-505
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the stage prompt and `load_config` stop honouring an overlay push escalation: the final gate is still TOLD `push_enabled=True` over a reviewed `false`
    - Candidate A2 -- `resume --config P` stops promising "the dispatcher picks this team up on its next round" while a global STOP is still in effect
    - Candidate A3 -- `rescues` stops printing a bare `verdict: no lost attempts` over a window where `losses` counts 25 lost attempts
    - Candidate B1 -- `company-lint-config` uses iter 504's overlay push-escalation guard, so the fleet view stops saying `verdict: clean` over a team whose own `lint-config` exits 1
    - Candidate B2 -- the overlay's load-time unknown-key error names the shipped repair verb, `foundry overlay --config P --unset <key>`, everywhere it surfaces (dispatcher log, `lint-config` exit 2, the `status` traceback)
    - Candidate B3 -- the tester's mandated scan (tester.md duty 1b) also runs the shipped `unfailable-asserts --files`, so `assert (x == 2, "msg")` stops scanning `verdict: clean`
    winner: A1
    ship: PUSHED b52bccf
  iter-504
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry iteration --config P --iter N [--json]`: a one-iteration dossier (picked candidate, per-stage attempt count and last-attempt cause, review/tester/ship verdicts, preserved patches)
    - Candidate A2 -- `foundry overlay --config P --show [--json]`: the READ half of the shipped writer. It lists each key `config.local.json` sets, the value it sets, the value the field would have without it (tracked or dataclass default), the overlay's `_comment`, and a per-key type verdict
    - Candidate A3 -- `foundry learnings --config P --role <stage> [--recent N] [--json]`: a seat's OWN lessons, untruncated, newest N
    - Candidate B1 -- a machine-local `config.local.json` can silently turn push ON and re-point the push target; `overlay --set` refuses that, and `lint-config` reports it as an error naming the overlay
    - Candidate B2 -- `resume --config P` stops saying "the dispatcher picks this team up on its next round" while a global STOP is still in effect
    - Candidate B3 -- `rescues` stops printing `verdict: no lost attempts` over a window where `losses` reports 25 lost attempts
    winner: B1
    ship: PUSHED f7230b2
  iter-503
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- README #9 and `StatusSummary.render`'s docstring name every line `foundry status` prints (live-lag, last ship, iter 500's `stop:`), plus a drift test derived from `render()`
    - Candidate A2 -- the unpinned stop/lift prose teaches `stop --reason` / `resume` instead of `touch` / "remove the file", and the dispatcher's global-STOP refusal names `resume --global`
    - Candidate A3 -- USAGE.md's config reference and README #27 say what a WRONG-TYPED value does: it loads silently, and only `lint-config` catches it (iter 499)
    - Candidate B1 -- `foundry overlay --config P --set KEY=VALUE | --unset KEY`: a validated WRITER for `config.local.json`, so the machine-local opt-ins stop being hand-typed JSON
    - Candidate B2 -- `foundry company-unfailable-asserts --config DISPATCH [--json]`: the fleet roll-up for the 4th false-green lens, which `company-test-quality` cannot see
    - Candidate B3 -- `foundry config --config P [--json]`: print the EFFECTIVE product config with per-field provenance (`tracked` / `overlay` / `default`) and an inline wrong-type mark
    winner: B1
    ship: PUSHED 395f4c0
  iter-502
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- RETRY iter 501's APPROVED `-n 0` patch: the suite's one nested `python -m pytest` stops spawning 12 xdist workers inside a 12-worker suite
    - Candidate A2 -- test_iter338 `test_ac_the_live_verb_runs_as_a_subprocess_with_the_documented_codes` keeps ONE subprocess for the exit-code contract and runs the other two `dormancy` calls in-process
    - Candidate A3 -- test_iter155 (the largest module in this run's slow list) builds each distinct hermetic fill fixture ONCE per module instead of once per test
    - Candidate B1 -- ARCHITECTURE.md's `events.jsonl` kind list gains iter 493's `resume` kind, plus a two-way drift test against `EVENT_KIND_RULES`
    - Candidate B2 -- the stop/lift on-ramp prose (README #59/#66 tail, CONTINUOUS.md "Stopping is a file", USAGE.md:67/86) names `stop --reason` / `resume` instead of `touch` / `rm`, leaving the sha-pinned cheat-sheet alone
    - Candidate B3 -- `directions` renders `ship: REVERTED (abort patch on disk)` instead of `unknown` when final.md is absent but `revert_repo`'s own `ABORTED_IMPLEMENTATION.patch` is in the iter dir
    winner: A1
    ship: PUSHED 0034e68
  iter-501
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- delete the never-raised `RESTART_NEEDED.md` flag family (`dispatch_restart_line` + its 4 helpers, -137 lines foundry.py)
    - Candidate A2 -- one `CompanyRollupCounts._rollup_head()` for the 8-line JSON prefix that 10 `Company*.to_dict` bodies hand-copy (item (q) subset bite, about -45 net)
    - Candidate A3 -- retire roadmap item (x) from PLATFORM_ROADMAP.md's open index: its NEXT BITE shipped in iter 489 and the bucket finds nothing left in its scope
    - Candidate B1 -- the suite's one nested `python -m pytest` (test_iter487_blackbox `test_eb1_eb2_pass_in_a_dirty_clone`) passes `-n 0`, plus a brake that every nested pytest argv carries `-n 0`
    - Candidate B2 -- the live-smoke fixture runs `company-weak-tests` human + JSON inside ONE shared `TEST_TREE_CACHE` scope, so the slowest test in the suite stops parsing the fleet's ~1150 test files twice
    - Candidate B3 -- test_iter338 `test_ac_the_live_verb_runs_as_a_subprocess_with_the_documented_codes` pays the full dormancy census 3 times in 3 subprocesses; keep ONE subprocess for the exit-code contract and run the other two in-process, where the per-process `lru_cache` makes them nearly free
    winner: B1
    ship: unknown
  iter-500
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- tester.md duty 1b also runs the shipped `unfailable-asserts --files` scan, so the tester stops reporting `verdict: clean` on `assert (x == 2, "msg")`
    - Candidate A2 -- `foundry status` reports an active STOP sentinel (scope + reason + the shipped lift verb) instead of a bare `verdict: OK` for a retired team
    - Candidate A3 -- USAGE.md's on-ramp migrates from `touch STOP` to the shipped `stop --reason` verb, so the documented action stops producing the reason-less sentinel `company-stops` cannot explain
    - Candidate B1 -- fold `CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` onto shared module-level `property(fn)` bodies plus two ClassVar strings (roadmap item (q), about -210 lines)
    - Candidate B2 -- `test_quality_cli`'s inline print/JSON/exit body collapses onto `_thin_gather_cli`, so the per-product thin-printer contract lives in one place instead of two
    - Candidate B3 -- retire roadmap item (x) from PLATFORM_ROADMAP.md: its "NEXT BITE" (the render triplet on the three test-quality Summary classes) shipped in iter 489, yet the index still lists it OPEN
    winner: A2
    ship: PUSHED 5400894
  iter-499
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `lint-config` reports a config value of the WRONG JSON TYPE as an exit-1 finding, and stops crashing on one
    - Candidate A2 -- `resume --config P` stops promising "picks this team up on its next round" while a global STOP still halts every team
    - Candidate A3 -- `events` / `company-events --kind <unknown>` say the kind is unknown and list the valid kinds
    - Candidate B1 -- the pipeline's mandated `test-quality` scan consults the 4th false-green lens (`unfailable-asserts`), so `assert (x == 2, "msg")` stops scanning `verdict: clean`
    - Candidate B2 -- `foundry status` reports the team's STOP sentinel (scope + reason) instead of `verdict: OK` for a retired team
    - Candidate B3 -- STOP on-ramps teach the shipped `stop` / `resume` verbs instead of `touch` / `rm`, and `company-stops` names the lift command per stopped team
    winner: A1
    ship: PUSHED 3eb94a9
  iter-498
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry config --config P [--json]`: print the EFFECTIVE product config with per-field provenance (`tracked` / `overlay` / `default`)
    - Candidate A2 -- `foundry iteration --config P --iter N [--json]`: a one-iteration dossier (winner, per-stage attempts and verdicts, ship action)
    - Candidate A3 -- `foundry company-unfailable-asserts --config DISPATCH [--json]`: the fleet roll-up for the 4th false-green lens
    - Candidate B1 -- a malformed `config.local.json` raises an error that NAMES the overlay file, everywhere it surfaces
    - Candidate B2 -- `events` / `company-events --kind <unknown>` say the kind is unknown and list the valid kinds
    - Candidate B3 -- `lint-config` reports a `config.local.json` key typo as an exit-1 finding that names the overlay
    winner: B1
    ship: PUSHED 235b75e
  iter-497
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE.md's `events.jsonl` kind list gains iter 493's `resume` kind and iter 494's read-time `--reclassify`, pinned by a two-way set-equality test against `EVENT_KIND_RULES`
    - Candidate A2 -- the `events` / `company-events` `--kind` help text lists the valid kinds, built from `EVENT_KIND_RULES`, and the "no events" line says when the requested kind is not a known kind
    - Candidate A3 -- the operator-flag narrative stops calling `RESTART_NEEDED.md` live: an ARCHITECTURE.md §5 inventory of the per-product flag files with each one's REAL status, pinned against the `dormancy` classifier
    - Candidate B1 -- `foundry resume --config P | --global`: the inverse of `foundry stop`. It prints the sentinel's own text (the reactivation condition), then lifts it
    - Candidate B2 -- `foundry config --config P [--json]`: print the EFFECTIVE product config with per-field provenance (`tracked` / `overlay` / `default`)
    - Candidate B3 -- `foundry company-unfailable-asserts --config DISPATCH [--json]`: the fleet roll-up for the 4th false-green lens, which is the only one of the four with no company view
    winner: B1
    ship: PUSHED f394182
  iter-496
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- postrelease reuses the same-sha `foundry preship` verdict instead of re-running the whole suite (bite 1: preship persists its verdict, plus a pure reuse decision, dormant)
    - Candidate A2 -- pause the cyclic GC for the duration of `gather_test_quality`'s existing `TEST_TREE_CACHE` scope (ONLY the GC pause; drop the def-index memo)
    - Candidate A3 -- the suite's one nested `python -m pytest` (test_iter487_blackbox `test_eb1_eb2_pass_in_a_dirty_clone`) passes `-n 0`, plus a brake that every nested pytest argv carries `-n 0`
    - Candidate B1 -- ARCHITECTURE.md's `events.jsonl` kind list is missing iter 493's `resume` kind; fix the list and add a two-way test against `EVENT_KIND_RULES`
    - Candidate B2 -- USAGE.md "Product config reference": one row per `ProductConfig` field, plus a two-way drift test against `config_field_names()`
    - Candidate B3 -- PLATFORM_ROADMAP.md's strangler epic says "Steps 2-5 are NEXT" and leaves step 4 unticked, while docs/STRANGLER_PLAN.md:92 records step 4 "DONE 2026-08-04"; tick it and add a cross-file status check
    winner: B2
    ship: PUSHED 6a1651b
  iter-495
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- fold `CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` onto shared module-level `property(fn)` / plain-fn bodies plus two `ClassVar[str]` (VERB, LABEL), each MRO staying exactly 3 (about -210 lines)
    - Candidate A2 -- one `_company_rollup_head(rollup)` helper for the 6-line JSON prefix that 8 `Company*.to_dict` bodies hand-copy (about -25 lines net, about -40 copied lines)
    - Candidate A3 -- delete `save_work_patch`, the `test-only` composition that its own successor `save_work_cli` documents it must not call (about -24 lines foundry.py)
    - Candidate B1 -- `find_assertionless_tests` builds the delegation table LAZILY, only when the first signal-less `test*` def appears (company-weak-tests ~4.6-5.6s -> ~3.1-3.2s, -30%, byte-identical)
    - Candidate B2 -- the suite's one nested `python -m pytest` (test_iter487_blackbox `test_eb1_eb2_pass_in_a_dirty_clone`) passes `-n 0`, plus a brake that any nested pytest argv carries `-n 0`
    - Candidate B3 -- scoped def-index + signal memo + paused cyclic GC inside `gather_test_quality`'s existing `TEST_TREE_CACHE` scope (company-test-quality ~8.8-10.9s -> ~4s, byte-identical)
    winner: B1
    ship: PUSHED 4998996
  iter-494
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A3 -- `events` / `company-events` re-classify `info`-stamped records at READ time, so the shipped `resume` kind finds its 7 real records
    - Candidate A2 -- doctor's `auth-loss:` line stops calling a 4-hold, 2-hour iteration "clean": count the auth resumes in the window and name the effective `auth_resume_max`
    - Candidate A1 -- `status` / `company-status` name which keys the `config.local.json` overlay sets (names only, never values)
    - Candidate B1 -- fold `CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` onto shared module-level `property(fn)` bodies plus two ClassVar strings, keeping each MRO at exactly 3 (about -210 lines)
    - Candidate B2 -- retire the superseded explicit `"dual_pm_scouts": true` from the 4 tracked product configs
    - Candidate B3 -- delete `save_work_patch`, the test-only "programmatic entry point" its own successor `save_work_cli` documents it must not call
    winner: A3
    ship: PUSHED 46313e8
  iter-493
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `lint-config` reports a `config.local.json` key typo as an exit-1 finding (naming the overlay), and stops a tracked typo hiding it
    - Candidate A2 -- a malformed `config.local.json` raises an error that NAMES the overlay file, on every `--config` verb and in the dispatcher log
    - Candidate A3 -- `directions` takes each scout's lens from the pipeline's own prompt record, so 110 of 212 seats stop rendering a wrong or missing `lenses:` label
    - Candidate B1 -- `status` (and `company-status`) report the effective `config.local.json` overlay: which keys it overrides, by NAME only
    - Candidate B2 -- the `auth resume N/M` log line gets its own event kind, so `events --kind` / `company-events` / `kind_counts` can see resumes
    - Candidate B3 -- doctor's `auth-loss:` line consults the resumes it currently calls "clean", and names the effective `auth_resume_max`
    winner: B2
    ship: PUSHED 687eae4
  iter-492
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry config --config P [--json]`: print the EFFECTIVE product config with per-field provenance (tracked / config.local.json overlay / dataclass default)
    - Candidate A2 -- `foundry auth-holds --config P [--limit N] [--json]`: per-iteration ledger of auth holds and auth resumes and how each held iteration ended
    - Candidate A3 -- `foundry resume --config P --reason R` (and `--global`): the inverse of `foundry stop` -- show the sentinel's own text, then lift it
    - Candidate B1 -- `refresh_directions_file` keeps already-committed DIRECTIONS.md blocks' `lenses:`/candidate lines verbatim (re-render only `winner:`/`ship:`, new blocks, the count line)
    - Candidate B2 -- `lint-config` reports a `config.local.json` key typo as an exit-1 finding instead of exit-2 "cannot read config", and stops masking it behind a tracked typo
    - Candidate B3 -- a malformed `config.local.json` raises an error that NAMES the overlay file (today the dispatcher silently skips the team with a bare `JSONDecodeError`)
    winner: B1
    ship: PUSHED 6a4a07a
  iter-491
    lenses: narrative-and-docs
    - Candidate A1 -- USAGE.md "Product config reference": one row per `ProductConfig` field, plus a two-way drift test against `config_field_names()`
    - Candidate A2 -- `directions_ship_label` gets the evidence ladder `winner:` got in iter 377, so the decision log stops saying `ship: unknown` for iterations whose outcome is on disk
    - Candidate A3 -- `refresh_directions_file` keeps already-committed iteration blocks' candidate lines verbatim (re-render only `winner:`/`ship:`, new blocks, and the count line)
    winner: absent (no pm.md)
    ship: unknown
  iter-490
    lenses: performance-and-throughput
    - Candidate A1 -- OPERATOR PIN: `config.local.json` overlay merged over the tracked product config in `load_config`
    - Candidate A2 -- `find_assertionless_tests` walks each tree once and computes each def's signal once (company-weak-tests 4.01s -> 3.02s, -25%, byte-identical)
    - Candidate A3 -- scoped def-index + signal memo + paused cyclic GC inside `gather_test_quality` (company-test-quality 8.09s -> 3.82s, -53%, byte-identical)
    - Candidate B1 -- OPERATOR PIN: `config.local.json` overlay merged over the tracked product config in `load_config`
    - Candidate B2 -- USAGE.md "Product config reference": one row per `ProductConfig` field, plus a two-way drift test against `config_field_names()`
    - Candidate B3 -- PLATFORM_ROADMAP.md strangler epic contradicts both STRANGLER_PLAN.md and its own NEXT-UP line; tick step 4 and add a cross-file status check
    winner: A1
    ship: PUSHED ebd8f4f
  iter-489
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- fold the 4 per-product test-scan Summary classes onto one `_TestScanSummary` base (about -275 lines)
    - Candidate A2 -- item (q) subset bite: the 4 summed properties x3 Company test-scan roll-ups become `property(fn)` (about -50 lines)
    - Candidate A3 -- retire the superseded explicit `"dual_pm_scouts": true` from the 4 tracked product configs
    - Candidate B1 -- memoize the per-tree function-node walk inside `gather_test_quality`'s existing `TEST_TREE_CACHE` scope (company-test-quality 7.65s -> 4.74s, -38%, byte-identical)
    - Candidate B2 -- the one nested `pytest` subprocess in the suite inherits `addopts = "-n auto"` and spawns 12 xdist workers to run 2 tests: pass `-n 0` and add a brake (8.54s in-suite -> ~0.3s; 6.9s CPU -> 0.23s)
    - Candidate B3 -- pause the cyclic GC for the duration of a test-scan scope (company-test-quality -10% alone, 4.74s -> 3.75s on top of B1)
    winner: A1
    ship: PUSHED e3bd5b9
  iter-488
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- OPERATOR pin: opt-in `auth_resume_max` re-runs the SAME stage after the auth hold
    - Candidate A2 -- `refresh_directions_file` keeps committed DIRECTIONS.md blocks verbatim
    - Candidate A3 -- `gather_directions` takes each scout's lens from the pipeline's own prompt record, not the scout's title
    - Candidate B1 -- OPERATOR pin: opt-in `auth_resume_max` re-runs the SAME stage after the auth hold
    - Candidate B2 -- collapse the four copy-pasted test-scan Summary classes + summarizers into one base (-~330 lines)
    - Candidate B3 -- collapse `CompanyWeakTests` / `CompanyConstantAsserts` / `CompanySkippedTests` onto one roll-up base (-~250 lines)
    winner: A1
    ship: PUSHED fab6797
  iter-487
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- OPERATOR pin (last queue item): retire the iter-469 EB5/EB6 fossils by pinning them to commit d9c40f7, and add a suite-wide guard against unscoped working-tree `git diff HEAD` assertions
    - Candidate A2 -- stop `refresh_directions_file` from re-expanding committed DIRECTIONS.md lines: keep an already-committed iteration block's candidate lines verbatim and re-render only `winner:`/`ship:` lines, new blocks and the count line
    - Candidate A3 -- `gather_reverts` reason fallback: when `ACTION: REVERTED` carries no trailing text, take the last prose paragraph above the sentinel (skipping `VERIFIED:` lines), bounded to ~160 chars
    - Candidate B1 -- OPERATOR pin (last queue item): retire or re-scope the red iter-469 EB5/EB6 fossils and add a suite-wide guard against unscoped `git diff HEAD` assertions
    - Candidate B2 -- `directions` reads each scout's lens from the pipeline's own record (the `for the '<lens>' lens` sentence `run_scout_phase` writes into `pm_scout_{a,b}.attempt1.prompt`) before falling back to the slate title
    - Candidate B3 -- `directions`/`outcomes` render `ship: ABORTED` (not `unknown`) when final.md is absent but the abort path's own `ABORTED_IMPLEMENTATION.patch` exists in the iter dir
    winner: A1
    ship: PUSHED bc08f21
  iter-486
    lenses: new-capability, hardening/DX
    - Candidate A1 -- OPERATOR pin (queue item 1): make "an un-retired OPERATOR pin is candidate 1 and the PM's pick" permanent in `roles/pm.md` 1b and `roles/pm_scout.md` 'Your assigned lens', plus a test asserting both cards name OPERATOR pins
    - Candidate A2 -- `foundry reverts` actually reports WHY: read the revert reason from the body above the sentinel, not from the bare `ACTION: REVERTED` line
    - Candidate A3 -- `foundry pins --config`: list the un-retired OPERATOR pins in a product's LEARNINGS head (read-only, `--json`, exit 1 when a queued pin is open)
    - B1 -- OPERATOR pin (queue item 1): make "an un-retired OPERATOR pin is candidate 1 of every slate and the PM's pick until it ships" permanent in roles/pm.md 1b and roles/pm_scout.md 'Your assigned lens', with a test asserting both cards name OPERATOR pins
    - B2 -- OPERATOR pin (queue item 2, NEXT): retire the two fossil iteration-local tests EB5/EB6 in tests/test_iter469_behavior.py that go red in every later iteration's worktree
    - B3 -- Brake against the fossil class: a meta-test that forbids a test from asserting on the WHOLE-tree `git diff HEAD` of the real repo
    winner: A1
    ship: PUSHED ade6c23
  iter-485
    lenses: narrative-and-docs
    - Candidate A1 -- fix `launch.sh` preflight to accept the dispatcher config
    - Candidate A2 -- make the operator-pin-priority rule permanent in `roles/pm.md` 1b and `roles/pm_scout.md`
    - Candidate A3 -- fix the strangler roadmap epic's stale "Steps 2-5 are NEXT" status
    - Candidate B1 -- fix `launch.sh` preflight to accept the dispatcher config
    - Candidate B2 -- `foundry company-reverts`: fleet-wide revert inventory roll-up
    - Candidate B3 -- `foundry company-outcomes`: fleet-wide gate-outcome roll-up
    winner: A1
    ship: PUSHED 0387c96
  iter-484
    lenses: unknown
    - Candidate A1 -- add the `awsCredentialExport` auth needle to `ATTEMPT_FAILURE_MARKERS`
    - Candidate A2 -- scope `_walk_attempt_logs` glob to kept dirs when `limit > 0`
    - Candidate A3 -- merge two `ast.walk` passes in `find_assertionless_tests` into one
    - Candidate B1 -- add the `awsCredentialExport` auth needle to `ATTEMPT_FAILURE_MARKERS`
    - Candidate B2 -- strangler roadmap epic says "Steps 2-5 are NEXT" but step 4 shipped 2026-08-04
    - Candidate B3 -- `docs/artifacts.md` catalogs 1 of 7 products and has never been updated
    winner: A1
    ship: PUSHED 96f307e
  iter-483
    lenses: unknown
    - Candidate A1 -- consolidate 30-file `_fn_names_consts` cluster into `tests/_shared.py` (-~470 lines, 5 hash-distinct variants → 1 canonical)
    - Candidate A2 -- consolidate 27-file `_module_names_consts` cluster into `tests/_shared.py` (-~375 lines, 14 hash-distinct variants → 1 canonical)
    - Candidate A3 -- collapse 11 company_*_cli docstrings onto a shared template (-~220 redundant declared lines; roadmap item (q) next bite)
    - Candidate B1 -- merge two redundant `ast.walk` passes in `find_assertionless_tests` into one (-1.1s per company-weak-tests call, -3.3s/suite)
    - Candidate B2 -- add `"test"` to `WEAK_TEST_ROOT_DIRS` (-580ms per company verb that touches graphql, -2.9s/suite)
    - Candidate B3 -- scope the `_gather_weak_test_files` whole-repo fallback to prune `node_modules`/`dist`/`.venv` directories (-580ms same case, defense-in-depth)
    winner: B2
    ship: PUSHED e28bcc3
  iter-478
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- scope `_walk_attempt_logs` glob to the kept dirs when `limit > 0`
    - Candidate A2 -- add the `awsCredentialExport` auth needle to `ATTEMPT_FAILURE_MARKERS`
    - Candidate A3 -- fold `gather_unfailable_asserts` into `gather_test_quality`'s `TEST_TREE_CACHE` scope
    - Candidate B1 -- `docs/artifacts.md` catalogs 1 of 7 products; the roster has never been updated since the repolens era
    - Candidate B2 -- README repo-map row still names `reporter.md` after iter 464 retired the reporter stage
    - Candidate B3 -- CONTINUOUS.md "Launch it" section teaches `nohup ... &` while `launch.sh` is the supported entry
    winner: A2
    ship: unknown
  iter-472
    lenses: narrative-and-docs
    - Candidate A1 -- targeted dir scan in `gather_recoverable(limit=N)` instead of full-state rglob (-206ms/PM prompt, 124x faster)
    - Candidate A2 -- retry the iter-471 `_old_population` lru_cache (-2.85s/module, 5% of suite)
    - Candidate A3 -- scope `pm_novelty_block`'s `directions` call to avoid re-parsing the full dispatcher.out log (-13ms/PM prompt)
    - Candidate B1 -- README repo-map and #48 description still name `reporter.md` / `reporter` stage after iter-464 retirement
    - Candidate B2 -- CONTINUOUS.md "Launch it" section teaches `nohup ... &` while `launch.sh` is the supported entry point
    - Candidate B3 -- USAGE.md cheat-sheet "See what shipped" row names raw `git log` while `foundry changelog` (iter 449) exists
    winner: A1
    ship: unknown
  iter-471
    lenses: unknown
    - Candidate A1 -- consolidate 30-file `_fn_names_consts` into `tests/_shared.py` (-~498 lines, 5 hash-distinct variants -> 1 canonical)
    - Candidate A2 -- consolidate 27-file `_module_names_consts` into `tests/_shared.py` (-~400 lines, 14 hash-distinct variants -> 1 canonical)
    - Candidate A3 -- retire `docs/DUAL_PM_SCOUT_SPEC.md` (40 lines): shipped feature's spec is a stale artifact with 3 path-existence assertions in 2 test files
    - Candidate B1 -- module-scope `_old_population` in test_iter132 (-2.85 s/module, 5% of suite)
    - Candidate B2 -- session-scoped `_parsed_tracked_trees` conftest fixture (-4.7 s overlap across 3 modules, 8% of suite)
    - Candidate B3 -- share the 7 hermetic-repo creations in test_iter155 via a module-scoped fixture (-1.0 s, plus 22% of that module)
    winner: B1
    ship: unknown
  iter-469
    lenses: unknown
    - Candidate A1 -- consolidate 41-file `_co_names_deep` cluster into `tests/_shared.py`
    - Candidate A2 -- USAGE.md cheat-sheet "See what shipped" row names `foundry changelog` instead of raw `git log`
    - Candidate A3 -- CONTINUOUS.md "Health checks" section teaches raw shell while `doctor`, `preflight`, and `status` exist
    - Candidate B1 -- `foundry company-reverts`: the company-wide roll-up of the per-product reverts verb
    - Candidate B2 -- USAGE.md cheat-sheet "See what shipped" row names `foundry changelog` instead of raw `git log`
    - Candidate B3 -- CONTINUOUS.md "Health checks" section teaches `pgrep`/`tail` while `doctor`, `preflight`, and `status` exist
    winner: A1
    ship: PUSHED cb40131
  iter-468
    lenses: unknown
    - Candidate A1 -- `foundry company-outcomes`: the company-wide roll-up of the per-product outcomes ledger
    - Candidate A2 -- `foundry reverts`: a per-product revert inventory with reason and retry class
    - Candidate A3 -- `foundry company-rescues`: the company-wide roll-up of the per-product rescues ledger
    - Candidate B1 -- fix the 2 unowned lines in the LEARNINGS Patterns head + dormant guard
    - Candidate B2 -- `watchdog-arm --install`: arm the resurrection cron entry from inside the framework
    - Candidate B3 -- `foundry reverts`: a per-product revert inventory with reason and retry class
    winner: A2
    ship: PUSHED 2b15ec0
  iter-467
    lenses: unknown
    - Candidate A1 -- CONTINUOUS.md "Health checks" teaches raw shell while doctor/preflight/status exist
    - Candidate A2 -- USAGE.md cheat-sheet "See what shipped" row names raw `git log` while `foundry changelog` exists
    - Candidate A3 -- ARCHITECTURE.md §2 tester vocabulary brake covers code->doc but not doc->code
    - Candidate B1 -- `foundry company-changelog`: the company-wide roll-up of the per-product changelog
    - Candidate B2 -- `foundry reverts`: a per-product revert inventory with reason and retry class
    - Candidate B3 -- `foundry company-outcomes`: the company-wide roll-up of the per-product outcomes ledger
    winner: B1
    ship: PUSHED 0dc2bf3
  iter-466
    lenses: performance-and-throughput
    - Candidate A1 -- scope _gather_weak_test_files to "test" alongside "tests" (-1.7 s/suite, -433 ms per company CLI call)
    - Candidate A2 -- session-scoped TEST_TREE_CACHE in conftest (-3.5 s/suite, 9 % wall-clock)
    - Candidate A3 -- exclude node_modules from _gather_weak_test_files walk (-1.7 s/suite, future-proof for JS/TS products)
    - Candidate B1 -- dispatcher.py docstring and README quickstart teach the bare launch recipe USAGE.md calls unsupported
    - Candidate B2 -- USAGE cheat-sheet "See what shipped" row names `git log` while `foundry changelog` does this job
    - Candidate B3 -- CONTINUOUS.md "Health checks" teaches raw shell recipes while `doctor`, `preflight`, and `status` exist
    winner: B1
    ship: PUSHED d0a34ca
  iter-465
    lenses: simplification-and-deletion
    - Candidate A1 -- consolidate 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~410 lines, 9 hash-distinct variants -> 1 canonical)
    - Candidate A2 -- consolidate the 28-file `_fn_names_consts` + 25-file `_module_names_consts` pair into `tests/_shared.py` (-~53 definition lines, 53 files -> 2 shared functions)
    - Candidate A3 -- retire completed `docs/DUAL_PM_SCOUT_SPEC.md` (40 lines): the feature shipped across iters 80-84 + 320 and its spec is now a stale artifact
    - Candidate B1 -- cache `drift_prompt_block` per `(cfg.name)` within a single `run_iteration` call, cutting 2 of 3 redundant I/O reads (-208ms/iteration, -~5s/suite)
    - Candidate B2 -- share the iter-155 hermetic-repo fixture across its 7 expensive tests via a module-scoped fixture (-~1.5s wall-clock)
    - Candidate B3 -- consolidate 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~410 lines, 9 hash-distinct variants -> 1 canonical)
    winner: B1
    ship: PUSHED 1753413
  iter-464
    lenses: unknown
    - A1 -- Wire `events --kind` into the reviewer card as a regression-check step
    - A2 -- Add `events` row to USAGE.md cheat-sheet so the operator's front door names the verb
    - A3 -- Wire `changelog` into the PM card as a prior-art check before scouting
    - Candidate B1 -- consolidate 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~410 lines, 9 hash-distinct variants -> 1 canonical)
    - Candidate B2 -- retire the periodic STATUS_REPORT branch: delete `REPORT_EVERY`, `mechanical_report`, `narrative_report`, their call sites in `run_continuous`, `roles/reporter.md`, `CHEATSHEET_DEAD_TARGETS`, and `cfg.report`
    - Candidate B3 -- consolidate the 25-file `_module_names_consts` + 29-file `_fn_names_consts` pair into `tests/_shared.py` (-~53 definition lines, 54 files -> 2 shared functions)
    winner: B2
    ship: PUSHED 4ba941f
  iter-460
    lenses: performance-and-throughput
    - Candidate A1 -- share the 8 `live_smoke_on_real_dispatch_config` tests via a session-scoped conftest fixture (-27 s of the 56 s suite, 48%)
    - Candidate A2 -- consolidate 41 `_co_names_deep` copies into `tests/_shared.py` (-411 lines, 9 hash-distinct variants -> 1 canonical)
    - Candidate A3 -- consolidate the 25-file `_module_names_consts` + 28-file `_fn_names_consts` pair into `tests/_shared.py` (-840 lines, 7 variants -> 2 canonical)
    - Candidate B1 -- CONTINUOUS.md "Health checks" section teaches `pgrep` and `tail` while `doctor`, `preflight`, and `launch.sh` exist
    - Candidate B2 -- ARCHITECTURE.md §2 reporter row output column says `STATUS_REPORT` while no product has ever produced that file
    - Candidate B3 -- USAGE.md cheat-sheet "See what shipped" row names `git log` while `foundry changelog` (iter 449) does this job
    winner: A1
    ship: PUSHED 519cfeb
  iter-458
    lenses: unknown
    - Candidate A1 -- USAGE cheat-sheet "See what shipped" row names `git log` while `foundry changelog` (iter 449) does this job
    - Candidate A2 -- `company-changelog` CLI: the iter-449 per-product changelog lacks its company-wide roll-up
    - Candidate A3 -- dispatcher.py docstring and README.md teach the unsupported bare launch recipe
    - Candidate B1 -- consolidate the 41-file `_co_names_deep` + `_module_deep_names` cluster into `tests/_shared.py` (-~508 duplicated lines)
    - Candidate B2 -- consolidate the 41-file `_snapshot_tree` cluster into `tests/_shared.py` (-~425 duplicated lines)
    - Candidate B3 -- delete the dispatcher.py docstring's unsupported bare launch recipe and align README.md line 181
    winner: B2
    ship: PUSHED a149401
  iter-457
    lenses: unknown
    - Candidate A1 -- roadmap STATUS paragraph currency: update "current through 323" to "current through 450" and add a dormant `roadmap_status_currency_gaps` guard
    - Candidate A2 -- fix the 2 unowned lines in the LEARNINGS Patterns head and add a dormant `learnings_head_unowned_gaps` guard
    - Candidate A3 -- `_notify_human_hold` logs stderr/stdout detail on non-zero exit
    - Candidate B1 -- USAGE cheat-sheet "See what shipped" row names the raw `git log` recipe while `foundry changelog` (iter 449) does this job better
    - Candidate B2 -- `company-changelog` CLI: the iter-449 per-product changelog lacks its company-wide roll-up
    - Candidate B3 -- `_notify_human_hold` includes stderr/stdout detail in the non-zero exit log line
    winner: A1
    ship: PUSHED 9ad290b
  iter-450
    lenses: new-capability)
    - Candidate A1 -- `foundry reverts --config CFG [--limit N] [--json]`: a revert inventory with reason and retry class
    - Candidate A2 -- `notify_cmd`: a product-config hook fired on human-required holds
    - Candidate A3 -- `foundry company-changelog --config <dispatch> [--limit N] [--json]`: the company-wide changelog roll-up
    - Candidate B1 -- consolidate the 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~400 lines, 41 duplicate definitions -> 1 shared helper)
    - Candidate B2 -- share the 8 `live_smoke_on_real_dispatch_config` tests via a session-scoped fixture (-14.55 s of the 38.41 s suite, 38%)
    - Candidate B3 -- fix the 2 unowned lines in the LEARNINGS `## Patterns` head + dormant `learnings_head_unowned_gaps` guard
    winner: A2
    ship: PUSHED 69b228f
  iter-449
    lenses: new-capability
    - Candidate A1 -- ARCHITECTURE.md §2 reporter row output column names STATUS_REPORT.md, a file 0 of 18 products have ever produced
    - Candidate A2 -- roadmap STATUS paragraph says "current through 323" while the Done ledger is at iter 448 — 125 iterations stale
    - Candidate A3 -- dispatcher.py docstring and README.md both teach the bare `dispatcher.py` launch recipe that USAGE.md calls unsupported
    - Candidate B1 -- `foundry changelog --config CFG [--limit N] [--json]`: per-product release notes from conventional ship commits
    - Candidate B2 -- `notify_cmd`: a product-config hook fired on human-required holds
    - Candidate B3 -- `foundry reverts --config CFG [--limit N] [--json]`: a revert inventory with reason and retry class
    winner: B1
    ship: PUSHED e2d6389
  iter-448
    lenses: unknown
    - Candidate A1 -- `_guard_nodes` result cached per `tests_dir`: cut 10 redundant 267-file AST parses in test_iter132 + test_control_path_freeze_scope (-9.4 s of 41 s suite, 23%)
    - Candidate A2 -- the 8 `live_smoke_on_real_dispatch_config` tests invoke `foundry.main` for the same fleet roll-up verbs redundantly: share the invocations via a session-scoped fixture (-15 s of 41 s suite, 37%)
    - Candidate A3 -- `test_iter132`'s 5 live-population tests re-derive the freeze-guard census via `scope.freeze_guards()`: inject a module-scoped fixture to compute once (-4.2 s of the module's 10.7 s, or -4.2 s of the 41 s suite)
    - Candidate B1 -- README quickstart step #3 teaches the unsupported dispatcher launch recipe while USAGE.md explicitly warns against it
    - Candidate B2 -- roadmap STATUS paragraph says "current through 323" while the Done ledger is at 447 — 124 iterations stale
    - Candidate B3 -- ARCHITECTURE.md §2 reporter row's output column names STATUS_REPORT, a file 0 of 18 products have ever produced
    winner: A1
    ship: PUSHED f5e4300
  iter-447
    lenses: unknown
    - Candidate A1 -- consolidate the 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~400 lines)
    - Candidate A2 -- archive the CLOSED Item 23 body from the roadmap index (-2,898 chars, +5.3% headroom)
    - Candidate A3 -- retire the periodic STATUS_REPORT branch: `REPORT_EVERY`, `mechanical_report`, `narrative_report`, `cfg.report`, `roles/reporter.md`
    - Candidate B1 -- preship's fresh-clone test suite is 39 s of the final gate's 661 s median; skip when the tester already proved the identical tree
    - Candidate B2 -- the four `live_smoke_on_real_dispatch_config` tests spawn 8 subprocesses; share one invocation per verb across the module
    - Candidate B3 -- `test_iter132` re-walks the 267-file test census three times; compute it once per module with a module-scoped fixture
    winner: A2
    ship: PUSHED b4b1d40
  iter-446
    lenses: unknown
    - Candidate A1 -- USAGE.md cheat-sheet gains a `doctor` row so the operator's first diagnostic tool has a discoverable on-ramp
    - Candidate A2 -- ARCHITECTURE.md §2 reporter row's output column names STATUS_REPORT, a file 0 of 18 products have ever produced; replace it with the actual artifact name
    - Candidate A3 -- `watchdog-arm` is dormant: wire it into `doctor` as its seventh drift line so the resilience path has its first human-facing consumer
    - Candidate B1 -- consolidate the 41-file `_co_names_deep` cluster into `tests/_shared.py` (-~370 lines)
    - Candidate B2 -- archive the CLOSED Item 23 body from the roadmap index (-~2,900 chars)
    - Candidate B3 -- retire the periodic STATUS_REPORT branch: `REPORT_EVERY`, `mechanical_report`, `narrative_report`, `cfg.report`, `roles/reporter.md`
    winner: A3
    ship: PUSHED 365fd4a
  iter-434
    lenses: unknown
    - Candidate A1 -- `launch.sh` gates on `preflight` instead of bare `single-brain`
    - Candidate A2 -- ARCHITECTURE.md §2 reporter row names STATUS_REPORT, a file 0 of 18 products have ever produced
    - Candidate A3 -- USAGE.md cheat-sheet names 8 of 61 verbs; add a `doctor` row so the operator's first diagnostic tool has an on-ramp
    - Candidate B1 -- consolidate the 40-file `_co_names_deep(fn)` cluster into `tests/_shared.py` (-~360 lines)
    - Candidate B2 -- retire the periodic STATUS_REPORT branch: `REPORT_EVERY`, `mechanical_report`, `narrative_report`, `cfg.report`, `roles/reporter.md`
    - Candidate B3 -- retire the `CHEATSHEET_DEAD_TARGETS` constant and its guard infrastructure now that its sole consumer is gone
    winner: A1
    ship: PUSHED 5664ca9
  iter-433
    lenses: unknown
    - Candidate A1 -- fix the 2 unowned lines in the LEARNINGS `## Patterns` head so doctor reads `learnings-head: OK` with 0 unowned
    - Candidate A2 -- update the roadmap STATUS paragraph from "current through 323" to "current through 432" and add a dormant `roadmap_status_currency` guard
    - Candidate A3 -- archive the CLOSED Item 23 body (2,898 chars) from the roadmap index to reclaim headroom before the 54,000-char hard wall
    - Candidate B1 -- `launch.sh` gates on `preflight` instead of bare `single-brain`
    - Candidate B2 -- `watchdog-arm --json`: close the last `--json` gap among read-only verdict verbs
    - Candidate B3 -- `foundry status` shows "since the last ship": elapsed iterations and time since the most recent PUSHED outcome
    winner: B3
    ship: PUSHED 30c70e8
  iter-432
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `notify_cmd`: a product-config hook fired on human-required holds so the 30-min auth sleep reaches a human
    - Candidate A2 -- `foundry changelog --config CFG [--limit N] [--json]`: render per-product release notes from ship commits
    - Candidate A3 -- `foundry reverts --config CFG [--limit N] [--json]`: inventory of every REVERTED iteration with the gate's named reason and a retry class
    - Candidate B1 -- fix the 2 unowned lines in the LEARNINGS `## Patterns` head and add a dormant `learnings_head_unowned_gaps` guard so they cannot reappear
    - Candidate B2 -- archive the CLOSED Item 23 body (2,898 chars) from the roadmap index to reclaim 53% of the headroom before the 54,000-char hard wall
    - Candidate B3 -- update the roadmap STATUS paragraph from "current through 323" to "current through 431" and add a dormant `roadmap_status_currency` guard that fails when the gap exceeds 10 iterations
    winner: B2
    ship: PUSHED 5da31b1
  iter-431
    lenses: unknown
    - Candidate A1 -- roadmap STATUS paragraph says "current through 323" while the Done ledger is at 430
    - Candidate A2 -- dispatcher.py docstring teaches the launch recipe USAGE.md calls unsupported
    - Candidate A3 -- ARCHITECTURE.md §2 reporter row output column names STATUS_REPORT, a file 0 of 18 products have ever produced
    - Candidate B1 -- `notify_cmd`: a product-config hook that fires on human-required holds so the 30-min auth sleep reaches a human
    - Candidate B2 -- `foundry changelog --config CFG [--limit N] [--json]`: render per-product release notes from conventional ship commits
    - Candidate B3 -- `foundry reverts --config CFG [--limit N] [--json]`: an inventory of every REVERTED iteration with the gate's named reason and a retry class
    winner: A1
    ship: PUSHED 123629d
  iter-430
    lenses: unknown
    - Candidate A1 — `_guard_nodes` result cached per `tests_dir`: cut 11 redundant 260-file AST parses (~10s of 63.6s suite)
    - Candidate A2 — per-file AST parse cache inside `_gather_test_scan`: parse each product's test files ONCE across all 8 `company-*` fleet roll-ups (~43s call time → ~14s)
    - Candidate A3 — `_delegated_signal_names` memoized per AST node id: halve the per-file walk cost inside `find_assertionless_tests` (~5.6s of 12.6s per fleet roll-up)
    - Candidate B1 -- ARCHITECTURE.md line 71's "8 rounds are still recoverable" is a present-tense figure frozen at iter 194, 229 iterations stale, in a word that now means something else
    - Candidate B2 -- dispatcher.py lines 26-27 teach the launch recipe USAGE.md calls unsupported, with no mention of launch.sh
    - Candidate B3 -- roadmap STATUS paragraph says "current through 323" with 100 iterations shipped since; the test floor is 124
    winner: B1
    ship: PUSHED cfcedd6
  iter-429
    lenses: unknown
    - Candidate A1 -- consolidate the 38-file `_co_names_deep` dominant cluster into `tests/_shared.py` (-~340 lines)
    - Candidate A2 -- retire the two SPENT OPERATOR head bullets (08-15 VERIFIED: ledger, 08-14 staged-empty-blob) VERBATIM into the LEARNINGS archive section (-1,563 chars from every stage prompt)
    - Candidate A3 -- archive the CLOSED Item 23 body (dead-stdout, 2,898 chars) from the roadmap index to free ledger-row runway
    - Candidate B1 -- `_delegated_signal_names` memoized per AST node id: halve the per-file walk cost inside `find_assertionless_tests` (5.6s of 12.6s per fleet roll-up)
    - Candidate B2 -- `freeze_guards()` result cached per `tests_dir` via module-level memo: cut test_iter132's 5 redundant 260-file parses (5.0s of 10.6s)
    - Candidate B3 -- single-pass AST walk inside `find_assertionless_tests`: extract test nodes AND delegation names in ONE `ast.walk` instead of two (9.9s of 12.6s per fleet roll-up)
    winner: A1
    ship: REVERTED
  iter-428
    lenses: integration-and-adoption
    - Candidate A1 -- `directions --undecided`: list the scouted-but-never-triaged iterations, and make their candidates part of the next PM lead's pool
    - Candidate A2 -- `foundry status` learns "since the last ship": one line from the shipped `outcomes` reader so the operator's status surface stops saying `verdict: OK` about a loop that has shipped nothing in 4 iterations and died at the first stage 3 times
    - Candidate A3 -- `watchdog-arm --json`: close the last `--json` gap among the read-only verdict verbs (census complete this run: 1 of 58)
    winner: absent (no pm.md)
    ship: unknown
  iter-427
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- empty the transient half of the `other` bucket: classify `database is locked` and `[provider] stopped sending data`, 23 measured failures that all healed on the next attempt yet slept on the 10/20 ladder (216 min idle vs 24)
    - Candidate A2 -- `permission` failure kind: one attempt, then a STOP-aware hold whose log line names the only fix, instead of 70 min of ladder per stage on a process that can never spawn again
    - Candidate A3 -- `launch.sh --foreground`: the supported launcher keeps its single-brain gate and log plumbing but `exec`s the dispatcher in the caller instead of double-fork + `setsid`, formalising the workaround that is running iter 427 right now
    - Candidate B1 -- `foundry stop` reports what it is waiting on: append the `inflight` line for the stopped team, so the operator who writes the STOP sentinel learns which stage is mid-flight and how long until the sentinel can be honoured
    - Candidate B2 -- `launch.sh` gates on `preflight` (GO/NO-GO/CAUTION) instead of bare `single-brain`, now that the launcher is on the table (Scout A's A3 proposes a `--foreground` path this iteration)
    - Candidate B3 -- put `directions --topic TERM` in the scout card's DIRECTIONS section (smallest bite: one command line + one sentence), because the `--limit 12` window hid every prior loss of two topics I nearly re-proposed this run
    winner: absent (no pm.md)
    ship: unknown
  iter-426
    lenses: new-capability
    - Candidate A1 -- `permission` failure kind: one attempt, one hold, and a log line that names the ONLY fix (relaunch from a live ACT turn)
    - Candidate A2 -- `notify_cmd`: a product-config hook fired from the human-only holds, so a 30-minute "a human must act" sleep reaches a human
    - Candidate A3 -- launch-dead self-STOP: when the failure is `permission`, write the product STOP file with the reason instead of holding, so the loop halts in one spawn and `foundry status` says why
    winner: absent (no pm.md)
    ship: unknown
  iter-425
    lenses: narrative-and-docs
    - Candidate A1 -- ARCHITECTURE.md's final-gate paragraph still reports the present-tense figure frozen at iter 194 ("8 rounds are still recoverable from the attempt logs on disk"), 231 iterations later; lost at iter 419 only because A1 (the VERIFIED: ledger card) outranked it, and that winner has now shipped
    - Candidate A2 -- a role card states a constant the code no longer matches: `roles/pm_scout.md` quotes the dormancy classifier at "~2s" after iter 423 changed its cost profile, and the "~600s per-stage cap" / "pool of six" lenses lines are unpinned against `foundry.py`
    - Candidate A3 -- the iter-424 death ("Cannot spawn Act sub-agent: parent permission ceiling is Auto") left NO record anywhere a future reader looks: no slate, no DIRECTIONS row, no roadmap line, and the failure string is absent from ARCHITECTURE.md's Resilience section
    winner: absent (no pm.md)
    ship: unknown
  iter-423
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- first bite of the `_co_names_deep` consolidation: add `co_names_deep` to `tests/_shared.py` and delete the 14-file identical cluster (-~140 lines), the "smaller bite next iteration" the iter-417 PM triage explicitly licensed
    - Candidate A2 -- retire the two LEARNINGS.md head OPERATOR bullets whose mandate now lives in `roles/final.md` (08-15 `VERIFIED:` ledger, 08-14 staged-empty-blob) VERBATIM into the existing archive section: -1,566 B from every stage prompt (~8.8% of this stage's 17,714 B prompt)
    - Candidate A3 -- retire the periodic STATUS_REPORT branch inside `run_continuous` (`REPORT_EVERY`, `narrative_report`, `mechanical_report`, `cfg.report`, `roles/reporter.md`): the artifact no product has ever produced, now that iter 422 A1 removed its last operator on-ramp
    - Candidate B1 -- `dormancy` re-parses 7.7 MB of source PER SYMBOL; parse once, build reference sets once, answer 547 symbols in ~1 s instead of 129 s
    - Candidate B2 -- the four `live_smoke_on_real_dispatch_config` tests are 35.0 s of the suite's 49.4 s call time; run the fleet roll-up ONCE per session and share the document
    - Candidate B3 -- `test_iter132` re-walks the live test population three times (9.70 + 4.36 + 4.27 s); compute the census once per module
    winner: B1
    ship: PUSHED 94ffd3d
  iter-422
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- USAGE.md's "See a team's status" row sends the operator to `STATUS_REPORT.md`, a file the supported launch path never writes (0 of 18 products have one); migrate the on-ramp to the live `status` verb and pin that the row names a shipped verb
    - Candidate A2 -- `launch.sh` consumes only `single-brain`; wire it to `preflight`, the composite launch verdict the README already addresses to the "launch-wrapper", so a launch on battery, with a bogus `FOUNDRY_AGENT_BIN`, missing `uv` or a dead remote is refused before it detaches
    - Candidate A3 -- give `tests/_shared.py` its first card mention: one sentence in `roles/tester.md`'s test-writing duty names the module and its two helpers, now that iter 421 put tester.md on the iter-244 allow-list (so the edit costs zero shipped-test amendments)
    - Candidate B1 -- Collapse the `*_claim_gaps` prose-guard family onto one generic helper
    - Candidate B2 -- Retire the never-produced STATUS_REPORT path (`run_continuous` / `narrative_report` / `mechanical_report` / `REPORT_EVERY`)
    - Candidate B3 -- Retire `foundry preship` in favour of the shipped `ledger-key` + `staged-check` verbs
    winner: A1
    ship: PUSHED d0a5bea
  iter-421
    lenses: hardening/DX
    - Candidate A1 -- `doctor live-lag` reports reachable-symbol lag, not commit count
    - Candidate A2 -- pm_scout_b at a 600.0s median: pre-compute the scout brief as a verb
    - Candidate A3 -- pin that `EXPECTED_VERBS` and every sorted-position literal are actually sorted
    - Candidate B1 -- move the `test-quality` consumer to a seat that can run it: the reviewer's scan is SKIPPED in 25 of 27 reviews because the tester has not written the file yet
    - Candidate B2 -- give `tests/_shared.py` an on-ramp: no role card names it, 3 of 250 test modules import it, and iter 420 copied three idioms verbatim from iter 415 instead
    - Candidate B3 -- put `directions --topic TERM` in the scout card: this stage's `--limit 12` window (iters 410-421) hid 5 reporter losses and 11 preflight slates, and `--topic` killed both in one call each
    winner: B1
    ship: PUSHED 348864f
  iter-420
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `live-lag` learns which lagging iterations the running brain can REACH: measured today, 2 of the 9 "NOT LIVE" iterations change a control-path symbol; 7 are inert to the brain
    - Candidate A2 -- `foundry changelog --config CFG [--limit N] [--json]`: render release notes for the PRODUCT from its ship-tagged conventional commits -- 654 ship commits across 5 products, 100% typed, zero rendered changelogs
    - Candidate A3 -- `notify_cmd`: a product-config hook fired by BARE-name seam from exactly ONE event, the iter-411 auth hold, so the 30-minute sleep that says "re-authenticate to resume" reaches a human instead of a log file
    - Candidate B1 -- `foundry ledger-key [--check FILE] [--json]`: pin ONE recipe for the `VERIFIED:` key the final gate has hand-rolled in FIVE formats across nine gates, and refuse the empty-input hash unless the tree is provably clean
    - Candidate B2 -- `foundry roadmap-brake --config CFG --iter N`: run the in-process HEAD-vs-worktree flip of `roadmap_ledger_gaps` that the OPERATOR 2026-08-24 directive prescribes and every gate since re-types in a Python heredoc
    - Candidate B3 -- `tests/_shared.py::without(text, marker)`: a shared single-deletion mutation helper that asserts `text.count(marker) == 1` before deleting, then migrate the unguarded call sites
    winner: B1
    ship: PUSHED a2260e4
  iter-419
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the final gate's `VERIFIED:` ledger (11-14 lines per gate, live at iters 415/417/418) is taught by NO role card: `rg -c 'VERIFIED:' roles/final.md` = 0, and its two-segment key rule lives only at LEARNINGS line 3499
    - Candidate A2 -- ARCHITECTURE.md's final-gate paragraph reports a present-tense figure frozen at iter 194: "8 rounds are still recoverable from the attempt logs on disk" (line 71), 225 iterations later, in the vocabulary of a verb (`recoverable`, iter 215) that measures something else
    - Candidate A3 -- `dispatcher.py` docstring teaches the unsupported launch command while USAGE.md says `./launch.sh` is the supported way in because only `launch.sh` gates on `single-brain`
    - Candidate B1 -- `foundry relaunch --when-idle`: perform the restart the `live-lag` WARN has asked a human to do for 8 shipped iterations, gated on `inflight` reporting no stage running
    - Candidate B2 -- `foundry reverts`: an inventory of every REVERTED iteration with the gate's named reason and a retry class (environmental vs review defect)
    - Candidate B3 -- per-stage cap override in the product config (`stage_caps`), additive-dormant, so a seat that sits AT the 600 s median (pm_scout_b today, 0.0 s headroom) can be given a measured budget instead of passing by luck
    winner: A1
    ship: PUSHED 10ad7f7
  iter-418
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- the suite's top-4 slow tests are still the four `live_smoke_on_real_dispatch_config` subprocess pairs (31.9 s CPU per run) and the SUBPROCESS they spawn, the fleet `company-weak-tests` roll-up, is the thing to make cheap, not the tests
    - Candidate A2 -- test_iter132's five "live population" freeze-guard tests re-derive the same census five times (22.9 s CPU: 9.64 + 4.17 + 4.16 + 2.62 + 2.28 s); compute it once per module
    - Candidate A3 -- the suite's wall floor is collection, not tests: 12 xdist workers each collect ~10.8k tests from 256 modules before the first test runs; measure and cut the per-worker collection cost
    - Candidate B1 -- ARCHITECTURE.md still declares the dual-scout pre-stage "OPT-IN" with a "default-off path", and README's pipeline diagram says "scouts = opt-in", 98 iterations after iter 320 flipped `dual_pm_scouts` to default TRUE; no test pins either wording and no guard ties the docs' claim to the default
    - Candidate B2 -- the roadmap index's `STATUS (iter 323)` paragraph says the ledger is "current through 323" with 38 iterations shipped since, and names no post-323 jump while three (327-333, 340-359, 383-410 = 55 numbers) are named in neither index nor archive; the two tests that read the line pin `>= 185` / `>= 202` under a comment claiming "every later iteration advances this line", so the guard is green on a 94-iteration-stale sentence
    - Candidate B3 -- (being measured: a role card or doc that states a figure the code no longer matches)
    winner: B1
    ship: PUSHED fa350ae
  iter-417
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- delete the dead `auth` retry ladder entry (`KIND_RETRY_LADDERS["auth"]`, its 31-line pins-only comment, the "rendered but never walked" prose) -- MEASURED: 30 red pins across 6 shipped test modules
    - Candidate A2 -- move the 33 AST-identical `_co_names_deep` copies (10 lines each, 41 test files) into ONE `tests/_shared.py` and delete the copies: -320 lines, first bite of a plan two PMs already licensed
    - Candidate A3 -- retire the superseded `(g)` clauses and the three "Moved to the archive by iter 208/209" stub sections from the LIVE roadmap index
    - Candidate B1 -- replace the quadratic `ast.get_source_segment` loops in the suite's three slowest in-process tests with one line-cached slicer: 7.84 s -> 0.0009 s, byte-identical
    - Candidate B2 -- run the FLEET roll-up subprocess once per module, not twice per `live_smoke_on_real_dispatch_config` test: 32.1 s CPU per suite run in four tests
    - Candidate B3 -- make the final gate skip its LOCAL full-suite run when the tester already passed the identical tree: a `suite-key` (HEAD sha + sha256 of `git diff HEAD` + untracked) recorded in tester.md and re-checked at the gate
    winner: B1
    ship: PUSHED 7885191
  iter-416
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `staged-check` shipped one commit ago with zero consumers: the final-gate card still teaches the manual `git ls-files -s` + `git show :path` pair, so the verb built for the gate is not on the gate's checklist
    - Candidate A2 -- the `live-lag` WARN (5 shipped iterations not live today) tells the operator to "restart the dispatcher" but names no verb; `doctor` should print the exact relaunch command the repo already ships
    - Candidate A3 -- the scout card's DIRECTIONS step reaches 12 of ~236 scouted iterations while `directions --topic TERM` (iter 414) has zero role-card consumers; add the `--topic` step to `roles/pm_scout.md` so the drop-repeats rule reads the whole record
    - Candidate B1 -- delete the dead `auth` retry ladder: `KIND_RETRY_LADDERS["auth"]`, its 31-line "retained only for the pins" comment, and the "rendered but never walked" sentence in both invariant docs
    - Candidate B2 -- retire the SPENT `OPERATOR 2026-08-30 RETRY iter 205` head bullet (784 of the head's 8,241 chars, 4.4% of every stage prompt) VERBATIM into the archive section iter 381 created
    - Candidate B3 -- fold the two verbatim markdown list-item scopers inside `cooldown_claim_scope_gaps` (iter 322) and `auth_hold_claim_gaps` (iter 412) onto one private helper
    winner: B3
    ship: PUSHED 3ed6e66
  iter-415
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `foundry staged-check`: a shipped check for the staged-empty-blob trap (after `git add -A`, no path may hold blob e69de29 while its worktree file is non-empty)
    - Candidate A2 -- `readme_flag_gaps`: the README usage-line brake learns FLAGS, not just verbs (measured today: 170 flags across 59 verbs, 0 gaps -- ships green as a regression fence)
    - Candidate A3 -- `foundry lead`: the write-early margin per seat (seconds between the required output's last write and the stage's end), the number `stage-budget` cannot produce and that separates "passed by design" from "passed by luck"
    - Candidate B1 -- `directions --topic TERM` shipped at iter 414 with zero consumers: the scout card still teaches `--limit 12` as the only way to check whether a topic already lost, so the drop-repeats rule reads 12 of 235 iterations
    - Candidate B2 -- the `live-lag` doctor line says "restart the dispatcher to activate" every iteration (4 shipped, not live today) but names no command; the on-ramp from a shipped iteration to a live brain is still a human reading prose
    - Candidate B3 -- read-only verdict verbs without a `--json` door: the framework's scriptable surface has holes (iter-380 A3 named `watchdog-arm`; census pending)
    winner: A1
    ship: PUSHED 2b4d0ca
  iter-414
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry outages`, re-proposed in the SMALL shape: per-outage windows from `dispatcher.out` backoff lines (span, attempts, hours asleep, dead iterations per product)
    - Candidate A2 -- `foundry directive`: a stamped OPERATOR bullet into the `## Patterns` head, refused when it would cross the prompt wall
    - Candidate A3 -- `directions --topic TERM`: search the WHOLE decision record for a topic (every slate, winner, and archive bullet naming it), unbounded by `--limit`
    - Candidate B1 -- the PM lead stage sits AT the 600 s cap (600.0 s median, 0.0 s headroom per stage-budget) and its role card has no write-early checkpoint contract, so every triage passes only by luck
    - Candidate B2 -- the staged-blob trap (`git add -N` leaves e69de29 as the staged content of a 900-line worktree file) has bitten three iterations and still has no shipped check, only a learnings bullet
    - Candidate B3 -- the state-dir reader is spelling-sensitive (`gather_directions` returned 0 entries for `iter-7`, `[(7,'B1')]` for `iter-07`), so any product whose dispatcher wrote unpadded dirs is silently invisible to `directions`
    winner: A3
    ship: PUSHED c7a1232
  iter-413
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the tracked decision log misrecords the winner of 4 iterations (132, 238, 381, 411) because `parse_triage_winner` reads the FIRST candidate id after `## Triage`, not the one the PM labelled `PICK:` -- and 2 of the last 3 labelled `_platform` bodies are among them
    - Candidate A2 -- iter 411 deleted the `--dual-pm-scouts` flag, but the operator docs and role cards may still teach it as the way to turn the two-scout phase on
    - Candidate A3 -- a role card states a constant (cap, pool size, attempt count) that the code no longer matches
    - Candidate B1 -- `foundry outages`: turn `dispatcher.out`'s `backing off ... (failure kind: K)` lines into per-outage windows (span, attempts, hours asleep, dead iterations minted per product)
    - Candidate B2 -- `foundry wake`: end the current auth hold (or any backoff sleep) the moment the human has paid the remedy, instead of waiting out the rest of the 30 minutes
    - Candidate B3 -- `foundry jumps`: a ledger-jump detector that lists every run of >= 5 missing `(foundry iter N)` tags and whether the roadmap index or archive names its `lo-hi` range
    winner: A1
    ship: PUSHED 8ad712f
  iter-412
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- the suite's #1 and #3 slowest tests are a quadratic trap foundry.py itself already documents and avoids: `ast.get_source_segment` re-splits the 1.49 MB source on EVERY call, and three test modules loop it over 793 top-level nodes
    - Candidate A2 -- four `live_smoke_on_real_dispatch_config` tests spawn a FLEET roll-up subprocess twice each (human + `--json`), 8 subprocesses = ~34 s of CPU per suite run, and they tax ONLY the operator machine where every gated stage runs
    - Candidate A3 -- a per-test duration ceiling brake so the suite's tail cannot regrow: `timing` only warns at 120 s for the WHOLE suite, and the suite grew 7.03 s -> 55.62 s with no per-test brake
    - Candidate B1 -- the inviolable Resilience invariant still promises 4 `auth` attempts on a 1-2-4 min ladder that `run_stage` stopped walking at iter 411, and the drift guard that exists to catch exactly this is green
    - Candidate B2 -- the roadmap's open-items block says (g) is STILL OPEN, CLOSED, and STILL OPEN again within six lines, and neither shipped roadmap oracle can see it
    - Candidate B3 -- the ledger jumps 326->334, 339->360 and 382->411 (55 iteration numbers) have no record anywhere a ledger reader looks, while the roadmap explains the 244->320 jump in a full paragraph
    winner: B1
    ship: PUSHED e4ae5f7
  iter-411
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- retire the superseded `--dual-pm-scouts` opt-in flag now that dual scouts are the default
    - Candidate A2 -- delete ~1,500 lines of AST-identical test helpers: 4 functions copied verbatim into 25-41 test files each move to ONE shared `tests/` module
    - Candidate A3 -- collapse the remaining near-duplicate walker/roll-up pair left after iter 380's `_walk_attempt_logs` fold
    - Candidate B1 -- One `auth` attempt, then hold: stop retrying and re-minting iterations on an expired session
    - Candidate B2 -- Mid-stage MANDATORY re-checkpoint at minute 5 for scouts: the cap kills the slate 62% of the time
    - Candidate B3 -- Retire the spent one-shot OPERATOR directives from the digest head (8,243 chars paid 7x per iteration)
    winner: B1
    ship: PUSHED 9d69d63
  iter-383
    lenses: narrative-and-docs
    - Candidate A1 -- the iter-382 ledger records a mechanism that never shipped
    - Candidate A2 -- the invariant documents still teach the dual-scout phase as OPT-IN
    - Candidate A3 -- README's verb census is stale and the shipped census rule cannot see README's phrasing
    winner: absent (no pm.md)
    ship: unknown
  iter-382
    lenses: performance-and-throughput, narrative-and-docs
    empty: scout a, scout b -- file present, 0 candidate headings
    winner: B3
    ship: PUSHED 553b544
  iter-381
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- (placeholder, being measured)
    - Candidate B1 -- run the two PM scouts concurrently: 30% of the critical path is a phase whose halves are independent, and serializing them costs ~570s per iteration
    - Candidate B2 -- retire 1,886 chars of dead instruction from the Patterns head: a headless orphan that re-argues a DE-LISTED item, plus two "text was moved" bookkeeping bullets, paid in every one of ~7.5 stage prompts per iteration
    - Candidate B3 -- make the cap-killed scout stop losing its work: a mid-stage MANDATORY re-checkpoint at minute 5 in `roles/pm_scout.md`, plus `directions` reporting the stub rate it already computes as a per-seat number
    stubs: 1 of 4 candidate line(s) are write-early placeholders, not measured candidates
    winner: B2
    ship: PUSHED 77d742c
  iter-380
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the reviewer's mandated test-quality scan still cannot see the FOURTH false-green lens, 57 iterations after it shipped
    - Candidate A2 -- nine iterations after `foundry stop` shipped, 7 of 9 operator-doc teaching sites still teach `touch STOP`, the action that writes the reason-less sentinel the reader cannot render
    - Candidate A3 -- `watchdog-arm` is the only read-only VERDICT verb of 59 with no `--json` door, so the framework's sole resilience probe cannot be scripted against
    - Candidate B1 -- the THIRD attempt-log walker iter 363 left behind: gather_rescues re-implements the walk gather_attempt_records was extracted to own (36 duplicated code lines, 0.75 similarity), and the shipped test names the fold 'a later bite'
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 2 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED 3871c4f
  iter-379
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- (measuring: a hardening gap in an existing verb or brake)
    - Candidate A2 -- (measuring: a DX gap in the builder's tooling)
    - Candidate A3 -- (measuring: a safety/test-coverage gap)
    - Candidate B1 -- the `dormancy` verb was built FOR the scout seat and the scout card never names it: 0 of 40 slates since it shipped have run it, 14 hand-rolled the census instead
    - Candidate B2 -- `watchdog-arm` gains `--json` and a seat in the `preflight` composite as a CAUTION-only contributor: the only launch-family verb with neither a machine door nor a consumer
    - Candidate B3 -- de-list roadmap item 3 bite 2 (auto-refresh `AGENTS.md` at ship time) and record WHY on the roadmap: the emitter has had zero consumers for 370 iterations and the shipped launcher cannot auto-load its output
    winner: B1
    ship: PUSHED 5e3d8e9
  iter-378
    lenses: new-capability (iteration 378), hardening/DX (iteration 378)
    - Candidate A1 -- `foundry resume`: the lift half of the STOP contract, which iteration 372's own PM recorded as re-proposable verbatim
    - Candidate A2 -- `foundry enroll`: the scaffolding verb builds a team the dispatcher will never pick up, then tells the operator to hand-paste it
    - Candidate A3 -- `escalation-check` learns the `--config/--ref` diff mode its sibling `leak-check` shipped 53 iterations ago
    - Candidate B1 -- the arm probe for the framework's ONLY resilience path reads a scheduler this box does not have, so six iterations after it shipped it has never produced a verdict
    - Candidate B2 -- the learnings-head WARN fires 221 chars before silent deletion and names no bullet, so its own remedy ("retire the spent directives NOW") cannot be executed
    - Candidate B3 -- doctor says NOT READY on a machine that has shipped 377 iterations, and the check that does it is the only line in the report with no remedy
    winner: B1
    ship: PUSHED 02f63b2
  iter-377
    lenses: narrative-and-docs (iteration 377), new-capability (iteration 377)
    - Candidate A1 -- the invariant document teaches the OPPOSITE polarity of the switch that started this very stage: ARCHITECTURE and README still call the two-scout phase OPT-IN, 57 iterations after the default flipped to ON
    - Candidate A2 -- the repo's own citation rule is unenforced on the highest-churn prose in the repo: all 4 `foundry.py:<N>` self-citations inside `foundry.py` are wrong today, and the shipped oracle that condemns the shape is pointed only at markdown
    - Candidate A3 -- ARCHITECTURE's migration-note ledger has been silent for 305 iterations under a charter that forbids the silence, and the doc never says whether the record CLOSED or lapsed
    - Candidate B1 -- `foundry gate-eval`: the ship-action gate's real-artifact corpus gets its first non-test reader
    - Candidate B2 -- `company-unfailable-asserts`: the 10th fleet roll-up, so the 4th false-green lens covers all 5 products in one command
    - Candidate B3 -- the decision log's `winner:` column learns the three states its own `ship:` column already distinguishes
    winner: B3
    ship: PUSHED ec10282
  iter-376
    lenses: performance-and-throughput (iteration 376), narrative-and-docs (iteration 376)
    - Candidate A1 -- (measuring: the scout phase's 1200s/iteration critical path with a 52% placeholder rate)
    - Candidate A2 -- (measuring: bytes paid on EVERY stage prompt that carry no live instruction)
    - Candidate A3 -- (measuring: repeated full-suite cost per iteration / wasted re-verification)
    - Candidate B1 -- README's own verb census is stale by 11 and the shipped rule that exists to stop exactly this is blind to README's phrasing
    - Candidate B2 -- four artifacts, three different memberships of the list the loop calls "inviolable"; the sentence in VISION miscounts the document it cites
    - Candidate B3 -- the roadmap cites a routing decision at two `foundry.py` line numbers; one is a comment about argument validation, the other is a BLANK LINE, and the census cannot see the blank-line one
    winner: B2
    ship: PUSHED 473eb4a
  iter-375
    lenses: simplification-and-deletion (iteration 375), performance-and-throughput (iteration 375)
    - Candidate A1 -- (measuring: dead/dormant symbol census in foundry.py)
    - Candidate A2 -- (measuring: near-duplicate path collapse, post-iter-374 family)
    - Candidate A3 -- (measuring: superseded flag / doc section / special-case retirement)
    - Candidate B1 -- (measuring: repeated per-stage cost on the critical path)
    - Candidate B2 -- (measuring: cost paid once per iteration vs once per stage)
    - Candidate B3 -- (measuring: wasted retries / redundant re-verification)
    winner: A3
    ship: PUSHED 3d80095
  iter-374
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- doctor's SEVENTH drift line: yesterday's watchdog-arm verdict reaches the surface an operator runs before every launch
    - Candidate A2 -- the operator runbook still teaches `touch STOP`, so every sentinel made the documented way is REASONLESS
    - Candidate A3 -- the reviewer's mandated test-quality scan is blind to the FOURTH false-green lens
    - Candidate B1 -- the last uncollapsed layer of the company roll-up family: 9 near-identical constructors, 174 lines, one general rule
    - Candidate B2 -- two switches for one behavior, with OPPOSITE defaults: retire the superseded `--dual-pm-scouts` flag
    - Candidate B3 -- the live roadmap index still carries a block whose own heading says ARCHIVED, plus 3 content-free stubs
    winner: B1
    ship: PUSHED 676b1fe
  iter-373
    lenses: hardening/DX, integration-and-adoption -- iteration 373
    - Candidate A1 -- the ONE resilience path the framework ships is armed on NO machine: 405 lines of watchdog with no installer, no scheduler entry, and no probe that can say so
    - Candidate A2 -- the suite that green-lights each iteration cannot see the file the iteration is shipping: 49 test modules key their tree domain on `git diff HEAD`, which is blind to an untracked path
    - Candidate A3 -- 3 paths in this repo are hidden only by `.git/info/exclude`, which git never clones, and one of them scores 5 leak-guard findings including two absolute macOS home-path literals -- in a PUBLIC auto-pushing repo
    - Candidate B1 -- (measuring: a shipped surface nothing yet consults)
    - Candidate B2 -- (measuring: machine-readable / scriptable output gap)
    - Candidate B3 -- (measuring: default / discoverability / migration on-ramp gap)
    winner: A1
    ship: PUSHED 35da29c
  iter-372
    lenses: new-capability -- iteration 372, hardening/DX -- iteration 372
    - Candidate A1 -- `foundry resume`: the DELETE half of the STOP contract, whose only current implementation is a hand `rm` that leaves no trace
    - Candidate A2 -- `foundry prd-stop`: the loop learns a definition of DONE, so a finished product retires itself instead of looping forever
    - Candidate A3 -- `foundry enroll`: the scaffolding verb creates a team the single brain will never run
    - Candidate B1 -- the slate-parser brake has been RED for five straight iterations, and all 3 of its "parse failures" are cap-kill debris its own docstring says must never count
    - Candidate B2 -- 9 brakes can silently EVAPORATE in the throwaway clone, and the loop's own red is the proof: the strongest control arm cannot see it
    - Candidate B3 -- one `test_cmd` for a 600s cap: the fix the learnings log has already prescribed, for the product it already killed, is still unshipped
    winner: B1
    ship: PUSHED 6083bc6
  iter-371
    lenses: narrative-and-docs, new-capability -- iteration 371
    - Candidate A1 -- (measuring: a doc/role-card claim the shipped code contradicts)
    - Candidate A2 -- (measuring: a decision whose reasoning exists nowhere a future reader will look)
    - Candidate A3 -- (measuring: an artifact that reports a stale figure)
    - Candidate B1 -- `foundry stop` / `foundry resume`: the WRITE half of the STOP contract the VISION sells
    - Candidate B2 -- a per-product `goal` config field, rendered into the PM and both scout prompts
    - Candidate B3 -- every stage learns its OWN measured budget, not the static "~600s" every role card recites
    winner: B1
    ship: PUSHED 323ed3b
  iter-370
    lenses: performance-and-throughput (iteration 370), narrative-and-docs (iteration 370)
    - Candidate A1 -- `stage-times`, the throughput census itself, reports the hottest stage's median as 2s
    - Candidate A2 -- (measuring: bytes paid on EVERY stage prompt that carry no live instruction)
    - Candidate A3 -- (measuring: wall clock burned by retries whose failure kind no retry can fix)
    - Candidate B1 -- README's own "a second READER, never a change to it" claim is now false by 597 seconds, and the figure it misdescribes is copied verbatim into every spec
    - Candidate B2 -- three doctor verdicts are wired into the PM and BOTH scout prompts, and not one of the three role cards that receive them says so; `roles/pm.md` still spends a stage subprocess fetching one of them by hand
    - Candidate B3 -- the four rotting line-number citations `PLATFORM_ROADMAP.md` inherited from iteration 335's own written deferral, with the paydown gate that blocked them now released
    winner: B1
    ship: PUSHED 9184f63
  iter-369
    lenses: simplification-and-deletion (iteration 369), performance-and-throughput (iteration 369)
    - Candidate A1 -- (measuring: dead/dormant symbol census)
    - Candidate A2 -- (measuring: near-duplicate path collapse outside foundry.py)
    - Candidate A3 -- (measuring: superseded doc section / flag retirement)
    - Candidate B1 -- (measuring: repeated per-stage cost on the critical path)
    - Candidate B2 -- (measuring: cost paid once per iteration vs once per stage)
    - Candidate B3 -- (measuring: wasted retries / redundant re-verification)
    winner: B2
    ship: PUSHED 40a6919
  iter-368
    lenses: integration-and-adoption, simplification-and-deletion (iteration 368)
    - Candidate C1 -- retry iteration 367's winner with the final gate's own one-line fix: doctor's PM-owned drift verdicts reach the stage prompt
    - Candidate C2 -- `lint-config` gains the missing half of its own key census: name the shipped fields a config never sets
    - Candidate C3 -- the supported on-ramp cannot reach 10 of the 22 config fields
    - Candidate B1 -- (measuring: duplication census, not dead code)
    winner: C1
    ship: PUSHED a6580e6
  iter-367
    lenses: hardening/DX (iteration 367), integration-and-adoption (iteration 367)
    - Candidate A1 -- weak-tests still calls 5 tests assertion-free whose oracle is a delegated test in an IMPORTED module
    - Candidate A2 -- `foundry.py --help` lists 55 verbs and 0 descriptions: all 60 `add_parser` sites pass no `help=`
    - Candidate A3 -- (measuring: live-lag's "restart the dispatcher" over-claims -- CLI-only vs brain-path changes)
    - Candidate B1 -- the shift-loop hook that flags a stale brain has ZERO production call sites, and the brain is 12 iterations stale RIGHT NOW
    - Candidate B2 -- all six of doctor's drift verdicts reach ZERO stage prompt, including the two whose remedy doctor's own docstring assigns to the PM
    - Candidate B3 -- exit code `2` means both "the census could not be taken" and "you typed the flag wrong", and the contract is documented in zero docs
    winner: B2
    ship: REVERTED
  iter-366
    lenses: new-capability, hardening/DX
    - Candidate A1 -- (measuring: a NEW user-facing capability the framework lacks)
    - Candidate A2 -- (measuring: a roadmap-endorsed OPEN item with a shipped prerequisite)
    - Candidate A3 -- (measuring: a vision promise with no shipped surface)
    - Candidate B1 -- the assertion-free detector misses this repo's own `_assert_*` helper convention, so its verdict has 24 findings and 0 are actionable
    - Candidate B2 -- doctor's stage-budget WARN names the stage to shrink by median alone, so a group with n=1 outranks four groups with n=6-7 at the same median
    - Candidate B3 -- (measuring)
    stubs: 1 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED 32b399e
  iter-365
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- (measuring: a doc/role-card claim the shipped code contradicts)
    - Candidate A2 -- (measuring: a decision whose reasoning exists nowhere a reader will look)
    - Candidate A3 -- (measuring: an artifact that reports a stale figure)
    - Candidate B1 -- (measuring: a NEW user-facing capability the framework lacks)
    - Candidate B2 -- (measuring: a vision promise with no shipped surface)
    - Candidate B3 -- (measuring: a capability the operator does by hand every iteration)
    winner: B1
    ship: PUSHED 2731c69
  iter-364
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- (measuring: repeated per-stage / per-suite cost)
    - Candidate A2 -- (measuring: cost paid once per iteration vs once per stage)
    - Candidate A3 -- (measuring: wasted retries / redundant re-verification)
    - Candidate B1 -- the loop's own slate-quality label reads "1 of 4 placeholders" for an iteration whose candidate rows are all placeholders, and the card that produces the shape never names it
    - Candidate B2 -- the number that decides whether a PM owes a roadmap paydown lives in two test files and one code comment, in zero docs, and the diagnostic the PM is sent to reports the other wall
    - Candidate B3 -- of the five line-number citations left in the live docs, the two that rot both sit in the migration note whose whole job is a resume-safety claim
    winner: B2
    ship: PUSHED 4569fc2
  iter-363
    lenses: simplification-and-deletion (iteration 363), performance-and-throughput
    - Candidate A1 -- 165 pure test helpers are copy-pasted 3,579 code-lines' worth across the suite, and cross-test imports are already a shipped pattern in 8 files
    - Candidate A2 -- the roadmap index carries 134 Done rows (15,589 chars, 31% of the file) that both brakes' own docstrings say may be dropped, while doctor reports 4,234 chars of headroom
    - Candidate A3 -- `gather_losses` and `gather_auth_recency` are 95.2% identical (128 lines), the LAST collapsible pair in foundry.py
    - Candidate B1 -- (measuring: per-test / per-stage repeated cost)
    - Candidate B2 -- (measuring: cost paid once per stage vs once per iteration)
    - Candidate B3 -- (measuring: wasted retries / redundant re-verification)
    winner: A3
    ship: PUSHED 1372987
  iter-362
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the five PM prompt feeds all return "" for both scout seats, so the seats that PROPOSE the feature see none of the evidence the seat that merely PICKS one does
    - Candidate A2 -- `doctor` is the launch surface every wrapper runs and the only read verb with no machine-readable door, so its 4 checks + 6 drift lines can only be screen-scraped
    - Candidate A3 -- `scout-plan` has no `--config`, so the verb whose only job is previewing the scout phase answers SINGLE for every product on disk while all 5 run DUAL
    - Candidate B1 -- doctor is WARNing that the pinned learnings head is 221 chars from eliding blocks out of EVERY stage prompt, and 988 of those chars are retirement NOTICES describing deletions that already happened
    - Candidate B2 -- 35 of the CLI's 55 verbs are hand-typed clones of one of six archetypes, costing 806 lines, and the pure oracle that would PROVE a collapse changed no verb is already in the tree (dormant)
    - Candidate B3 -- the 8 `summarize_company_*` roll-up constructors are 156 lines of 0.76-0.95 textually identical code, and this is the SECOND time the census has been taken
    winner: A3
    ship: PUSHED e0b8d93
  iter-361
    lenses: hardening/DX -- iteration 361, integration-and-adoption -- iteration 361
    - Candidate B1 -- doctor's auth-loss WARN has no recency, so it is printing "a HUMAN must re-authenticate" right now, 5h and 8 consecutive healthy attempts AFTER the human already did
    - Candidate B2 -- a frozen `THIS_ITER = 204` in the test allow-list makes every iteration either hand-write a row or depend on secret command ORDER at the gate; 29 rows and 128 iterations of that tax are on disk
    - Candidate B3 -- `preflight`, the verb whose only job is "may this shift launch", prints ZERO of doctor's SIX drift lines, and 3 of the 6 are WARNing right now
    - C1 -- (measuring: a shipped surface with zero consumers)
    - C2 -- (measuring: machine-readable / scriptable output gap)
    - C3 -- (measuring: default / on-ramp adoption gap)
    winner: B1
    ship: PUSHED 6502360
  iter-360
    lenses: new-capability (iteration 360), hardening/DX (iteration 360)
    - Candidate A1 -- the framework has no machine-readable "a human is blocking this loop" verdict, so 80 attempts and 9.5 h ran against a condition its own doctor had already diagnosed
    - Candidate A2 -- `run_iteration` already has an `infra-fail` status, and `history` can never report it: 20 total losses render as `no-ship` and the roll-up counts them as nothing
    - Candidate A3 -- VISION sells a "weekly-defined goal" and no product config has any goal field, so the only way to steer this loop is to hand-edit a shared prose head that doctor says is 221 chars from truncation
    - Candidate B1 -- the auth needle decayed a THIRD time: 162 attempt logs across ALL FOUR products carry a 199-byte expired-session blob that classifies `timeout`, and one of them is read on the ship path
    - Candidate B2 -- the OK branch of doctor's stage-budget gauge already HOLDS `76 no-output attempts in 77` and prints neither, so a stage that failed 76 of 77 times read "597.0s clear of the cap"
    - Candidate B3 -- every ship is re-verified in a fresh clone, and the gate records the wall-time but never how many tests actually RAN, while 63 of 261 test files carry a skip guard
    winner: B1
    ship: PUSHED 55fe9b4
  iter-339
    lenses: simplification-and-deletion (iteration 339), performance-and-throughput (iteration 339)
    - Candidate A1 -- (measuring: dead-symbol census via the shipped `dormancy` verb)
    - Candidate A2 -- (measuring: near-duplicate path collapse)
    - Candidate A3 -- (measuring: superseded doc/flag retirement)
    - Candidate B1 -- (measuring: per-test duration census, hot repeated work)
    - Candidate B2 -- (measuring: cost paid once per stage vs once per iteration)
    - Candidate B3 -- (measuring: wasted retries / redundant re-verification)
    winner: A1
    ship: PUSHED 93ac505
  iter-338
    lenses: integration-and-adoption (iteration 338), simplification-and-deletion (iteration 338)
    - Candidate A1 -- 43 of the 53 CLI verbs are named in ZERO role card, so seats re-derive by hand what a shipped verb already computes
    - Candidate A2 -- `symbol_dormancy_class` shipped 12 iterations ago to stop false dormancy findings, has zero consumers, and the same false findings recurred inside THIS run
    - Candidate A3 -- the two newest PM prompt feeds reach 1 of 5 products, and the supported on-ramp never mentions them
    - Candidate B1 -- (measuring)
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A2
    ship: PUSHED 1d203c3
  iter-337
    lenses: hardening/DX -- iteration 337, integration-and-adoption
    - Candidate A1 -- every health surface prices stage TIME and no-output; none prices YIELD, so 8 of 22 scout seats since iter 320 reported SUCCESS while delivering zero candidates
    - Candidate A2 -- 2 of the 43 state-reading verbs have no `--config` door, and getting it wrong prints all 56 verb names without ever naming the flag they want
    - Candidate A3 -- two doctor gauges guard two prompt budgets; only one warns before the wall, and it is the other one that has 221 chars of headroom left
    empty: scout b -- file present, 0 candidate headings
    winner: A3
    ship: PUSHED 8bc3eb7
  iter-336
    lenses: new-capability (iteration 336), hardening/DX
    - Candidate A1 -- (measuring)
    - Candidate A2 -- (measuring)
    - Candidate A3 -- (measuring)
    - Candidate B1 -- (measuring)
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 6 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: unparsed (pm.md present)
    ship: PUSHED 6247724
  iter-335
    lenses: narrative-and-docs (iteration 335), new-capability
    - Candidate A1 -- 11 of the 13 code citations in the two LIVE docs point at the wrong line, by 36 to 8,501 lines, and the only 2 that survive both point into the one file that stopped growing
    - Candidate A2 -- the catalog whose only job is "what has this foundry built" has ONE entry, and it describes work finished BEFORE this repo existed
    - Candidate A3 -- ARCHITECTURE.md makes a migration note MANDATORY for any resume-semantics change; its own ledger's newest entry is iter 72, 262 iterations ago, and two later iterations provably qualified
    - Candidate B1 -- (measuring)
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED 58f226f
  iter-334
    lenses: performance-and-throughput (iteration 334), narrative-and-docs (iteration 334)
    - Candidate A1 -- foundry.py's own docstrings ban `ast.get_source_segment`; five shipped test files still call it 10 times for 27.1 s of the suite's 244 s CPU
    - Candidate A2 -- (benchmark in flight: the fresh-clone verification costs 2.1x the warm suite -- 77.57 s vs 36.66 s)
    - Candidate A3 -- 13 test files each build their own whole-tree source census, and one census costs 0.97 s of which 0.92 s is re-parsing the same 224 files
    - Candidate B1 -- `dual_pm_scouts` has defaulted TRUE since iter 320, but ARCHITECTURE.md and README still sell the two-scout leg as OPT-IN / default-off, while `docs/DUAL_PM_SCOUT_SPEC.md` documents the flip correctly -- the shipped tree now contradicts itself
    - Candidate B2 -- 13 committed `ship: REVERTED` rows in DIRECTIONS.md record no reason, and every reason lives ONLY in `products/*/state/`, which is gitignored -- so the log the loop reads as its repetition brake cannot say why a third of its losses happened
    - Candidate B3 -- the committed DIRECTIONS.md disagrees with what the shipped code renders from the same inputs: 5 rows are stale RIGHT NOW, including one that reads `pending (not yet decided)` for an iteration that shipped 7 iterations ago -- and no check anywhere can see it
    winner: B2
    ship: PUSHED 6539dcc
  iter-333
    lenses: simplification-and-deletion (iteration 333), performance-and-throughput (iteration 333)
    - Candidate A1 -- (measuring: dormant module-level function census via last iteration's own oracle)
    - Candidate A2 -- (measuring)
    - Candidate A3 -- (measuring)
    - Candidate B1 -- the parallel suite is scheduler-bound, not CPU-bound: 25 of 8659 tests hold ~73% of the CPU and the default `--dist load` cannot rebalance them (A/B PENDING)
    - Candidate B2 -- the 8 slowest tests are whole-tree censuses that each re-walk the same corpus; memoize the read inside the production helper and every stage plus every read-only verb gets faster
    - Candidate B3 -- the gate's 240s budget and the timing verb's hard-coded 120s alarm are unrelated to each other, so a suite growing +0.38s/iteration walks toward a ship-blocking wall nothing announces
    stubs: 2 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B2
    ship: REVERTED
  iter-326
    lenses: integration-and-adoption (iteration 326), simplification-and-deletion (iteration 326)
    - Candidate A1 -- the operator's "a restart is owed" flag has zero writers and zero readers, and is the only one of three such flags missing from `.gitignore`
    - Candidate A2 -- the composite test-quality scan the reviewer runs EVERY iteration is blind to the 4th lens, which shipped three iterations ago
    - Candidate A3 -- the anti-drift renderer for the retry ladders has no consumer, so the drift it exists to prevent is still policed by a hand-typed literal
    - Candidate B1 -- the live roadmap index is 38.5% verbatim duplicate of the archive, and the repo already ships the two functions that prove which rows are safe to cut
    - Candidate B2 -- nine `summarize_company_*` roll-up constructors are the same function nine times (174 lines, 0.73-0.94 textual similarity), and every consumer can keep its name
    - Candidate B3 -- `docs/research/` is 105,192 bytes (9 files) that zero code paths read, and the design it was evidence for has been dormant for 261 iterations
    winner: A3
    ship: PUSHED 7411e95
  iter-325
    lenses: hardening/DX, integration-and-adoption (iteration 325)
    - Candidate A1 -- the fail-CLOSED public-repo leak gate is invoked by hand-typed shell in the one seat that pushes, and iteration 324's gate read its verdict as the empty string
    - Candidate A2 -- two iterations running, the PM omitted the archive bullet and the ENGINEER found out from 14 red tests; the two-sided oracle those tests use has no CLI
    - Candidate A3 -- the stage now sitting AT the 600 s cap is the only build stage with no checkpoint vocabulary, so 726 `engineer.md` artifacts are unclassifiable
    - Candidate B1 -- (measuring)
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED d07b9ba
  iter-324
    lenses: new-capability, hardening/DX
    - Candidate A1 -- 25 attempts and 5 iteration numbers died on an expired session, and the framework has no flag that says "a human must re-authenticate"
    - Candidate A2 -- `parse_triage_winner` knows one id vocabulary, so 38 of 579 real Triage sections yield `None` and the decision log records "winner: unknown"
    - Candidate A3 -- `company-unfailable-asserts`: the 4th test-quality lens got its per-product CLI last iteration and is the only one of four with no fleet roll-up
    - Candidate B1 -- 27 every-suite guards byte-freeze `scripts/`, which is why iteration 241 shipped nothing; ship the SEMANTIC net first and leave every guard untouched
    - Candidate B2 -- the leak guard reports "0 finding(s) in 1 file(s)" after silently dropping a whole directory from the scan, and exits 0
    - Candidate B3 -- the meta-test that keeps the permanent freezes NARROW cannot see a pathspec built from a constant, and one shipped guard is already in that blind spot
    winner: A2
    ship: PUSHED a88bcfd
  iter-323
    lenses: narrative-and-docs (iteration 323), new-capability
    - Candidate A1 -- iter 322's own archive section states a FORCED reason for a move that was optional, and the index it claims to have shrunk GREW 241 chars in the same commit
    - Candidate A2 -- three committed docs say the always-on roster is "exactly five seats" and "the entire standing cost of a product team"; seven seats have run every iteration since 320, and I am one of the two they omit
    - Candidate A3 -- the gap-radar integration spec is headed "Status: SPEC, not yet implemented" while foundry.py's own comments say phase 2 shipped 130 iterations ago and inject it into every PM prompt
    - Candidate B1 -- the 4th test-quality detector shipped 137 iterations ago and is still the ONLY one with zero consumers: give `find_unfailable_assert_tests` its CLI
    - Candidate B2 -- nothing in the framework measures a CONSECUTIVE no-output streak, so a 36.6-hour, 75-iteration outage happened with every read-only verb exiting 0
    - Candidate B3 -- three read-only verbs and one brake collapse "the file was never written" into the same word as "the file exists but did not parse", and 75 outage rows are indistinguishable from the live iteration
    winner: B1
    ship: PUSHED 51b850e
  iter-322
    lenses: performance-and-throughput (iteration 322), narrative-and-docs -- iteration 322
    - Candidate A1 -- (measuring)
    - Candidate A2 -- (measuring)
    - Candidate A3 -- (measuring)
    - Candidate B1 -- the Resilience invariant promises a per-loop infra cooldown that the SUPPORTED operating mode does not have, and this week that cost 36.6 hours
    - Candidate B2 -- "the invariants" is enumerated four different ways in four shipped artifacts, and the section all four cite has SIX bullets
    - Candidate B3 -- ARCHITECTURE.md and README still sell the two-scout PM leg as OPT-IN and "default-off"; it has defaulted TRUE since iter 320
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED 4465cbe
  iter-321
    lenses: simplification-and-deletion (iteration 321), performance-and-throughput (iteration 321)
    - Candidate A1 -- (measuring)
    - Candidate A2 -- (measuring)
    - Candidate A3 -- (measuring)
    - Candidate B1 -- (measuring)
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 6 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED 0b4d664
  iter-320
    lenses: integration-and-adoption (iteration 320), simplification-and-deletion (iteration 320)
    - Candidate A1 -- the dual-scout default is the path only the RETIRED product takes: flip it, blast radius zero
    - Candidate A2 -- the machine that auto-pushes a PUBLIC repo is guarded by an untracked 49-line script; the reviewed 397-line guard has no consumer
    - Candidate A3 -- give the two-sided roadmap-ledger flip a verb, because the seat that needs it is currently told to hand-write Python
    - Candidate B1 -- retire the starved `prd.json` story meter's PRODUCER half
    - Candidate B2 -- the README front door is 61.7% single-line essays
    - Candidate B3 -- the `Company*` roll-up `exit_code` group (roadmap item (q))
    winner: A1
    ship: PUSHED 45fd051
  iter-244
    lenses: performance-and-throughput (iteration 244), narrative-and-docs (iteration 244)
    - Candidate A1 -- the 8,921-char lesson tail is a 0.71-iteration window because APPEND ORDER, not role, decides who gets in
    - Candidate A2 -- the head is 222 chars from a wall that has no near-wall band, unlike the roadmap wall next to it
    - Candidate A3 -- one orphaned head fragment is 900 chars of every prompt and makes the only over-cap block
    - Candidate B1 -- the invariants doc describes a two-outcome tester contract; the code has routed FIVE dispositions for two iterations, and the one it omits is the only one that lets a non-PASS tree ship
    - Candidate B2 -- two committed docs tell an adopter to read a per-team status file that has never existed once in 826 iterations, because its only writer is unreachable on the recommended path
    - Candidate B3 -- the roadmap's own "current through" figure says 240 while its ledger carries rows through 243, and the number is derivable from the file it lives in
    winner: B1
    ship: PUSHED 24224da
  iter-243
    lenses: simplification-and-deletion (iteration 243), performance-and-throughput (iteration 243)
    - Candidate A1 -- (measuring)
    - Candidate A2 -- (measuring)
    - Candidate A3 -- (measuring)
    - Candidate B1 -- the lesson tail buys 8,000 chars per prompt to deliver 2,210 chars of rule, and cuts all 10 mid-word
    - Candidate B2 -- the digest HEAD has no role scoping, and 33% of what a seat reads is addressed to a different seat
    - Candidate B3 -- the two most expensive stages in the pipeline are the two whose prompt no verb can price
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED 70ee5a8
  iter-242
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the seat that decides whether an iteration ships hand-writes Python for the two reads `foundry outcomes` already answers, and role cards name 4 of 51 verbs
    - Candidate A2 -- `RESULT: BLOCKED`: the tester's two-value sentinel is a machine contract with 7 readers, and a legitimately blocked round has no token meaning "there was nothing to test"
    - Candidate A3 -- the committed gate-eval corpus registers 1 of the 4 sentinel parsers, and its only consumer is the test that shipped it
    - Candidate B1 -- 26 per-iteration acceptance tests froze `dispatcher.py`, `scripts/` and `.gitignore` for the rest of time, and the operator has been hand-committing past them
    - Candidate B2 -- (measuring)
    - Candidate B3 -- (measuring)
    stubs: 2 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A2
    ship: PUSHED ddcc2d3
  iter-241
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the leak guard's own `--files` mode fails OPEN: a directory or a typo'd path scans zero files and exits 0 "clean"
    - Candidate A2 -- 46 of the last 196 ships edited a PREVIOUSLY-SHIPPED behavior module, the single most audit-worthy line in a diff, and no verb names it
    - Candidate A3 -- the mechanism that makes a retried release gate resumable is in no role card, and 107 ledger lines on disk carry a key that is the hash of nothing
    - Candidate B1 -- the watchdog resurrects the brain with a hand-rolled command that sends the stage log to /dev/null, so every timing verb (including yesterday's `inflight`) goes dark on the one path built for unattended survival
    - Candidate B2 -- `USAGE.md` tells the operator to read a per-team status file that no code path can write under the recommended operating mode, and 5 teams and 560+ iterations have produced zero of them
    - Candidate B3 -- `foundry inflight` ships a 1/0/2 exit-code contract that means "work is being lost right now", and the one process that could act on it never asks
    winner: A1
    ship: REVERTED
  iter-240
    lenses: new-capability, hardening/DX
    - A1 -- the one stage attempt the operator actually cares about is the one no verb can see
    - A2 -- the framework's most severe outcome has 192 recorded instances and no reader
    - A3 -- the roadmap tells the PM which items are open, and it is stale and self-contradicting
    - B1 -- the staging trap that cost two whole iterations is enforced only by a rotating prose bullet, and the one check that exists is hard-coded to one filename
    - B2 -- on the machine that auto-pushes a PUBLIC repo, the leak guard in force is a 49-line untracked script, and the reviewed 397-line one is unarmed
    - B3 -- the dispatcher classifies WHY an attempt died, then throws the word away one minute before it would change the retry's behavior
    winner: A1
    ship: PUSHED 9c3cd4e
  iter-239
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the README map of the framework names 7 of the 8 role cards, and the one it drops is the seat that runs FIRST
    - Candidate A2 -- the two sentences iteration 238 shipped into the invariants doc overstate an opt-in UP-TO bound as exact, and deny a loss the code comment admits
    - Candidate A3 -- CONTINUOUS.md still teaches the liveness command iteration 237 retired, and it answers 3-for-1 including the stage that runs it (queued by 238's PM; its blocking objection is answered here)
    - Candidate B1 -- placeholder (measuring)
    - Candidate B2 -- placeholder (measuring)
    - Candidate B3 -- placeholder (measuring)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED ed77e6b
  iter-238
    lenses: performance-and-throughput -- iteration 238, narrative-and-docs -- iteration 238
    - Candidate A1 -- placeholder (measuring)
    - Candidate A2 -- placeholder (measuring)
    - Candidate A3 -- placeholder (measuring)
    - Candidate B1 -- the last ship inverted the liveness mechanism, and the command the operator doc still teaches answers 3-for-1 on this machine
    - Candidate B2 -- two committed docs give the operator opposite instructions for the one action that can violate single-brain
    - Candidate B3 -- the doc every stage prompt is sent to for the invariants names 5 of the 6 prompt budgets, and the one it omits is the newest
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B3
    ship: PUSHED 4cc876a
  iter-237
    lenses: simplification-and-deletion (iteration 237), performance-and-throughput (iteration 237)
    - Candidate A1 -- watchdog.py is the last automated caller of the `pgrep` scan the repo already banned, and it fails SHUT
    - Candidate A2 -- the `Company*` test-quality report family: 6 byte-identical method groups across 5 classes
    - Candidate A3 -- `main()` is 1,085 lines, and 83 of its 148 `add_argument` calls are two flags typed by hand
    - Candidate B1 -- the PM leg is 37.6% of all stage time and its three seats re-measure the same numbers from scratch
    - Candidate B2 -- the 8,069-test suite is bought 4-5 times per iteration, including by stages that are not the verifier
    - Candidate B3 -- the tester leg costs 24.5% of stage time with 12/15 attempts killed at the wall
    winner: A1
    ship: PUSHED c219b2b
  iter-236
    lenses: integration-and-adoption, simplification-and-deletion (iteration 236)
    - Candidate A1 -- the hardened launch path the whole framework depends on is machine-local, leak-dirty, and ships nowhere
    - Candidate A2 -- `foundry --help` is the front door for 53 verbs and describes none of them
    - Candidate A3 -- 46 verbs publish `--json` and not one has a machine consumer; give the launch verdict its first reader
    - Candidate B1 -- the print/JSON/exit-code contract has two "ONE shared body" owners and is still typed out 11 times
    - Candidate B2 -- 2,374 lines of byte-identical test helpers, and every new iteration adds more
    - Candidate B3 -- one WRITE-EARLY rule instead of 8 verbatim copies plus a 34-line audit whose only job is keeping the copies equal
    winner: A1
    ship: PUSHED 5f95496
  iter-235
    lenses: hardening/DX -- iteration 235, integration-and-adoption -- iteration 235
    - Candidate B1 -- `foundry.log` is the one control-path writer with no guard, and it is the exact 08-03 incident that hardened its twin
    - Candidate B2 -- the reviewer's `[NIT]` channel is write-only: 34 findings in 9 iterations, zero readers
    - Candidate B3 -- retire the per-iteration hand-edit tax on the tests/ allow-list brake (re-proposal; new evidence, same fix)
    - Candidate B1 -- the repo's one AUTOMATED launcher still uses the raw `pgrep -f` scan that `dispatcher_proc_match` was built to replace (measured live: 3 pids for 1 brain), and it fails SHUT
    - Candidate B2 -- `scripts/launch_dispatcher.sh`: give `preflight`'s three-way launch verdict its first machine consumer
    - Candidate B3 -- (being measured)
    stubs: 1 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED b77f3f0
  iter-234
    lenses: new-capability (iteration 234), hardening/DX (iteration 234)
    - Candidate A1 -- give the operator's steering channel a machine expiry, so "which directive is spent" stops being a human judgement
    - Candidate A2 -- the first NON-heuristic test-strength evidence: a stdlib-only, one-mutant probe (roadmap item 6, blocked since day one)
    - Candidate A3 -- the decision log the scouts now read contains 10 rows that name no real candidate
    - Candidate B1 -- the every-iteration hand-edit tax on the tests/ allow-list brake, retired by one flag
    - Candidate B2 -- the shared stage-log parser silently drops every Feb-29 row, and rides a dated Python break
    - Candidate B3 -- (being measured; see refinement below)
    winner: B2
    ship: PUSHED f7dbc53
  iter-233
    lenses: narrative-and-docs, new-capability
    - Candidate A1 (primary) -- the doc that explains what every stage reads is now wrong about what every stage reads
    - Candidate A2 -- this framework has TWO stage walls, both observed firing in the live log, and no artifact says so
    - Candidate A3 -- the two seats that decide what to build are never told the loop keeps a record of what it already considered
    - Candidate B1 -- placeholder (being measured)
    - Candidate B2 -- placeholder (being measured)
    - Candidate B3 -- placeholder (being measured)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A3
    ship: PUSHED 5447797
  iter-232
    lenses: performance-and-throughput (iteration 232), narrative-and-docs (iteration 232)
    - Candidate A1 -- fleet-level auth circuit breaker: stop 21 shifts re-discovering one dead session
    - Candidate A2 -- pay the stage's wall-clock deadline forward into its prompt
    - Candidate A3 -- role-scope the learnings digest tail (88.4% of every prompt, 0% on-role)
    - Candidate B1 -- placeholder (measuring)
    - Candidate B2 -- placeholder (measuring)
    - Candidate B3 -- placeholder (measuring)
    stubs: 3 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A3
    ship: PUSHED 1ab677f
  iter-231
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- one reader for the ACTION line, and retire the guard that forbids it
    - Candidate A2 -- hoist the byte-identical methods out of the three test-quality lens report types
    - Candidate A3 -- collapse the ten `company-*` argparse registrations onto one helper
    - Candidate A -- retire the quadratic `ast.get_source_segment` loop in the AST brakes
    - Candidate B -- a per-test duration budget, so suite growth stops being invisible
    - Candidate C -- stop re-buying the digest bytes a stage can never act on
    winner: A1
    ship: PUSHED 8ff7ce1
  iter-230
    lenses: integration-and-adoption (iteration 230), simplification-and-deletion (iteration 230)
    - Candidate A1 -- doctor grows a fifth drift line so `test-touch` finally has a reader
    - Candidate A2 -- `doctor --json`: a machine contract for the four "you owe" diagnostics
    - Candidate A3 -- `new-product` scaffolds the VISION its own next-steps block tells you to point at
    - Candidate B1 -- the last duplicated `ACTION:` sentinel rule collapses onto one token core
    - Candidate B2 -- retire the superseded 60,000-char roadmap budget: one file, two walls, and the taller one can never fire
    - Candidate B3 -- 27 hand-copied control-path freeze guards collapse onto one AST/symbol invariant (roadmap item (o))
    winner: A1
    ship: REVERTED
  iter-229
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `foundry roadmap-rows`: derive the paydown's pin set from tests/, fail-closed
    - Candidate A2 -- name a missing iteration behavior module at the earliest stage that can still fix it
    - Candidate A3 -- report tests whose precondition is a COUNT of the ambient repo tree
    - Candidate B1 -- the scouts write the decision log and are never allowed to read it: give `foundry directions` its first consumer
    - Candidate B2 -- the `reporter` role has never run: reach its 4 mechanical sections through the ledgers that already ship
    - Candidate B3 -- three shipped feeds are switched on for 1 of 5 teams: close the config-default gap
    winner: A2
    ship: PUSHED 8e8f712
  iter-228
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry roadmap-rows`: name the ledger rows the archive already carries, and delete them
    - Candidate A2 -- `foundry unfailable-asserts`: the 4th test-quality lens has no surface
    - Candidate A3 -- (being measured; see refinement)
    - Candidate B1 -- the index budget reports EFFECTIVE headroom, so `doctor` stops printing OK while the suite is already RED
    - Candidate B2 -- `preship` preserves the clone's suite tail, so a BROKEN verdict names the failing tests
    - Candidate B3 -- `foundry ledger-check --config C --iter N`: the PM's mandatory bookkeeping gets a preflight
    winner: A1
    ship: PUSHED 64c12d0
  iter-227
    lenses: narrative-and-docs (iteration 227), new-capability (iteration 227)
    - Candidate A1 -- the CLI-verb-figure brake has been VACUOUS since the commit that shipped it, and the one live figure it cannot see is stale by 4
    - Candidate A2 -- the comment that claims to enumerate the dormancy-denial vocabulary is missing a phrase and 10 of the entries it fires on
    - Candidate A3 -- two files each call themselves the canonical launch, and the one an operator must run is not in the repo
    - Candidate B1 -- `foundry gap-check`: give the gap-claim verdict trio the operator surface it was explicitly split off to get
    - Candidate B2 -- a committed, redacted `evals/` corpus plus a pure replay runner for the loop's own gate parsers
    - Candidate B3 -- `foundry unfailable-asserts [--json]`: the 4th test-quality lens has never had a surface
    winner: B2
    ship: PUSHED 70ede7f
  iter-226
    lenses: performance-and-throughput (iteration 226), narrative-and-docs (iteration 226)
    - Candidate A1 -- teach the auth classifier the agent CLI's current wording
    - Candidate A2 -- a census verb that names recurring UNCLASSIFIED failure blobs
    - Candidate A3 -- stop re-entering a product whose every attempt died of the same unhealable kind
    - Candidate B1 -- the README dormancy brake audits two entries that no longer make the claim, and item 25 is now false
    - Candidate B2 -- `foundry.py`'s own dormancy claims must agree with its call graph, checked by the helper already shipped to check them
    - Candidate B3 -- retract the false retirement claim in the pinned steering head, with a check that survives the file being untracked
    winner: A1
    ship: PUSHED b6bc521
  iter-220
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- stop re-reading and re-parsing the whole tree once per tree-wide brake
    - Candidate A2 -- the stage prompt states this attempt's wall-clock deadline
    - Candidate A3 -- the UNFINISHED tester retry resumes from its own checkpoint instead of restarting
    - Candidate B1 -- two docs describe a reporter seat the live company has never run
    - Candidate B2 -- the public catalog of what the foundry has built is frozen at day one
    - Candidate B3 -- the PM card never states the id contract the committed decision log parses
    winner: A3
    ship: PUSHED cd2ae64
  iter-219
    lenses: simplification-and-deletion (iteration 219), performance-and-throughput
    - Candidate A1 -- collapse the ten near-duplicate company roll-up constructors onto one shared body
    - Candidate B1 -- delete the roadmap tombstones the spent-block detector cannot see, and fix its inverted recall
    - Candidate C1 -- evict the spent operator directives from the 10,000-char prompt head
    - Candidate B1 -- stop the cross-worker repo-root race that turns the green suite red
    - Candidate B2 -- bound prompt assembly so a hung pre-launch probe cannot stall the fleet
    - Candidate B3 -- make the tester's machine-checkable verdict a checkpoint, not a gamble
    winner: B1
    ship: PUSHED 490bf35
  iter-218
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the shipped product-gate pre-check gets its first producer: `roles/pm.md`
    - Candidate A2 -- `recoverable` gets its first consumer, on the retry path it was built for
    - Candidate A3 -- the scout prompt gets the repetition brake only the PM lead has
    - Candidate B1 -- collapse the weak/constant/skipped `render` triplet onto one renderer parameterised by its two literals
    - Candidate B2 -- replace nine hand-written `Company*.verdict` label dicts with one general rule
    - Candidate B3 -- retire the dominated second roadmap budget (two budgets become one)
    winner: A2
    ship: PUSHED b6792a7
  iter-217
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- make the TWO live readers of `ACTION:` disclose when they disagree (report-only; do NOT tighten)
    - Candidate A2 -- `recoverable` proves a preserved patch APPLIES; make it also say whether it carries its own oracle
    - Candidate A3 -- lint an artifact for colliding with the sentinels this product itself ships
    - Candidate B1 -- `status` reads the liveness verdict, so `company-status` answers "is my brain behind its own code?"
    - Candidate B2 -- re-scope the 26 dispatcher byte-freezes to an AST/symbol invariant (roadmap item (o))
    - Candidate B3 -- the `agents` renderer gets its first consumer: an AGENTS.md drift line
    winner: B1
    ship: PUSHED 7a2bc85
  iter-216
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry roster-lag`: teams registered in config the LIVE brain never loaded
    - Candidate A2 -- `foundry company-losses`: fleet-wide lost work, by cause, one row per team
    - Candidate A3 -- `foundry company-recoverable`: fleet view of whether preserved work still applies
    - Candidate B1 -- anchor the unfinished-tester marker to a line START, not a bare substring
    - Candidate B2 -- `foundry ledger-check`: the mandated two-tree roadmap-record oracle, as one verb
    - Candidate B3 -- a brake tying every runtime-flag constant to real `git check-ignore` coverage
    winner: B1
    ship: PUSHED d4c8aa8
  iter-215
    lenses: narrative-and-docs (iteration 215), new-capability (iteration 215)
    - Candidate A1 -- the roadmap STATUS line's freshness guard is a FROZEN FLOOR (>= 202) while the derivable rule sits in the same file
    - Candidate A2 -- README calls `company-constant-asserts` "the 6th and LAST company-* member"; three later README lines and the registry all contradict it
    - Candidate A3 -- ARCHITECTURE.md presents `PROMPT_LEARNINGS_BUDGET_CHARS` as an active bound; it is arithmetically unreachable on the live path
    - Candidate B1 -- `foundry recover`: does the work this loop PRESERVED still apply?
    - Candidate B2 -- `foundry roadmap-record`: ask the record brakes BEFORE committing
    - Candidate B3 -- `foundry now`: distinguish an iteration IN FLIGHT from one that finished
    winner: B1
    ship: PUSHED 100cf2f
  iter-214
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- extend the on-disk leak brake from `tests/**/*.py` to the whole shipping population
    - Candidate A2 -- deliver a role-addressed operator directive only to the role it names
    - Candidate A3 -- (placeholder, being measured) price the idle tail of a cap-killed stage
    - Candidate B1 -- the pinned LEARNINGS head tells every stage that a LIVE product is retired
    - Candidate B2 -- the pinned head's ARCHIVE boundary does not survive rendering, so 16 of the 19 bullets every stage reads are spent directives that look live
    - Candidate B3 -- pin the README's negative-existence claims so the next artifact cannot silently falsify them
    winner: A1
    ship: PUSHED 5624fac
  iter-213
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse the three code-identical test-quality summary dataclasses onto one shared base
    - Candidate A2 -- the same collapse one rung up: the three `Company*` per-axis roll-up classes
    - Candidate A3 -- TBD (measuring)
    - Candidate B1 -- a per-product FAST test command for the non-tester stages
    - Candidate B2 -- shrink the fresh-clone cost the final gate pays twice per iteration
    - Candidate B3 -- TBD (measuring stalled-attempt waste)
    stubs: 1 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: B1
    ship: PUSHED 2678ad5
  iter-212
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the release gate reads the `GAP:` claim that `roles/pm.md` already forces every PM to write
    - Candidate A2 -- the ten `company-*` roll-ups say "no enabled products" when you hand them the wrong config
    - Candidate A3 -- route `losses` to the owner each cause names, on a surface a human already runs
    - Candidate B1 -- collapse `test_quality_cli`'s duplicated inline composition onto the existing `gather_test_quality` seam
    - Candidate B2 -- extract the 4x byte-identical iteration-window preamble into one `_iteration_window` seam
    - Candidate B3 -- retire the three per-axis company roll-up verbs in favour of the general `company-test-quality`
    winner: B1
    ship: PUSHED 96f1f47
  iter-211
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the only sanctioned dispatcher launcher is untracked, hidden in `.git/info/exclude`, while two tracked docs teach the invocation that killed a 68-shift brain
    - Candidate A2 -- a year-less `strptime` makes the stage-duration digest silently empty on leap day, and Python 3.15 turns that into every day
    - Candidate A3 -- `foundry doctor`, the one verb a role card runs every iteration, reports NOT READY from inside every stage, on a check no stage can satisfy
    - Candidate B1 -- roles/reviewer.md runs the composite test-quality scan on this iteration's own new test file
    - Candidate B2 -- roles/pm.md consults `live-lag --json`, so the stage that CHOOSES the next feature knows which surfaces are live
    - Candidate B3 -- `save-work --json`: give the one verb the loop actually runs a machine-readable payload, and correct its stale adoption comment
    winner: B1
    ship: PUSHED 467dc68
  iter-210
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry recoverable`: which preserved never-shipped work can still be retried
    - Candidate A2 -- `foundry unfailable-asserts`: the 4th test-quality lens gets a surface
    - Candidate A3 -- `foundry deadtail`: name the wall clock spent after a stage's artifact stopped growing
    - Candidate B1 -- a repo-wide public-safety brake over `tests/`, because the per-module self-check convention collapsed after iter 140
    - Candidate B2 -- `foundry doctor`'s roadmap-index advisory reports OK inside a 1,120-char band where the suite is already RED
    - Candidate B3 -- the record obligation has no operator surface at all: both oracles are consumed only by the suite
    winner: B1
    ship: PUSHED 615b435
  iter-209
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- the roadmap advertises a SHIPPED item as open work, and contradicts its own ledger doing it
    - Candidate B1 -- a spec doc still headed "not yet implemented" after 2.5 of its 6 phases went live
    - Candidate C1 -- five product-config fields exist only in code, including both knobs that switch on the gap feed
    - Candidate B1 -- a structured live-lag verdict + `foundry live-lag --json`
    - Candidate B2 -- `foundry unfailable-asserts [--json]`: the 4th test-quality lens, dormant since iter 186
    - Candidate B3 -- a tri-state triage verdict: tell "no contest" apart from "winner unreadable"
    winner: B1
    ship: PUSHED b30b00a
  iter-208
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- price the stalled-tester tax and make the declared test command non-silent
    - Candidate A2 -- cap-saturation ranking replaces a WARN that fires on 9 of 10 stages
    - Candidate A3 -- resumable tester evidence ledger (mirror the final gate's VERIFIED: ledger)
    - Candidate A1 -- README's per-verb DORMANT status field misreports live call sites
    - Candidate B1 -- "the five invariants" has three rosters and no resolvable one
    - Candidate C1 -- a stale verb-count figure that every existing brake is blind to
    winner: A1
    ship: PUSHED 7e8e6a5
  iter-207
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse the `exit_code` x4 hand-copy onto one module-level function
    - Candidate A2 -- one anchored-sentinel TOKENIZER retires the last 2 of the 5 gate parsers
    - Candidate A3 -- collapse the `to_dict` x3 duplicate (the largest single deletion available)
    - Candidate B1 -- the prompt pays 8,000 chars for 10 truncated lessons when 9,615 buys 7 whole ones under the SAME budget
    - Candidate B2 -- stage-times splits cap-saturated seconds into dead tail vs destroyed-at-the-wall
    - Candidate B3 -- optional per-product fast stage check command, dormant, full suite reserved for the isolated tester and the gate
    winner: A1
    ship: PUSHED 8d66a1e
  iter-206
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the public-safety scan gains a consumer BEFORE the gate
    - Candidate B1 -- doctor reports whether the committed leak-guard is actually armed
    - Candidate C1 -- the release gate gets its first GAP: consumer (documented phase 3)
    - Candidate A -- collapse the `exit_code` x4 roll-up group (roadmap item (q)'s named next bite)
    - Candidate B -- collapse the `render` triplet on the three test-quality Summary classes (item (x)'s named next bite)
    - Candidate C -- extract the shared `ACTION:` prologue, and do NOT reuse the sentinel core
    winner: A1
    ship: PUSHED 6752dcb
  iter-205
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the gate's tester-verdict helper answers "no tester report" when handed a directory path
    - Candidate A2 -- a reviewer CHANGES_REQUIRED with no BLOCKING finding still buys a fix round
    - Candidate A3 -- the repo-root read-only guard watches three files the running loop itself writes
    - Candidate B1 -- every subparser gets a one-line `help=`, kept honest by a derived brake
    - Candidate B2 -- `doctor --json`, so the one verb a role card runs every iteration stops being scraped
    - Candidate B3 -- tester.md consumes the four test-quality detectors that exist to grade its own output
    winner: A1
    ship: REVERTED
  iter-204
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry behavior-trace`: report which numbered spec behaviors shipped with no test that names them
    - Candidate A2 -- `foundry retry-debt`: name the preserved-but-unlanded work, because today only a human remembers it
    - Candidate A3 -- `foundry shifts`: read the dispatcher's own ledger, which 658 shifts later nothing has ever read
    - Candidate B1 -- a meta-brake on "newest-ness" pins in tests/, keyed on LAST/MAX claims rather than on iteration literals
    - Candidate B2 -- the outcomes ledger stops recording a cap-killed checkpoint as a red suite
    - Candidate B3 -- enforce the one rule roles/reviewer.md already states: no CHANGES_REQUIRED without a BLOCKING finding
    winner: A1
    ship: PUSHED 9a70305
  iter-203
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- commit the canonical dispatcher launch, and make the docs stop teaching the invocation that killed a 68-shift brain
    - Candidate A2 -- make the invariant SET derived, so "five hard-won invariants" cannot disagree with the six bullets it points at
    - Candidate A3 -- `docs/artifacts.md` claims to be a running catalog; it has one entry and has never been updated
    - Candidate B1 -- classify the SHIP DIFF's added lines, the escalation bite the code itself names as next
    - Candidate B2 -- `foundry stops`: name every halt sentinel, its age, and the reason inside it
    - Candidate B3 -- `foundry relands`: a ledger of preserved rescue patches and which still apply
    winner: B2
    ship: REVERTED
  iter-202
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- move the gate's cold-clone verification earlier so a revert becomes a fix
    - Candidate A2 -- retire dead chars from the pinned digest head
    - Candidate A3 -- price and cut redundant full-suite runs per iteration
    - Candidate B1 -- the roadmap STATUS line is 3 iterations stale, and its brake is a floor pinned to iteration 185
    - Candidate B2 -- README says the CLI has 48 verbs; it has 50, and the existing figure brake cannot see the sentence
    - Candidate B3 -- three artifacts name three different sets of "the invariants", and one of them is in every stage prompt
    winner: B1
    ship: PUSHED 890d4cf
  iter-201
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- three byte-identical sentinel verdict parsers collapse onto one rule
    - Candidate A2 -- one `company-*` subparser helper replaces 9 hand-copied flag declarations
    - Candidate A3 -- retire the quadratic `company-*` preamble comments, which have already decayed into two contradictory claims
    - Candidate A -- recent-vs-all-time DELTA on the `stage-budget:` line
    - Candidate B -- a prose-only deadtail advisory in the stage prompt (dormant first bite)
    - Candidate C -- put SECONDS on the lost-work accounting
    winner: A1
    ship: REVERTED
  iter-200
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- the watchdog's resurrection writes the `dispatcher.out` that four shipped surfaces read
    - Candidate A2 -- `roles/pm.md` must answer the repetition brake, the way iter 197 made it answer `GAP:`
    - Candidate A3 -- give `foundry agents` its first consumer, so house rules reach the repo fresh agents read
    - Candidate B1 -- placeholder pending measurement
    stubs: 1 of 4 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED 16857fe
  iter-199
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the brain scan stops reporting 3 dispatchers when ONE brain is running
    - Candidate A2 -- a failed process scan must not license a second brain
    - Candidate A3 -- the loop's own freeze brake gives two different answers in one iteration
    - Candidate B1 -- grade the GAP: answer inside the linter the PM card ALREADY runs, instead of minting a verb
    - Candidate B2 -- the mandated GAP: answer is recorded ONLY in a gitignored file
    - Candidate B3 -- the layer filter every PM prompt is scoped by is unvalidated and was set against a 16-record register
    winner: A1
    ship: REVERTED
  iter-198
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry gap-check`: print the gap-claim verdict for an iteration's spec
    - Candidate A2 -- `foundry unfailable-asserts` (+ `--json`): give the 4th test-quality lens a surface
    - Candidate A3 -- a committed `evals/` corpus + pure replay runner for the loop's own gate parsers
    - Candidate B1 -- the brain scan stops reporting 3 dispatchers when ONE brain is running
    - Candidate B2 -- ship a TRACKED, repo-agnostic launcher under `scripts/` that fails CLOSED
    - Candidate B3 -- `preship` names the revision it verified and the uncommitted work it is blind to
    winner: B3
    ship: PUSHED d4172e9
  iter-197
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE.md credits iteration 194 twice for the gate wiring that shipped as 195
    - Candidate A2 -- `docs/artifacts.md` calls itself "a running catalog" and reports 1 of 5 products, at 10 iterations
    - Candidate A3 -- the invariants doc never names `preship`, the only step that can BLOCK a push, nor its asymmetric rule
    - Candidate B1 -- `foundry unfailable-asserts [--json]`: give the 4th test-quality lens a CLI
    - Candidate B2 -- `foundry gap-check --config <cfg> --spec <file> [--json]`: is a `GAP:` claim traceable?
    - Candidate B3 -- a role-targeted operator directive channel with its own budget
    winner: B2
    ship: PUSHED 642ae0b
  iter-196
    lenses: performance-and-throughput, narrative-and-docs
    - A1 -- an expired session gets its own failure kind, checked BEFORE the `timeout` needle
    - A2 -- stop buying attempts 2-4 for a failure no retry can heal
    - A3 -- `retry-value`: price every ladder rung by what it has ever rescued
    - Candidate A1 -- ARCHITECTURE.md credits the live final gate to iteration 194, which never shipped
    - Candidate B1 -- the roadmap's own STATUS line is stale by two shipped iterations
    - Candidate C1 -- the index lists item (k) as STILL OPEN and, 50 lines later, as DE-LISTED
    winner: A1
    ship: PUSHED a72c8aa
  iter-195
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse the `exit_code` x4 identical Company roll-up bodies onto one shared body
    - Candidate A2 -- collapse the `to_dict` x3 identical bodies -- the same win with no `property()` trick
    - Candidate A3 -- retire the SECOND roadmap budget: two constants, two dataclasses, two verdicts become one
    - Candidate C1 -- stage-times prices the post-checkpoint tail (wall clock burned after the deliverable's last write)
    - Candidate A1 -- audit the write-early OUTCOME, not the card: the contract holds everywhere except the remediation stages
    - Candidate B1 -- price the digest payload every attempt pays for, and make digest_truncations > 0 visible
    winner: unparsed (pm.md present)
    ship: PUSHED e63e14b
  iter-194
    lenses: integration-and-adoption, simplification-and-deletion
    - A1 -- the PM card must ANSWER the gap feed it already receives (`GAP:` line, graded by the linter the card already runs)
    - A2 -- the committed decision log says `winner: unknown` for iterations that DID pick, and cannot tell that from "no contest"
    - A3 -- the lag reporter that would ask the operator to restart has no caller, and its own iteration-scoped guard forbids one
    - B1 -- collapse the 5 anchored-sentinel gate parsers onto one shared rule
    - B2 -- the `Company*` `render` triplet, which no roadmap item owns
    - B3 -- retire the 2 SPENT operator directives riding in every stage prompt
    winner: B1
    ship: REVERTED
  iter-193
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- a pre-bulk-verb stray inventory: name every untracked+unignored path that `git add -A` would stage and `git clean -fd` would destroy
    - Candidate B1 -- an atomic write seam, starting with the rescue patch that `revert_repo` writes seconds before it destroys the tree
    - Candidate C1 -- a tested enumerator for the reviewer's BLOCKING findings, so the release gate stops hand-rolling the query
    - Candidate B1 -- the PM must ANSWER the gap register it now reads, and the decision log records the answer
    - Candidate B2 -- `foundry gaps [--config C] [--limit N] [--json]` plus a `doctor` gap-register line
    - Candidate B3 -- feed the dispatcher's live-but-silent story meter, using the producer verb that already ships
    winner: B1
    ship: unknown
  iter-192
    lenses: new-capability, hardening/DX
    - Candidate A1 -- wire `pm_gap_block` into `build_prompt` and opt `_platform` in
    - Candidate A2 -- `foundry gaps [--config C] [--layer L] [--limit N] [--json]`
    - Candidate A3 -- `gap-evidence`: emit DRAFT register records from the loop's own kills
    - Candidate B1 -- retire the gate's ad-hoc substring rule: wire `ship_decision`, reading the kill fact off the attempt logs
    - Candidate B2 -- a PROBE HYGIENE rule in all 8 role cards, enforced by a pure card audit + live brake
    - Candidate B3 -- close the tester-verdict helper pair's argument-type trap
    winner: A1
    ship: PUSHED de9d946
  iter-191
    lenses: narrative-and-docs, new-capability
    - Candidate A -- retire the 4 stale `foundry.py:NNNN` line pointers for symbol anchors, plus a brake
    - Candidate B -- `docs/artifacts.md` claims to be a running catalog and reports one product with pre-generalization figures
    - Candidate C -- ARCHITECTURE.md never records the gate rule with the largest measured cost, nor its dormant successor
    - Candidate A -- `foundry steer`: the first WRITE path to the steering channel, with a delivery proof
    - Candidate B -- `foundry recurrence`: the 431 losing scout candidates nothing has ever read
    - Candidate C -- grade a role's ARTIFACT against its own card, the way `lint-spec` grades the PM's
    winner: A3
    ship: PUSHED 648f5b3
  iter-190
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- stage-times reports cap saturation in SECONDS, and says so in its verdict
    - Candidate A2 -- wire the dormant ship_decision so a cap-killed final gate retries instead of reverting
    - Candidate A3 -- every stage prompt carries its own measured pacing line on attempt 1
    - Candidate B1 -- ARCHITECTURE's gate invariant documents the post-push verify and never names `preship`, the only step that can BLOCK a push
    - Candidate B2 -- `roles/final.md` credits `parse_ship_action` for a branch the loop actually takes with a whole-file substring test
    - Candidate B3 -- "five hard-won invariants" disagrees with the six the doc it summarises actually lists
    winner: A1
    ship: PUSHED 23f32c2
  iter-189
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- two argparse helpers retire 33 duplicated `--config` declarations
    - Candidate A2 -- collapse the byte-identical methods in the 10-class `Company*` roll-up family
    - Candidate A3 -- retire the 6 spent roadmap index blocks the detector already names
    - Candidate B1 -- `stage-burn`: measure the wall-clock spent AFTER the output file stops changing
    - Candidate B2 -- price the digest, the one payload every stage pays for
    - Candidate B3 -- derive a per-stage wall-clock deadline from measured medians (the `final` precedent)
    winner: B1
    ship: PUSHED 35919b4
  iter-188
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- teach the story meter the register's `prd.json` key, so the dispatcher's already-live hook stops reading "unparseable"
    - Candidate A2 -- gap-radar phase 1, built on measured bytes: FIVE contract corrections, three of them new
    - Candidate A3 -- give the fleet's highest-kill stage the diff-scoping verb it already ships: `gate-scope` into `roles/tester.md`
    - Candidate B1 -- three of the five gate-sentinel parsers collapse onto one anchored-token helper
    - Candidate B2 -- the `exit_code` property written four times becomes one module-level function
    - Candidate B3 -- retire the dominated 60,000-char roadmap budget, so ONE wall guards the index
    winner: A2
    ship: PUSHED 8634b02
  iter-187
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- a pure "killed mid-verification" vs "refused to ship" disposition for the ship gate
    - Candidate B1 -- report an enabled team that the RUNNING dispatcher never saw
    - Candidate C1 -- make `rescues` say WHEN work was last lost, so a healthy loop stops reading red
    - Candidate B2 -- gap-radar phase 1 (`gather_gaps` / `gap_advice` / `pm_gap_block`), read the register JSON directly rather than the uninstalled CLI
    - Candidate B3 -- an adoption ratchet: 45 of 50 shipped CLI verbs have no in-loop consumer
    - Candidate B4 -- inject the test-quality verdict into the tester prompt: 9 scanners the test-writing stage never consults
    winner: absent (no pm.md)
    ship: unknown
  iter-186
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry mutation-probe`: the offline, deterministic half of roadmap item 6
    - Candidate A2 -- `foundry heartbeat`: is the IN-FLIGHT stage still writing, or alive-but-broken?
    - Candidate A3 -- `foundry deadtail`: the wall clock burned after a stage's artifact stops growing
    - Candidate B1 -- `unfailable-asserts`: the 4th test-quality lens, with a LIVE known-bad in tests/
    - Candidate B2 -- guard the ambient-tree PRECONDITION class that turned a green ship post-release BROKEN
    - Candidate B3 -- fold the leak guard into a foundry verb so its exit code cannot be lost in a pipe
    winner: B1
    ship: PUSHED b291238
  iter-185
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- retire roadmap item (p): its stated defect is measurably closed and its figure drifted twice
    - Candidate A2 -- docs must anchor on symbols, not line numbers: 10 of 10 source line citations in docs/ are wrong
    - Candidate A3 -- the decision log asserts ignorance it does not have: 4 of 4 unknown winners are parse failures
    - Candidate B1 -- the push-target guard is PROSE, not code: nothing compares the declared target to the repo's real remote
    - Candidate B2 -- price the DEAD TAIL: the wall clock a stage burns after its required artifact stops growing
    - Candidate B3 -- the story meter has a producer and a reader but NOTHING can advance it
    winner: A1
    ship: PUSHED d1c4589
  iter-184
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A -- `stage-times --limit N`, so the PM's required sizing line prices the CURRENT loop
    - Candidate B -- a `deadtail` report: wall-clock paid AFTER the required artifact stopped growing
    - Candidate C -- price live-lag as a RUN RATE, not a count
    - Candidate B1 -- the invariant doc never names 4 of the 5 verbs the role cards order, incl. `preship`, the one gate that can BLOCK a push
    - Candidate B2 -- "the five invariants" contradicts the six bullets it points at, on four surfaces, with no check
    - Candidate B3 -- five stale present-tense figures in README index prose; make the verb count derived
    winner: B1
    ship: PUSHED 7a8e388
  iter-183
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse the three `gather_*` test-quality scanners onto one shared body
    - Candidate B1 -- collapse the `render` triplet on the three test-quality Summary classes
    - Candidate C1 -- delete the duplicated pinned-head region scan behind `learnings_digest`
    - Candidate B1 -- dispatcher re-execs itself when its loaded foundry.py is stale
    - Candidate B2 -- surface each product's measured suite wall-time to the tester
    - Candidate B3 -- ration the lessons window per role so it covers >1 iteration
    winner: A1
    ship: PUSHED a11b0c0
  iter-182
    lenses: integration-and-adoption (iteration 182), simplification-and-deletion (iteration 182)
    - Candidate A1 -- the reporter seat and STATUS_REPORT.md are unreachable on the path this company actually runs
    - Candidate B1 -- make `foundry agents` non-destructive so item 3's on-ramp becomes runnable at all
    - Candidate C1 -- the tester card consumes the shipped weak-assertion scan it currently ignores
    - Candidate B1 -- one anchored-sentinel rule instead of five
    - Candidate B2 -- the `exit_code` property written four times becomes one function
    - Candidate B3 -- archive the four spent migration notes before the index wall reverts an iteration
    winner: B1
    ship: PUSHED ae0dbd3
  iter-181
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- doctor's learnings-head WARN names the WORST truncated bullet
    - Candidate A2 -- reconcile the two gauges that price the 600s wall and disagree ~7x
    - Candidate A3 -- (placeholder, refining) tests whose domain is `git ls-files`
    - Candidate B1 -- the periodic reporter hand-parses what 8 ledger verbs already answer
    - Candidate B2 -- the reviewer has never been shown the test-quality scanner
    - Candidate B3 -- the `agents` default mode would clobber TRACKED source, and it blocks item 3
    winner: A1
    ship: PUSHED ec0ade8
  iter-180
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `doctor` gains a 5th drift line: the live brain's TEAM ROSTER is stale, and nothing can say so
    - Candidate A2 -- `restore-work`: the framework saves the work its abort path destroys and still cannot give it back
    - Candidate A3 -- make the ship ledger tell in-flight, stranded, and forbidden-token apart
    - Candidate B1 -- the gate ledger reads the wrong tester report: 27 iterations render `tester: FAIL` for rounds that PASSED and shipped
    - Candidate B2 -- re-scope the 27 every-suite byte-freeze guards to an AST/symbol invariant (roadmap item (o))
    - Candidate B3 -- the roadmap index sits 869 chars from a hard wall that reverts a verified iteration for a docs-only reason, and the automated paydown is exhausted
    winner: B1
    ship: PUSHED 55d6640
  iter-179
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- Commit the revert-and-re-land runbook; today its only copy is gitignored
    - Candidate A2 -- ARCHITECTURE.md prices the 30-minute timeout and never mentions the 600-second kill the loop actually survives
    - Candidate A3 -- Three committed artifacts, three different rosters of "the invariants" -- and the divergent one is inlined into every stage prompt
    - Candidate B1 -- `restore-work`: the framework can SAVE the work its abort path destroys and cannot RESTORE it
    - Candidate B2 -- `push-target`: nothing in 18,352 lines checks that the declared push target is the repo git would actually push to
    - Candidate B3 -- name the committed artifacts the pipeline rewrites, so a test stops pinning a moving target
    winner: B1
    ship: PUSHED c32d099
  iter-178
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A2 -- stop the unfinished-checkpoint tester chain from re-paying a whole stage
    - Candidate A3 -- price post-deliverable agent time, and re-scope de-listed item (i) to the report-only stages
    - Candidate A1 -- the learnings digest is 87% of every prompt, and it is over budget while truncating
    - Candidate B1 -- the committed decision log tells GitHub that two shipped iterations never shipped
    - Candidate B2 -- ARCHITECTURE.md never names 4 of the 5 verbs the role cards mandate
    - Candidate B3 -- the roadmap-record duty is named in the PM's card and in no card that outlives it
    winner: B1
    ship: REVERTED
  iter-177
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse `exit_code` x4 in the findings-family roll-ups onto one shared function
    - Candidate B1 -- one anchored-sentinel helper behind the 5 gate parsers
    - Candidate C1 -- two flag helpers retire 33 hand-copied `--config` and 13 `--json` declarations in `main()`
    - Candidate A2 -- inherit `-n auto` from `pyproject.toml` addopts: 71.21 s -> 24.17 s suite, measured green
    - Candidate B2 -- re-price the post-last-write tail: it is 23.56 h and it is NOT where item (i) says it is
    - Candidate C2 -- price the per-stage prompt, the one cost paid on every single attempt
    winner: A2
    ship: PUSHED a5da0f7
  iter-176
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- `foundry adoption`: a derived verb-consumption ledger
    - Candidate B1 -- make `foundry agents` stop silently planting a file in the release diff
    - Candidate C1 -- give the PM's size self-check the measured stage budget, via a role-card line
    - Candidate A1 -- collapse the three `gather_*` test-scanners onto one parametrised gatherer
    - Candidate B1 -- one anchored-sentinel parser instead of four hand-maintained ones
    - Candidate C1 -- retire the frozen-literal allowlist that gates the README-index brake
    winner: C1
    ship: PUSHED 59ce9f4
  iter-175
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- One shared README-index rule in foundry.py, plus a tests/-WIDE guard whose domain is not one file
    - Candidate A2 -- Report WHICH steering bullets never reach a stage prompt (3,198 chars are being cut right now)
    - Candidate A3 -- A calibrated tests/ guard against preconditions on gitignored or ambient tree state
    - Candidate B1 -- roles/pm.md runs `foundry doctor` before it specs (apply the proven preship wiring to the best unconsumed verb)
    - Candidate B2 -- write the one missing file that four shipped consumers are all waiting on (`prd.json`)
    - Candidate B3 -- `--json` on `doctor`, closing the machine-readable contract where it matters
    winner: A1
    ship: PUSHED dff23fc
  iter-174
    lenses: new-capability, hardening/DX
    - Candidate A1 -- `foundry roster`: one verb that says whether every configured team can actually load
    - Candidate A2 -- `foundry delisted`: surface the "do not re-propose" record the scouts cannot see
    - Candidate A3 -- `foundry ignore-source`: is a path ignored PORTABLY, or only on this machine?
    - Candidate B1 -- a genuinely RED retry report must re-enter the fix-tests repair pair, not fall through to the release gate
    - Candidate B2 -- the revert path must name the FOREIGN untracked paths `git clean -fd` is about to delete
    - Candidate B3 -- fail fast on the stale-IPC attempt signature instead of burning the whole retry ladder
    winner: B3
    ship: PUSHED c51c6e3
  iter-173
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- VISION claims "five invariants"; ARCHITECTURE documents six
    - Candidate A2 -- the rescue-recovery runbook exists nowhere a future reader looks
    - Candidate A3 -- `DIRECTIONS.md` prints `ship: unknown` where it knows something narrower
    - Candidate B1 (primary) -- `foundry losses`: name WHY work was lost, not just how often
    - Candidate B2 -- `foundry iteration --iter NN`: one command for "what happened in that iteration"
    - Candidate B3 -- `company-rescues`: the fleet sibling the iter-168 docstring already deferred
    winner: B1
    ship: REVERTED
  iter-172
    lenses: performance-and-throughput (iteration 172), narrative-and-docs (iteration 172)
    - Candidate A1 -- per-stage CAP-PINNED RATE, because the shipped median gauge is saturated
    - Candidate A2 -- (see refined file)
    - Candidate A3 -- (see refined file)
    - Candidate B1 -- the artifact catalog has no entry for the biggest artifact the foundry has built
    - Candidate B2 -- the committed decision log says "unknown" about ships the repo can prove
    - Candidate B3 -- three code comments still name the fixed scout lens pair the rotation retired
    stubs: 2 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: unknown
  iter-171
    lenses: simplification-and-deletion, performance-and-throughput (iteration 171)
    - Candidate A1 -- collapse the five gate sentinel parsers onto one anchored-last-line rule
    - Candidate A2 -- roadmap item (q) next bite: hoist the x4 identical scanner `exit_code`
    - Candidate A3 -- one order-preserving `to_dict` template for the 7 roll-ups whose key order matches
    - Candidate B1 (primary) -- Price the stale-brain lag in reclaimable hours, from the log the loop already writes
    - Candidate B2 -- Re-measure post-last-write dead time PER STAGE, because the de-listing that killed it may be narrower than written
    - Candidate B3 -- Charge the tester's 120 s-stall retries to the suite, not to the ladder
    winner: B1
    ship: unknown
  iter-170
    lenses: integration-and-adoption (iter 170), simplification-and-deletion
    - Candidate A1 -- fold the dormant `roadmap_spent_blocks` into `doctor`'s `roadmap-index:` line
    - Candidate A2 -- name the foundry checkout in every stage prompt's `## Context` block
    - Candidate A3 -- make `test-quality` trustworthy enough for a role card to consume
    - Candidate B1 -- one arity-explicit sentinel helper replaces the rule written 5 times in the gate parsers
    - Candidate B2 -- collapse the x4 identical `exit_code` bodies onto one shared function (roadmap item (q)'s next bite)
    - Candidate B3 -- the 9 company verbs' identical flag declarations collapse onto two helpers, proven by byte-exact `--help`
    winner: A3
    ship: PUSHED a9a982e
  iter-169
    lenses: hardening/DX -- iteration 169, integration-and-adoption -- iteration 169
    - Candidate A1 -- `foundry ship-landed`: ask the SERVER whether the ship commit is public, so an ambiguous push is never read as a gate failure
    - Candidate A2 -- the steering-head budget gets a NEAR-WALL band: warn at 122 chars of headroom, not after the operator directives are already gone
    - Candidate A3 -- catch the missing per-iteration oracle at the earliest repairable stage (roadmap item (c))
    - Candidate B1 -- make the README verb index a DERIVED contract, and land the two entries it is missing (roadmap item (p))
    - Candidate B2 -- `foundry doctor --json`, and put the framework's own health verb into the documented health-check recipe
    - Candidate B3 -- the reporter seat has never run in the dispatcher era; give the re-grounding report a producer that is not the frozen dispatcher
    winner: B1
    ship: PUSHED b7febf2
  iter-168
    lenses: new-capability, hardening/DX
    - Candidate A1 (primary) -- `foundry salvage`: the rescue patches nothing has ever read, now growing one per iteration
    - Candidate A2 -- the health surface reports 26% of the hard kills, because a rescued kill looks like a clean success
    - Candidate A3 -- `foundry inflight`: which stage is running right now, and how much of its 600 seconds is gone
    - Candidate B1 (primary) -- the committed decision log names the REJECTED candidate as the winner in 7 of 64 rows, and the PM card is why
    - Candidate B2 -- the head row of the decision log can never say whether it shipped, and it says "unknown" rather than "pending"
    - Candidate B3 -- give the final gate a verb that writes the ship token, so a placeholder cannot be typed
    winner: A2
    ship: PUSHED be7d6eb
  iter-167
    lenses: narrative-and-docs, new-capability
    - Candidate A -- the pinned steering head broadcasts a claim this repo falsified 48 iterations ago
    - Candidate B -- retire two false dormancy claims inside ProductConfig, gated by a claim-vs-reader scan
    - Candidate C -- close the README command index against the shipped verb extractor
    - Candidate B1 -- `foundry salvage`: an inventory of the rescue patches nothing has ever read
    - Candidate B2 -- `foundry sentinels`: read the control plane instead of trusting a claim about it
    - Candidate B3 -- `foundry plan`: price the next iteration before spending the shift on it
    winner: B1
    ship: PUSHED 0253a24
  iter-166
    lenses: performance-and-throughput (iter 166), narrative-and-docs (iter 166)
    - Candidate A1 -- suite headroom and slope, priced against the 120s wall before it is crossed
    - Candidate A2 -- the four live-smoke fleet scans cost 22% of the suite and contribute nothing in a clone
    - Candidate A3 -- re-price the parallel suite (roadmap item k), whose stated precondition has since shipped
    - Candidate B1 -- close the README verb index with ONE derived rule; two shipped verbs are documented nowhere
    - Candidate B2 -- the roadmap index is ~3 iterations from reverting an iteration for a docs-only reason, and its own growth figure is unreproducible
    - Candidate B3 -- the committed decision log cannot say which scout won, and its own card is why
    winner: B2
    ship: PUSHED 44c80b1
  iter-165
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- eight per-product CLI printers collapse onto one shared thin-printer body
    - Candidate B1 -- one anchored-sentinel reader replaces five hand-copied gate parsers
    - Candidate C1 -- eight company verdict methods hoist onto the base class they already share
    - Candidate B1 -- price the stale brain in EXCESS SLEEP HOURS, and let a restart zero it
    - Candidate B2 -- the learnings digest is 88% of every stage prompt; budget it by SHARE
    - Candidate B3 -- the two scouts are 23.8% of all agent time for a slate that is 5/6 discarded
    winner: A1
    ship: PUSHED 349c77e
  iter-164
    lenses: integration-and-adoption (iter 164), simplification-and-deletion (iter 164)
    - Candidate A1 -- Close the README verb index with ONE derived rule (two shipped verbs are documented NOWHERE)
    - Candidate A2 -- A role card runs the composite test-quality scan on THIS iteration's own new test file
    - Candidate A3 -- Doctor gains a stage-budget headroom line, so the #1 cause of lost shifts reaches the preflight
    - Candidate B1 -- Retire the `exit_code` x4 hand-copy via a shared property, WITHOUT touching the MRO (roadmap item (q), next bite)
    - Candidate B2 -- One `tests/_shared.py` retires 38 hand-copied `_snapshot_tree` definitions
    - Candidate B3 -- Retire the `FAST_RETRY_KINDS` special case into the general `KIND_RETRY_LADDERS` rule
    winner: A3
    ship: PUSHED a552767
  iter-163
    lenses: hardening/DX -- iteration 163, integration-and-adoption (iteration 163)
    - Candidate A1 (primary) -- a near-wall WARN band for the pinned steering head, mirroring the shipped roadmap-index shape
    - Candidate A2 -- a decidably-scoped fresh-clone-safety guard over tests/, calibrated two-sidedly
    - Candidate A3 -- doctor's oldest check tells the operator a variable name, and separates "never configured" from "configured but gone"
    - Candidate B1 (primary) -- give the dormant `save-work` verb its first real consumer: one runnable line in `roles/engineer.md` (+ `roles/fix.md`)
    - Candidate B2 -- the adopter's status on-ramp points at a file no mode ever writes; re-route it to the shipped `status` verb and brake the class
    - Candidate B3 -- a TRACKED, repo-agnostic launcher that gates on `single-brain` (fail-CLOSED), so a fresh clone can start the loop safely
    winner: B1
    ship: PUSHED fb3e1d1
  iter-162
    lenses: new-capability, hardening/DX
    - Candidate A1 (primary) -- `foundry save-work`: an abort rescue that runs in a fresh process, so live-lag cannot mute it
    - Candidate A2 -- the ship ledger gets a category for an ABANDONED iteration, so destroyed work is countable
    - Candidate A3 -- verbatim retry of iteration 161's `doctor stops:` line, with both known defects pre-solved
    - Candidate B1 -- the steering-head doctor line gets the headroom WARN its sibling already has
    - Candidate B2 -- an assertion-shaped brake on ambient-tree preconditions (roadmap item (s))
    - Candidate B3 -- one whole-output WARN assertion becomes line-scoped, plus a meta-brake
    winner: A1
    ship: PUSHED 8d01fb5
  iter-161
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- retire the four DORMANT claims their own wiring outran, behind a call-site checker
    - Candidate A2 -- the two shipped CLI verbs that no human-facing doc names, plus a coverage guard
    - Candidate A3 -- stop the two frozen figures that git can already contradict
    - Candidate B1 -- the health surface cannot see a STOP sentinel, so a halted team reports OK
    - Candidate B2 -- `foundry attempts`: read the attempt EVIDENCE in the state dir, not the dispatcher log
    - Candidate B3 -- `foundry salvage`: is any reverted iteration's work still recoverable?
    winner: B1
    ship: unknown
  iter-160
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- share one AST parse across the 4 live-smoke CLI tests
    - Candidate A2 -- re-price roadmap item (k) parallel suite now that preship exists
    - Candidate A3 -- stage-times reports wasted agent-SECONDS, not just attempt counts
    - Candidate B1 -- the retry ladder is DERIVED from `retry_delay` into both docs, checked line-by-line
    - Candidate B2 -- README's `# N.` command index gains its two missing verbs, behind ONE derived completeness rule
    - Candidate B3 -- ARCHITECTURE.md's ship sequence names the pre-push clone gate, guarded by "a verb a role card orders a stage to run must be documented"
    winner: B1
    ship: PUSHED 9fca86e
  iter-159
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- collapse the nine `company-*` argparse registrations onto one flat loop
    - Candidate A2 -- cap the README Quickstart entry prose against its own `--help`
    - Candidate A3 -- replace the 28-case pre-`load_config` if-chain with one dispatch table
    - Candidate B1 -- parse each test file ONCE and share the tree across the three test-quality lenses
    - Candidate B2 -- gather the test-file list once per product instead of three times
    - Candidate B3 -- retire the two spent 2026-08-04 OPERATOR-SET blocks from the pinned steering head
    winner: B1
    ship: PUSHED fa6483e
  iter-158
    lenses: integration-and-adoption, simplification-and-deletion
    - A1 -- `live-lag` is the only high-value verb whose report exists ONLY as prose: give it `--json` over a frozen record
    - A2 -- `new-product` births a product with a live story meter (the `prd.json` consumer chain has been starved since iter 12)
    - A3 -- wire the dormant config lint into `preflight`, the launch surface an operator already runs
    - B1 -- Retire the roadmap index's superseded blocks: it sits 2,902 chars from a live suite wall
    - B2 -- One sentinel grammar is implemented four times: collapse the verdict parsers
    - B3 -- Three false-green scan gatherers differ only in the detector: parameterise one
    winner: B1
    ship: PUSHED 66bb1f8
  iter-157
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- `foundry roadmap-archive`: a measured, verbatim section-move verb for the index budget
    - Candidate A2 -- the stage prompt carries the product config path, so `--config` verbs in role cards are runnable
    - Candidate A3 -- a timed-out stage attempt keeps the child's partial output instead of a 25-char stub
    - Candidate B1 -- `launch_dispatcher.sh` gates on the shipped `preflight` verb instead of its own fail-open `pgrep`
    - Candidate B2 -- the USAGE.md controls cheat-sheet migrates off raw-file reading, and one row points at a file that has NEVER existed
    - Candidate B3 -- `live-lag` is the one verb whose machine verdict must be scraped from its own prose; give it a structured payload + `--json`
    winner: A2
    ship: PUSHED 6895601
  iter-156
    lenses: new-capability (iter 156), hardening/DX (iter 156)
    - Candidate A1 -- `foundry steer`: a supported writer for the pinned operator steering head, delivery proven by the consumer's own parser
    - Candidate A2 -- `foundry stop`: a structured pause verb over the two STOP sentinels, with `--list` across the fleet
    - Candidate A3 -- `foundry resume-work`: surface and re-apply the abort patches the loop already saves
    - Candidate B1 -- `preship`: run the verifier's environment as a gate BETWEEN the commit and the push
    - Candidate B2 -- a calibrated brake on ambient-tree preconditions in `tests/` (roadmap item (s))
    - Candidate B3 -- make the per-iteration behavior test a CHECKED precondition (roadmap item (c))
    winner: B1
    ship: PUSHED 9ba9b4b
  iter-155
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- Derive the retry-ladder figures in ARCHITECTURE.md / CONTINUOUS.md from the constants, plus a live drift brake
    - Candidate B1 -- One derived README-verb-index rule, replacing iteration 117's hand-written per-verb assertion, and the missing `new-product` entry
    - Candidate C1 -- Correct the two stale claims iteration 154's release gate deferred, at their exact recorded sites
    - Candidate A1 -- `foundry sentinels [--json]`: make the control plane's CONTENT readable, and give it a consumer
    - Candidate B1 -- A forensic witness block on every no-output attempt log -- plus a MEASURED FALSIFICATION of the standing fix
    - Candidate C1 -- `foundry recover [--json]`: make a reverted iteration's preserved patch findable and its retry decidable
    winner: unparsed (pm.md present)
    ship: PUSHED c82e5c9
  iter-154
    lenses: performance-and-throughput (iteration 154), narrative-and-docs
    - A1 -- Make the tree-snapshot test bounded: 6574-file double walk, 3rd slowest test, and flaky by design
    - B1 -- Parallel suite for the build stages only, on a fresh 2.63x measurement (roadmap item (k))
    - C1 -- Shrink the payload every attempt pays: the pinned head is 92.5% full and part of it is spent
    - A1 -- ARCHITECTURE.md and CONTINUOUS.md price ONE retry ladder; the code ships THREE, and the documented one fires for 17% of real retries
    - B1 -- 46 CLI verbs, 46 numbered README entries, and `new-product` appears NOWHERE in the README
    - C1 -- the budget that actually kills stages is documented in 8 agent prompts and 0 human-facing docs
    winner: A1
    ship: PUSHED 18d28ee
  iter-153
    lenses: simplification-and-deletion, performance-and-throughput (iteration 153)
    - A1 -- one counts mixin retires 27 hand-copied properties across the 9 company roll-up classes
    - B1 -- state the dispatch-order rule once, delete the 20 restatements accreted inside main()
    - C1 -- the eight single-product report printers collapse onto one shared printer
    - Candidate B1 -- collapse the 5 near-duplicate live-smoke tests onto one cached fixture
    - Candidate B2 -- a measured suite wall-time budget with a doctor line
    - Candidate B3 -- TBD (refining)
    stubs: 1 of 6 candidate line(s) are write-early placeholders, not measured candidates
    winner: A1
    ship: PUSHED 6430ba4
  iter-152
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- doctor grows a fourth drift line so the stage-budget WARN reaches the operator
    - Candidate A2 -- the brain scan counts processes that only MENTION the dispatcher
    - Candidate A3 -- the launch wrapper gates on the shipped preflight instead of its own pgrep
    - Candidate B1 -- the shared roll-up body absorbs the three `company_*_cli` stragglers
    - Candidate B2 -- 39 byte-identical copies of `_snapshot_tree` become one shared test helper
    - Candidate B3 -- retire the `FAST_RETRY_KINDS` special case into the general per-kind ladder
    winner: B1
    ship: PUSHED 4067258
  iter-151
    lenses: hardening/DX -- iteration 151, integration-and-adoption (iteration 151)
    - Candidate A1 -- capture the implementation diff before `revert_repo` hard-resets it
    - Candidate A2 -- one total text-read seam, replacing four inconsistent guard idioms
    - Candidate A3 -- price the 120s silence watchdog, the wall that is actually killing stages
    - Candidate B1 -- one derived rule for the README command index, plus the one verb missing from it
    - Candidate B2 -- one dispatcher-liveness probe, and make the launcher consult the gate that exists
    - Candidate B3 -- feed the story meter the dispatcher already reads every shift
    winner: A1
    ship: PUSHED bc86d58
  iter-150
    lenses: new-capability, hardening/DX
    - Candidate A1 -- read-only `foundry stops`: make a PAUSED company visible
    - Candidate A2 -- `foundry exhaustion`: flag a team that has run out of real work
    - Candidate A3 -- product build-readiness probe before a new repo burns shifts
    - Candidate B1 -- name the 120 s stall ceiling as a constant and give the suite a countdown to it
    - Candidate B2 -- put the anti-stall testing discipline into roles/tester.md, policed by a live brake
    - Candidate B3 -- a foundry-side forensic header on every attempt log
    winner: A1
    ship: unknown
  iter-149
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- ARCHITECTURE section 3 "Resilience" tells the truth about retry timing: real per-kind ladders plus the binding ~600s cap
    - Candidate A2 -- the prompt-inlined quality_bar stops naming two invariants that do not exist
    - Candidate A3 -- one derived README verb-index rule, replacing a per-verb literal that can only ever police one verb
    - Candidate B1 -- `foundry stop` / `foundry resume`: give the STOP control plane a CLI that forces owner, reason and lift condition
    - Candidate B2 -- `foundry retry-advice`: name WHY an iteration did not ship, and whether it is re-doable verbatim
    - Candidate B3 -- `foundry roadmap-record`: write BOTH roadmap records atomically, or write neither
    winner: A2
    ship: PUSHED d47275a
  iter-148
    lenses: performance-and-throughput, narrative-and-docs -- iteration 148
    - A1 -- stage-times reports a failure-KIND ledger and prices the retry sleep
    - A2 -- a slope-triggered suite-growth advisory, not a fixed 120 s wall
    - A3 -- bound the digest share of the stage prompt
    - Candidate B1 -- two design docs price a retry ladder that misdescribes 130 of 151 real retries
    - Candidate B2 -- the ~600s agent-CLI cap, the constraint that shaped all 8 role cards, is explained in no design doc
    - Candidate B3 -- the prompt-inlined quality_bar names two invariants ARCHITECTURE.md does not have
    winner: A1
    ship: PUSHED 525783a
  iter-147
    lenses: simplification-and-deletion (iteration 147), performance-and-throughput
    - Candidate A1 -- finish iteration 146: the last three `company_*_cli` bodies become thin wrappers too
    - Candidate A2 -- one shared body behind the three test-scan gatherers
    - Candidate A3 -- one pure `sentinel_remainder` behind the five gate-sentinel parsers
    - Candidate B1 -- anchored review-gate trigger: stop firing a fix-review pass on an APPROVE
    - Candidate B2 -- live-lag is 25 iterations, so every shipped throughput fix is inert
    - Candidate B3 -- reclaim the engineer stage's in-stage verification cost
    winner: B1
    ship: PUSHED 5811610
  iter-146
    lenses: integration-and-adoption (iteration 146), simplification-and-deletion
    - Candidate A1 -- the reviewer card runs a shipped test-quality diagnostic
    - Candidate A2 -- `live-lag --json`, with the WARN outcome derived from the same token as the exit code
    - Candidate A3 -- the dormant RESTART_NEEDED flag gets its first LEGAL producer, in `watchdog.py`
    - Candidate B1 -- collapse the six byte-identical `company_*_cli` bodies into one shared body + six thin wrappers
    - Candidate B2 -- delete 27 byte-identical copies of `_snapshot_tree` into one shared test helper module
    - Candidate B3 -- retire the superseded 60,000 wall's three live-index brakes, so one file has one wall
    winner: B1
    ship: PUSHED b8116d9
  iter-145
    lenses: hardening/DX, integration-and-adoption (iteration 145)
    - Candidate A1 -- the roadmap brake that actually reverts an iteration is a bare literal; the budget the tools report is 7,313 chars too generous
    - Candidate A2 -- `build_prompt` still recomputes the digest that iteration 144 extracted; make the drift IMPOSSIBLE instead of merely detectable
    - Candidate A3 -- `foundry stage-times` never says WHY a stage died, and the retry waits it cannot see cost 13.25 h of sleep in 6.35 days
    - Candidate B1 -- `foundry status` reports the stage-budget WARN it already has an alarm for
    - Candidate B2 -- give iteration 24/28's launch gate its first real consumer: a tracked, portable launcher
    - Candidate B3 -- the operator cheat-sheet migrates from the manual way to the shipped verbs, with a drift brake
    winner: A1
    ship: PUSHED e461577
  iter-144
    lenses: new-capability (iteration 144), hardening/DX
    - Candidate A1 -- read-only `foundry prompt`: render the exact bytes a stage receives
    - Candidate A2 -- read-only `foundry stops`: enumerate and validate the STOP control plane
    - Candidate A3 -- preserve partial stage output: dormant streaming attempt-log core (bite 1 of 2)
    - Candidate B1 -- the anti-stall test discipline moves from the rotating learnings head into the four cards that mandate a suite run
    - Candidate B2 -- a missing `tests/test_iterNN*.py` becomes repairable instead of fatal (roadmap item (c), still open)
    - Candidate B3 -- re-scope the 27 control-path freeze guards from a path byte-diff to a symbol invariant (roadmap item (o))
    winner: A1
    ship: PUSHED a001c40
  iter-143
    lenses: narrative-and-docs (iteration 143), new-capability
    - Candidate A -- ARCHITECTURE's Resilience invariant states a retry ladder the code stopped using two shipped iterations ago
    - Candidate B -- four artifacts claim "five invariants" and name three different sets, including the one every platform prompt carries
    - Candidate C -- the README command index, the record of every shipped CLI verb, silently skipped the verb iteration 137 shipped
    - Candidate B1 -- stage-level resume of an abandoned iteration (report-only bite 1)
    - Candidate B2 -- give the fleet's shipped progress meter its first data: generate a `prd.json`
    - Candidate B3 -- a machine-readable per-attempt evidence envelope
    winner: B2
    ship: PUSHED ad632e0
  iter-142
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate A1 -- optional fast in-stage test command; the gates keep the declared serial one
    - Candidate A2 -- bounded open-items view of the roadmap, so the repeated read stops costing 53,415 chars
    - Candidate A3 -- a timed-out attempt keeps its transcript
    - Candidate B1 -- the card mandates a `foundry` command that does not exist
    - Candidate B2 -- the Resilience bullet still prices one retry ladder, and never names the cap that actually kills stages
    - Candidate B3 -- the prompt-inlined `quality_bar` names two invariants that exist in no document
    winner: B1
    ship: PUSHED ad23b2c
  iter-141
    lenses: simplification-and-deletion (iteration 141), performance-and-throughput (iteration 141)
    - Candidate A1 -- restore the 583 over-moved chars and pay for them by archiving a superseded section
    - Candidate A2 -- collapse seven byte-identical rollup constructors into one general rule
    - Candidate A3 -- compact eight stacked STATUS paragraphs into one watermark line plus live clauses
    - Candidate B1 -- restart-on-lag detector: 19 shipped iterations are NOT executing in the live brain
    - Candidate B2 -- concurrent scout stages behind a default-off flag (measured 476s = 14.1% of an iteration)
    - Candidate B3 -- windowed throughput report so a per-stage regression is visible while it happens
    winner: B1
    ship: PUSHED 7042af6
  iter-140
    lenses: integration-and-adoption (iteration 140), simplification-and-deletion (iteration 140)
    - Candidate A1 -- preflight, the launch gate, drops both drift lines doctor prints, incl. an 18-iteration-stale brain
    - Candidate A2 -- the dispatcher roster is the one config nothing lints, and the only linter gives it destructive advice
    - Candidate A3 -- iter-09's AGENTS.md renderer has produced zero artifacts in 131 iterations
    - Candidate B1 -- collapse the nine company_*_cli bodies; the executable variation is 5 lines, not 37
    - Candidate B2 -- archive the completed roadmap prose; the index is 4.5 iterations from failing the suite
    - Candidate B3 -- one general last-line sentinel parser replaces five special cases (139 lines)
    winner: A2
    ship: PUSHED a621ade
  iter-139
    lenses: hardening/DX, integration-and-adoption
    - Candidate A1 -- the two gate role cards still order the behavior that lost four iterations
    - Candidate A2 -- parse_triage_winner reads the winner ids the PMs actually write
    - Candidate A3 -- an attempt log that describes itself, so a 600s kill leaves evidence
    - Candidate A1 -- every stage prompt carries the one foundry-CLI invocation that actually works
    - Candidate B1 -- the operator's launcher gates on the composite preflight verdict
    - Candidate C1 -- foundry agents renders an AGENTS.md that exists nowhere; give it a real reader
    winner: A1
    ship: PUSHED 3e17d63
  iter-138
    lenses: new-capability, hardening/DX
    - Candidate A -- foundry trust: name the verdicts no transcript ever backed
    - Candidate B -- foundry verify: is main deployable RIGHT NOW, without waiting for a ship
    - Candidate C -- foundry sentinels: the pause control plane has no read-out
    - Candidate B1 -- make the PM card's two MANDATED foundry commands actually runnable from a stage
    - Candidate B2 -- doctor reports NOT READY on a healthy fleet (false alarm in the pre-flight verb)
    - Candidate B3 -- the pinned prompt head is CORRUPTED in delivery, not merely over budget
    winner: B3
    ship: PUSHED ff0aa10
  iter-137
    lenses: narrative-and-docs, new-capability
    - A1 -- Docs price the retry ladder at one ladder; 83.6% of real failures now draw a different one
    - B1 -- The quality bar inlined into every stage prompt names two invariants ARCHITECTURE.md has never defined
    - C1 -- The public artifacts catalog credits the foundry with 1 product; it has shipped 4, one of them to completion
    - B1 -- `foundry pin`: delivery-verified operator steering, because a hand-written pin can silently delete the entire steering channel
    - B2 -- `foundry new-product`: the VISION's headline promise has no command, and the documented recipe fails with exit 1
    - B3 -- `foundry retire`: the sentinel control plane is invisible to git and to the health probe
    winner: B2
    ship: PUSHED f2e5239
  iter-136
    lenses: performance-and-throughput (iteration 136), narrative-and-docs
    - A1 -- Activate-on-lag: make the live brain execute the retry pricing it already shipped
    - A2 -- Run the two independent PM scouts concurrently instead of back-to-back
    - A3 -- Cut the suite from 46.6 s to 17.0 s so the silent-command stall cannot reach 120 s
    - Candidate B1 -- Retire the spent operator directives; both artifacts still say the discovery loop was never built
    - Candidate B2 -- The invariants doc still prices a retry ladder the code stopped using two iterations ago
    - Candidate B3 -- The PM role card mandates a command that cannot run
    winner: B1
    ship: PUSHED 1c4568a
  iter-135
    lenses: simplification-and-deletion (iteration 135), performance-and-throughput
    - A1 -- Collapse the Company{WeakTests,ConstantAsserts,SkippedTests} triplet onto one shared frozen base
    - A2 -- Replace the duplicated argparse flag boilerplate in main() with three shared arg-adders
    - A3 -- Roadmap item (i), narrowed to the six same-signature company_*_cli bodies
    - B1 -- Make the quality-check command parallel: 46.84s -> 16.76s per verify
    - B2 -- Put the `stalled` failure kind on the fast retry ladder: 3.8h of fleet-wide sleep -> 0.4h
    - B3 -- Give the inlined learnings digest a TOTAL character budget, not two stacked ones
    winner: B2
    ship: PUSHED 9dc9849
  iter-134
    lenses: integration-and-adoption (iteration 134), simplification-and-deletion (iteration 134)
    - Candidate A1 -- `lint-config` reports a typo'd config key as a FINDING (exit 1), not as "cannot read config" (exit 2)
    - Candidate A2 -- name the runnable foundry CLI in every stage prompt, so 40 shipped verbs stop being unreachable
    - Candidate A3 -- the committed decision log records WHICH candidate won (and refuses to invent one)
    - B1 -- collapse the nine near-identical `company_*` roll-up CLI bodies into one shared seam
    - B2 -- consolidate the 26 every-suite control-path freeze guards into one
    - B3 -- retire the completed discovery-loop directive to a short, accurate stub
    winner: A1
    ship: PUSHED d4b1599
  iter-133
    lenses: hardening/DX, integration-and-adoption
    - A1 -- Finish the decision log's WINNER half: marker precedence, and drop the cross-validation nobody needs
    - A2 -- Two of the six live scout lenses are defined; the other scout in THIS iteration is running an undefined one
    - A3 -- Name the auth failure kind: the loop currently retries, and then re-enters, a wall only a human can move
    - B1 -- The push contract with an adopted repo is prompt-only: verify it against the real remote before the shift
    - B2 -- The house rules never reach the adopted repo: wire the AGENTS.md refresh (roadmap item 3, bite 2)
    - B3 -- Strangler step 3: the stage retry path delegates to the public library (integration, not a copy)
    winner: A2
    ship: PUSHED b6774f9
  iter-132
    lenses: new-capability (iteration 132), hardening/DX
    - Candidate A1 -- Finish the decision log's WINNER half: a strict-fallback, cross-validated triage-winner rule
    - Candidate A2 -- `foundry new-product`: turn the VISION's "point it at any git repo" into an actual command
    - Candidate A3 -- Record the REJECTED alternative and the reason it lost -- the half of bite 4 that never shipped
    - B1 -- Re-anchor the every-suite freeze-guard meta-test on guard BEHAVIOR, not the exact guard name
    - B2 -- Define the 4 undefined scout lenses in roles/pm_scout.md, bound to the pool by a suite test
    - B3 -- Ground-truth the test gate: an earned PASS with no oracle file on disk
    winner: B1
    ship: PUSHED 65c428e
  iter-131
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- Teach the decision log the candidate-heading shapes scouts actually write (32 of 135 slates currently render as zero candidates)
    - Candidate A2 -- Define the 4 undefined scout lenses, and retire the fixed a/b mapping three tracked docs still assert as fact
    - Candidate A3 -- Pin the README verb catalog with a suite test, so a missing verb fails at the tester instead of at the gate
    - Candidate B1 -- Recover a killed stage's real transcript from the agent CLI's own artifact store, since streaming its stdout provably cannot work
    - Candidate B2 -- Let the loop say "this box needs a human": name an auth failure kind and stop the product instead of burning the shift
    - Candidate B3 -- `foundry new-product`: make the VISION's "point it at any git repo" an actual command
    winner: A1
    ship: PUSHED 1f9353a
  iter-130
    lenses: performance-and-throughput (iteration 130), narrative-and-docs
    - Candidate A -- give `stalled` its own retry ladder (fast first retry, long thereafter)
    - Candidate B -- first-write telemetry: probe whether the deliverable exists mid-attempt
    - Candidate C -- fix the mandatory-tooling tax every PM stage pays (verified live this run)
    - Candidate B1 -- The scout role card defines 2 of the 6 live lenses; half of all iterations run BOTH scouts on an undefined lens
    - Candidate B2 -- The decision log silently drops what it cannot parse: 8 of 54 scout slates render as ZERO candidates
    - Candidate B3 -- "Shipped" is not "live": 8 shipped iterations are inert in the running brain and no artifact says so
    winner: B3
    ship: PUSHED a734465
  iter-129
    lenses: simplification-and-deletion, performance-and-throughput
    - A1 -- Collapse the nine `company_*_cli` bodies onto ONE generic roll-up driver (bite 1 = the six uniform ones)
    - A2 -- Table-driven registration for the nine `company-*` argparse blocks in `main()`
    - A3 -- Consolidate the 26 every-suite control-path freeze guards to one canonical guard (I MEASURED AWAY ITS MAIN SELLING POINT)
    - B1 -- Failure-kind-aware retry delay: stop paying a 10/20/40-minute rate-limit sleep for a stage that was killed by the 600 s cap
    - B2 -- Run the full-suite gate command in parallel (`-n auto`), and ONLY the full-suite command (I measured the obvious version and it is 5.7x SLOWER)
    - B3 -- Flatten the useless retry tail: attempts 3 and 4 won 2 of 547 stage-runs while costing 8.33 h of sleep
    winner: B1
    ship: PUSHED c9eb30d
  iter-128
    lenses: integration-and-adoption, simplification-and-deletion
    - Candidate A1 -- fail-closed unknown-key guard at config LOAD time
    - Candidate A2 -- deliver roadmap item 3's payoff: refresh AGENTS.md at ship time, leak-safely
    - Candidate A3 -- `foundry adopt`: one-command onboarding for a new repo
    - Candidate B1 -- collapse 26 duplicated every-suite freeze guards into ONE, and stop the meta-test that polices them from failing open
    - Candidate B2 -- delete the fail-silent winner heuristic in `parse_triage_winner`; read the PM's own PICK line
    - Candidate B3 -- collapse the 9-member `company_*_cli` clone family behind one parameterized fan-out
    winner: A1
    ship: PUSHED 54a8ecb
  iter-127
    lenses: hardening/DX — iteration 127 (CHECKPOINT, refining in place), integration-and-adoption -- iteration 127
    - Candidate A — route the test-gate trigger through ONE anchored seam
    - Candidate B — make every command a role card mandates actually runnable in a stage
    - Candidate C — repair a missing iteration test file at the earliest repairable stage
    - Candidate B1 -- surface the config keys `load_config` silently swallows
    - Candidate B2 -- refresh the product repo's AGENTS.md on ship (roadmap item 3, bite 2 of 2)
    - Candidate B3 -- `foundry init-product`: the missing onramp for a new repo
    winner: B1
    ship: PUSHED a476d7e
  iter-126
    lenses: new-capability -- iteration 126, hardening/DX -- iteration 126
    - Candidate A -- a first-class operator directive inbox (`DIRECTIVES.md`), race-free, injected into the PM lead prompt
    - Candidate B -- reverted-but-verified work becomes a platform artifact (`RETRY_AVAILABLE` advisory flag)
    - Candidate C -- `foundry adopt`: one-command product onboarding
    - Candidate B1 -- teach the test gate the difference between RED and UNFINISHED, and spend the repair round on the tester
    - Candidate B2 -- one anchored test-gate predicate instead of two unanchored copies
    - Candidate B3 -- make the checkpoint contract real in the cards: the TEST FILE is the artifact, and never emit a sentinel you have not earned
    winner: B1
    ship: PUSHED 2ee80ca
  iter-125
    lenses: narrative-and-docs, new-capability
    - Candidate A1 -- The scout role card defines 2 of the 6 rotated lenses, and three tracked docs still assert the retired fixed a/b lens mapping
    - Candidate A2 -- The decision log records `ship: unknown` for iterations that git PROVES shipped
    - Candidate A3 -- 7 of the 18 pinned-head directives will be delivered cut mid-sentence the moment the dispatcher restarts
    - Candidate B1 -- Retry iteration 121: its preserved patch still applies cleanly to HEAD, and only the missing test file blocked it
    - Candidate B2 -- A per-product FAST test command for the build stages, so the full suite stops being every stage's tax
    - Candidate B3 -- Make every stage budget-aware: give the prompt its wall-clock deadline plus this stage's own measured attempt history
    winner: B1
    ship: REVERTED
  iter-124
    lenses: performance-and-throughput, narrative-and-docs
    - Candidate C1 -- Parallelise the suite: `-n auto` via pytest-xdist in the quality bar
    - Candidate C2 -- Per-product `fast_test_cmd` for the build stages
    - Candidate C3 -- Bounded in-prompt code map (cut agent time-to-context)
    - Candidate B1 -- Close the roadmap contract's missing third leg: a shipped iteration with no Done-ledger row
    - Candidate B2 -- The decision log records `ship: unknown` for iterations that provably PUSHED
    - Candidate B3 -- The scout card defines 2 of 6 rotated lenses, and two tracked docs state the wrong mapping
    winner: B1
    ship: PUSHED 0b26349
  iter-123
    lenses: simplification-and-deletion, performance-and-throughput
    - Candidate A1 -- Collapse the 9 near-identical `summarize_company_*` roll-ups behind one parameterized helper
    - Candidate A2 -- Replace the 9 hand-copied `company-*` argparse blocks in `main()` with one declarative table
    - Candidate A3 -- Put a consumer registry on the CLI surface so the 39 verbs stop multiplying
    - Candidate B1 -- Failure-cause-aware retry delay (dormant classifier + policy + waste digest)
    - Candidate B2 -- Per-product `fast_test_cmd` for the build stages (dormant config field)
    - Candidate B3 -- Make the loop consume its own stage-times WARN (advisory flag, proven lifecycle)
    winner: B1
    ship: unknown
  iter-122
    lenses: integration-and-adoption (iteration 122), simplification-and-deletion (iteration 122)
    - Candidate A1 -- per-product FAST stage test command (`fast_test_cmd`) in the stage prompt
    - Candidate A2 -- make the foundry CLI actually invocable from inside a stage
    - Candidate A3 -- repair the adoption on-ramp (`USAGE.md` Recipe A), optionally behind a print-only `foundry onboard`
    - Candidate B1 -- Split PLATFORM_ROADMAP.md into a terse INDEX + PLATFORM_ROADMAP_ARCHIVE.md, with a char budget the SUITE enforces
    - Candidate B2 -- Collapse the 9 near-identical `summarize_company_*` roll-ups into one parameterized helper (bite 1 of the company-* de-duplication)
    - Candidate B3 -- Put a lid on the CLI surface: every registered verb must have a named consumer, or be an explicitly allow-listed human-operator tool
    winner: B1
    ship: PUSHED efddc28
  iter-121
    lenses: hardening/DX, integration-and-adoption
    - CANDIDATE A -- teach `run_stage` that a self-declared provisional artifact from a CRASHED attempt is not a finished stage
    - CANDIDATE B -- retry iteration 120 (the dispatcher stale-import adoption advisory), re-derived rather than re-applied
    - CANDIDATE C -- bound the 2.66 MB `LEARNINGS.md` by rotation into `LEARNINGS_ARCHIVE.md`
    - CANDIDATE A -- `stage_test_cmd`: let a product declare a stage-budget-safe check for the CAPPED agent stages
    - CANDIDATE B -- make the foundry's own CLI invocable from inside a stage
    - CANDIDATE C -- close the ACTIVATION gap on the shipped IPC endpoint self-heal (doc + `doctor` check)
    winner: A1
    ship: REVERTED
  iter-120
    lenses: new-capability, hardening/DX
    - Candidate C1 -- The loop cannot adopt its own shipped code: surface stale-import drift
    - Candidate C2 -- Never-silent unattended runs: a `notify_cmd` outbound hook
    - Candidate C3 -- `foundry goal`: an operator-intent channel with its own budget
    - H1 -- Name the CAUSE of a zero-output stage attempt (pure classifier + recorded elapsed/exit)
    - H2 -- Ship the WORKING `foundry` CLI invocation into every stage prompt
    - H3 -- Make the shipped IPC self-heal's DORMANCY visible (config-drift check via `preflight`)
    winner: C1
    ship: REVERTED
  iter-119
    lenses: narrative-and-docs, new-capability
    - Candidate C1 -- Define all six scout lenses in the scout card, and retire the dead two-lens mapping (with a pool-vs-card oracle)
    - Candidate C2 -- Stop the decision log silently dropping candidate slates (heading contract + a precise candidate-heading predicate)
    - Candidate C3 -- Split the README front door from its 37KB command reference (with a verb-coverage + size oracle)
    - Candidate B1 -- Attempt-aware retry: escalate the stage prompt after a zero-output attempt
    - Candidate B2 -- Per-product FAST build-stage test command (with its motivating evidence honestly expired)
    - Candidate B3 -- `foundry init`: scaffold a new product from a repo path in one command
    winner: B1
    ship: PUSHED 1fedfb5
  iter-118
    lenses: performance-and-throughput, narrative-and-docs
    - C1 -- Cause-aware retry backoff (classify the attempt failure, then pick the ladder)
    - C2 -- Close the `## Patterns` head exemption in the prompt char budget
    - C3 -- Per-product FAST build-stage test command (operator-proposed 2026-08-04)
    - B1 -- Make the tracked DIRECTIONS.md decision log survive the ship (defect fix)
    - B2 -- `foundry lint-docs`: a mechanical oracle for gate 5's "README is accurate"
    - B3 -- Split the README front door from the 43-entry command reference
    winner: C2
    ship: PUSHED (per git)
  iter-117
    lenses: new-capability, hardening/DX
    - Candidate C1 -- `foundry init`: the product-onboarding front door (bite 1 = pure scaffold renderer + read-only preview)
    - Candidate C2 -- `foundry pause <product> [--reason R]`: a guarded, well-formed per-team STOP writer (the offboarding verb, symmetric to init)
    - Candidate C3 -- `foundry goal "<text>"`: an append-only operator steering channel for the "weekly-defined goal"
    - Candidate B1 -- `foundry stage-times`: per-stage duration observability CLI (operator fix #2, priority-2 of three)
    - Candidate B2 -- `foundry doctor` stale-IPC-endpoint advisory (completes the iter-114 self-heal)
    - Candidate B3 -- fix `roles/pm.md` lint-spec invocation (kill a recurring per-PM-turn tax)
    winner: B1
    ship: PUSHED 705388a
  iter-116
    lenses: new-capability, hardening/DX
    - Candidate C1 -- Wire discovery bite 4b: append a dated decision block to a TRACKED DIRECTIONS.md on every scouted iteration
    - Candidate C2 -- `foundry init <repo> [--name N]`: the product-onboarding front door
    - Candidate C3 -- `foundry goal "<text>"`: an operator steering channel for the "weekly-defined goal"
    - B1 — `foundry doctor` stale-IPC-endpoint advisory (completes the iter-114 self-heal)
    - B2 — role-card `foundry lint-spec` invocation fix (DX paper-cut, prose + content-test)
    - B3 — preserve partial stage output on a 600s kill (operator fix #3)
    winner: C1
    ship: PUSHED ebcaff9
  iter-115
    lenses: new-capability, hardening/DX
    - Candidate C1 -- `foundry directions`: the DIRECTIONS.md decision-log render CLI (discovery bite 4a)
    - Candidate C2 -- `foundry init <target>`: one-command product onboarding scaffolder
    - Candidate C3 -- `foundry vision-check`: the INTENT-doc (VISION.md) linter
    - Candidate B1 — `foundry stage-times [--config C] [--json]`: per-STAGE attempt-duration digest + `STAGE_SOFT_BUDGET` WARN
    - Candidate B2 — extend `foundry doctor` with a stale-IPC-endpoint WARN check
    - Candidate B3 — prose-only DX fix: give `roles/pm.md` the WORKING `lint-spec` invocation
    winner: C1
    ship: PUSHED e54b5ab
  iter-114
    lenses: new-capability (iter 114), hardening/DX
    - Candidate 1 -- `foundry directions` : the human-readable decision log (bite 4)
    - Candidate 2 -- `foundry init <target>` : scaffold a new product onto any repo
    - Candidate 3 -- `foundry vision-check [--config C]` : validate a product's intent doc
    - Candidate B1 — Wire the dormant `resolve_agent_endpoint` into `run_stage` (self-healing agent IPC endpoint)
    - Candidate B2 — `foundry stage-times [--json]` read-only per-stage duration digest + `STAGE_SOFT_BUDGET` WARN
    - Candidate B3 — Fix the `roles/pm.md` `foundry lint-spec` PATH paper-cut (prose-only card fix)
    winner: B1
    ship: PUSHED 27b2bbb
  iter-113
    lenses: unknown
    - Candidate 1 -- Wire live lens rotation into the scout pre-phase (complete discovery bite 2)
    - Candidate 2 -- `foundry directions` + `DIRECTIONS.md` decision log (discovery bite 4)
    - Candidate 3 -- `foundry init <name> --repo <url>` product scaffolder
    - Candidate B1 -- `foundry stage-times [--json]`: read-only per-stage attempt-duration digest + soft-budget WARN
    - Candidate B2 -- Preserve partial stage output on timeout in `run_stage` (operator fix #3)
    - Candidate B3 -- Fix the `roles/pm.md` `foundry lint-spec` PATH paper-cut (prose-only)
    winner: B1
    ship: PUSHED 6956a53
  iter-112
    lenses: new-capability (iteration 112), hardening/DX (iteration 112)
    - Candidate C1 -- `foundry directions [--json]`: the decision-digest renderer (bite 4a, dormant-first)
    - Candidate C2 -- wire the 6-lens rotation into the LIVE scout phase (bite 2 completion)
    - Candidate C3 -- `foundry new-product --dry-run`: scaffold a product config for any repo
    - Candidate B1 -- put the WRITE-EARLY checkpoint rule in EVERY role card (roles/*.md)
    - Candidate B2 -- `foundry stage-times [--json]`: per-stage attempt-duration digest + soft-budget WARN
    - Candidate B3 -- re-wire `resolve_agent_endpoint` into run_stage's subprocess `env=` (the reverted-but-correct iter-111 fix)
    winner: B1
    ship: PUSHED e81b95e
  iter-111
    lenses: new-capability, hardening/DX
    - C1 (primary) — Bite 4a: DORMANT `render_directions_block` pure renderer + frozen `DirectionsRecord`
    - C2 — Bite 4a data source (prose-scan): DORMANT `directions_record_from_state(state_dir, plan)`
    - C3 — Bite 4a data source (structured contract): PM decision-footer + DORMANT `parse_decision_footer`
    - C1 — Wire `resolve_agent_endpoint` into `run_stage`'s subprocess env (IPC self-healing) [highest value]
    - C2 — `fast_test_cmd` per-product config field (DORMANT foundation)
    - C3 — Surface a stale inherited IPC endpoint as an operator early-warning (read-only) [weakest]
    winner: C1
    ship: REVERTED
  iter-110
    lenses: new-capability (iter 110), hardening/DX (iter 110)
    - Candidate slate (new-capability lens)
    - Candidate slate (hardening/DX lens)
    winner: C1
    ship: PUSHED d1becb6
  iter-109
    lenses: hardening/DX (iter 109)
    - Candidate C1 — Wire lens rotation into the LIVE scout pre-phase (discovery bite 2, the "pedal")
    - Candidate C2 — `DIRECTIONS.md` decision log, fully wired (discovery bite 4)
    - Candidate C3 — `DIRECTIONS.md` DORMANT foundation only (resume-safe de-risk split of C2)
    - Candidate C1 -- `resolve_agent_endpoint` pure resolver (DORMANT foundation, no wiring)
    - Candidate C2 -- strangler STEP 4: watchdog delegates to the library `decide`/`supervise`
    - Candidate C3 -- per-product `fast_test_cmd` config field (DORMANT foundation)
    winner: C1
    ship: unknown
  iter-108
    lenses: new-capability (iter 108)
    - Candidate C1 -- WIRE the lens rotation into the live scout pre-phase (bite 2 of 2)
    - Candidate C2 -- DIRECTIONS.md live decision-log append (bite 4)
    - Candidate C3 -- make the RUT directive actionable via recent-lens history
    - Candidate C1 -- Strangler STEP 4: watchdog.py delegates `decide` to the library
    - Candidate C2 -- Strangler STEP 2: dispatcher.py delegates scheduling to `Scheduler`
    - Candidate C3 -- Write-side lesson-size cap (directive + patchable constant)
    winner: C1
    ship: unknown
  iter-107
    lenses: new-capability (iter 107), hardening/DX (iter 107)
    - Candidate C1 -- Bite 2: deterministic lens-rotation pool (FULL slice)
    - Candidate C2 -- Bite 2 as a SPLIT: dormant foundation only (BITE 1 of 2)
    - Candidate C3 -- Bite 4: DIRECTIONS.md decision-log builder + read-only `foundry directions` reader (dormant)
    - Candidate C1 -- Strangler STEP 4: delegate watchdog decide/relaunch to the library
    - Candidate C2 -- Write-side lesson-size cap directive (constant + prompt-inline, NO CLI)
    - Candidate C3 -- Strangler STEP 2: dispatcher round-robin -> library Scheduler (high-value, higher-risk)
    winner: C1
    ship: PUSHED 1231993
  iter-106
    lenses: new-capability, hardening/DX
    - Candidate C1 -- Bite 3b: wire the novelty verdict into the PM stage (the pedal)
    - Candidate C2 -- Bite 2: deterministic 6-lens rotation pool
    - Candidate C3 -- Bite 4: DIRECTIONS.md decision log + `foundry directions` reader
    - Candidate C1 -- Strangler STEP 4: delegate `watchdog.decide` to the library
    - Candidate C2 -- Regression test: build_prompt inlines a CHARACTER-BOUNDED digest
    - Candidate C3 -- Cap new lesson-bullet size at the WRITE side (root-cause DX)
    winner: C1
    ship: PUSHED 875caed
  iter-105
    lenses: new-capability, hardening/DX
    - Candidate 1 -- `foundry novelty-check [--json]` (discovery bite 3, the repetition brake)
    - Candidate 2 -- `DIRECTIONS.md` decision log + `foundry directions [--json]` reader (discovery bite 4)
    - Candidate 3 -- deterministic lens-rotation pool (`PM_SCOUT_LENS_POOL` + iteration-seeded selector) (discovery bite 2)
    - Candidate 1 -- strangler STEP 4: watchdog.decide delegates to the library (the SAFEST single step)
    - Candidate 2 -- strangler STEP 3: the stage retry path delegates to run_with_retry (higher value, medium resume-risk)
    - Candidate 3 -- _truncate_lesson robustness guard + stale-comment correction (the diversity pick; honestly low-but-real value)
    winner: A1
    ship: PUSHED 21410d8
  iter-104
    lenses: new-capability (iter 104), hardening/DX (iter 104)
    - Candidate 1 (my strongest): `foundry novelty-check [--json]` -- the repetition brake
    - Candidate 2: `DIRECTIONS.md` decision log + `foundry directions [--json]` reader
    - Candidate 3: deterministic lens-rotation pool (the exploration mechanism)
    - Candidate 1 (my strongest): give `learnings_digest` a real CHARACTER budget
    - Candidate 2: strangler -- delegate ONE reliability primitive to the library
    - Candidate 3: cap lesson length at WRITE time (root-cause, defense in depth)
    winner: B1
    ship: PUSHED 2f6dd82
327 scouted iterations
