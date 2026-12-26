#!/usr/bin/env bash
set -euo pipefail

# manuf v2.0 doctor — verifies manuf-owned skills (.manuf-installed marker),
# companion scripts, and runtime dependencies (including actual Playwright resolution).
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="claude"
PROJECT_DIR=""
TOOLS_HOME="${MANUF_HOME:-$HOME/.local/share/manuf}"
MARKER=".manuf-installed"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:?missing value for --target}"; shift 2 ;;
    --dir) PROJECT_DIR="${2:?missing value for --dir}"; shift 2 ;;
    *) shift ;;
  esac
done

case "$TARGET" in
  claude) CHECK_DIRS=("$HOME/.claude/skills") ;;
  agents|codex) CHECK_DIRS=("$HOME/.agents/skills") ;;
  cursor) CHECK_DIRS=("$HOME/.cursor/skills") ;;
  all) CHECK_DIRS=("$HOME/.claude/skills" "$HOME/.agents/skills") ;;
  project) CHECK_DIRS=("${PROJECT_DIR:-.}/.claude/skills") ;;
  *) CHECK_DIRS=("$HOME/.claude/skills") ;;
esac

FAILS=0
ok()   { printf "  PASS  %-38s %s\n" "$1" "${2:-}"; }
warn() { printf "  OPT   %-38s %s\n" "$1" "${2:-}"; }
miss() { printf "  MISS  %-38s %s\n" "$1" "${2:-}"; FAILS=$((FAILS + 1)); }

echo "=== manuf v2.0 Doctor ==="
echo "Repo root:   $ROOT"
echo "Tools home:  $TOOLS_HOME"
echo ""

echo "1) Core Runtime Dependencies"
if command -v python3 >/dev/null 2>&1; then
  pv="$(python3 -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")')"
  python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,12) else 1)' \
    && ok "python3 ($pv)" "stdlib only" || miss "python3 ($pv)" "need >= 3.12"
else
  miss "python3" "install Python 3.12+"
fi

if command -v node >/dev/null 2>&1; then
  nv="$(node -v)"
  node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 20 ? 0 : 1)' \
    && ok "node ($nv)" "built-in APIs only" || miss "node ($nv)" "need >= 20"
else
  miss "node" "install Node.js 20+ (nvm / NodeSource)"
fi

command -v git >/dev/null 2>&1 && ok "git" || miss "git" "required for tree hashes"
command -v ffmpeg >/dev/null 2>&1 && ok "ffmpeg" "video/audio encoding" || warn "ffmpeg" "needed for Stage 6 launch video"
command -v ffprobe >/dev/null 2>&1 && ok "ffprobe" "media QA" || warn "ffprobe" "needed for Stage 6 launch video"
command -v pdftoppm >/dev/null 2>&1 && ok "pdftoppm" "PDF page QA" || warn "pdftoppm" "install poppler / poppler-utils"
command -v gitleaks >/dev/null 2>&1 && ok "gitleaks" "secret-scan" || warn "gitleaks" "optional (https://github.com/gitleaks/gitleaks)"
command -v jq >/dev/null 2>&1 && ok "jq" "hook JSON parsing" || warn "jq" "optional for rigor-gate.sh"

# Check ACTUAL Playwright Node package resolution (not just Chrome binary!)
if command -v node >/dev/null 2>&1 && node -e '
const fs = require("fs"), path = require("path"), { createRequire } = require("module");
const os = require("os");
const cands = [
  process.env.PLAYWRIGHT_PATH,
  path.join(process.cwd(), "package.json"),
  path.join(process.env.MANUF_HOME || path.join(os.homedir(), ".local/share/manuf"), "playwright/package.json"),
].filter(Boolean);
for (const c of cands) {
  if (!fs.existsSync(c)) continue;
  const req = createRequire(c);
  for (const pkg of ["playwright", "playwright-core"]) {
    try { req.resolve(pkg); process.exit(0); } catch {}
  }
}
process.exit(1);
' 2>/dev/null; then
  ok "playwright (Node package)" "qa-walk ready"
else
  warn "playwright (Node package)" "run ./install.sh --with-deps (or set PLAYWRIGHT_PATH)"
fi

echo ""
echo "2) Repo CLI Gates, Templates & Companion Helpers"
for f in manuf-line.py dmaic-check.py cut.py qa-walk-init.py qa-walk-runner.mjs test_qa_walk.py launch-preflight.mjs rigor-gate.sh rigor-run.py walk-check.py trace-check.py manuf-qa-stamp.sh manuf-pack-validate.sh platform.sh; do
  [ -f "$ROOT/scripts/$f" ] && ok "scripts/$f" || miss "scripts/$f" "missing from repo"
done
[ -f "$ROOT/templates/rigor.md" ] && ok "templates/rigor.md" || miss "templates/rigor.md" "missing"
[ -f "$ROOT/skills/product-walk/tools/walkmap.py" ] && ok "skills/product-walk/tools/walkmap.py" || miss "walkmap.py" "missing"

ALL_SKILLS="manuf amazon-writing-rules pr-faq faq writing-style zen-product-flow five-step product-walk auteur spec rigor ponytail stress-test lenses manuf-product-design manuf-design-qa manufacture manuf-qa secret-scan ship-verify product-launch director"
for cdir in "${CHECK_DIRS[@]}"; do
  echo ""
  echo "3) Installed manuf-owned Skills ($cdir)"
  INST=0
  TOTAL=0
  for s in $ALL_SKILLS; do
    TOTAL=$((TOTAL + 1))
    if [ -f "$cdir/$s/SKILL.md" ] && [ -f "$cdir/$s/$MARKER" ]; then
      INST=$((INST + 1))
    elif [ -f "$cdir/$s/SKILL.md" ]; then
      warn "skill: $s" "exists without $MARKER (external copy)"
    else
      warn "skill: $s" "not installed yet (run ./install.sh --target $TARGET)"
    fi
  done
  echo "  manuf-owned installed: $INST / $TOTAL skills"
done

echo ""
if [ "$FAILS" -gt 0 ]; then
  echo "RESULT: $FAILS required check(s) missing."
  exit 1
fi
echo "RESULT: All required runtime checks and repo scripts OK."
