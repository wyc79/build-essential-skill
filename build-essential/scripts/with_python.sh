#!/usr/bin/env bash
# Run a Python script with the first Python 3.9+ that actually runs.
#   bash with_python.sh script.py [args...]
#   bash with_python.sh --which        print the command it would use
#   bash with_python.sh --candidates   print what it tries, in order
# Order: $PYTHON, python3, python, py -3, then ~/miniconda3, ~/anaconda3 and
# $LOCALAPPDATA/Programs/Python/Python3*. A candidate counts only if it runs: on Windows,
# python and python3 can be the Microsoft Store alias, which prints "Python was not found..."
# and exits 49 (measured 2026-12-06), so finding a name on PATH proves nothing.
# Same order as with_python.mjs, for projects whose scripts run under Node.
set -u
probe='import sys; sys.exit(sys.version_info < (3, 9))'

home=${HOME:-}
if [ -n "${LOCALAPPDATA:-}" ] && command -v cygpath >/dev/null 2>&1; then
  local_app_data=$(cygpath -u "$LOCALAPPDATA")
else
  local_app_data=${LOCALAPPDATA:-$home/AppData/Local}
fi
folders=("$home/miniconda3/python.exe" "$home/miniconda3/bin/python3"
         "$home/anaconda3/python.exe" "$home/anaconda3/bin/python3")
for d in "$local_app_data"/Programs/Python/Python3*; do
  [ -d "$d" ] && folders+=("$d/python.exe")
done

if [ "${1:-}" = "--candidates" ]; then
  [ -n "${PYTHON:-}" ] && printf '%s\n' "$PYTHON"
  printf '%s\n' python3 python "py -3" "${folders[@]}"
  exit 0
fi

found=()
try() { if "$@" -c "$probe" >/dev/null 2>&1; then found=("$@"); return 0; fi; return 1; }
if { [ -n "${PYTHON:-}" ] && try "$PYTHON"; } || try python3 || try python || try py -3; then
  :
else
  for c in "${folders[@]}"; do
    [ -f "$c" ] && try "$c" && break
  done
fi

if [ ${#found[@]} -eq 0 ]; then
  echo "with_python: no Python 3.9+ that runs. Tried \$PYTHON, python3, python, py -3," \
       "~/miniconda3, ~/anaconda3 and \$LOCALAPPDATA/Programs/Python/Python3*." \
       "Set PYTHON to the interpreter's full path." >&2
  exit 127
fi
if [ "${1:-}" = "--which" ]; then
  printf '%s\n' "${found[*]}"
  exit 0
fi
exec "${found[@]}" "$@"
