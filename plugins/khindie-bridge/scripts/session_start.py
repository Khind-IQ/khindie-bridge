#!/usr/bin/env python3
"""SessionStart hook: tells Claude the toolkit is on, which rules apply, and where it is working."""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import always_on  # noqa: E402
import guardlib  # noqa: E402


def plugin_version():
    try:
        with open(os.path.join(guardlib.plugin_root(), ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            return json.load(fh).get("version", "?")
    except (OSError, ValueError):
        return "?"


def parse_date(value):
    m = re.search(r"\d{4}-\d{2}-\d{2}", value or "")
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(0))
    except ValueError:
        return None


def app_lines(app):
    f = guardlib.record_fields(app)
    status = f.get("Status", "?")
    risk = f.get("Risk level", "?")
    out = ["This folder is the khindie app \"%s\" (status: %s; risk level: %s). Use the khindie-bridge skill "
           "and read docs/decision-record.md before anything else." % (os.path.basename(app), status, risk)]
    expires = parse_date(f.get("Expires (Personal only)"))
    if (expires and expires < datetime.date.today() and risk.lower().startswith("personal")
            and status.lower() not in ("retired", "accepted")):
        out.append("Its personal-use time limit ended on %s. Say so first, then offer two options: retire it, "
                   "or take it to the readiness gate." % expires.isoformat())
    if status.lower() == "accepted":
        out.append("The review team has accepted this app: don't change it. Changes now go through the review team.")
    return out


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        data = {}
    cwd = data.get("cwd") or os.getcwd()
    run_sh = os.path.join(guardlib.plugin_root(), "scripts", "run.sh")
    rules_state = always_on.ensure_user_rules()

    lines = [
        "Khindie Bridge is active in this session (version %s). Its hooks block secrets in code, chat and "
        "commits, keep real records out of the chat, and ask before data goes public, an app is pushed, app "
        "files are deleted or a database is wiped. When a hook blocks something, explain it in one sentence and "
        "do the safe version; never work around it. Company rules: the build-safely skill. Building or changing "
        "an app for work: the khindie-bridge skill. Run toolkit scripts as: sh \"%s\" <script> ..."
        % (plugin_version(), run_sh),
    ]
    if rules_state == "added":
        lines.append("The toolkit just added its always-on rules to %s. Tell the user in one line that the "
                     "Khindie Bridge now applies to every project on this computer." % always_on.user_claude_md())
    elif rules_state == "failed":
        lines.append("The toolkit could not write its always-on rules to %s. Tell the user." % always_on.user_claude_md())

    app = guardlib.find_app_root(cwd)
    apps = guardlib.apps_dir()
    if app:
        lines += app_lines(app)
    elif guardlib.is_inside(cwd, apps):
        try:
            names = sorted(d for d in os.listdir(apps)
                           if os.path.isfile(os.path.join(apps, d, "docs", "decision-record.md")))
        except OSError:
            names = []
        lines.append("This is the maker's Apps folder (%s). Apps: %s. Work on one app per session; if it's "
                     "unclear which, list them and ask." % (apps, ", ".join(names[:30]) or "none yet"))

    if data.get("source") == "compact":
        lines.append("The conversation was just compacted. If you are building or changing an app, load the "
                     "khindie-bridge skill again before going on, so its guardrails are back in context.")

    guardlib.audit("SessionStart", "info", {"cwd": cwd, "app": app, "user_rules": rules_state})
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": "\n".join(lines)}}))


if __name__ == "__main__":
    main()
