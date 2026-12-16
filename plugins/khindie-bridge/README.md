# Khindie Bridge plugin

Khind's kit for staff who build work apps with Claude Code. It merges khindie-bridge (the maker
workflow) with the Khindie Bridge referee (hooks and checks). Install it at user scope so it applies
to every project; the installer in the toolkit zip does this.

```
/plugin install khindie-bridge@khindie
```

## Skills

- `khindie-bridge`: the maker workflow. Interview in plain-language rounds, decision record, app folder
  with local git, build with the maker's named tool or a default path (website, Laravel web app, phone
  PWA, Electron, Power Platform, Python job), guardrails.
- `build-safely`: the company's eight rules, in every project.
- `ready-check`: smoke checks, the automated referee check, a code review and the maker's click-through,
  with a READY or NOT READY verdict.
- `handover`: business owner sign-off, handover pack, gate check and the handover zip for the readiness gate.
- `always-on`: checks the toolkit is on for every project and fixes it if not.

## Hooks

- SessionStart: briefs Claude on the rules, notices app folders, expired personal apps and compaction,
  and keeps the always-on rules in the user-level CLAUDE.md.
- PreToolUse on Write, Edit, Read, Grep, Bash and PowerShell: blocks secrets in files, commands and
  commits, reading secret files, reading whole data files, and pushing apps or adding remotes in the
  Apps folder; asks before public uploads, serving to other devices, database wipes and deleting or
  discarding work in the Apps folder.

## Scripts

Run through `scripts/run.sh`, which finds Python 3.8+ on Windows, macOS and Linux:
`new_app.py`, `env_tool.py`, `ready_check.py`, `make_handover_zip.py`, `secret_scan.py`, `always_on.py`.

Company values are in `company/settings.md`. Requires Python 3.8+ and Git (Git for Windows on Windows).
