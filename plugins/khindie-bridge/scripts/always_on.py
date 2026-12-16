#!/usr/bin/env python3
"""Keeps the Khindie Bridge on for every project on this computer, and checks that it is.

  always_on.py install   add or refresh the toolkit's block in the user-level CLAUDE.md
  always_on.py check     report whether the toolkit is on for every project (exit 1 if not)
  always_on.py remove    take the block out (used when uninstalling)

The block sits between two marker lines; nothing outside them is changed. The SessionStart hook
calls ensure_user_rules() every session, so the block comes back while the plugin is installed.
"""
import json
import os
import shutil
import sys

PLUGIN_ID = "khindie-bridge@khindie"
BLOCK_VERSION = "2"
START = "<!-- khindie-bridge:start v%s (managed by the Khindie Bridge plugin; edits inside are replaced) -->"
END = "<!-- khindie-bridge:end -->"

RULES = """## Khindie Bridge: company guardrails, always on

These rules come from Khind Group IT's Khindie Bridge plugin. They apply in every project on this
computer, whatever language or tool is used.

- Follow the company rules in the `khindie-bridge:build-safely` skill in all work.
- When someone starts a new app, tool, dashboard, form, script or automation for work, use
  `khindie-bridge:khindie-bridge` first. It interviews the maker, creates the app in the Apps folder
  with a decision record and local git, and builds on Group IT's standard stack. A quick personal
  script unrelated to work still follows the secret and data rules.
- Before anything is shared, deployed or used by other people, run `khindie-bridge:ready-check`,
  then `khindie-bridge:handover`.
- Never write secrets (API keys, passwords, tokens, connection strings) into code, documents, chat or
  commits, and never read .env or key files into the chat.
- Never copy real personal or customer data into code, test data, documents or the chat. Read only
  the header row of a data file, and only table and column names in a database.
- Company data stays on approved company systems, reached only through the approved routes in the
  toolkit's company settings.
- If the session did not start with the note "Khindie Bridge is active", the toolkit's checks are not
  running. Say so and ask the user to reinstall or enable the plugin before going on with company work."""


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def user_claude_md():
    return os.path.join(config_dir(), "CLAUDE.md")


def block():
    return "%s\n%s\n%s\n" % (START % BLOCK_VERSION, RULES, END)


def _split(text):
    """Return (before, existing_block, after); existing_block is None when absent."""
    s = text.find("<!-- khindie-bridge:start")
    if s == -1:
        return text, None, ""
    e = text.find(END, s)
    if e == -1:
        return text, None, ""
    e += len(END)
    if text[e:e + 1] == "\n":
        e += 1
    return text[:s], text[s:e], text[e:]


def ensure_user_rules():
    """Add or refresh the block. Returns 'added', 'updated', 'unchanged' or 'failed'."""
    path = user_claude_md()
    try:
        text = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        before, existing, after = _split(text)
        new = block()
        if existing == new:
            return "unchanged"
        if existing is None:
            sep = "" if not before or before.endswith("\n\n") else ("\n" if before.endswith("\n") else "\n\n")
            result, out = "added", before + sep + new
        else:
            result, out = "updated", before + new + after
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".khindie-tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(out)
        os.replace(tmp, path)
        return result
    except Exception:  # noqa: BLE001
        return "failed"


def remove_user_rules():
    path = user_claude_md()
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return "unchanged"
    before, existing, after = _split(text)
    if existing is None:
        return "unchanged"
    out = before.rstrip("\n") + ("\n\n" if before.strip() and after.strip() else "\n" if before.strip() else "") + after.lstrip("\n")
    try:
        tmp = path + ".khindie-tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(out)
        os.replace(tmp, path)
        return "removed"
    except OSError:
        return "failed"


def _load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return None


def managed_settings_paths():
    if sys.platform == "darwin":
        base = ["/Library/Application Support/ClaudeCode"]
    elif os.name == "nt":
        base = [r"C:\Program Files\ClaudeCode", r"C:\ProgramData\ClaudeCode"]
    else:
        base = ["/etc/claude-code"]
    paths = []
    for b in base:
        paths.append(os.path.join(b, "managed-settings.json"))
        drop_in = os.path.join(b, "managed-settings.d")
        if os.path.isdir(drop_in):
            paths += [os.path.join(drop_in, f) for f in sorted(os.listdir(drop_in)) if f.endswith(".json")]
    return paths


def check():
    """Return (ok, lines) describing whether the toolkit is on for every project."""
    lines, ok = [], True

    user_settings = _load_json(os.path.join(config_dir(), "settings.json")) or {}
    user_on = (user_settings.get("enabledPlugins") or {}).get(PLUGIN_ID) is True
    managed_on, managed_file = False, None
    for p in managed_settings_paths():
        data = _load_json(p)
        if data is not None and (data.get("enabledPlugins") or {}).get(PLUGIN_ID) is True:
            managed_on, managed_file = True, p
            break

    if managed_on:
        lines.append("PASS  Plugin is switched on by company managed settings (%s), "
                     "so it runs in every project and the builder can't turn it off in Claude Code." % managed_file)
    elif user_on:
        lines.append("PASS  Plugin is switched on for this user (user scope), so its checks run in every project.")
    else:
        ok = False
        lines.append("FAIL  Plugin is not switched on for every project. Install it for the user: "
                     "claude plugin install %s --scope user" % PLUGIN_ID)

    md = user_claude_md()
    text = ""
    if os.path.exists(md):
        with open(md, encoding="utf-8") as fh:
            text = fh.read()
    existing = _split(text)[1]
    if existing is None:
        ok = False
        lines.append("FAIL  Always-on rules are missing from %s. Run: always_on.py install "
                     "(or start a new Claude Code session, which adds them)." % md)
    elif existing.startswith(START % BLOCK_VERSION):
        lines.append("PASS  Always-on rules are in %s." % md)
    else:
        lines.append("WARN  The always-on rules in %s are from an older toolkit version. "
                     "Run: always_on.py install (or start a new session)." % md)

    if sys.version_info >= (3, 8):
        lines.append("PASS  Python %d.%d is available for the checks." % sys.version_info[:2])
    if shutil.which("gitleaks"):
        lines.append("INFO  gitleaks is installed and adds a second secret scan on commits.")
    if not shutil.which("git"):
        ok = False
        lines.append("FAIL  git is not installed. Apps need local git; ask Group IT to install Git.")
    if not managed_on:
        lines.append("INFO  Without company managed settings, the builder can still switch the plugin off themselves.")
    lines.append("RESULT  %s" % ("ON for every project" if ok else "NOT fully on"))
    return ok, lines


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "install":
        r = ensure_user_rules()
        print({"added": "Added the always-on rules to %s.",
               "updated": "Refreshed the always-on rules in %s.",
               "unchanged": "The always-on rules are already in %s.",
               "failed": "Could not write %s."}[r] % user_claude_md())
        return 1 if r == "failed" else 0
    if cmd == "remove":
        r = remove_user_rules()
        print({"removed": "Removed the always-on rules from %s.", "unchanged": "No always-on rules in %s.",
               "failed": "Could not write %s."}[r] % user_claude_md())
        return 1 if r == "failed" else 0
    if cmd == "check":
        ok, lines = check()
        print("\n".join(lines))
        return 0 if ok else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
