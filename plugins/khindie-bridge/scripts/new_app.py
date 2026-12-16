#!/usr/bin/env python3
"""Create a new app in the maker's Apps folder, or refresh the Apps folder guide.

  new_app.py APP-FOLDER-NAME [--maker "Maker Name"]
  new_app.py --merge-scaffold APP_DIR
  new_app.py --refresh-apps-folder

Creates the Apps folder guide if missing, then the app folder with its documents, safety files,
a pre-commit secret check, a local git repository (never a remote) and the first commit.
--merge-scaffold moves a framework project made in APP_DIR/.scaffold/<name>/ into the app folder,
keeping the app's own README.md and AGENTS.md, merging .gitignore and .env.example, then removes
.scaffold.
Exit codes: 0 done, 2 bad name, 3 app already exists, 4 folder exists but isn't an app, 5 git failed,
6 no .scaffold folder.
"""
import datetime
import json
import os
import re
import shutil
import stat
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402

TEMPLATES = os.path.join(guardlib.plugin_root(), "templates")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PRE_COMMIT = """#!/bin/sh
# Khindie Bridge: blocks commits that contain secrets.
ROOT=$(git rev-parse --show-toplevel)
if command -v gitleaks >/dev/null 2>&1; then
  if gitleaks git --help >/dev/null 2>&1; then
    gitleaks git --staged --no-banner --redact >/dev/null 2>&1
  else
    gitleaks protect --staged --no-banner --redact >/dev/null 2>&1
  fi
  if [ $? -eq 1 ]; then
    echo "Commit blocked: gitleaks found secrets. Move them to .env and commit .env.example with empty placeholders."
    exit 1
  fi
fi
SCAN="$ROOT/scripts/guardrails/secret_scan.py"
[ -f "$SCAN" ] || exit 0
case "$OS" in
  Windows_NT) CANDIDATES="python py python3" ;;
  *)          CANDIDATES="python3 python py" ;;
esac
for NAME in $CANDIDATES; do
  PY=$(command -v "$NAME" 2>/dev/null) || continue
  "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1 || continue
  "$PY" "$SCAN" --staged && exit 0
  echo "Commit blocked: secrets found. Move them to .env and commit .env.example with empty placeholders."
  exit 1
done
echo "Khindie secret check skipped: Python 3.8 or newer not found."
exit 0
"""


def version():
    try:
        with open(os.path.join(guardlib.plugin_root(), ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            return json.load(fh).get("version", "?")
    except (OSError, ValueError):
        return "?"


def fill(text, values):
    for k, v in values.items():
        text = text.replace(k, v)
    return text


DOTFILES = {"gitignore": ".gitignore", "env.example": ".env.example"}


def copy_tree(src, dst, values, created):
    for root, _, files in os.walk(src):
        rel_dir = os.path.relpath(root, src)
        for f in files:
            rel = os.path.normpath(os.path.join(rel_dir, DOTFILES.get(f, f)))
            target = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(os.path.join(root, f), encoding="utf-8") as fh:
                text = fill(fh.read(), values)
            if os.path.basename(target) == ".gitignore" and os.path.exists(target):
                with open(target, encoding="utf-8") as fh:
                    have = fh.read()
                extra = [l for l in text.splitlines() if l.strip() and l not in have.splitlines()]
                if extra:
                    with open(target, "a", encoding="utf-8") as fh:
                        fh.write(("" if have.endswith("\n") else "\n") + "\n".join(extra) + "\n")
                continue
            if os.path.exists(target):
                continue
            with open(target, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            created.append(rel.replace("\\", "/"))


def ensure_apps_folder(apps, refresh=False):
    os.makedirs(apps, exist_ok=True)
    values = {"<time limit>": "%d days" % guardlib.personal_time_limit_days()}
    for f in ("README.md", "AGENTS.md"):
        target = os.path.join(apps, f)
        if refresh or not os.path.exists(target):
            with open(os.path.join(TEMPLATES, "apps-folder", f), encoding="utf-8") as fh:
                text = fill(fh.read(), values)
            with open(target, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)


def git(app, *args):
    return subprocess.run(["git", "-C", app] + list(args), capture_output=True, text=True, errors="replace")


def _rmtree(path):
    def retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onerror=retry)


def _env_keys(text):
    return {m.group(1) for m in re.finditer(r"(?m)^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", text)}


def _merge_dirs(src, dst, moved, kept, prefix=""):
    for name in os.listdir(src):
        s, t = os.path.join(src, name), os.path.join(dst, name)
        rel = prefix + name
        if not os.path.exists(t):
            shutil.move(s, t)
            moved.append(rel)
        elif os.path.isdir(s) and os.path.isdir(t):
            _merge_dirs(s, t, moved, kept, rel + "/")
        else:
            kept.append(rel)


def merge_scaffold(app):
    sc = os.path.join(app, ".scaffold")
    if not os.path.isdir(sc):
        print("No .scaffold folder in %s." % app)
        return 6
    entries = os.listdir(sc)
    src = os.path.join(sc, entries[0]) if len(entries) == 1 and os.path.isdir(os.path.join(sc, entries[0])) else sc
    moved, kept = [], []
    for name in os.listdir(src):
        s, t = os.path.join(src, name), os.path.join(app, name)
        if name == ".git":
            continue
        if name == ".gitignore" and os.path.exists(t):
            with open(s, encoding="utf-8") as fh:
                theirs = fh.read().splitlines()
            with open(t, encoding="utf-8") as fh:
                ours = fh.read()
            extra = [l for l in theirs if l.strip() and l not in ours.splitlines()]
            with open(t, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(("" if ours.endswith("\n") else "\n") + "\n".join(extra) + ("\n" if extra else ""))
            moved.append(".gitignore (merged)")
        elif name == ".env.example" and os.path.exists(t):
            with open(s, encoding="utf-8") as fh:
                theirs = fh.read()
            with open(t, encoding="utf-8") as fh:
                ours = fh.read()
            app_name = re.search(r"(?m)^APP_NAME=.*$", ours)
            if app_name:
                theirs = re.sub(r"(?m)^APP_NAME=.*$", lambda _m: app_name.group(0), theirs)
            missing = [l for l in ours.splitlines() if l.strip() and not l.lstrip().startswith("#")
                       and next(iter(_env_keys(l)), None) not in _env_keys(theirs)]
            with open(t, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(theirs.rstrip("\n") + "\n" + ("\n".join(missing) + "\n" if missing else ""))
            moved.append(".env.example (merged)")
        elif name in ("README.md", "AGENTS.md", "CLAUDE.md") and os.path.exists(t):
            kept.append(name)
        elif os.path.isdir(s) and os.path.isdir(t):
            _merge_dirs(s, t, moved, kept, name + "/")
        elif os.path.exists(t):
            kept.append(name)
        else:
            shutil.move(s, t)
            moved.append(name)
    _rmtree(sc)
    print("Moved the project into %s: %s" % (app, ", ".join(moved) or "nothing"))
    if kept:
        print("Kept the app's own copy (framework copy dropped): %s" % ", ".join(kept))
    print("Removed .scaffold.")
    return 0


def main(argv):
    if "--merge-scaffold" in argv:
        rest = [a for a in argv if a != "--merge-scaffold"]
        return merge_scaffold(os.path.abspath(rest[0] if rest else "."))
    if "--refresh-apps-folder" in argv:
        apps = guardlib.apps_dir()
        ensure_apps_folder(apps, refresh=True)
        print("Refreshed README.md and AGENTS.md in %s. No app was touched." % apps)
        return 0
    maker = ""
    if "--maker" in argv:
        i = argv.index("--maker")
        maker = argv[i + 1] if i + 1 < len(argv) else ""
        argv = argv[:i] + argv[i + 2:]
    if not argv or not SLUG.match(argv[0]) or len(argv[0]) > 60:
        print("Give the app folder name in lowercase words joined by hyphens, for example: expense-claims")
        return 2
    if not shutil.which("git"):
        print("Git is not installed. Ask the maker whether to install it (see build.md), or ask IT.")
        return 5
    slug = argv[0]
    apps = guardlib.apps_dir()
    app = os.path.join(apps, slug)
    if os.path.isfile(os.path.join(app, "docs", "decision-record.md")):
        print("The app %s already exists at %s. Read its docs/decision-record.md and continue it." % (slug, app))
        return 3
    if os.path.isdir(app) and os.listdir(app):
        print("A folder named %s already exists in the Apps folder and isn't a khindie app. Pick another name." % slug)
        return 4
    ensure_apps_folder(apps)

    title = " ".join(w.capitalize() for w in slug.split("-"))
    values = {"<app name>": title, "<App name>": title, "<version of khindie-bridge>": version(),
              "| Started | <YYYY-MM-DD> |": "| Started | %s |" % datetime.date.today().isoformat()}
    created = []
    copy_tree(os.path.join(TEMPLATES, "app"), app, values, created)
    guard_dir = os.path.join(app, "scripts", "guardrails")
    os.makedirs(guard_dir, exist_ok=True)
    for f in ("guardlib.py", "secret_scan.py"):
        shutil.copy2(os.path.join(guardlib.plugin_root(), "scripts", f), os.path.join(guard_dir, f))
        created.append("scripts/guardrails/" + f)

    if not os.path.isdir(os.path.join(app, ".git")):
        r = git(app, "init", "-q", "-b", "main")
        if r.returncode != 0:
            r = git(app, "init", "-q")
        if r.returncode != 0:
            print("git init failed: %s" % r.stderr.strip())
            return 5
    if not git(app, "config", "user.name").stdout.strip():
        git(app, "config", "user.name", maker or os.environ.get("USERNAME") or os.environ.get("USER") or "Maker")
    if not git(app, "config", "user.email").stdout.strip():
        git(app, "config", "user.email", "maker@example.invalid")
    hook = os.path.join(app, ".git", "hooks", "pre-commit")
    os.makedirs(os.path.dirname(hook), exist_ok=True)
    with open(hook, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(PRE_COMMIT)
    os.chmod(hook, os.stat(hook).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    git(app, "add", "-A")
    r = git(app, "commit", "-q", "-m", "Start %s: decision record and safety files" % slug)
    if r.returncode != 0:
        print("The first commit failed: %s" % (r.stderr.strip() or r.stdout.strip()))
        return 5
    guardlib.audit("NewApp", "created", {"app": app})
    print("Created the app folder: %s" % app)
    print("Files: %s" % ", ".join(sorted(created)))
    print("Local git repository started with a first commit and a pre-commit secret check. No remote.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
