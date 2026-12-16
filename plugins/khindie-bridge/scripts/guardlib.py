"""Shared detection rules for the Khindie Bridge.

Standard library only, Python 3.8+. Used by the hooks (guard.py), the ready check, the handover
zip and the git pre-commit scan, so every entry point applies the same rules.

Severity: "deny" blocks the action (high-confidence secret). "ask" asks the user (could be a
false positive).
"""
import fnmatch
import json
import os
import re
import time

SECRET_RULES = [
    ("private-key", "deny",
     re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----"),
     "a private key"),
    ("aws-access-key", "deny",
     re.compile(r"\b(?:AKIA|ASIA|AGPA|AIDA|AROA|ANPA|ANVA|AIPA)[A-Z0-9]{16}\b"),
     "an AWS access key"),
    ("github-token", "deny",
     re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{60,}\b"),
     "a GitHub token"),
    ("gitlab-token", "deny", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b"), "a GitLab token"),
    ("slack-token", "deny", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}\b"), "a Slack token"),
    ("slack-webhook", "deny",
     re.compile(r"https://hooks\.slack\.com/services/T[A-Za-z0-9]+/B[A-Za-z0-9]+/[A-Za-z0-9]+"),
     "a Slack webhook URL"),
    ("teams-webhook", "ask",
     re.compile(r"https://[a-z0-9-]+\.webhook\.office\.com/webhookb2/[^\s\"']+"),
     "a Microsoft Teams webhook URL"),
    ("google-api-key", "deny", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"), "a Google API key"),
    ("stripe-key", "deny", re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b"), "a Stripe live key"),
    ("anthropic-key", "deny", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}\b"), "an Anthropic API key"),
    ("openai-key", "deny",
     re.compile(r"\bsk-(?:proj|svcacct|admin)-[A-Za-z0-9_\-]{20,}\b|\bsk-[A-Za-z0-9]{20}T3BlbkFJ[A-Za-z0-9]{20}\b"),
     "an OpenAI API key"),
    ("azure-storage-key", "deny",
     re.compile(r"AccountKey=[A-Za-z0-9+/]{40,}={0,2}"), "an Azure storage account key"),
    ("azure-sas-token", "ask",
     re.compile(r"[?&]sig=[A-Za-z0-9%+/]{30,}={0,2}"), "an Azure SAS token signature"),
    ("sendgrid-key", "deny", re.compile(r"\bSG\.[A-Za-z0-9_\-]{22}\.[A-Za-z0-9_\-]{43}\b"), "a SendGrid key"),
    ("twilio-key", "deny", re.compile(r"\bSK[0-9a-fA-F]{32}\b"), "a Twilio API key"),
    ("jwt", "ask",
     re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b"),
     "a JSON Web Token"),
    ("laravel-app-key", "deny",
     re.compile(r"APP_KEY\s*=\s*base64:[A-Za-z0-9+/]{40,}={0,2}"), "a Laravel APP_KEY"),
    ("db-url-password", "deny",
     re.compile(r"\b(?:postgres(?:ql)?|mysql|mariadb|sqlserver|mssql|mongodb(?:\+srv)?|redis|amqp|redshift)://"
                r"[^\s:/@'\"]+:([^\s@'\"]{3,})@"),
     "a database connection string with a password"),
    ("odbc-password", "ask",
     re.compile(r"(?i)(?:^|[;\"'\s])(?:password|pwd)\s*=\s*([^;\"'\s]{6,})"),
     "a connection string with a password"),
    ("generic-secret-assignment", "ask",
     re.compile(r"(?i)\b([A-Za-z0-9_.\-]*(?:password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?key|"
                r"auth[_-]?token|access[_-]?token|client[_-]?secret|private[_-]?key|token))"
                r"\b[\"']?\s*(?:=>|:=|=|:)\s*[\"']([^\"'\s]{8,})[\"']"),
     "a hard-coded password, token or key"),
    ("env-secret-assignment", "ask",
     re.compile(r"(?im)^\s*(?:export\s+)?([A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|API_KEY|APIKEY|TOKEN|"
                r"ACCESS_KEY|PRIVATE_KEY|CLIENT_SECRET))\s*=\s*[\"']?([^\s\"'#]{8,})"),
     "a secret value in an environment file"),
]

VALUE_RULES = ("generic-secret-assignment", "env-secret-assignment", "odbc-password")

PLACEHOLDER_RE = re.compile(
    r"(?i)^(?:x+|\*+|\.+|-+|0+|changeme|change_me|change-me|replace[_-]?me|example|sample|dummy|"
    r"placeholder|redacted|secret|password|your[_-].*|<.*>|\{.*\}|\$\{.*\}|\$\(.*\)|%.*%|"
    r"null|none|true|false|todo|tbd|test|testing|fake.*|.*example.*|.*_here|.*-here|"
    r"env\(.*|getenv\(.*|process\.env.*|os\.environ.*|config\(.*|\$[A-Za-z_].*)$"
)

SAFE_LINE_RE = re.compile(
    r"(?i)(getenv\(|\benv\(|\$_ENV\[|\$_SERVER\[|process\.env|os\.environ|os\.getenv|"
    r"config\(['\"]|Environment\.GetEnvironmentVariable|System\.getenv|KeyVault|SecretClient|"
    r"secretsmanager|ssm\.get_parameter|vault\s+kv|\$\{\{\s*secrets\.)"
)


BENIGN_VALUE_RE = re.compile(
    r"(?i)\||^(?:required|nullable|sometimes|confirmed|string|hashed|bail|current_password|"
    r"password_confirmation|new-password|current-password)$")


def _is_placeholder(value):
    v = value.strip().strip("'\"")
    if PLACEHOLDER_RE.match(v) or BENIGN_VALUE_RE.search(v):
        return True
    return len(set(v)) <= 2


def scan_text(text, path=None):
    """Findings as dicts with rule, severity, line and description. Never holds the secret itself."""
    findings = []
    if not text:
        return findings
    is_example_file = bool(path) and is_example_path(path)
    for lineno, line in enumerate(text.splitlines(), 1):
        if len(line) > 5000:
            line = line[:5000]
        for rule_id, severity, rx, desc in SECRET_RULES:
            for m in rx.finditer(line):
                if rule_id in VALUE_RULES:
                    value = m.group(m.lastindex or 1)
                    if is_example_file or _is_placeholder(value) or SAFE_LINE_RE.search(line):
                        continue
                if rule_id == "db-url-password":
                    value = m.group(1)
                    if _is_placeholder(value) or value.startswith(("$", "%")):
                        continue
                findings.append({"rule": rule_id, "severity": severity, "line": lineno,
                                 "description": desc})
                break
    findings.extend(scan_personal_data(text))
    return findings


NRIC_RE = re.compile(r"\b\d{6}-\d{2}-\d{4}\b")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
SAMPLE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", "example.invalid", "test.com",
                        "localhost")


def _luhn_ok(digits):
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def scan_personal_data(text):
    findings = []
    nric = len(NRIC_RE.findall(text))
    if nric >= 3:
        findings.append({"rule": "bulk-nric", "severity": "ask", "line": 0,
                         "description": "%d Malaysian IC (NRIC) numbers" % nric})
    cards = 0
    for m in CARD_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and _luhn_ok(digits) and len(set(digits)) > 2:
            cards += 1
    if cards:
        findings.append({"rule": "card-number", "severity": "ask", "line": 0,
                         "description": "%d payment card number(s)" % cards})
    emails = {e.lower() for e in EMAIL_RE.findall(text)}
    emails = {e for e in emails if not e.endswith(SAMPLE_EMAIL_DOMAINS)}
    if len(emails) >= 20:
        findings.append({"rule": "bulk-emails", "severity": "ask", "line": 0,
                         "description": "%d personal email addresses" % len(emails)})
    return findings


def is_data_finding(f):
    return f["rule"].startswith(("bulk-", "card-"))


SECRET_FILE_GLOBS = [
    ".env", ".env.*", "*.env", ".envrc",
    "*.pem", "*.key", "*.p12", "*.pfx", "*.jks", "*.keystore", "*.ppk",
    "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
    "credentials", "credentials.json", "client_secret*.json", "service-account*.json",
    "*.kdbx", ".netrc", ".pgpass", ".npmrc", ".pypirc", ".git-credentials",
    "secrets.yml", "secrets.yaml", "secrets.json", "auth.json",
]
SECRET_DIR_PARTS = {".ssh", ".aws", ".azure", ".gnupg", ".kube", "secrets", ".secrets"}
EXAMPLE_SUFFIXES = (".example", ".sample", ".template", ".dist", ".tpl")


def _base(path):
    return path.replace("\\", "/").rstrip("/").split("/")[-1]


def is_example_path(path):
    base = _base(path).lower()
    return base.endswith(EXAMPLE_SUFFIXES) or ".example." in base or ".sample." in base


def is_secret_path(path):
    """True when the path looks like a file that holds real secrets."""
    if not path:
        return False
    norm = path.replace("\\", "/").lstrip("<>")
    base = _base(norm)
    if not base or is_example_path(norm) or base.endswith(".pub"):
        return False
    if any(fnmatch.fnmatch(base, g) for g in SECRET_FILE_GLOBS):
        return True
    parts = [p for p in norm.split("/") if p]
    return any(p in SECRET_DIR_PARTS for p in parts[:-1])


DATA_FILE_EXT = (".csv", ".tsv")
SAMPLE_DATA_PARTS = {"tests", "test", "database", "seeders", "factories", "fixtures", "sample-data"}


def is_data_path(path):
    return bool(path) and _base(path).lower().endswith(DATA_FILE_EXT)


def is_sample_data_path(path):
    parts = [p.lower() for p in path.replace("\\", "/").split("/") if p]
    return any(p in SAMPLE_DATA_PARTS for p in parts[:-1])


def home_dir():
    return os.environ.get("KHINDIE_HOME") or os.path.expanduser("~")


def plugin_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def settings_path():
    return os.path.join(plugin_root(), "company", "settings.md")


def read_settings():
    try:
        with open(settings_path(), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def apps_dir():
    if os.environ.get("KHINDIE_APPS_DIR"):
        return os.path.abspath(os.path.expanduser(os.environ["KHINDIE_APPS_DIR"]))
    m = re.search(r"(?m)^- Location: `([^`]+)` in the maker's home folder", read_settings())
    return os.path.join(home_dir(), m.group(1) if m else "Apps")


def personal_time_limit_days():
    m = re.search(r"(?m)^- Time limit: (\d+) days", read_settings())
    return int(m.group(1)) if m else 90


def norm(path):
    return os.path.normcase(os.path.abspath(path))


def is_inside(path, root):
    p, r = norm(path), norm(root)
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:
        return False


def find_app_root(path):
    """The app folder (holding docs/decision-record.md) at or above path, inside the Apps folder."""
    apps = apps_dir()
    cur = os.path.abspath(path)
    while is_inside(cur, apps) and norm(cur) != norm(apps):
        if os.path.isfile(os.path.join(cur, "docs", "decision-record.md")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    if os.path.isfile(os.path.join(path, "docs", "decision-record.md")):
        return os.path.abspath(path)
    return None


def record_fields(app_root):
    """The field table at the top of docs/decision-record.md, as a dict."""
    fields = {}
    try:
        with open(os.path.join(app_root, "docs", "decision-record.md"), encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return fields
    for m in re.finditer(r"(?m)^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", text.split("\n## ")[0]):
        key, value = m.group(1), m.group(2)
        if key.lower() not in ("field", "---") and not key.startswith("-"):
            fields[key] = value
    return fields


def is_placeholder_value(value):
    v = (value or "").strip()
    return not v or (v.startswith("<") and v.endswith(">"))


def audit(event, decision, detail):
    try:
        base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(home_dir(), ".claude", "khindie-bridge")
        os.makedirs(base, exist_ok=True)
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": event,
               "decision": decision, "detail": detail,
               "cwd": os.getcwd(), "user": os.environ.get("USER") or os.environ.get("USERNAME")}
        with open(os.path.join(base, "audit.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
    except Exception:  # noqa: BLE001
        pass


def summarize(findings, limit=5):
    parts = []
    for f in findings[:limit]:
        where = (" (line %d)" % f["line"]) if f.get("line") else ""
        parts.append(f["description"] + where)
    if len(findings) > limit:
        parts.append("and %d more" % (len(findings) - limit))
    return "; ".join(parts)
