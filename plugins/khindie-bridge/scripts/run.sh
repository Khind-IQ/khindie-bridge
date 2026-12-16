#!/bin/sh
# Runs a toolkit script with whichever Python 3.8+ is installed, on macOS, Linux and Windows (Git Bash).
# On Windows "python3" is usually the Microsoft Store shortcut, which fails slowly, so it is tried last.
# The working interpreter is cached, because hooks run before every tool call.
case "$0" in
  */* | *\\*) DIR=${0%[/\\]*} ;;
  *)          DIR=. ;;
esac
SCRIPT="$1"; shift

CACHE=""
if [ -n "$CLAUDE_PLUGIN_DATA" ]; then
  CACHE="$CLAUDE_PLUGIN_DATA/python-path"
elif [ -n "$HOME" ]; then
  CACHE="$HOME/.claude/khindie-bridge/python-path"
fi

if [ -n "$CACHE" ] && [ -f "$CACHE" ]; then
  PY=""
  read -r PY < "$CACHE"
  if [ -n "$PY" ] && [ -x "$PY" ]; then
    exec "$PY" "$DIR/$SCRIPT" "$@"
  fi
fi

case "$OS" in
  Windows_NT) CANDIDATES="python py python3" ;;
  *)          CANDIDATES="python3 python py" ;;
esac

for NAME in $CANDIDATES; do
  PY=$(command -v "$NAME" 2>/dev/null) || continue
  if "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    if [ -n "$CACHE" ] && mkdir -p "${CACHE%/*}" 2>/dev/null; then
      printf '%s\n' "$PY" > "$CACHE.$$" 2>/dev/null && mv -f "$CACHE.$$" "$CACHE" 2>/dev/null
      rm -f "$CACHE.$$" 2>/dev/null
    fi
    exec "$PY" "$DIR/$SCRIPT" "$@"
  fi
done

if [ "$SCRIPT" = "session_start.py" ]; then
  echo "WARNING: the Khindie Bridge cannot run its safety checks because Python 3.8 or newer is not installed. Secret and data checks are OFF in this session. Tell the maker to ask Group IT to install Python 3, then restart Claude Code."
else
  echo "khindie-bridge: Python 3.8+ not found, check skipped." >&2
  [ "$SCRIPT" = "guard.py" ] || exit 1
fi
exit 0
