#!/usr/bin/env bash
# manuf-qa-stamp.sh — write or check the QA grade stamp for a spec pack.
#
# WHAT IT IS FOR
#   The two QA skills grade a pack in prose. Prose cannot open or close a gate,
#   so each QA run ends by writing a small JSON stamp; the manufacture workflow
#   (and you, before a merge) read the stamp, not the chat. No stamp, no pass.
#
#     /manuf-design-qa  → specs/NNN-feature/.qa/design-qa.json  (plan is complete; assemble may start)
#     /manuf-qa         → specs/NNN-feature/.qa/manuf-qa.json   (build matches plan; may merge)
#
# USAGE
#   manuf-qa-stamp.sh write <design-qa|manuf-qa> <pack> <GRADE> [--env=local|staging|prod] [--notes='...'] [--from-report=<path>] [--require-report]
#   manuf-qa-stamp.sh check <design-qa|manuf-qa> <pack> --min=<GRADE> [--env=prod] [--require-report]
#   GRADE: F < C < B < A < A+++
#   Exit: 0 pass/written · 1 below floor, stale, or blocked by report/U13 · 2 usage or write error
set -uo pipefail

usage() {
  cat >&2 <<'EOF'
USAGE
  manuf-qa-stamp.sh write <design-qa|manuf-qa> <pack> <GRADE> [--env=local|staging|prod] [--notes='...'] [--from-report=<path>] [--require-report]
  manuf-qa-stamp.sh check <design-qa|manuf-qa> <pack> --min=<GRADE> [--env=prod] [--require-report]
  GRADE: F < C < B < A < A+++
  Exit: 0 pass/written · 1 below floor, stale, or blocked by report/U13 · 2 usage or write error
EOF
  exit 2
}

rank() { case "$1" in F) echo 0;; C) echo 1;; B) echo 2;; A) echo 3;; 'A+++') echo 4;; *) echo -1;; esac; }

[ $# -ge 3 ] || usage
cmd=$1 kind=$2 pack=$3; shift 3
case "$kind" in design-qa|manuf-qa) ;; *) usage;; esac
stamp="$pack/.qa/$kind.json"

env=local notes='' min='' grade='' from_report='' require_report=0
if [ "$cmd" = write ]; then grade=${1:-}; shift || true; fi
for a in "$@"; do
  case "$a" in
    --env=*)         env=${a#--env=} ;;
    --notes=*)       notes=${a#--notes=} ;;
    --min=*)         min=${a#--min=} ;;
    --from-report=*) from_report=${a#--from-report=}; [ -n "$from_report" ] || usage ;;
    --require-report) require_report=1 ;;
    *) usage ;;
  esac
done
case "$env" in local|staging|prod) ;; *) usage ;; esac

case "$cmd" in
  write)
    [ "$(rank "$grade")" -ge 0 ] || { echo "bad grade '$grade' (F|C|B|A|A+++)" >&2; exit 2; }
    [ -d "$pack" ] || { echo "pack not found: $pack" >&2; exit 2; }
    ;;
  check)
    [ -n "$min" ] && [ "$(rank "$min")" -ge 0 ] || usage
    [ -z "$from_report" ] || usage
    ;;
  *) usage ;;
esac

PYTHONDONTWRITEBYTECODE=1 exec python3 - "$cmd" "$kind" "$pack" "$stamp" "$grade" "$min" "$env" "$notes" "$from_report" "$require_report" <<'PY'
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

cmd, kind, pack_s, stamp_s, grade, min_grade, env, notes, from_report, req_rep_s = sys.argv[1:11]
require_report = req_rep_s == "1"
pack = Path(pack_s)
stamp = Path(stamp_s)

RANK = {"F": 0, "C": 1, "B": 2, "A": 3, "A+++": 4}
GRADE_BY_RANK = {v: k for k, v in RANK.items()}
ENVS = {"local", "staging", "prod"}
EXCLUDED_SEGMENTS = {".qa", ".git", "node_modules", "__pycache__"}
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def fail(msg: str, code: int = 1, stderr: bool = False):
    print(msg, file=sys.stderr if stderr else sys.stdout)
    sys.exit(code)


def git_run(cwd: Path, *args: str):
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1"},
    )


def resolve_git_repo(start: Path):
    p = git_run(start, "rev-parse", "--show-toplevel")
    if p.returncode != 0:
        return None, None
    root = Path(p.stdout.decode("utf-8", errors="replace").strip())
    hp = git_run(root, "rev-parse", "--verify", "HEAD^{commit}")
    if hp.returncode != 0:
        return root, None
    head = hp.stdout.decode("utf-8", errors="replace").strip()
    return (root, head) if HEX40_RE.match(head) else (root, None)


def is_excluded_rel(rel: str) -> bool:
    posix = rel.replace("\\", "/")
    if posix.startswith("./"):
        posix = posix[2:]
    if not posix:
        return True
    if posix == "launch" or posix.startswith("launch/"):
        return True
    return any(seg in EXCLUDED_SEGMENTS for seg in posix.split("/"))


def compute_product_tree(repo_root: Path) -> str:
    """Canonical product_tree SHA-256 (matches qa-walk-runner.mjs computeProductTreeHash byte-for-byte)."""
    p1 = git_run(repo_root, "ls-files", "-z")
    p2 = git_run(repo_root, "ls-files", "-o", "--exclude-standard", "-z")
    if p1.returncode != 0 or p2.returncode != 0:
        fail(f"BLOCKED: cannot list git files in {repo_root}", 1, stderr=(cmd == "write"))
    rel_set = set()
    for raw in (p1.stdout + b"\0" + p2.stdout).split(b"\0"):
        if not raw:
            continue
        rel = raw.decode("utf-8", errors="surrogateescape").replace("\\", "/")
        if not is_excluded_rel(rel):
            rel_set.add(rel)
    rels = sorted(rel_set)
    outer = hashlib.sha256()
    for rel in rels:
        full = repo_root / rel
        try:
            if not full.is_file():
                continue
            with open(full, "rb") as fh:
                file_sha = hashlib.file_digest(fh, "sha256").hexdigest()
        except OSError:
            continue
        outer.update(f"{rel}\0{file_sha}\n".encode("utf-8"))
    return outer.hexdigest()


def nonneg_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def count_metric(summary: dict, top: dict, key: str, default: int = 0) -> int:
    vals = []
    for src in (summary, top):
        if key in src and src[key] is not None:
            if not nonneg_int(src[key]):
                return -1
            vals.append(src[key])
    return max(vals) if vals else default


def evaluate_report(report_path: Path, cur_tree: str, is_write: bool):
    """Return (max_grade, rep_tree_matches, report_sha256, reason_detail)."""
    err_stream = is_write
    try:
        raw_bytes = report_path.read_bytes()
        rep = json.loads(raw_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as e:
        fail(f"FAIL: unreadable qa-walk report {report_path}: {e}", 1, stderr=err_stream)
    if not isinstance(rep, dict):
        fail(f"FAIL: qa-walk report {report_path} must be a JSON object", 1, stderr=err_stream)

    rep_sha = hashlib.sha256(raw_bytes).hexdigest()
    rep_tree = rep.get("product_tree")
    tree_ok = isinstance(rep_tree, str) and bool(HEX64_RE.match(rep_tree)) and rep_tree == cur_tree

    summary = rep.get("summary") if isinstance(rep.get("summary"), dict) else {}
    total = None
    if "total" in summary and summary["total"] is not None:
        total = summary["total"] if nonneg_int(summary["total"]) else -1
    elif "total" in rep and rep["total"] is not None:
        total = rep["total"] if nonneg_int(rep["total"]) else -1
    elif isinstance(rep.get("steps"), list):
        total = len(rep["steps"])

    failed = count_metric(summary, rep, "failed", 0)
    flaky = count_metric(summary, rep, "flaky", 0)
    p0_nv = count_metric(summary, rep, "p0_not_verified", 0)
    cov_gaps = count_metric(summary, rep, "coverage_gaps", 0)
    unallow = count_metric(summary, rep, "unallowlisted_scripts", 0)
    if any(x < 0 for x in (failed, flaky, p0_nv, cov_gaps, unallow)) or (total is not None and total < 0):
        fail(f"FAIL: malformed summary counts in qa-walk report {report_path}", 1, stderr=err_stream)

    steps = rep.get("steps") if isinstance(rep.get("steps"), list) else []
    step_failed = sum(
        1 for s in steps
        if isinstance(s, dict) and str(s.get("status", "")).strip().lower() in ("fail", "failed", "error")
    )
    step_flaky = sum(
        1 for s in steps
        if isinstance(s, dict) and (str(s.get("status", "")).strip().lower() == "flaky" or s.get("flaky") is True)
    )
    defects = rep.get("defects") if isinstance(rep.get("defects"), list) else []
    p0_p1_defects = sum(
        1 for d in defects
        if isinstance(d, dict) and str(d.get("severity", "")).strip().upper() in ("P0", "P1")
    )
    nvs = rep.get("not_verified") if isinstance(rep.get("not_verified"), list) else []
    nv_bad = sum(
        1 for nv in nvs
        if not isinstance(nv, dict)
        or str(nv.get("severity", "")).strip().upper() == "P0"
        or not str(nv.get("owner", "")).strip()
    )

    failed = max(failed, step_failed, p0_p1_defects)
    flaky = max(flaky, step_flaky)
    p0_nv = max(p0_nv, nv_bad)
    mode = str(rep.get("mode", "run")).strip()

    if total is None or total == 0:
        max_rank = RANK["F"]
    elif failed > 0 or p0_nv > 0 or cov_gaps > 0 or unallow > 0:
        max_rank = RANK["C"]
    elif flaky > 0 or mode == "validate-only":
        max_rank = RANK["B"]
    else:
        max_rank = RANK["A+++"]

    if "computed_grade" in rep and rep["computed_grade"] is not None:
        cg = rep["computed_grade"]
        if cg not in RANK:
            fail(f"FAIL: invalid computed_grade {cg!r} in qa-walk report {report_path}", 1, stderr=err_stream)
        max_rank = min(max_rank, RANK[cg])

    detail = (
        f"total={total}, failed={failed}, flaky={flaky}, p0_not_verified={p0_nv}, "
        f"coverage_gaps={cov_gaps}, unallowlisted_scripts={unallow}, mode={mode}"
    )
    return GRADE_BY_RANK[max_rank], tree_ok, rep_tree, rep_sha, detail


if cmd == "write":
    repo_root, head_sha = resolve_git_repo(pack)
    if repo_root is None or head_sha is None:
        fail(f"BLOCKED: {pack_s} is not inside a git repository with a valid HEAD commit", 1, stderr=True)
    cur_tree = compute_product_tree(repo_root)

    # U13 enforcement: manuf-qa grade >= A on a pack with design/ requires valid PNGs (>=100 bytes + PNG magic).
    design_dir = pack / "design"
    if kind == "manuf-qa" and RANK[grade] >= RANK["A"] and design_dir.is_dir() and any(design_dir.iterdir()):
        vis_dir = pack / ".qa" / "visual"
        pngs = sorted(vis_dir.glob("*.png")) if vis_dir.is_dir() else []
        if not pngs:
            fail(
                f"BLOCKED (U13): {pack_s} has design/ boards but no rendered comparison PNGs in "
                f"{pack_s}/.qa/visual/*.png — save side-by-side screenshot PNGs first",
                1,
                stderr=True,
            )
        for png in pngs:
            try:
                is_reg = png.is_file()
                sz = png.stat().st_size if is_reg else 0
                with open(png, "rb") as fh:
                    hdr = fh.read(8)
            except OSError:
                is_reg, sz, hdr = False, 0, b""
            if not is_reg or sz < 100 or hdr != PNG_MAGIC:
                fail(
                    f"BLOCKED (U13): invalid PNG {png} (size={sz}B; requires >=100B and PNG magic \\x89PNG\\r\\n\\x1a\\n) "
                    f"— save valid comparison PNGs first",
                    1,
                    stderr=True,
                )

    default_rep = pack / ".qa" / "qa-walk-report.json"
    rep_path = None
    if from_report:
        rep_path = Path(from_report)
        if not rep_path.is_file():
            fail(f"BLOCKED: qa-walk report not found at {from_report}", 1, stderr=True)
    elif require_report:
        rep_path = default_rep
        if not rep_path.is_file():
            fail(f"BLOCKED: --require-report set, but no report at {default_rep}", 1, stderr=True)
    elif kind == "manuf-qa" and default_rep.is_file():
        rep_path = default_rep

    rep_sha = None
    if rep_path is not None:
        max_grade, tree_ok, rep_tree, rep_sha, detail = evaluate_report(rep_path, cur_tree, is_write=True)
        if not tree_ok and (bool(from_report) or require_report or RANK[grade] >= RANK["B"]):
            fail(
                f"BLOCKED: qa-walk report product_tree mismatch (report={str(rep_tree or '')[:12] or 'missing'}, "
                f"current={cur_tree[:12]}) — re-run qa-walk on current tree",
                1,
                stderr=True,
            )
        if RANK[grade] > RANK[max_grade]:
            fail(
                f"BLOCKED: grade {grade} exceeds report-derived max {max_grade} ({detail}) in {rep_path}",
                1,
                stderr=True,
            )

    try:
        (pack / ".qa").mkdir(parents=True, exist_ok=True)
        doc = {
            "kind": kind,
            "grade": grade,
            "env": env,
            "notes": notes,
            "commit": head_sha,
            "product_tree": cur_tree,
            "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        }
        if rep_sha:
            doc["report_sha256"] = rep_sha
        stamp.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    except OSError as e:
        fail(f"FAILED to write {stamp_s}: {e}", 2, stderr=True)
    print(f"STAMPED {stamp_s} grade={grade} env={env}")
    sys.exit(0)

# cmd == "check"
if not stamp.is_file():
    skill_cmd = "manuf-design-qa" if kind == "design-qa" else "manuf-qa"
    fail(f"FAIL: no stamp at {stamp_s} — run /{skill_cmd} first", 1)

try:
    d = json.loads(stamp.read_text(encoding="utf-8"))
except (OSError, UnicodeDecodeError, ValueError):
    fail(f"FAIL: unreadable stamp {stamp_s}", 1)
if not isinstance(d, dict):
    fail(f"FAIL: unreadable stamp {stamp_s}", 1)

got = d.get("grade")
genv = d.get("env")
gcommit = d.get("commit")
gtree = d.get("product_tree")

if got not in RANK or genv not in ENVS:
    fail(f"FAIL: malformed grade or env in stamp {stamp_s}", 1)
if RANK[got] < RANK[min_grade]:
    fail(f"FAIL: {kind} grade {got} < {min_grade}", 1)

# Reject missing, empty, "-", or non-existent commit SHAs (no "-" bypass).
if not isinstance(gcommit, str) or not HEX40_RE.match(gcommit):
    fail(f"FAIL: {kind} stamp has missing or invalid commit SHA ({gcommit!r}) — re-run QA", 1)

repo_root, head_sha = resolve_git_repo(pack)
if repo_root is None or head_sha is None:
    fail(f"FAIL: {pack_s} is not inside a git repository with a valid HEAD commit", 1)
if git_run(repo_root, "cat-file", "-e", f"{gcommit}^{{commit}}").returncode != 0:
    fail(f"FAIL: {kind} stamp commit {gcommit[:8]} does not exist in repository — forged or rewritten history", 1)

# Validate live product_tree SHA-256 (excludes .qa/ and launch/, catching committed and uncommitted product edits).
if not isinstance(gtree, str) or not HEX64_RE.match(gtree):
    fail(f"FAIL: {kind} stamp missing valid product_tree SHA-256 — re-run QA", 1)
cur_tree = compute_product_tree(repo_root)
if gtree != cur_tree:
    fail(
        f"FAIL: {kind} stamp is stale (stamped product_tree {gtree[:12]}, current {cur_tree[:12]}) — re-run QA",
        1,
    )

default_rep = pack / ".qa" / "qa-walk-report.json"
if require_report and not default_rep.is_file():
    fail(f"FAIL: --require-report set, but no report at {default_rep}", 1)
if kind == "manuf-qa" and default_rep.is_file():
    max_grade, tree_ok, rep_tree, _, detail = evaluate_report(default_rep, cur_tree, is_write=False)
    if not tree_ok:
        fail(
            f"FAIL: qa-walk report product_tree is stale (report={str(rep_tree or '')[:12] or 'missing'}, "
            f"current={cur_tree[:12]}) — re-run qa-walk",
            1,
        )
    if RANK[got] > RANK[max_grade]:
        fail(f"FAIL: stamp grade {got} exceeds qa-walk report max {max_grade} ({detail})", 1)

if env == "prod" and genv != "prod":
    fail(f"FAIL: stamp is env={genv}, prod needs a stamp written with --env=prod", 1)

print(f"PASS: {kind} grade {got} >= {min_grade} (env={genv})")
PY
