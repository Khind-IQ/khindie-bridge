# Changelog

## 2.0.0 (2026-12-16)

Merges khindie-bridge 3.0.0 into the Khindie Toolkit plugin, renamed khindie-bridge.

- The maker workflow is khindie-bridge's: plain-language interview rounds, three core questions in the
  maker's own words, decision record, risk level, playback, business owner questionnaire, UI standard,
  smoke checks and the maker's click-through. The `start` skill is replaced by `khindie-bridge`.
- Technology: the tool the maker names wins. Otherwise Claude picks silently from six default paths:
  website, Laravel web app, phone PWA, Electron, Power Platform flow, Python data job.
- Real company data only through the approved routes listed in `company/settings.md`; Claude never
  reads real records.
- New scripts: `new_app.py` (app folder, documents, git, pre-commit check, first commit; merges a
  framework scaffold), `env_tool.py` (see and set `.env` settings without showing values).
- `ready_check.py` (was `handover_check.py`) adds bridge's checks (smoke tests, Prototype badge, no
  databases or imports tracked in git) and a `--gate` mode: Team or sensitive route, complete handover
  pack, recorded sign-off, no open questions, everything committed, no secrets in git history.
  `make_handover_zip.py` refuses unless the gate check passes.
- Hooks: commits are checked after `cd`, with `git -C` and with `commit -a`; `cp .env.example .env` is
  allowed; the Grep tool and PowerShell commands are covered; whole data files can't be read into the
  chat; inside the Apps folder, pushing and adding remotes are blocked and deleting or discarding work
  asks first; serving an app to other devices asks first; common Laravel validation rules no longer
  look like passwords.
- SessionStart notices app folders, expired personal apps and context compaction.
- Skills run every script through `run.sh`, so they work on Windows where `python3` is a Store shortcut.
- New Mac installer. Both installers update in place instead of removing the marketplace, so the audit
  log survives updates, and they add the always-on rules straight away.
- Managed settings examples for enforcing the toolkit are in `managed-settings/`.

## 1.1.1

Khindie Toolkit referee: hooks, build-safely, ready-check, handover, always-on, Windows installer.
