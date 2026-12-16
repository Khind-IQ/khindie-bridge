---
name: always-on
description: Checks that the Khindie Bridge is on for every project on this computer, and fixes it if not. Use when the user or IT asks whether the toolkit is installed, active, always on or enforced, after installing or updating it, or when a session didn't start with the note that the toolkit is active.
---

# Always on: check the referee is everywhere

The Khindie Bridge applies to every project on this computer. Two things make that true:

1. **The plugin is switched on at user scope**, or by company managed settings. Then its hooks run in
   every Claude Code session, in every folder: secrets are blocked, secret files aren't read, risky
   commands are asked about, and each session starts with the company rules.
2. **The always-on rules are in the user-level CLAUDE.md** (`~/.claude/CLAUDE.md`). They tell Claude to
   use khindie-bridge, build-safely, ready-check and handover in every project. The plugin adds them at
   the start of every session and puts them back if they're deleted.

## Steps

1. Run the check and show the result as it comes back:

   ```
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" always_on.py check
   ```

2. If the always-on rules are missing or old, add them:

   ```
   sh "${CLAUDE_PLUGIN_ROOT}/scripts/run.sh" always_on.py install
   ```

3. If the plugin isn't switched on for every project, give the user this command to run in a terminal
   (it can't be run by Claude), then restart Claude Code. Running the toolkit's installer again does the
   same.

   ```
   claude plugin install khindie-bridge@khindie --scope user
   ```

   A plugin installed with `--scope project` or `--scope local` only works in that one folder.

4. Say plainly what can't be enforced from here: on a computer without company managed settings, the
   user can still switch the plugin off or uninstall it. Group IT can prevent that with the managed
   settings described in the `managed-settings` folder of the toolkit's installer zip.
