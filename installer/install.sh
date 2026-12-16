#!/bin/sh
# Khindie Bridge installer for macOS (also works on Linux).
# Makers double-click "Install on Mac.command", which runs this script. It checks the computer, copies
# the toolkit onto it, and switches it on in Claude Code for this user. Running it again updates the
# toolkit in place and keeps its audit log.
#
# For Group IT:
#   KHINDIE_INSTALL_DIR  where the toolkit is copied
#                        (default: ~/Library/Application Support/KhindieBridge on macOS)
#   CLAUDE_CONFIG_DIR    Claude Code's own setting; set it to test the installer in a throwaway folder

SRC=$(cd "$(dirname "$0")/.." && pwd)
case "$(uname -s)" in
  Darwin) DEFAULT_TARGET="$HOME/Library/Application Support/KhindieBridge" ;;
  *)      DEFAULT_TARGET="${XDG_DATA_HOME:-$HOME/.local/share}/KhindieBridge" ;;
esac
TARGET="${KHINDIE_INSTALL_DIR:-$DEFAULT_TARGET}"
PLUGIN_ID="khindie-bridge@khindie"

ok() { printf '  \033[32mOK\033[0m   %s\n' "$1"; }
fail() {
  printf '\n\033[31mNOT INSTALLED: %s\033[0m\n' "$1"
  echo "Please send a screenshot of this window to Group IT (KIQ)."
  exit 1
}

has_clt() {
  [ "$(uname -s)" != "Darwin" ] && return 0
  xcode-select -p >/dev/null 2>&1
}

usable() {
  # On a Mac without Apple's command line tools, /usr/bin/python3 and /usr/bin/git only open an install dialog.
  case "$1" in
    /usr/bin/python3|/usr/bin/git) has_clt ;;
    *) return 0 ;;
  esac
}

find_claude() {
  for p in "$(command -v claude 2>/dev/null)" "$HOME/.local/bin/claude" "$HOME/.claude/local/claude" \
           /opt/homebrew/bin/claude /usr/local/bin/claude "$HOME/.npm-global/bin/claude"; do
    [ -n "$p" ] && [ -x "$p" ] && { echo "$p"; return 0; }
  done
  return 1
}

find_python() {
  for name in python3 python; do
    p=$(command -v "$name" 2>/dev/null) || continue
    usable "$p" || continue
    "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1 && { echo "$p"; return 0; }
  done
  return 1
}

echo
printf '\033[36mKhindie Bridge installer\033[0m\n'
echo "-------------------------"
echo "Close Claude Code before installing. Checking this computer..."

[ -f "$SRC/.claude-plugin/marketplace.json" ] || fail "the toolkit files are missing. The installer must stay in the same folder as the '.claude-plugin' and 'plugins' folders."

CLAUDE=$(find_claude) || fail "Claude Code is not installed on this computer. Ask Group IT to install it first."
ok "Claude Code found"

if ! has_clt; then
  fail "Apple's command line tools are missing (they include Git and Python). Open Terminal, run: xcode-select --install, then run this installer again. If that needs an admin password you don't have, ask Group IT."
fi

PY=$(find_python) || fail "Python 3 is not installed on this computer. Ask Group IT to install Python 3 first: the safety checks need it."
ok "Python 3 found"

GIT=$(command -v git 2>/dev/null)
{ [ -n "$GIT" ] && usable "$GIT"; } || fail "Git is not installed on this computer. Ask Group IT to install it first."
ok "Git found"

echo
echo "Copying the toolkit to this computer..."
if [ "$(cd "$SRC" && pwd -P)" != "$(mkdir -p "$TARGET" && cd "$TARGET" && pwd -P)" ]; then
  mkdir -p "$TARGET" || fail "could not create $TARGET."
  for part in .claude-plugin plugins; do
    if ! { rm -rf "${TARGET:?}/$part" && cp -R "$SRC/$part" "$TARGET/$part"; }; then
      fail "could not copy the toolkit to $TARGET. Close Claude Code and try again."
    fi
  done
fi
ok "Copied to $TARGET"

echo
echo "Switching the toolkit on in Claude Code..."
STATE=$("$CLAUDE" plugin marketplace list --json 2>/dev/null | "$PY" -c '
import json, os, sys
try:
    items = json.load(sys.stdin)
except ValueError:
    print("unknown"); sys.exit()
target = os.path.realpath(sys.argv[1])
for m in items:
    if m.get("name") == "khindie":
        same = m.get("source") == "directory" and m.get("path") and os.path.realpath(m["path"]) == target
        print("same" if same else "other"); sys.exit()
print("none")
' "$TARGET")
if [ "$STATE" = "other" ]; then
  "$CLAUDE" plugin marketplace remove khindie >/dev/null 2>&1
fi
if [ "$STATE" != "same" ]; then
  "$CLAUDE" plugin marketplace add "$TARGET" || fail "Claude Code could not add the toolkit."
fi

"$CLAUDE" plugin install "$PLUGIN_ID" --scope user || fail "Claude Code could not install the toolkit."

enabled() {
  "$CLAUDE" plugin list --json 2>/dev/null | "$PY" -c '
import json, sys
try:
    items = json.load(sys.stdin)
except ValueError:
    print("error"); sys.exit()
for p in items:
    if p.get("id") == sys.argv[1] and p.get("scope") == "user":
        print("yes" if p.get("enabled") is True else "no"); sys.exit()
print("missing")
' "$PLUGIN_ID"
}
ON=$(enabled)
if [ "$ON" = "no" ]; then
  "$CLAUDE" plugin enable "$PLUGIN_ID" --scope user >/dev/null 2>&1
  ON=$(enabled)
fi
[ "$ON" = "error" ] && fail "Claude Code could not list its plugins. Ask Group IT to update Claude Code."
[ "$ON" = "yes" ] || fail "the toolkit did not show as switched on in Claude Code."
ok "Toolkit installed and switched on"

"$PY" "$TARGET/plugins/khindie-bridge/scripts/always_on.py" install >/dev/null 2>&1 && ok "Always-on rules added for every project"

echo
printf '\033[32mDONE. The Khindie Bridge is installed.\033[0m\n'
echo
echo "Next steps:"
echo "  1. Open Claude Code again."
echo "  2. To check, type  /khindie-bridge:always-on  in Claude Code. It should say ON for every project."
echo "  3. To start a new app, open Claude Code in your Apps folder and say what you need."
exit 0
