#!/bin/sh
set -eu
cd "$(dirname "$0")"
compiler=${LEAN:-lean}
"$compiler" --version | grep -F 'version 4.36.0,' >/dev/null
report=$(mktemp)
trap 'rm -f "$report"' EXIT
"$compiler" -DwarningAsError=true Audit.lean > "$report" || { cat "$report"; exit 1; }
cat "$report"
diff -u AXIOMS.txt "$report"
python3 audit.py
