# Enforcing the Khindie Bridge (Group IT)

Installed with the installer, the toolkit runs at user scope: it applies to every project, but the
user can still switch it off. To make it impossible to switch off, deliver it through managed settings.

1. Copy the toolkit's `.claude-plugin` and `plugins` folders to a folder every user can read:
   - Windows: `C:\ProgramData\KhindieBridge`
   - macOS: `/Library/Application Support/KhindieBridge`
2. Deploy the matching example from this folder as Claude Code's managed settings, through MDM, the
   managed settings file, or server-managed settings in the claude.ai admin console. If you already
   have managed settings, merge the two keys into them. Check the current file locations in Claude Code's
   managed settings documentation; commonly `C:\Program Files\ClaudeCode\managed-settings.json` on
   Windows and `/Library/Application Support/ClaudeCode/managed-settings.json` on macOS.
3. Users restart Claude Code. `/khindie-bridge:always-on` then reports that the plugin is switched on by
   company managed settings.

A managed entry for the `khindie` marketplace replaces any copy a user registered with the installer.
To update, replace the files in the shared folder; the plugin loads from there at the next session.

The machines still need Python 3.8+ and Git (Git for Windows on Windows), as for the installer.
