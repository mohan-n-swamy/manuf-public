#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "=== 1/5 manuf-line self-test ==="
PYTHONDONTWRITEBYTECODE=1 python3 scripts/manuf-line.py --self-test

echo "=== 2/5 cut.py self-test + dogfood demo ==="
PYTHONDONTWRITEBYTECODE=1 python3 scripts/cut.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 scripts/cut.py specs/001-manuf-v2/zen-flow/adopt-manuf/inventory.json --out specs/001-manuf-v2/zen-flow/adopt-manuf

echo "=== 3/5 dmaic-check self-test + sample comparison ==="
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dmaic-check.py --self-test
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dmaic-check.py power --sd 4.0 --delta 3.0 --alpha 0.05 --power 0.80

echo "=== 4/5 qa-walk unit tests ==="
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_qa_walk.py

echo "=== 5/5 launch-preflight self-test + dogfood check ==="
node scripts/launch-preflight.mjs --self-test
node scripts/launch-preflight.mjs --dir launch --spec specs/001-manuf-v2

echo "=== BONUS: manuf-line on specs/001-manuf-v2 (expect Stage 5 PENDING — honest baseline!) ==="
PYTHONDONTWRITEBYTECODE=1 python3 scripts/manuf-line.py specs/001-manuf-v2 || true
echo "Demo complete."
