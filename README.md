# Khindie Bridge 2.0

Khind's kit for staff who build work apps with Claude Code. Version 2.0 merges two things:

- **khindie-bridge**: the maker workflow. Claude interviews the maker in plain-language rounds, keeps a
  decision record, builds in the maker's Apps folder with local git, checks the app, and prepares the
  handover for the readiness gate.
- **Khindie Toolkit 1.x**: the referee. Hooks block leaked secrets and risky actions in every Claude
  Code session, and scripts check that an app is ready.

Owned by Group IT (KIQ and Digital). Questions: Zulkifli Zin, zulkifli.zin@khind.com.

## Install (makers)

You need Claude Code, Python 3.8 or newer, and Git. If one is missing, the installer says so: ask
Group IT to install it.

1. Close Claude Code.
2. Unzip this folder anywhere, for example in Downloads.
3. Double-click the installer for your computer:
   - Windows: `Install on Windows.cmd`
   - Mac: `Install on Mac.command`. If macOS says it can't be opened, right-click it, choose Open, then Open again.
4. When it says DONE, open Claude Code and type `/khindie-bridge:always-on`. It should say ON for every project.

To start an app, open Claude Code in the `Apps` folder in your home folder (the toolkit creates it with
the first app) and say what you need, for example "I need an app to track expense claims."

To update, run the newer installer the same way. Your apps and the toolkit's audit log are kept.

## What it does

| Part | What it does |
|---|---|
| `khindie-bridge` skill | Interview, decision record, app folder with local git, build with the maker's named tool or a default path, guardrails |
| `build-safely` skill | The company's eight rules, in every project |
| `ready-check` skill | Smoke checks, automated referee check, code review, the maker's click-through, READY or NOT READY |
| `handover` skill | Business owner sign-off, handover pack, gate check, handover zip for KC |
| `always-on` skill | Checks the toolkit is on for every project |
| Hooks | Block secrets in files, commands and commits; block reading `.env`, keys and whole data files; block pushing apps or adding remotes in the Apps folder; ask before public uploads, serving to other devices, database wipes and deleting work in the Apps folder |

Default paths when the maker names no tool: plain HTML website, Laravel web app, phone PWA, Electron PC
program, Power Platform flow, Python data job. A tool the maker names is used instead, logged in the
decision record and flagged in handover part B.

## For Group IT

- **Company values** (contacts, gate booking, time limit, Apps folder, approved data routes) are in
  `plugins/khindie-bridge/company/settings.md`. Edit it before rolling out; check the approved data
  routes table especially.
- **Enforce it** so users can't switch it off: see `managed-settings/`.
- **Audit log**: every block, ask, ready check, new app and handover zip is logged, without secret
  values, in the plugin's data folder (`~/.claude/plugins/data/khindie-bridge-khindie/audit.jsonl`).
- **Uninstall** for one user: `claude plugin uninstall khindie-bridge@khindie`, then
  `claude plugin marketplace remove khindie`, then remove the block between the `khindie-bridge` markers
  in `~/.claude/CLAUDE.md` (or run `scripts/always_on.py remove` before uninstalling).
- **Change the toolkit**: in the source package, run the tests in `dev/` (`python3 -m unittest discover dev/tests`), validate
  with `claude plugin validate . --strict`, try the prompts in `dev/evals/`, raise the version in
  `plugin.json`, `marketplace.json` and the khindie-bridge skill, and add a line to `CHANGELOG.md`.
- **What is enforced and what is instructed**: the hooks enforce the rules listed above, whatever the
  model does. Everything else (the interview, the default paths, sample data, the UI standard, the
  handover pack) is instructions in the skills, checked by the ready check and the readiness gate.
