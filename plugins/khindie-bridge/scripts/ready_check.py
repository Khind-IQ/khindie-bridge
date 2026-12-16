#!/usr/bin/env python3
"""Referee check: is this app safe and ready to hand over to Group IT?

  ready_check.py [APP_DIR] [--gate]

Prints a PASS / WARN / FAIL report in Markdown and a verdict. --gate adds the readiness-gate
rules (Team or sensitive route, handover pack complete, sign-off recorded, no open questions).
Exit code 1 if anything FAILs. Never prints secret values.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402
import secret_scan  # noqa: E402

CODE_EXT = {".php", ".py", ".js", ".ts", ".mjs", ".cjs", ".jsx", ".tsx", ".go", ".rb", ".java", ".cs",
            ".ps1", ".sh", ".bat", ".cmd", ".vb", ".kt", ".rs", ".sql", ".r"}
ENV_REF = re.compile(
    r"(?:getenv\(\s*['\"]|\benv\(\s*['\"]|\$_ENV\[\s*['\"]|\$_SERVER\[\s*['\"]|process\.env\.|"
    r"process\.env\[\s*['\"]|os\.environ\[\s*['\"]|os\.environ\.get\(\s*['\"]|os\.getenv\(\s*['\"]|"
    r"Environment\.GetEnvironmentVariable\(\s*\"|System\.getenv\(\s*\"|\$env:)([A-Z][A-Z0-9_]{2,})")
LARAVEL_PREFIXES = ("APP_", "DB_", "LOG_", "MAIL_", "AWS_", "REDIS_", "CACHE_", "SESSION_", "QUEUE_",
                    "FILESYSTEM_", "BROADCAST_", "MEMCACHED_", "PUSHER_", "VITE_", "BCRYPT_", "ARGON_",
                    "POSTMARK_", "RESEND_", "SLACK_", "PAPERTRAIL_", "SQS_", "DYNAMODB_", "SES_", "AUTH_",
                    "PASSWORD_", "HASH_", "REVERB_", "SCOUT_", "TELESCOPE_", "PHP_", "NIGHTWATCH_")
LOG_REF = re.compile(r"(?i)(\bLog::|\blogger\b|\blogging\.|\bmonolog\b|\bwinston\b|\bpino\b|\bserilog\b|"
                     r"\bILogger\b|\blog\.(info|error|warn|warning|debug)\(|Write-Log|console\.error\(|electron-log)")
README_SECTIONS = {
    "purpose": r"purpose|what (it|this app) does|overview|about",
    "owner": r"owner|contact|maintainer",
    "how to run": r"run|getting started|setup|install|usage",
    "configuration": r"config|environment|settings|variables",
    "deployment": r"deploy|hosting|release|where it runs",
}
RUNBOOK_SECTIONS = {
    "health check": r"health|is it working|status check|smoke",
    "logs": r"\blog",
    "common problems": r"troubleshoot|common (problems|issues|errors)|known issues|faq",
    "restart / recovery": r"restart|recover|rollback|re-?run|resubmit",
    "escalation": r"escalat|contact|support|on-?call",
}
CLASSIFICATIONS = re.compile(r"(?i)\b(public|internal|confidential|restricted)\b")
POWER_MARKERS = ("solution.xml", "customizations.xml", ".msapp", "connectionreferences", "power-platform.md")
LOCKFILES = ("composer.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock",
             "requirements.txt", "Pipfile.lock", "uv.lock", "go.sum", "Gemfile.lock", "packages.lock.json")
HTML_TAGS = {"br", "p", "b", "i", "a", "div", "span", "img", "details", "summary", "code", "pre", "sub", "sup",
             "kbd", "hr", "table", "tr", "td", "th", "ul", "li", "ol", "em", "strong"}
PLACEHOLDER = re.compile(r"\bTODO\b|<([A-Za-z][\w ,./()'+-]{1,80})>")
FORBIDDEN_TRACKED = re.compile(r"(?i)(\.sqlite3?$|\.db$|(^|/)storage/app/private/|(^|/)imports?/.+|(^|/)exports?/.+)")


def read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def headings(md):
    return " ".join(re.findall(r"(?m)^#{1,6}\s+(.+)$", md)).lower()


def placeholders(text):
    found = []
    for m in PLACEHOLDER.finditer(text):
        inner = m.group(1)
        if inner is None or inner.split()[0].lower().strip("/") not in HTML_TAGS:
            found.append(m.group(0))
    return found


def walk(root):
    for r, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in secret_scan.SKIP_DIRS and d != ".scaffold"]
        for f in files:
            yield os.path.join(r, f)


def git(root, *args):
    try:
        p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, errors="replace")
        return p.returncode, p.stdout
    except OSError:
        return 127, ""


def app_type(root, files):
    names = {os.path.relpath(f, root).replace("\\", "/") for f in files}
    if "artisan" in names:
        return "laravel"
    if "package.json" in names and "electron" in read(os.path.join(root, "package.json")):
        return "electron"
    if any(m in f.lower() for f in names for m in POWER_MARKERS):
        return "power-platform"
    if any(f.endswith(".py") and not f.startswith("scripts/guardrails/") for f in names):
        return "python"
    if "index.html" in names:
        return "website"
    return "other"


def open_questions(record):
    sec = re.split(r"(?m)^## ", record)
    oq = next((x for x in sec if x.lower().startswith("open questions")), "")
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in oq.splitlines()
            if l.strip().startswith("|") and not re.match(r"^\|\s*-", l.strip())]
    return [r for r in rows[1:] if r and r[0] and not r[0].startswith("<") and (not r[-1] or r[-1].startswith("<"))]


def checks_rows(record):
    sec = re.split(r"(?m)^## ", record)
    ck = next((x for x in sec if x.lower().startswith("checks")), "")
    rows = [l for l in ck.splitlines() if l.strip().startswith("|") and not re.match(r"^\|\s*-", l.strip())]
    return [r for r in rows[1:] if re.search(r"\d{4}-\d{2}-\d{2}", r)]


def main(argv):
    gate = "--gate" in argv
    args = [a for a in argv if not a.startswith("--")]
    root = os.path.abspath(args[0] if args else ".")
    results = []

    def add(status, item, note=""):
        results.append((status, item, note))

    files = list(walk(root))
    kind = app_type(root, files)
    is_git = os.path.isdir(os.path.join(root, ".git"))
    own = [f for f in files if not os.path.relpath(f, root).replace("\\", "/").startswith("scripts/guardrails/")]
    code_files = [f for f in own if os.path.splitext(f)[1].lower() in CODE_EXT]
    record = read(os.path.join(root, "docs", "decision-record.md"))
    fields = guardlib.record_fields(root)
    risk = fields.get("Risk level", "")
    team = risk.lower().startswith("team")

    findings = secret_scan.scan_paths([root], tracked_only=is_git)
    findings = [(p, f) for p, f in findings if "scripts/guardrails/" not in p.replace("\\", "/")]
    deny = [(p, f) for p, f in findings if f["severity"] == "deny"]
    ask = [(p, f) for p, f in findings if f["severity"] == "ask"]
    if deny:
        add("FAIL", "No secrets in the app", "; ".join("%s: %s" % (p, f["description"]) for p, f in deny[:6]))
    elif ask:
        add("WARN", "No secrets in the app",
            "check these by hand: " + "; ".join("%s: %s" % (p, f["description"]) for p, f in ask[:6]))
    else:
        add("PASS", "No secrets or bulk personal data found")

    gi = read(os.path.join(root, ".gitignore"))
    if re.search(r"(?m)^\s*/?\.env\b", gi):
        add("PASS", ".gitignore keeps .env out")
    else:
        add("FAIL", ".gitignore keeps .env out", "add a line `.env` to .gitignore")
    if is_git:
        _, tracked = git(root, "ls-files")
        bad = [t for t in tracked.splitlines() if guardlib.is_secret_path(t) or FORBIDDEN_TRACKED.search(t)]
        if bad:
            add("FAIL", "No secrets, databases or imported files in git",
                "tracked: %s; untrack them (git rm --cached) and add them to .gitignore" % ", ".join(bad[:6]))
        else:
            add("PASS", "No secrets, databases or imported files in git")

    doc_fail = "FAIL" if gate else "WARN"
    for name, sections in (("README.md", README_SECTIONS), ("RUNBOOK.md", RUNBOOK_SECTIONS)):
        text = read(os.path.join(root, name))
        if not text:
            add("FAIL", name, "missing")
            continue
        h = headings(text) or text.lower()
        miss = [k for k, rx in sections.items() if not re.search(rx, h)]
        left = placeholders(text)
        if left:
            add(doc_fail, name, "still has %d placeholder(s), such as %s" % (len(left), left[0]))
        else:
            add("WARN" if miss else "PASS", name, ("missing sections: " + ", ".join(miss)) if miss else "")

    inv = read(os.path.join(root, "DATA-INVENTORY.md"))
    if not inv:
        add("FAIL", "DATA-INVENTORY.md", "missing")
    elif placeholders(inv):
        add(doc_fail, "DATA-INVENTORY.md", "still has placeholders (TODO); list each data source")
    else:
        rows = [l for l in inv.splitlines() if l.strip().startswith("|") and CLASSIFICATIONS.search(l)
                and not re.search(r"(?i)classification", l)]
        add("PASS" if rows else "WARN", "DATA-INVENTORY.md",
            "" if rows else "list each data source with a classification (Public, Internal, Confidential, Restricted)")

    used = set()
    for f in code_files:
        used.update(ENV_REF.findall(read(f)))
    if kind == "laravel":
        used = {v for v in used if not v.startswith(LARAVEL_PREFIXES)}
    example = ""
    for cand in (".env.example", ".env.sample", "config.example.json", ".env.template"):
        if os.path.exists(os.path.join(root, cand)):
            example = read(os.path.join(root, cand))
            break
    readme_runbook = read(os.path.join(root, "README.md")) + read(os.path.join(root, "RUNBOOK.md"))
    if kind == "power-platform":
        ok = re.search(r"(?i)environment variable|connection reference", readme_runbook + read(
            os.path.join(root, "docs", "power-platform.md")))
        add("PASS" if ok else "WARN", "Power Platform settings documented",
            "" if ok else "list the solution's environment variables and connection references in docs/power-platform.md")
    elif used:
        undocumented = sorted(v for v in used if not re.search(r"(?m)^\s*(?:export\s+)?%s\s*=" % re.escape(v), example))
        if not example:
            add("FAIL", ".env.example", "missing; the code reads %d settings from the environment" % len(used))
        elif undocumented:
            add("WARN", ".env.example", "settings used in code but not listed: " + ", ".join(undocumented[:12]))
        else:
            add("PASS", ".env.example lists every setting the code reads")

    if not record:
        add("FAIL", "docs/decision-record.md", "missing; the khindie-bridge skill creates it")
    else:
        pending = open_questions(record)
        if pending:
            add("FAIL" if gate else "WARN", "Open questions answered", "%d still waiting" % len(pending))
        else:
            add("PASS", "Open questions answered")
        if not checks_rows(record):
            add("WARN", "Checks recorded", "log the date and result of each check in the record's Checks table")
    if is_git:
        rc, out = git(root, "rev-list", "--count", "HEAD")
        n = int(out.strip() or 0) if rc == 0 else 0
        add("PASS" if n >= 2 else "WARN", "Git history",
            "%d commit(s)" % n + ("" if n >= 2 else "; commit after each finished task"))
    else:
        add("FAIL" if gate else "WARN", "Git history", "not a git repository")

    if kind in ("laravel", "python", "electron", "other") and code_files:
        logged = any(LOG_REF.search(read(f)) for f in code_files)
        add("PASS" if logged else "WARN", "Logging",
            "" if logged else "no logger found; log errors and key events so IT can troubleshoot")
        lock = any(os.path.basename(f) in LOCKFILES for f in files)
        add("PASS" if lock else "WARN", "Dependencies pinned",
            "" if lock else "commit a lock file or requirements.txt so IT can rebuild the same versions")
    elif kind == "power-platform":
        ok = re.search(r"(?i)run history|error handling|scope|run after", readme_runbook)
        add("PASS" if ok else "WARN", "Flow error handling documented",
            "" if ok else "describe error handling (Scope + run after) and where to see run history in RUNBOOK.md")

    if kind == "laravel":
        tests = [f for f in own if re.search(r"[/\\]tests[/\\]Feature[/\\].+Test\.php$", f)
                 and not f.endswith("ExampleTest.php")]
        add("PASS" if len(tests) >= 3 else "WARN", "Smoke checks",
            "%d feature test file(s)" % len(tests) + ("" if len(tests) >= 3 else "; write 3 to 5 checks of the main tasks"))
    elif kind == "electron":
        tests = [f for f in own if re.search(r"\.test\.[cm]?js$", f)]
        add("PASS" if tests else "WARN", "Smoke checks", "" if tests else "write 3 to 5 checks with node --test")
    if kind in ("laravel", "electron", "website"):
        ui = [f for f in own if f.endswith((".blade.php", ".html", ".vue", ".jsx", ".tsx"))]
        badge = any(re.search(r">\s*Prototype\s*<", read(f)) for f in ui)
        add("PASS" if badge else "WARN", "Prototype badge", "" if badge else "show a Prototype badge in the navbar")
    if not os.path.exists(os.path.join(root, "AGENTS.md")):
        add("WARN", "AGENTS.md", "missing; it points AI agents and the review team to the right documents")

    if gate:
        if not team:
            add("FAIL", "Risk level is Team or sensitive",
                "the record says %s; change it to Team or sensitive and log why before the gate" % (risk or "nothing"))
        handover = read(os.path.join(root, "docs", "handover.md"))
        if not handover:
            add("FAIL", "docs/handover.md", "missing; the handover skill writes it")
        else:
            left = placeholders(handover)
            add("FAIL" if left else "PASS", "docs/handover.md complete",
                ("%d placeholder(s) left, such as %s" % (len(left), left[0])) if left else "")
            signed = re.search(r"(?i)Confirmed by:\s*(?!<)\S", handover)
            add("PASS" if signed else "FAIL", "Business owner sign-off recorded",
                "" if signed else "record who confirmed, when and how, from their reply to the questionnaire")
        if is_git:
            _, status = git(root, "status", "--porcelain")
            dirty = [l for l in status.splitlines() if l.strip()]
            add("FAIL" if dirty else "PASS", "Everything committed",
                "%d uncommitted change(s)" % len(dirty) if dirty else "")
            hist = secret_scan.scan_history(root)
            if hist:
                add("FAIL", "No secrets in git history",
                    "; ".join("%s: %s" % (p, f["description"]) for p, f in hist[:5])
                    + ". Ask the maker to change those secrets, then ask the review team how to clean the history")
            else:
                add("PASS", "No secrets in git history")

    fails = sum(1 for s, _, _ in results if s == "FAIL")
    warns = sum(1 for s, _, _ in results if s == "WARN")
    verdict = "NOT READY" if fails else ("READY WITH WARNINGS" if warns else "READY")
    print("# Ready check%s: %s (%s)\n" % (" for the readiness gate" if gate else "", os.path.basename(root), kind))
    print("Verdict: **%s** (%d fail, %d warning)\n" % (verdict, fails, warns))
    print("| Result | Check | Notes |\n|---|---|---|")
    for s, item, note in results:
        print("| %s | %s | %s |" % (s, item, note.replace("|", "/")))
    guardlib.audit("ReadyCheck", verdict, {"app": root, "gate": gate, "fails": fails, "warnings": warns})
    if "--json" in argv:
        print(json.dumps({"verdict": verdict, "fails": fails, "warnings": warns}))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
