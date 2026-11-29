# Usage — pointing the foundry at work

Three recipes. All you ever write by hand is a `VISION.md` and a `config.json`;
the PM writes the roadmap on iteration 1 and the teams do the rest.

## Recipe A — build a brand-new product from an idea

```bash
# 1. Make the product repo (private first — trial-and-error freedom).
mkdir -p ~/projects/mytool && cd ~/projects/mytool
git init -b main
gh repo create mytool --private --source=. --remote=origin
# 2. Write the fixed intent. Keep it short; it is the guardrail, not the plan.
cat > VISION.md <<'V'
# mytool — <one-line what it is>
<2-4 sentences: who it's for, the single job it does, the quality bar,
 and any hard constraints (offline-only? deterministic? language?).>
V
git add -A && git commit -m "chore: seed vision" && git push -u origin main

# 3. Wire it into the foundry — scaffold the product config, then read its lint.
cd ~/projects/agent-foundry
uv run python foundry.py new-product --name mytool --repo ~/projects/mytool
#   writes products/mytool/config.json with every key spelled correctly, then lints
#   it and prints what is still missing (a fresh scaffold WARNs "vision path is
#   unset") plus a paste-ready dispatcher roster snippet.
#   Exit 0 clean / 1 an argument needs fixing / 2 refused (bad --name, or the file
#   already exists — re-run with --force to replace it).
#   Then edit: vision, and optionally roadmap, quality_ref, quality_bar.
#   The scaffold sets push_enabled false; flip it when you want the gate to push.

# 4. Run it.
uv run python foundry.py run --config products/mytool/config.json
```

The PM creates `PRODUCT.md` (the roadmap) on iteration 1 from your VISION, then
picks one small feature per iteration forever.

## Recipe B — improve an existing project

Same as A, but skip repo creation and set `repo` to the existing checkout. Two
cautions for brownfield code (see the `ai-brownfield-practices` skill):

- **Feedback loops first.** If the test suite is slow or thin, the teams are
  blind. Give the PM an early roadmap item to speed the suite and/or generate
  tests from real usage before piling on features. Set `test_cmd` to the
  project's actual fast check.
- **Steering.** Point `quality_ref` at a sibling repo whose conventions you
  want mirrored, and put hard constraints in `quality_bar`. Consider adding an
  `AGENTS.md` to the product repo so every fresh agent auto-reads the house rules.

## Recipe C — run the whole company continuously (recommended)

```bash
cd ~/projects/agent-foundry
cp foundry.config.example.json foundry.config.json
#   enable/disable teams, set priority (lower = earlier each round).
# Set your agent CLI FIRST — launch.sh has no default for FOUNDRY_AGENT_BIN and
# refuses to start without it. FOUNDRY_AGENT_ARGS is the argv list it gets, with
# a {prompt} placeholder.
export FOUNDRY_AGENT_BIN=/path/to/your/agent-cli
export FOUNDRY_AGENT_ARGS='["run", "--task", "{prompt}"]'
./launch.sh
```

The dispatcher runs the platform team (improves the foundry) and every enabled
product team, one iteration at a time, until you `touch STOP`. This is the
quota-safe way to have more than one team "always on."

`./launch.sh` is the supported way in — do not run `dispatcher.py` in the
foreground. It gates the launch on `foundry.py preflight` (refusing on both
NO-GO and CAUTION, so a broken environment or a second brain can never slip
through), then detaches: no controlling terminal, stdin on `/dev/null`, and both
output streams appended to `$FOUNDRY_LOG` (default: a file under `$TMPDIR`).
That is what stops a reaped terminal killing a healthy run, which it once did
after 68 shifts. Override `FOUNDRY_CONFIG` / `FOUNDRY_LOG` to move either path.

## Invoking from your agent, in plain language

Once this repo exists you can just say things like:

- *"Use the foundry to build a new CLI that does X"* → follow Recipe A.
- *"Use the foundry to keep improving <existing repo>"* → Recipe B.
- *"Run the foundry"* / *"keep the company running"* → Recipe C (launch the
  dispatcher as one backgrounded task; see CONTINUOUS.md).
- *"Stop the foundry"* → `touch STOP`.

## Controls cheat-sheet

| Want | Do |
|---|---|
| Launch the brain (detached) | `./launch.sh` (export `FOUNDRY_AGENT_BIN` first) |
| Stop everything | `touch ~/projects/agent-foundry/STOP` |
| Retire one team | `touch ~/projects/agent-foundry/products/<name>/STOP` |
| One iteration only | `foundry.py once --config <cfg>` |
| Scaffold a new product config | `foundry.py new-product --name X --repo ~/projects/X` |
| Dry-run (no push) | set `"push_enabled": false` in the product config |
| See a team's status | `foundry.py status --config <cfg>` |
| Re-ground after an absence | `foundry.py history --config <cfg> --limit 12` |
| See what shipped | `git -C <product repo> log --oneline` |
| See the shift log | `cat DISPATCH_LOG.md` |

Restart after the current shift (no lost work): `kill -USR1 <pid>`, with the pid from the
`drain armed: kill -USR1 <pid>` dispatch-log line. This DRAINS the dispatcher: the shift in
flight finishes, `drain honored after N shifts` is logged and it exits 0 at the next shift
boundary, whereas STOP abandons the iteration in flight. A dispatcher launched before
iteration 515 has no handler and DIES on SIGUSR1 (the default action), so restart such a
brain once with STOP first.

Machine-local operator knobs: `products/<name>/config.local.json` (gitignored) is THE home
for them, e.g. `{"auth_resume_max": 24}`. It is merged over the `config.json` beside it and
its keys win, EXCEPT the push-safety fields `push_enabled`, `repo` and `allowed_push_repo`:
the overlay is never reviewed, so it may turn push off (`"push_enabled": false`) but an
overlay `"push_enabled": true` over a tracked non-true value, or any change to `repo` /
`allowed_push_repo`, is ignored at load time (one `ignored <key>` stderr line per key; the
tracked value is kept). Put a push enable or a new push target in the tracked `config.json`.
An unknown key in the overlay fails closed exactly like one in `config.json` (prefix a key
with `_` to keep it a comment).

## Product config reference

Every key a `products/<name>/config.json` may hold, in declaration order. Any key may live in
either the tracked `config.json` or the gitignored `config.local.json` beside it, and the
overlay's value is used, except that an overlay may not escalate push: turning `push_enabled`
on, or changing `repo` / `allowed_push_repo`, from the overlay is ignored (turning push off is
allowed). An unknown key fails closed at load time, so a typo stops the team instead of being
silently ignored; prefix a key with `_` to keep it as a comment. Path values accept `~` and
`{FOUNDRY}` (the foundry checkout).

| Field | Default | Meaning |
|---|---|---|
| `name` | required | Product name; names the team and its `products/<name>/` work dir. |
| `repo` | required | Path to the product's git repo, the tree every stage edits. |
| `allowed_push_repo` | required | Repo basename the final gate is allowed to push; any other target is refused. |
| `branch` | `"main"` | Branch the final gate commits to and pushes. |
| `vision` | `""` | Path to VISION.md, the fixed product intent every stage stays inside. |
| `roadmap` | `""` | Path to the roadmap file the PM owns. |
| `prd` | `""` | Path to the prd.json machine roadmap; empty resolves to `prd.json` in `repo`. |
| `quality_ref` | `""` | Sibling repo whose conventions set the quality bar. |
| `test_cmd` | `"uv run pytest"` | Quality-check command; the full suite must pass before a ship. |
| `roles_dir` | `""` | Directory of role cards; empty resolves to `roles/` under the foundry checkout. |
| `work_root` | `""` | Team state dir (iteration state, logs, STOP); empty resolves to `products/<name>/` under the foundry checkout. |
| `learnings` | `""` | Learnings log path; empty resolves to `LEARNINGS.md` in `work_root`. |
| `staffing` | `""` | Staffing manifest path; empty resolves to `staffing.json` in `work_root`. |
| `quality_bar` | `""` | Free-form quality constraints inlined into every stage prompt. |
| `goal` | `""` | Optional operator goal rendered as one Context line for the PM and the two scouts only; empty changes no prompt; `lint-config` warns on a blank or over-cap goal. |
| `push_enabled` | `true` | Whether the final gate may push; `false` is a dry-run / review-only team. |
| `postrelease_enabled` | `true` | Whether each ship is re-verified from a throwaway fresh clone. |
| `setup_cmd` | `"uv sync"` | How the fresh-clone re-verify installs dependencies. |
| `smoke_cmd` | `null` | Optional smoke command for the fresh-clone re-verify; `null` skips it. |
| `dual_pm_scouts` | `true` | Two-scout PM pre-phase; `false` runs the single-PM lead only. |
| `gap_register` | `""` | Directory holding an external `gaps/*.json` register; empty turns the feed off. |
| `gap_layers` | `[]` | Stack layers kept from the gap register; empty keeps every layer. |
| `practice_register` | `""` | Directory holding an external practice `DIGEST.md`; empty turns the feed off. |
| `notify_cmd` | `""` | Shell command fired when a hold needs a human or post-release raises HOTFIX_NEEDED.md; empty sends nothing. Test it with `foundry notify-test`. |
| `auth_resume_max` | `0` | Re-runs of the same stage after an auth hold; `0` keeps one hold then fail. |
