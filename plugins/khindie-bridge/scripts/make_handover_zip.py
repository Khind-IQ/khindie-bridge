#!/usr/bin/env python3
"""Make the handover zip for the readiness gate.

  make_handover_zip.py [APP_DIR]

Runs the ready check in gate mode first and refuses while anything FAILs. Writes
<app-folder-name>-handover.zip next to the app folder (in the Apps folder), with the git history
and documents, and without secrets, databases, logs, imported files or dependencies.
"""
import contextlib
import fnmatch
import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402
import ready_check  # noqa: E402
import secret_scan  # noqa: E402

EXCLUDE_DIRS = {"node_modules", "vendor", ".venv", "venv", "__pycache__", ".scaffold", "imports", "exports",
                "dist", "out", ".pytest_cache"}
EXCLUDE_REL_DIRS = {"storage/app/private", "storage/app/public", "storage/logs", "storage/framework",
                    "bootstrap/cache"}
EXCLUDE_FILES = ["*.sqlite", "*.sqlite3", "*.db", "*.log", "*.zip", "*.xlsx", "*.xls", "*.csv", "*.tsv"]


def wanted(rel):
    parts = rel.replace("\\", "/").split("/")
    norm = "/".join(parts)
    if parts[0] == ".git":
        return not parts[-1].endswith(".lock")
    if any(p in EXCLUDE_DIRS for p in parts[:-1]):
        return False
    if any(norm.startswith(d + "/") for d in EXCLUDE_REL_DIRS):
        return False
    if guardlib.is_secret_path(norm):
        return False
    if any(fnmatch.fnmatch(parts[-1].lower(), g) for g in EXCLUDE_FILES):
        return guardlib.is_sample_data_path(norm) and guardlib.is_data_path(norm)
    return True


def main(app_dir):
    app_dir = os.path.abspath(app_dir)
    name = os.path.basename(app_dir)
    report = io.StringIO()
    with contextlib.redirect_stdout(report):
        rc = ready_check.main([app_dir, "--gate"])
    if rc != 0:
        print("Handover zip NOT made: the ready check for the gate failed. Fix every FAIL first.\n")
        print(report.getvalue())
        return 1

    files = []
    for root, dirs, fs in os.walk(app_dir):
        for f in fs:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, app_dir)
            if wanted(rel):
                files.append((full, rel))
    to_scan = [full for full, rel in files if rel.replace("\\", "/").split("/")[0] != ".git"]
    findings = secret_scan.scan_paths(to_scan) if to_scan else []
    blocking = [(p, f) for p, f in findings if f["severity"] == "deny"]
    if blocking:
        print("Handover zip NOT made: secrets found. Take them out, and ask the maker to change any real key:")
        for p, f in blocking[:10]:
            print("  - %s: %s" % (p, f["description"]))
        return 1

    out = os.path.join(os.path.dirname(app_dir), "%s-handover.zip" % name)
    tmp = out + ".part"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for full, rel in files:
            z.write(full, os.path.join(name, rel))
    os.replace(tmp, out)
    print("Handover zip ready: %s (%d files)." % (out, len(files)))
    print("Left out: secrets (.env, keys), databases, logs, imported data files, vendor/ and node_modules/.")
    for p, f in findings:
        print("  check by hand: %s: %s" % (p, f["description"]))
    guardlib.audit("HandoverZip", "made", {"app": app_dir, "files": len(files)})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
