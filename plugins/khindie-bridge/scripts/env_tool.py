#!/usr/bin/env python3
"""Work with an app's .env file without ever showing a value.

  env_tool.py names [FILE]           each setting in FILE (default .env), marked set or empty
  env_tool.py check [DIR]            settings .env.example lists that are missing or empty in .env
  env_tool.py set KEY VALUE [FILE]   set a setting that isn't secret; refuses passwords, keys and tokens
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardlib  # noqa: E402

LINE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_.]*)\s*=\s*(.*)$")
SECRET_KEY = re.compile(r"(?i)(PASSWORD|PASSWD|PWD|SECRET|TOKEN|PRIVATE|CREDENTIAL|API_?KEY|ACCESS_KEY|"
                        r"_KEY$|^KEY$|AUTH|SAS|CONNECTION_STRING|DSN|(DB|DATABASE|REDIS|MAIL|QUEUE|CACHE)_URL$)")


def parse(path):
    out = []
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = LINE.match(line)
                if m and not line.lstrip().startswith("#"):
                    raw = m.group(2).strip()
                    if raw[:1] not in ('"', "'"):
                        raw = re.sub(r"(^|\s+)#.*$", "", raw)
                    out.append((m.group(1), raw.strip("\"'") != ""))
    except OSError:
        return None
    return out


def cmd_names(path):
    items = parse(path)
    if items is None:
        print("%s does not exist." % path)
        return 1
    for key, filled in items:
        print("%s (%s)" % (key, "set" if filled else "empty"))
    return 0


def cmd_check(folder):
    example = parse(os.path.join(folder, ".env.example"))
    env = parse(os.path.join(folder, ".env"))
    if example is None:
        print("No .env.example in %s." % folder)
        return 1
    if env is None:
        print(".env is missing. Copy .env.example to .env first, then the maker fills in any secret values.")
        return 1
    have = dict(env)
    missing = [k for k, _ in example if k not in have]
    empty = [k for k, _ in example if k in have and not have[k]]
    if not missing and not empty:
        print("Every setting in .env.example is set in .env.")
        return 0
    if missing:
        print("Missing from .env: %s" % ", ".join(missing))
    if empty:
        print("Empty in .env: %s" % ", ".join(empty))
    secret = [k for k in missing + empty if SECRET_KEY.search(k)]
    if secret:
        print("The maker types these into .env themselves (never in the chat): %s" % ", ".join(secret))
    return 0


def cmd_set(key, value, path):
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", key):
        print("Not a valid setting name: %s" % key)
        return 2
    if SECRET_KEY.search(key) or [f for f in guardlib.scan_text("%s=%s" % (key, value)) if f["severity"] == "deny"]:
        print("%s looks secret, so it isn't set from here. Ask the maker to open .env and type the value "
              "after %s= themselves." % (key, key))
        return 3
    quoted = '"%s"' % value.replace("\\", "\\\\").replace('"', '\\"') if re.search(r"[\s#\"'$]", value) else value
    lines = []
    if os.path.exists(path):
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.read().splitlines()
    done = False
    for i, line in enumerate(lines):
        m = LINE.match(line)
        if m and m.group(1) == key and not line.lstrip().startswith("#"):
            lines[i] = "%s=%s" % (key, quoted)
            done = True
            break
    if not done:
        lines.append("%s=%s" % (key, quoted))
    tmp = path + ".khindie-tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    os.replace(tmp, path)
    print("Set %s in %s." % (key, path))
    return 0


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "names":
        return cmd_names(argv[1] if len(argv) > 1 else ".env")
    if argv[0] == "check":
        return cmd_check(argv[1] if len(argv) > 1 else ".")
    if argv[0] == "set" and len(argv) >= 3:
        return cmd_set(argv[1], argv[2], argv[3] if len(argv) > 3 else ".env")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
