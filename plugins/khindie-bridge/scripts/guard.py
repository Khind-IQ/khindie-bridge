#!/usr/bin/env python3
"""PreToolUse guard for the Khindie Bridge.

  guard.py write|read|grep|bash    (hook JSON on stdin)

Prints a PreToolUse decision: "deny" blocks the call and tells Claude why, "ask" asks the user,
no output lets the normal permission flow continue.
"""
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402

RUN_SH = os.path.join(guardlib.plugin_root(), "scripts", "run.sh")
ENV_HINT = ("To see which settings are filled in without showing values, run: "
            "sh \"%s\" env_tool.py names .env" % RUN_SH)
HELP_SECRETS = (
    "Keep secrets out of code, chat and git: the app reads them from environment variables "
    "(Laravel: env() in config files only, then config()), from a .env file that is never committed, "
    "or from a vault. Put an empty placeholder in .env.example and ask the maker to type the real value "
    "into .env themselves. In Power Platform, use connections and environment variables of type Secret. "
    "See the build-safely skill."
)
HELP_DATA = ("Real records never come into the chat: read only the header row of a data file "
             "(Read with limit 1, or head -n 1), and only table and column names in a database. "
             "Build with made-up sample data.")


def decide(decision, reason, detail):
    guardlib.audit("PreToolUse", decision, detail)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": decision,
                                             "permissionDecisionReason": "Khindie guardrail: " + reason}}))
    sys.exit(0)


def worst(findings):
    if any(f["severity"] == "deny" for f in findings):
        return "deny"
    return "ask" if findings else None


def check_write(data):
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or ""
    texts = [ti.get(k) for k in ("content", "new_string", "new_source")]
    texts += [(e or {}).get("new_string") for e in ti.get("edits") or []]
    text = "\n".join(t for t in texts if isinstance(t, str))
    findings = guardlib.scan_text(text, path)
    name = os.path.basename(path) or "the file"
    detail = {"tool": data.get("tool_name"), "file": path, "rules": sorted({f["rule"] for f in findings})}
    secrets = [f for f in findings if not guardlib.is_data_finding(f)]
    personal = [f for f in findings if guardlib.is_data_finding(f)]
    d = worst(secrets)
    if d == "deny":
        decide("deny", "blocked writing %s because it contains %s. %s"
               % (name, guardlib.summarize(secrets), HELP_SECRETS), detail)
    if d == "ask":
        decide("ask", "%s looks like it contains %s. Approve only if this is not a real secret. %s"
               % (name, guardlib.summarize(secrets), HELP_SECRETS), detail)
    if personal:
        decide("ask", "%s contains %s. Real personal or customer data must not be copied into code, "
               "test files or documents. Use made-up sample data, or approve only if this data is made up."
               % (name, guardlib.summarize(personal)), detail)


def data_read_allowed(path, limit):
    if not guardlib.is_data_path(path) or guardlib.is_sample_data_path(path):
        return True
    try:
        return limit is not None and 0 < int(limit) <= 5
    except (TypeError, ValueError):
        return False


def check_read(data):
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("path") or ""
    detail = {"tool": data.get("tool_name"), "file": path}
    if guardlib.is_secret_path(path):
        decide("deny", "%s holds secrets, so it is not read into the conversation. Read .env.example "
               "for the list of settings. %s" % (os.path.basename(path), ENV_HINT), detail)
    if not data_read_allowed(path, ti.get("limit")):
        decide("deny", "%s may hold real records. %s" % (os.path.basename(path), HELP_DATA), detail)


SECRET_PROBES = [".env", ".env.local", ".env.production", "id_rsa", "server.pem", "server.key",
                 "credentials.json", "secrets.json"]


def check_grep(data):
    ti = data.get("tool_input") or {}
    path = ti.get("path") or ""
    glob = ti.get("glob") or ""
    detail = {"tool": "Grep", "path": path, "glob": glob}
    if guardlib.is_secret_path(path) or (glob and any(fnmatch.fnmatch(p, glob) for p in SECRET_PROBES)):
        decide("deny", "this search would read secret files into the conversation. %s" % ENV_HINT, detail)
    mode = ti.get("output_mode") or "files_with_matches"
    if mode == "content" and guardlib.is_data_path(path) and not guardlib.is_sample_data_path(path):
        decide("deny", "searching %s would print real records. %s" % (os.path.basename(path), HELP_DATA), detail)


READ_CMDS = {"cat", "less", "more", "head", "tail", "type", "bat", "nl", "strings", "xxd", "od",
             "grep", "egrep", "fgrep", "rg", "awk", "sed", "base64", "get-content", "gc", "select-string",
             "sls", "findstr", "import-csv", "ipcsv", "format-hex", "fhx", "jq", "sort", "uniq", "cut",
             "column", "csvlook", "csvcut"}
COPY_CMDS = {"cp", "scp", "copy", "copy-item", "cpi", "rsync", "xcopy", "mv", "move", "move-item", "mi"}
NET_CMDS = {"curl", "wget", "invoke-webrequest", "iwr", "invoke-restmethod", "irm", "nc", "ncat", "ftp",
            "sftp", "http", "https"}
INTERPRETERS = {"python", "python3", "py", "node", "php", "ruby", "perl", "deno", "bun"}
DELETE_CMDS = {"rm", "rmdir", "rd", "del", "erase", "remove-item", "ri", "unlink", "shred"}
CD_CMDS = {"cd", "chdir", "set-location", "sl", "pushd", "push-location"}
SAFE_DELETE_PARTS = {".scaffold", "node_modules", "vendor", "dist", "build", "out", "__pycache__", ".venv",
                     "venv", ".pytest_cache", "coverage", ".vite"}
PRECIOUS_DELETE = re.compile(r"(?i)(\.sqlite3?$|\.db$|(^|/)\.env$|(^|/)\.git(/|$)|(^|/)docs(/|$)|"
                             r"(^|/)storage/app(/|$)|(^|/)imports?(/|$)|(^|/)exports?(/|$))")
EXFIL_HOSTS = re.compile(
    r"(?i)\b(pastebin\.com|paste\.ee|hastebin|ghostbin|transfer\.sh|file\.io|0x0\.st|tmpfiles\.org|"
    r"wetransfer\.com|webhook\.site|requestbin|pipedream\.net|ngrok\.io|ngrok-free\.app|ngrok\.app|"
    r"anonfiles|gofile\.io|termbin\.com|serveo\.net|localhost\.run|pinggy\.io|loca\.lt|trycloudflare\.com)\b")
TUNNEL_CMDS = {"ngrok", "localtunnel", "lt", "cloudflared", "bore", "expose", "pinggy"}
DESTRUCTIVE_SQL = re.compile(r"(?i)\b(DROP\s+(DATABASE|TABLE|SCHEMA)|TRUNCATE\s+TABLE?|DELETE\s+FROM\s+\w+\s*;?\s*$)")
DESTRUCTIVE_LARAVEL = re.compile(r"\bartisan\s+(migrate:fresh|migrate:reset|migrate:refresh|db:wipe)\b")
ENV_FILE_MENTION = re.compile(r"(?<![\w.-])\.env(?:\.(?!example|sample|template|dist)[\w-]+)?(?![\w.-])")
LAN_HOST = re.compile(r"(?i)--host(?:=|\s+)(?!127\.0\.0\.1|localhost)\S+|--host\s*(?:$|--)|\b0\.0\.0\.0\b")
SPLIT_RE = re.compile(r"&&|\|\||;|\||\n|\$\(|`|\(|\)")
STMT_RE = re.compile(r"&&|\|\||;|\||\n")


def resolve(cwd, p):
    p = os.path.expanduser(p.strip("'\""))
    if os.name == "nt":
        m = re.match(r"^/([a-zA-Z])(/.*)?$", p)
        if m:
            p = m.group(1).upper() + ":" + (m.group(2) or "/")
    if not os.path.isabs(p):
        p = os.path.join(cwd, p)
    return os.path.normpath(p)


def tokens_of(seg, powershell):
    if powershell:
        seg = seg.replace("\\", "/")
    try:
        toks = shlex.split(seg, posix=True)
    except ValueError:
        toks = seg.split()
    raw = [t.strip("'\"").replace("\\", "/") for t in seg.split()]
    return toks, raw


def strip_prefix(toks):
    while toks:
        t = toks[0]
        if (re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t) or t in ("sudo", "command", "exec", "nohup", "time", "&", "=")
                or re.match(r"^\$[A-Za-z_][\w:]*=?$", t)):
            toks = toks[1:]
            continue
        break
    return toks


def positional(args):
    return [a for a in args if not a.startswith("-") and not re.match(r"^/[a-zA-Z]$", a)]


def first_n_lines(prog, args):
    joined = " ".join(args)
    if prog == "head":
        m = re.search(r"(?:-n\s*|--lines=|^-|\s-)(\d+)", joined)
        return int(m.group(1)) if m else 10
    if prog in ("get-content", "gc"):
        m = re.search(r"(?i)-(?:totalcount|first|head)\s+(\d+)", joined)
        return int(m.group(1)) if m else None
    return None


def run(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=25, errors="replace")
        return p.returncode, p.stdout, p.stderr
    except Exception as exc:  # noqa: BLE001
        return 127, "", str(exc)


def scan_diff(diff):
    results, current, added = [], None, {}
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and not line.startswith("+++") and current:
            added.setdefault(current, []).append(line[1:])
    for fname, lines in added.items():
        for f in guardlib.scan_text("\n".join(lines), fname):
            f = dict(f, line=0, description="%s in %s" % (f["description"], fname))
            results.append(f)
    return results


def commit_findings(cwd, include_worktree):
    results = []
    rc, names, _ = run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"], cwd)
    if rc != 0:
        return results
    staged = [n for n in names.splitlines() if n.strip()]
    if include_worktree:
        _, more, _ = run(["git", "diff", "--name-only", "--diff-filter=ACMR"], cwd)
        staged += [n for n in more.splitlines() if n.strip()]
    for name in staged:
        if guardlib.is_secret_path(name):
            results.append({"rule": "secret-file", "severity": "deny", "line": 0,
                            "description": "the secret file %s would be committed" % name})
    _, diff, _ = run(["git", "diff", "--cached", "-U0", "--no-color"], cwd)
    results += scan_diff(diff)
    if include_worktree:
        _, diff, _ = run(["git", "diff", "-U0", "--no-color"], cwd)
        results += scan_diff(diff)
    gl = shutil.which("gitleaks")
    if gl and not include_worktree:
        rc, _, _ = run([gl, "git", "--staged", "--no-banner", "--redact", "--exit-code", "1"], cwd)
        if rc not in (0, 1):
            rc, _, _ = run([gl, "protect", "--staged", "--no-banner", "--redact"], cwd)
        if rc == 1:
            results.append({"rule": "gitleaks", "severity": "deny", "line": 0,
                            "description": "gitleaks found secrets in the staged changes"})
    return results


COMMIT_VALUE_LONG = {"--message", "--file", "--author", "--date", "--template", "--reuse-message",
                     "--reedit-message", "--fixup", "--squash", "--cleanup", "--trailer", "--pathspec-from-file"}


def commit_takes_worktree(args):
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--":
            return True if args[i + 1:] else False
        if a in ("--all", "--include", "--only"):
            return True
        if a.startswith("--"):
            if a in COMMIT_VALUE_LONG:
                i += 1
        elif a.startswith("-") and len(a) > 1:
            cluster = a[1:]
            if "a" in cluster.split("m")[0] or cluster in ("i", "o"):
                return True
            for j, ch in enumerate(cluster):
                if ch in "mFCct":
                    if j == len(cluster) - 1:
                        i += 1
                    break
        else:
            return True
        i += 1
    return False


def parse_git(args, cwd):
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-C" and i + 1 < len(args):
            cwd = resolve(cwd, args[i + 1])
            i += 2
        elif a in ("-c", "--git-dir", "--work-tree", "--namespace", "--exec-path") and i + 1 < len(args):
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            return a, args[i + 1:], cwd
    return None, [], cwd


def in_apps(path):
    return guardlib.is_inside(path, guardlib.apps_dir())


def check_git(sub, rest, cwd, detail):
    apps = in_apps(cwd)
    if sub == "add":
        paths = positional(rest)
        for a in paths:
            if guardlib.is_secret_path(a):
                decide("deny", "%s holds secrets and is never committed. Add it to .gitignore and commit "
                       ".env.example with empty placeholders instead." % a, detail)
        if any(a in (".", "-A", "--all", "*", ":/") for a in rest) or not paths:
            for cand in (".env", ".env.local", ".env.production"):
                if os.path.exists(os.path.join(cwd, cand)):
                    rc, _, _ = run(["git", "check-ignore", "-q", cand], cwd)
                    if rc == 1:
                        decide("deny", "%s exists and is not in .gitignore, so this would stage it. "
                               "Add %s to .gitignore first." % (cand, cand), detail)
    elif sub == "commit":
        findings = commit_findings(cwd, commit_takes_worktree(rest))
        d = worst(findings)
        if d:
            detail["rules"] = sorted({f["rule"] for f in findings})
            decide(d, "the commit %s: %s. Take the value out of the code, unstage the file "
                   "(git restore --staged <file>) and load it from the environment. If a real key was ever "
                   "committed, treat it as leaked and ask the maker to change it. %s"
                   % ("was blocked" if d == "deny" else "needs a check", guardlib.summarize(findings),
                      HELP_SECRETS), detail)
    elif sub == "push":
        if apps:
            decide("deny", "apps in the Apps folder stay in local git until the readiness gate, so they are "
                   "never pushed. The only thing that leaves this computer is the handover zip, sent by "
                   "the maker.", detail)
        if any(a in ("--force", "-f", "--force-with-lease") for a in rest) and \
                any(a.split(":")[-1] in ("main", "master", "production", "prod") for a in rest):
            decide("ask", "force-pushing to a main or production branch rewrites shared history. "
                   "Confirm this is intended.", detail)
    elif sub == "remote" and rest[:1] and rest[0] in ("add", "set-url") and apps:
        decide("deny", "apps in the Apps folder stay in local git until the readiness gate, so they get no "
               "remote. After the gate, the review team decides where the repository lives.", detail)
    elif apps and (
            (sub == "clean" and any(re.match(r"^-\w*f", a) or a == "--force" for a in rest))
            or (sub == "reset" and "--hard" in rest)
            or (sub == "checkout" and "--" in rest and "." in rest)
            or (sub == "restore" and "--staged" not in rest and "-S" not in rest and positional(rest))
            or (sub == "branch" and any(a in ("-D", "--delete") for a in rest))
            or (sub == "stash" and rest[:1] and rest[0] in ("drop", "clear"))):
        decide("ask", "this throws away work in an app folder (git %s). The maker's changes and history are "
               "never discarded; commit them instead, and remove only what you created yourself." % sub, detail)


def check_delete(prog, args, cwd, detail):
    if prog in ("remove-item", "ri"):
        recursive = any(a.lower() in ("-recurse", "-r") for a in args)
    else:
        recursive = prog in ("rmdir", "rd") or any(
            re.match(r"^-[a-zA-Z]*[rR][a-zA-Z]*$", a) or a.lower() in ("--recursive", "/s") for a in args)
    targets = [resolve(cwd, t) for t in positional(args) if t not in ("-", "--")]
    for t in targets:
        if not in_apps(t):
            continue
        rel = os.path.relpath(t, guardlib.apps_dir()).replace("\\", "/")
        parts = set(rel.split("/"))
        if parts & SAFE_DELETE_PARTS:
            continue
        if recursive or PRECIOUS_DELETE.search(rel) or "/" not in rel:
            decide("ask", "this deletes %s in the Apps folder. The maker's files, data and history are never "
                   "deleted; remove only files you created yourself in this session." % rel, detail)


def check_bash(data):
    tool = data.get("tool_name") or "Bash"
    powershell = tool == "PowerShell"
    ti = data.get("tool_input") or {}
    command = ti.get("command") or ""
    cwd = data.get("cwd") or os.getcwd()
    detail = {"tool": tool, "command": command[:200]}

    inline = [f for f in guardlib.scan_text(command) if f["severity"] == "deny"]
    if inline:
        detail["rules"] = sorted({f["rule"] for f in inline})
        decide("deny", "this command contains %s. Never put secrets in commands; the app reads them from "
               ".env. %s" % (guardlib.summarize(inline), HELP_SECRETS), detail)

    if EXFIL_HOSTS.search(command):
        decide("ask", "this sends data to, or exposes the app through, a public service outside the company. "
               "Company data stays on approved systems. Approve only if Group IT agreed to this.", detail)

    for stmt in [s.strip() for s in STMT_RE.split(command) if s.strip()]:
        first = strip_prefix(tokens_of(stmt, powershell)[0])
        prog = os.path.basename(first[0].replace("\\", "/")).lower() if first else ""
        if prog.endswith(".exe"):
            prog = prog[:-4]
        if prog in INTERPRETERS and ENV_FILE_MENTION.search(stmt) and "env_tool.py" not in stmt:
            decide("ask", "this script opens a .env file, which holds secrets. Approve only if it loads "
                   "settings without printing them. %s" % ENV_HINT, detail)

    for seg in [s.strip() for s in SPLIT_RE.split(command) if s.strip()]:
        toks, raw = tokens_of(seg, powershell)
        toks = strip_prefix(toks)
        if not toks:
            continue
        prog = os.path.basename(toks[0].replace("\\", "/")).lower()
        if prog.endswith(".exe"):
            prog = prog[:-4]
        args = toks[1:]
        candidates = args + [r for r in raw[1:] if r not in args]

        if prog in CD_CMDS:
            dest = positional(args)
            cwd = resolve(cwd, dest[0]) if dest else guardlib.home_dir()
            continue

        if prog in READ_CMDS:
            for a in candidates:
                if not a.startswith("-") and guardlib.is_secret_path(a):
                    decide("deny", "%s holds secrets, so its contents are not printed into the conversation. %s"
                           % (a, ENV_HINT), detail)
                if guardlib.is_data_path(a) and not guardlib.is_sample_data_path(a):
                    n = first_n_lines(prog, args)
                    if n is None or n > 5:
                        decide("deny", "%s may hold real records. %s" % (a, HELP_DATA), detail)

        if prog in COPY_CMDS:
            pos = positional(args)
            for a in pos[:-1] if len(pos) > 1 else pos:
                if guardlib.is_secret_path(a):
                    decide("deny", "%s holds secrets and is not copied or moved elsewhere. Copying "
                           ".env.example to .env is fine." % a, detail)

        if prog in NET_CMDS:
            for a in candidates:
                if guardlib.is_secret_path(re.sub(r"^(?:[\w-]+=)?@", "", a)):
                    decide("deny", "this would send the secret file %s over the network." % a, detail)

        if (prog in ("env", "printenv") and not args) or (prog == "set" and not args and not powershell) or \
                (prog in ("get-childitem", "gci", "dir", "ls") and [a.lower().rstrip("/") for a in args] == ["env:"]) or \
                "[environment]::getenvironmentvariables" in seg.lower():
            decide("ask", "printing every environment variable can show secrets in the conversation. "
                   "Print only the variable you need, by name.", detail)

        if prog == "git" and args:
            sub, rest, git_cwd = parse_git(args, cwd)
            if sub:
                check_git(sub, rest, git_cwd, detail)

        if prog in DELETE_CMDS:
            check_delete(prog, args, cwd, detail)

        if prog in TUNNEL_CMDS or (prog == "tailscale" and "funnel" in args):
            decide("ask", "this exposes the app to the internet. Apps run only on this computer until "
                   "Group IT accepts them.", detail)
        if prog == "gh" and args[:2] in (["gist", "create"], ["repo", "create"]) and "--public" in args:
            decide("ask", "this creates something public that anyone can read. Company code and data stay "
                   "private unless Group IT agreed otherwise.", detail)

        serving = ("artisan" in seg and " serve" in seg) or prog in ("vite", "npm", "npx", "pnpm", "yarn") \
            or (prog in INTERPRETERS and ("http.server" in seg or " -S " in seg + " "))
        if serving and (LAN_HOST.search(seg) or ("http.server" in seg and not re.search(
                r"(?:--bind|-b)\s+(?:127\.0\.0\.1|localhost)", seg))):
            decide("ask", "this makes the app reachable from other devices. Apps run only on this computer "
                   "(127.0.0.1) until Group IT accepts them.", detail)

        if DESTRUCTIVE_LARAVEL.search(seg) or (prog in ("psql", "mysql", "sqlcmd", "sqlite3") and
                                               DESTRUCTIVE_SQL.search(seg)):
            decide("ask", "this wipes database data or tables. If the maker has entered or imported data, "
                   "change the database with a new migration instead. Make sure this is a local or test "
                   "database.", detail)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except Exception:  # noqa: BLE001
        sys.exit(0)
    handler = {"write": check_write, "read": check_read, "grep": check_grep, "bash": check_bash}.get(mode)
    if handler:
        handler(data)
    sys.exit(0)


if __name__ == "__main__":
    main()
