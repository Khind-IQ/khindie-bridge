# Khindie Bridge 2.0: design notes

For maintainers. The maker-facing guide is the Apps folder README the toolkit writes; the Group IT
guide is the top-level README.

## Where each part came from

| Part | Source | Change in 2.0 |
|---|---|---|
| Interview, three core questions, rounds, risk level, playback, questionnaire | khindie-bridge 3.0.0 | Technical choices follow the maker's named tool; playback mentions approved routes |
| Decision record, handover pack | bridge, as adapted by toolkit 1.1.1 | Record gains "Approved data routes"; handover part B item 2 records the maker's tool |
| Build standard, UI standard, smoke checks | bridge | Adds Power Platform and Python paths, approved routes, logging, docs kept current |
| Eight rules, data classification | toolkit 1.1.1 | Rule 3 points to the approved routes in company settings |
| Hooks and detection rules | toolkit 1.1.1 | See CHANGELOG; Apps-folder rules added from bridge's guardrails |
| README, RUNBOOK, DATA-INVENTORY | toolkit 1.1.1 | Created for every app by `new_app.py` |
| Ready check | toolkit's handover_check + bridge's checks | Gate mode enforces the readiness-gate rules |
| Handover zip | both | Refuses unless the gate check passes; scans git history |
| Always-on rules in user CLAUDE.md | toolkit 1.1.1 | Rules text v2 |

## Decisions (December 2026, Zulkifli Zin)

1. **Technology**: the tool the maker names wins (toolkit rule). Claude never raises technical choices
   itself; with no named tool it picks one of six default paths. A maker's choice is logged and shown to
   the review team in handover part B, because Group IT hosts Laravel and PostgreSQL.
2. **Scope**: hooks and workflow apply in every project (toolkit rule). The always-on block in the user
   CLAUDE.md sends any new work app to khindie-bridge; apps still live in the Apps folder.
3. **Live data**: approved routes are allowed while prototyping (toolkit rule), with app-specific
   least-privilege accounts from Group IT. Claude never reads real records, enforced for data files.
4. **Platforms**: Windows and macOS, Claude Code only. Hooks are Claude Code features, so the skill no
   longer installs into other agents.

## What is enforced and what is instructed

| Rule | Enforced by | Instructed in |
|---|---|---|
| No secrets in files, commands, commits | guard.py, pre-commit hook, ready check, zip | build-safely, khindie-bridge |
| No reading `.env`, keys, credentials | guard.py (Read, Grep, Bash, PowerShell) | khindie-bridge |
| Header row only for data files | guard.py (Read, Grep, shell readers) | khindie-bridge, build.md |
| No push or remote for apps | guard.py (inside the Apps folder) | khindie-bridge |
| No deleting the maker's work | guard.py asks (Apps folder) | khindie-bridge |
| Local only, no tunnels or public uploads | guard.py asks | khindie-bridge |
| No database wipes after real data | guard.py asks | build.md |
| Readiness gate requirements | ready_check.py --gate, make_handover_zip.py | handover skill |
| Interview, default paths, UI standard, sample data | ready check warnings, the readiness gate | khindie-bridge, build.md |

Interpreter one-liners that read data (for example pandas printing rows) and database queries that
print rows can't be caught reliably by a hook; they stay instructions.

## Testing

- `python3 -m unittest discover dev/tests`: hooks and scripts, in a sandbox per test.
- `claude plugin validate . --strict` from the package root.
- `installer/install.sh` can be tested on macOS or Linux with `CLAUDE_CONFIG_DIR` and
  `KHINDIE_INSTALL_DIR` pointing at throwaway folders; `install.ps1` the same way on Windows.
- `dev/evals/evals.json` and `trigger-queries.json`: run each prompt in a fresh Claude Code session
  with the plugin installed and compare against the expected behaviour.
