#!/usr/bin/env python3
"""Scan files or the staged git changes for secrets and bulk personal data.

  secret_scan.py --staged        what `git commit` would commit (used by the pre-commit hook)
  secret_scan.py --history DIR   every line ever added in DIR's git history (deny-level secrets only)
  secret_scan.py PATH [PATH...]  files or folders

Exit code 1 when a blocking (deny) finding exists, 0 otherwise. Never prints secret values.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402

SKIP_DIRS = {".git", "node_modules", "vendor", ".venv", "venv", "__pycache__", "dist", "build",
             "storage", ".idea", ".vscode", "bootstrap/cache"}
MAX_BYTES = 2_000_000


def iter_files(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in files:
                yield os.path.join(root, f)


def read_text(path):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return None
        with open(path, "rb") as fh:
            raw = fh.read()
        if b"\x00" in raw[:4096]:
            return None
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return None


def scan_paths(paths, tracked_only=False):
    results = []
    files = list(iter_files(paths))
    if tracked_only:
        try:
            out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, cwd=paths[0]).stdout
            tracked = {os.path.normpath(os.path.join(paths[0], x)) for x in out.splitlines()}
            files = [f for f in files if os.path.normpath(f) in tracked]
        except Exception:  # noqa: BLE001
            pass
    for f in files:
        rel = os.path.relpath(f)
        if guardlib.is_secret_path(f):
            results.append((rel, {"rule": "secret-file", "severity": "ask", "line": 0,
                                  "description": "a secret file (must stay out of git and handover packs)"}))
        text = read_text(f)
        if text is None:
            continue
        for fd in guardlib.scan_text(text, f):
            results.append((rel, fd))
    return results


def scan_staged():
    results = []
    names = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
                           capture_output=True, text=True).stdout.splitlines()
    for n in names:
        if guardlib.is_secret_path(n):
            results.append((n, {"rule": "secret-file", "severity": "deny", "line": 0,
                                "description": "a secret file is staged"}))
        blob = subprocess.run(["git", "show", ":" + n], capture_output=True, text=True, errors="replace")
        if blob.returncode == 0:
            for fd in guardlib.scan_text(blob.stdout, n):
                results.append((n, fd))
    return results


def scan_history(repo, max_bytes=50_000_000):
    """Deny-level secrets in every line ever added to the repository's history."""
    try:
        p = subprocess.Popen(["git", "-C", repo, "log", "--all", "-p", "-U0", "--no-color", "--format=commit %H"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return []
    results, current, seen, read = [], None, set(), 0
    for raw in p.stdout:
        read += len(raw)
        if read > max_bytes:
            break
        line = raw.decode("utf-8", errors="replace").rstrip("\n")
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
            if current and guardlib.is_secret_path(current) and current not in seen:
                seen.add(current)
                results.append((current, {"rule": "secret-file", "severity": "deny", "line": 0,
                                          "description": "a secret file was committed in the past"}))
        elif line.startswith("+") and current:
            for f in guardlib.scan_text(line[1:], current):
                key = (current, f["rule"])
                if f["severity"] == "deny" and key not in seen:
                    seen.add(key)
                    results.append((current, dict(f, line=0, description=f["description"] + " in git history")))
    p.stdout.close()
    p.wait()
    return results


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--staged":
        results = scan_staged()
    elif argv[0] == "--history":
        results = scan_history(argv[1] if len(argv) > 1 else ".")
    else:
        results = scan_paths(argv)
    blocking = False
    for rel, f in results:
        where = ":%d" % f["line"] if f.get("line") else ""
        print("[%s] %s%s  %s (%s)" % (f["severity"].upper(), rel, where, f["description"], f["rule"]))
        blocking = blocking or f["severity"] == "deny"
    if not results:
        print("No secrets or bulk personal data found.")
    return 1 if blocking else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
