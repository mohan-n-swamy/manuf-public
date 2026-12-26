#!/usr/bin/env bash
set -euo pipefail

# manuf-public one-command installer
# Installs /manuf + all 21 bundled sibling skills + companion gate scripts
# + optional runtime dependencies (ffmpeg, poppler, jq, gitleaks, Playwright Chromium).

ROOT="$(cd "$(dirname "$0")" && pwd)"
TARGET="claude"
PROJECT_DIR=""
WITH_DEPS=0
DRY_RUN=0
FORCE=0
UNINSTALL=0
DOCTOR_ONLY=0
TOOLS_HOME="${MANUF_HOME:-$HOME/.local/share/manuf}"
MARKER=".manuf-installed"

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Installs the complete manuf v2.0 workflow:
  - manuf (conductor + 14 station craft manuals + templates + CLI gates)
  - All 21 bundled sibling skills pulled by manuf
  - Companion gate helpers (rigor-gate.sh, rigor-run.py, walk-check.py,
    trace-check.py, walkmap.py, manuf-qa-stamp.sh, manuf-pack-validate.sh)

Options:
  --target <claude|agents|codex|cursor|all|project>
                        Install target (default: claude -> ~/.claude/skills)
                        all     -> ~/.claude/skills AND ~/.agents/skills
                        codex   -> ~/.agents/skills
                        cursor  -> ~/.cursor/skills
                        project -> <dir>/.claude/skills (requires --dir)
  --dir <path>          Target project directory (used with --target project)
  --with-deps           Install missing runtime deps (checks Node >= 20, installs Playwright Chromium into $MANUF_HOME)
  --force               Back up (to $MANUF_HOME/backups/) and overwrite existing skill directories
  --dry-run             Show actions without writing anything
  --doctor              Check installed skills, scripts, and runtime dependencies only
  --uninstall           Remove ONLY manuf-installed skills (checks .manuf-installed marker)
  -h, --help            Show this help
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:?missing value for --target}"; shift 2 ;;
    --dir) PROJECT_DIR="${2:?missing value for --dir}"; shift 2 ;;
    --with-deps) WITH_DEPS=1; shift ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --doctor) DOCTOR_ONLY=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

resolve_targets() {
  case "$TARGET" in
    claude)        printf '%s\n' "$HOME/.claude/skills" ;;
    agents|codex)  printf '%s\n' "$HOME/.agents/skills" ;;
    cursor)        printf '%s\n' "$HOME/.cursor/skills" ;;
    all)           printf '%s\n%s\n' "$HOME/.claude/skills" "$HOME/.agents/skills" ;;
    project)
      if [ -z "$PROJECT_DIR" ]; then
        echo "ERROR: --target project requires --dir <path>" >&2
        exit 2
      fi
      printf '%s\n' "$PROJECT_DIR/.claude/skills"
      ;;
    *) echo "ERROR: unsupported --target '$TARGET'" >&2; exit 2 ;;
  esac
}

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

backup_dir() {
  local dest="$1"
  local name
  name="$(basename "$dest")"
  local bdir="$TOOLS_HOME/backups/$(date -u +%Y%m%dT%H%M%SZ)"
  run_cmd mkdir -p "$bdir"
  echo "  BACKUP $dest -> $bdir/$name"
  run_cmd mv "$dest" "$bdir/$name"
}

check_node_20() {
  if ! command -v node >/dev/null 2>&1; then
    return 1
  fi
  node -e 'process.exit(Number(process.versions.node.split(".")[0]) >= 20 ? 0 : 1)'
}

install_deps() {
  echo "=== Checking & installing runtime dependencies ==="
  OS="$(uname -s)"
  if [ "$OS" = "Darwin" ]; then
    if ! command -v brew >/dev/null 2>&1; then
      echo "WARN: Homebrew not found; install from https://brew.sh/ then re-run --with-deps" >&2
    else
      for pkg in python@3.12 node git ffmpeg poppler jq gitleaks; do
        bin="$pkg"
        case "$pkg" in
          python@3.12) bin="python3" ;;
          poppler) bin="pdftoppm" ;;
        esac
        if command -v "$bin" >/dev/null 2>&1; then
          if [ "$bin" = "node" ] && ! check_node_20; then
            run_cmd brew upgrade node
          else
            echo "  OK   $bin"
          fi
        else
          run_cmd brew install "$pkg"
        fi
      done
    fi
  elif [ "$OS" = "Linux" ]; then
    need_apt=()
    command -v python3 >/dev/null 2>&1 || need_apt+=(python3 python3-venv)
    command -v git >/dev/null 2>&1 || need_apt+=(git)
    command -v ffmpeg >/dev/null 2>&1 || need_apt+=(ffmpeg)
    command -v pdftoppm >/dev/null 2>&1 || need_apt+=(poppler-utils)
    command -v jq >/dev/null 2>&1 || need_apt+=(jq)
    if [ "${#need_apt[@]}" -gt 0 ]; then
      if command -v apt-get >/dev/null 2>&1; then
        SUDO=""
        [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1 && SUDO="sudo"
        run_cmd $SUDO apt-get update
        run_cmd $SUDO apt-get install -y "${need_apt[@]}"
      else
        echo "WARN: apt-get not found. Install manually: ${need_apt[*]}" >&2
      fi
    fi
    if ! check_node_20; then
      echo "WARN: Node.js >= 20 is required (Ubuntu 24.04 apt ships Node 18)." >&2
      echo "      Install Node 20/22 via nvm (https://github.com/nvm-sh/nvm) or official NodeSource repo, then re-run." >&2
    else
      echo "  OK   node ($(node -v))"
    fi
    if ! command -v gitleaks >/dev/null 2>&1; then
      echo "  OPT  gitleaks not installed via apt; optional binary: https://github.com/gitleaks/gitleaks/releases"
    fi
  fi

  if command -v npm >/dev/null 2>&1 && check_node_20; then
    PW_DIR="$TOOLS_HOME/playwright"
    if [ -d "$PW_DIR/node_modules/playwright" ]; then
      echo "  OK   playwright ($PW_DIR)"
    else
      echo "  Installing Playwright + Chromium into $PW_DIR ..."
      run_cmd mkdir -p "$PW_DIR"
      if [ "$DRY_RUN" -eq 0 ]; then
        (cd "$PW_DIR" && npm init -y >/dev/null 2>&1 && npm install --no-audit --no-fund playwright && npx playwright install chromium)
      else
        echo "[dry-run] (cd $PW_DIR && npm init -y && npm install playwright && npx playwright install chromium)"
      fi
    fi
  else
    echo "WARN: npm / Node 20+ not available; skipping Playwright Chromium install." >&2
  fi
}

write_marker() {
  local dest="$1"
  if [ "$DRY_RUN" -eq 0 ]; then
    printf 'manuf-public v2.0\ninstalled_at=%s\n' "$(date -u +%FT%TZ)" > "$dest/$MARKER"
  fi
}

install_manuf_root() {
  local dest="$1/manuf"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$FORCE" -eq 0 ]; then
      echo "  SKIP manuf (already exists at $dest; use --force to back up & replace)"
      return 0
    fi
    backup_dir "$dest"
  fi
  echo "  INSTALL manuf -> $dest"
  run_cmd mkdir -p "$dest"
  for item in SKILL.md WORKFLOW.md references scripts templates; do
    [ -e "$ROOT/$item" ] && run_cmd cp -R "$ROOT/$item" "$dest/$item"
  done
  if [ -f "$ROOT/skills/product-walk/tools/walkmap.py" ]; then
    run_cmd mkdir -p "$dest/skills/product-walk/tools"
    run_cmd cp "$ROOT/skills/product-walk/tools/walkmap.py" "$dest/skills/product-walk/tools/walkmap.py"
  fi
  if [ "$DRY_RUN" -eq 0 ]; then
    find "$dest/scripts" -type f \( -name "*.sh" -o -name "*.py" -o -name "*.mjs" \) -exec chmod +x {} + 2>/dev/null || true
  fi
  write_marker "$dest"
}

install_sibling() {
  local src="$1"
  local name
  name="$(basename "$src")"
  local dest="$2/$name"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ "$FORCE" -eq 0 ]; then
      echo "  SKIP $name (already exists at $dest; use --force to back up & replace)"
      return 0
    fi
    backup_dir "$dest"
  fi
  echo "  INSTALL $name -> $dest"
  run_cmd cp -R "$src" "$dest"
  write_marker "$dest"
}

if [ "$DOCTOR_ONLY" -eq 1 ]; then
  exec bash "$ROOT/scripts/doctor.sh" --target "$TARGET" ${PROJECT_DIR:+--dir "$PROJECT_DIR"}
fi

if [ "$UNINSTALL" -eq 1 ]; then
  while IFS= read -r tdir; do
    echo "=== Uninstalling manuf-owned skills from $tdir ==="
    for name in manuf $(ls "$ROOT/skills"); do
      if [ -f "$tdir/$name/$MARKER" ]; then
        echo "  REMOVE $tdir/$name"
        run_cmd rm -rf "$tdir/$name"
      elif [ -e "$tdir/$name" ] || [ -L "$tdir/$name" ]; then
        echo "  KEEP   $tdir/$name (no $MARKER marker — not installed by manuf)"
      fi
    done
  done < <(resolve_targets)
  echo "Done."
  exit 0
fi

[ "$WITH_DEPS" -eq 1 ] && install_deps

while IFS= read -r tdir; do
  echo "=== Installing manuf + 21 sibling skills into $tdir ==="
  run_cmd mkdir -p "$tdir"
  install_manuf_root "$tdir"
  for sdir in "$ROOT/skills"/*; do
    [ -d "$sdir" ] && install_sibling "$sdir" "$tdir"
  done
done < <(resolve_targets)

run_cmd mkdir -p "$TOOLS_HOME"
if [ "$DRY_RUN" -eq 0 ]; then
  cat > "$TOOLS_HOME/env.sh" <<EOF
export MANUF_HOME="$TOOLS_HOME"
[ -d "$TOOLS_HOME/playwright/node_modules" ] && export NODE_PATH="$TOOLS_HOME/playwright/node_modules\${NODE_PATH:+:\$NODE_PATH}"
EOF
fi

echo ""
echo "=== Verifying installation ==="
if [ "$DRY_RUN" -eq 0 ]; then
  bash "$ROOT/scripts/doctor.sh" --target "$TARGET" ${PROJECT_DIR:+--dir "$PROJECT_DIR"} || true
else
  echo "[dry-run] skipped doctor check"
fi
