#!/usr/bin/env bash
# learned-taste-lint.sh — run Owner-approved regex rules from learned-lint-rules.tsv.
# Adapted from emilkowalski/skills learn-taste (https://github.com/emilkowalski/skills @82d613b), MIT.
#
# Usage: learned-taste-lint.sh <rules.tsv> <file|dir> [more...]
# Exit: 0 = clean, 1 = violation(s) found, 2 = usage error.
set -uo pipefail

[ $# -lt 2 ] && { echo "usage: learned-taste-lint.sh <rules.tsv> <file|dir> [more...]"; exit 2; }
RULES="$1"; shift
[ -f "$RULES" ] || { echo "no learned rules file: $RULES"; exit 0; }

python3 - "$RULES" "$@" <<'PY'
import re, sys
from pathlib import Path

rules_path = Path(sys.argv[1])
targets = [Path(p) for p in sys.argv[2:]]
rules = []
for line in rules_path.read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    parts = line.split("\t")
    if len(parts) < 3:
        continue
    rules.append((parts[0], parts[1], re.compile(parts[2], re.I)))

files = []
for t in targets:
    if t.is_dir():
        files.extend(p for p in t.rglob("*") if p.is_file() and p.suffix in {".tsx", ".jsx", ".ts", ".js", ".css", ".scss", ".html", ".md"})
    elif t.is_file():
        files.append(t)

hits = 0
for f in files:
    for lineno, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        for rid, sev, pat in rules:
            if pat.search(line):
                print(f"  [{sev}] {rid:<22} {f}:{lineno}")
                hits += 1

sys.exit(1 if hits else 0)
PY
