#!/usr/bin/env python3
"""Automated `/manuf` v2 conveyor gate checker (the owner's 6 Stages + Rigor Plan Lock + Single-Station Polish).
Usage: manuf-line.py [<spec_dir>] [--repo <dir>] [--track T0|T1|T2|T3|T4] [--only <station>] [--json] [--self-test]
"""
from __future__ import annotations

import argparse, hashlib, importlib.util, json, math, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS = REPO_ROOT
MANUF_REFS = REPO_ROOT / "references"
REQUIRED_STATION_REFS = (
    "station-prfaq.md",
    "station-prd.md",
    "station-screen-design.md",
    "station-ui-ux-craft.md",
    "station-filtering-and-tables.md",
    "station-graphics-and-charts.md",
    "station-reporting-and-alerts.md",
    "station-architecture-and-ponytail.md",
    "station-eng-data-and-ops.md",
    "station-security.md",
    "station-dmaic-and-proof.md",
    "shape-and-cobuild.md",
    "build-and-gates.md",
)
# Named aliases only (no colliding s1..s7 numbers) mapped to the owner's 6 stages:
# 1 What & Why · 2 How & Who · 3 Build It · 4 Iterate & Field · 5 DMAIC Proof · 6 Adoption & Launch
STATION_ALIASES = {
    "prfaq": (1, "/pr-faq + /faq + /amazon-writing-rules", "references/station-prfaq.md"),
    "prd": (1, "/manuf-product-design (Pillar 1)", "references/station-prd.md"),
    "zen": (2, "/zen-product-flow + /five-step", "references/shape-and-cobuild.md"),
    "walk": (2, "/product-walk", "references/shape-and-cobuild.md"),
    "screen-design": (2, "/auteur (Claude Design)", "references/station-screen-design.md"),
    "ui-ux": (2, "/auteur + UI/UX craft", "references/station-ui-ux-craft.md"),
    "filtering": (2, "Filtering & Tables workstation", "references/station-filtering-and-tables.md"),
    "charts": (2, "Graphics & Charts workstation", "references/station-graphics-and-charts.md"),
    "reporting": (2, "Reporting & Alerts workstation", "references/station-reporting-and-alerts.md"),
    "plan": (3, "/spec + /rigor + /manuf-product-design + /manuf-design-qa", "references/build-and-gates.md"),
    "rigor": (3, "/rigor (RIGOR-ALGORITHM.md)", "references/station-architecture-and-ponytail.md"),
    "ponytail": (3, "/ponytail (7-rung efficiency ladder)", "references/station-architecture-and-ponytail.md"),
    "arch": (3, "Architecture & /lenses engineering", "references/station-architecture-and-ponytail.md"),
    "eng": (3, "Engineering, Data & Ops workstation", "references/station-eng-data-and-ops.md"),
    "ops": (3, "SRE, Migrations & Ops workstation", "references/station-eng-data-and-ops.md"),
    "tests": (3, "Testing strategy (Doctrine 4)", "references/station-eng-data-and-ops.md"),
    "security": (3, "OWASP ASVS 5.0 / Top 10:2025 / STRIDE / DPDP + /secret-scan", "references/station-security.md"),
    "qa": (4, "/manuf-qa (qa-walk + viewport-audit)", "references/station-click-qa.md"),
    "dmaic": (5, "DMAIC Statistical Proof (dmaic-check.py)", "references/station-dmaic-and-proof.md"),
    "launch": (6, "/product-launch + /hyperframes + /ship-verify", "product-launch/references/launch-qa-gates.md"),
    "adoption": (6, "/product-launch (guides, manuals, video)", "product-launch/references/what-is-x-and-prfaq.md"),
}
WALKMAP = Path(os.environ["MANUF_WALKMAP"]) if os.environ.get("MANUF_WALKMAP") else (REPO_ROOT / "skills/product-walk/tools/walkmap.py")
WALK_CHECK = Path(os.environ["MANUF_WALK_CHECK"]) if os.environ.get("MANUF_WALK_CHECK") else (REPO_ROOT / "scripts/walk-check.py")
PACK_VAL = Path(os.environ["MANUF_PACK_VALIDATE"]) if os.environ.get("MANUF_PACK_VALIDATE") else (REPO_ROOT / "scripts/manuf-pack-validate.sh")
QA_STAMP = Path(os.environ["MANUF_QA_STAMP"]) if os.environ.get("MANUF_QA_STAMP") else (REPO_ROOT / "scripts/manuf-qa-stamp.sh")
RIGOR_GATE = Path(os.environ["MANUF_RIGOR_GATE"]) if os.environ.get("MANUF_RIGOR_GATE") else (REPO_ROOT / "scripts/rigor-gate.sh")
RIGOR_RUN = Path(os.environ["MANUF_RIGOR_RUN"]) if os.environ.get("MANUF_RIGOR_RUN") else (REPO_ROOT / "scripts/rigor-run.py")
SKIP_SEGS = {".qa", ".git", "node_modules", "__pycache__"}
RANK = {"F": 0, "C": 1, "B": 2, "A": 3, "A+++": 4}
LOCK_RE = re.compile(r"^\s*(?:\*\*)?Locked(?:\*\*)?:\s*\d{4}-\d{2}-\d{2}\s+by\s+.+", re.M)
TRACK_RE = re.compile(r"^\s*(?:\*\*)?Track(?:\*\*)?:\s*(T[0-4])\b", re.M)
NEEDS_CLAR_RE = re.compile(r"\[needs clarification", re.I)
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
BAD_STATUSES = {"BLOCKED", "MISSING", "PENDING"}

_run = lambda cmd: (lambda p: (p.returncode, (p.stdout + "\n" + p.stderr).strip()))(subprocess.run(cmd, capture_output=True, text=True, check=False))
_rjson = lambda p: json.loads(p.read_text("utf-8")) if p.is_file() else None


def _safe_json(p: Path) -> dict | None:
    try:
        d = _rjson(p)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def resolve_repo_root(start: Path) -> Path:
    rc, out = _run(["git", "-C", str(start), "rev-parse", "--show-toplevel"])
    return Path(out.splitlines()[0].strip()) if rc == 0 and out else start.resolve()


def _keep_prod_rel(rel: str) -> bool:
    return bool(rel) and rel != "launch" and not rel.startswith("launch/") and not any(s in SKIP_SEGS for s in rel.split("/"))


def _prod_rels(repo: Path) -> list[str]:
    p1 = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], capture_output=True, check=False)
    p2 = subprocess.run(["git", "-C", str(repo), "ls-files", "-o", "--exclude-standard", "-z"], capture_output=True, check=False)
    if p1.returncode == 0 and p2.returncode == 0:
        rels = {r for b in (p1.stdout + b"\0" + p2.stdout).split(b"\0") if b
                for r in [b.decode("utf-8", "surrogateescape").replace("\\", "/").removeprefix("./")] if _keep_prod_rel(r)}
    else:
        rels = {f.relative_to(repo).as_posix() for f in repo.rglob("*") if f.is_file() and _keep_prod_rel(f.relative_to(repo).as_posix())}
    return sorted(rels)


def compute_product_tree(repo: Path) -> str:
    """Matches qa-walk-runner.mjs & manuf-qa-stamp.sh byte-for-byte (keeps leading dots like .gitignore)."""
    h = hashlib.sha256()
    for rel in _prod_rels(repo):
        f = repo / rel
        if f.is_file():
            h.update(f"{rel}\0{hashlib.sha256(f.read_bytes()).hexdigest()}\n".encode("utf-8"))
    return h.hexdigest()


def compute_docs_tree(launch_dir: Path) -> str:
    """Matches launch-preflight.mjs computeDocsTreeHash byte-for-byte."""
    excl = {"preflight-report.json", ".launch/preflight-report.json"}
    rels = [f.relative_to(launch_dir).as_posix() for f in launch_dir.rglob("*") if f.is_file()]
    rels = sorted(r for r in rels if r not in excl and not ({".git", "node_modules"} & set(r.split("/"))))
    h = hashlib.sha256()
    for rel in rels:
        h.update(rel.encode("utf-8") + b"\0" + (launch_dir / rel).read_bytes() + b"\0")
    return h.hexdigest()


def infer_track(spec: Path | None, repo: Path) -> str:
    if spec and (spec / "prd.md").is_file():
        m = TRACK_RE.search((spec / "prd.md").read_text("utf-8", "ignore"))
        if m:
            return m.group(1)
    if not spec:
        return "T1" if (repo / ".rigor.md").is_file() else "T0"
    counts, man = _safe_json(spec / "walk/counts.json") or {}, _safe_json(spec / "manifest.json") or {}
    if "not_needed" in counts and not (man.get("ui_screens") or []) and not (spec / "design").is_dir():
        return "T2"
    return "T3" if ("see" in counts or (_safe_json(spec / "walk/map.json") or {}).get("slice")) else "T4"


def missing_station_refs(refs_dir: Path = MANUF_REFS) -> list[str]:
    return [name for name in REQUIRED_STATION_REFS if not (refs_dir / name).is_file()]


def _load_rigor_run():
    if not RIGOR_RUN.is_file():
        return None
    sp = importlib.util.spec_from_file_location("manuf_rigor_run", str(RIGOR_RUN))
    if not sp or not sp.loader:
        return None
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def _check_plan_md(repo: Path, spec: Path | None, required: bool) -> list[str]:
    plan = next((p for p in (((spec / "plan.md") if spec else None), repo / "plan.md") if p and p.is_file()), None)
    if not plan:
        return ["missing plan.md (Formal Plan Mode)"] if required else []
    txt = plan.read_text("utf-8", "ignore")
    errs = []
    if not txt.strip():
        errs.append(f"{plan.name} is empty")
    if NEEDS_CLAR_RE.search(txt):
        errs.append(f"{plan.name} has unresolved [NEEDS CLARIFICATION]")
    return errs


def _check_rigor(repo: Path, spec: Path | None, require_plan: bool = False) -> tuple[str, str]:
    """Reuse rigor-run.py answers_sha/items/check_hash to block empty, forged, incomplete, or stale receipts."""
    errs = _check_plan_md(repo, spec, required=require_plan)
    rfile = next((p for p in (((spec / ".rigor.md") if spec else None), repo / ".rigor.md") if p and p.is_file()), None)
    if not rfile:
        return ("MISSING" if not errs else "BLOCKED"), "; ".join(errs + ["missing .rigor.md"])
    if not os.environ.get("MANUF_RIGOR_GATE") and not os.environ.get("MANUF_RIGOR_RUN") and RIGOR_GATE == Path("/none") and RIGOR_RUN == Path("/none"):
        rtext = rfile.read_text("utf-8", "ignore")
        for needle in ("OBJECTIVE:", "FLAWLESS", "MUST NOT"):
            if needle not in rtext:
                errs.append(f".rigor.md missing {needle}")
        if re.search(r"<(?:YYYY-MM-DD|one line|observable fact|command)>", rtext):
            errs.append(".rigor.md has unfilled placeholders")
        return ("BLOCKED", "; ".join(errs)) if errs else ("PASS", f"{rfile.name} valid (portable standalone check)")
    if not RIGOR_GATE.is_file():
        return "BLOCKED", f"rigor validator missing: {RIGOR_GATE}"
    rc, out = _run(["bash", str(RIGOR_GATE), "--validate", str(rfile)])
    if rc != 0:
        errs.append("rigor-gate invalid: " + (out.splitlines()[0][:80] if out else f"rc={rc}"))
    rr = _load_rigor_run()
    if rr is None:
        return "BLOCKED", f"rigor-run helper missing: {RIGOR_RUN}"
    rec = rfile.parent / ".rigor.receipt.tsv"
    if not rec.is_file():
        errs.append("missing .rigor.receipt.tsv")
        return "BLOCKED", "; ".join(errs)
    raw = rec.read_text("utf-8", "ignore").splitlines()
    if len(raw) < 2:
        errs.append("empty/truncated .rigor.receipt.tsv")
        return "BLOCKED", "; ".join(errs)
    head = raw[0].split("\t")
    if len(head) < 3 or head[0] != "# rigor-receipt v2":
        errs.append("malformed .rigor.receipt.tsv header")
        return "BLOCKED", "; ".join(errs)
    if not raw[1].startswith("id\tkind\tstatus\t"):
        errs.append("malformed .rigor.receipt.tsv columns")
        return "BLOCKED", "; ".join(errs)
    rtext = rfile.read_text("utf-8", "ignore")
    try:
        raw_items = rr.items(rtext)
        expected = {iid: (rr.kind(chk) if hasattr(rr, "kind") else ("REVIEW" if chk.startswith(("REVIEW:", "HUMAN:")) else "AUTO"), rr.check_hash(chk)) for iid, chk in raw_items}
        want_sha = rr.answers_sha(rtext)
    except Exception as exc:
        errs.append(f"rigor-run parse failed: {str(exc)[:80]}")
        return "BLOCKED", "; ".join(errs)
    if head[1] != want_sha:
        errs.append("receipt answers_sha mismatch (stale plan)")
    try:
        run_ts = float(head[2])
        if not math.isfinite(run_ts) or run_ts <= 0:
            raise ValueError("non-positive epoch")
        if run_ts > time.time() + 60.0:
            errs.append("receipt timestamp in the future")
    except ValueError:
        errs.append("invalid receipt start timestamp")
        run_ts = -1.0
    if run_ts > 0:
        if rfile.stat().st_mtime > run_ts:
            errs.append(".rigor.md modified after receipt")
        newest = 0.0
        for rel in _prod_rels(repo):
            if rel.endswith(".rigor.receipt.tsv") or rel.startswith(".session/") or rel == ".session":
                continue
            f = repo / rel
            if f.is_file():
                newest = max(newest, f.stat().st_mtime)
        if newest > run_ts:
            errs.append("product file modified after receipt (stale)")
    seen: dict[str, tuple[str, str, str]] = {}
    dups: list[str] = []
    for ln in raw[2:]:
        if not ln:
            continue
        if ln.startswith("#"):
            errs.append(f"unexpected comment row in receipt: {ln[:24]}")
            continue
        cols = ln.split("\t")
        if len(cols) < 6:
            errs.append(f"malformed receipt row: {ln[:24]}")
            continue
        if cols[0] in seen:
            dups.append(cols[0])
        seen[cols[0]] = (cols[1], cols[2], cols[5])
    if dups:
        errs.append("duplicate receipt ids: " + ",".join(sorted(set(dups))[:6]))
    missing_ids = sorted(set(expected) - set(seen))
    extra_ids = sorted(set(seen) - set(expected))
    if missing_ids:
        errs.append("receipt missing items: " + ",".join(missing_ids[:6]))
    if extra_ids:
        errs.append("receipt extra items: " + ",".join(extra_ids[:6]))
    bad = []
    for iid, (want_k, want_h) in expected.items():
        if iid in seen:
            kind_v, st_v, got_h = seen[iid]
            if got_h != want_h:
                bad.append(f"{iid}:SHA")
            elif kind_v != want_k:
                bad.append(f"{iid}:KIND")
            elif kind_v == "AUTO" and st_v != "PASS":
                bad.append(f"{iid}:{st_v}")
            elif kind_v in ("REVIEW", "HUMAN") and st_v != "SIGNED":
                bad.append(f"{iid}:{st_v}")
            elif kind_v not in ("AUTO", "REVIEW", "HUMAN"):
                bad.append(f"{iid}:KIND")
    if bad:
        errs.append("receipt open/fail/hash: " + ",".join(bad[:6]))
    return ("BLOCKED", "; ".join(errs)) if errs else ("PASS", f"{rfile.name} valid + receipt complete ({len(expected)}/{len(expected)})")


def _validate_dmaic_report(rep: dict, repo: Path) -> list[str]:
    errs = []
    cmd = rep.get("command")
    if cmd not in ("compare", "proportions"):
        errs.append(f"command={cmd!r} (need compare|proportions)")
    better = rep.get("better")
    if better not in ("lower", "higher"):
        errs.append(f"better={better!r} (need lower|higher)")
    verdict = str(rep.get("verdict") or "UNKNOWN")
    if verdict != "IMPROVED":
        errs.append(f"verdict={verdict}")
    alpha = rep.get("alpha")
    if not isinstance(alpha, (int, float)) or isinstance(alpha, bool) or not math.isfinite(alpha) or alpha <= 0 or alpha > 0.05:
        errs.append(f"alpha={alpha!r} (need 0 < alpha <= 0.05)")
    for k in ("n_pre", "n_post"):
        v = rep.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v < 20:
            errs.append(f"{k}={v!r} (<20)")
    ci = rep.get("ci_95")
    if not isinstance(ci, list) or len(ci) != 2 or not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in ci):
        errs.append("missing/invalid ci_95")
    elif ci[0] > ci[1]:
        errs.append(f"reversed ci_95={ci}")
    elif better == "lower" and not (ci[1] < 0):
        errs.append(f"ci_95={ci} disagrees with better=lower")
    elif better == "higher" and not (ci[0] > 0):
        errs.append(f"ci_95={ci} disagrees with better=higher")
    dsha = str(rep.get("data_sha256") or "")
    if not HEX64.match(dsha):
        errs.append("missing/invalid data_sha256")
    if rep.get("p90_regressed") is not False:
        errs.append(f"p90_regressed={rep.get('p90_regressed')!r} (need false)")
    if rep.get("zero_variance") is not False:
        errs.append(f"zero_variance={rep.get('zero_variance')!r} (need false)")
    csha = rep.get("commit")
    if csha is not None:
        if not isinstance(csha, str) or not HEX40.match(csha):
            errs.append("invalid commit sha")
        elif (repo / ".git").exists():
            rc, _ = _run(["git", "-C", str(repo), "cat-file", "-e", f"{csha}^{{commit}}"])
            if rc != 0:
                errs.append(f"commit {csha[:8]} not found in repo")
    return errs


def _check_dmaic(repo: Path, spec: Path | None) -> tuple[str, str]:
    """Check Stage 5 DMAIC proof report strictly scoped (spec reports only when spec exists; repo reports only when no spec)."""
    raw_cands = ((spec / ".qa/dmaic-report.json"), (spec / "dmaic-report.json")) if spec else ((repo / ".qa/dmaic-report.json"), (repo / "dmaic-report.json"))
    cands = [p for p in raw_cands if p.is_file()]
    if cands:
        parsed = []
        for p in cands:
            r = _safe_json(p)
            if r is None:
                return "BLOCKED", f"{p.name} unreadable JSON"
            parsed.append((p, r))
        verdicts = {str(r.get("verdict") or "UNKNOWN") for _, r in parsed}
        if len(verdicts) > 1:
            return "BLOCKED", "disagreeing dmaic-report.json files: " + ", ".join(f"{p.name}={r.get('verdict')}" for p, r in parsed)
        chosen, rep = max(parsed, key=lambda pair: pair[0].stat().st_mtime)
        errs = _validate_dmaic_report(rep, repo)
        if errs:
            return "BLOCKED", f"{chosen.name}: " + "; ".join(errs)[:160]
        warns = []
        if rep.get("autocorr_warn") is True:
            warns.append("AUTOCORR_WARN")
        if rep.get("p90_inconclusive") is True:
            warns.append("P90_INCONCLUSIVE")
        if rep.get("counter_p90_inconclusive") is True:
            warns.append("COUNTER_P90_INCONCLUSIVE")
        warn = (" (" + ", ".join(warns) + ": inspect tail/independence before scaling)") if warns else ""
        return "PASS", f"{chosen.name}: IMPROVED (n={rep['n_pre']}/{rep['n_post']}, alpha={rep['alpha']}){warn}"
    own_ledger = (spec / "baseline-and-proof.md") if spec else None
    if own_ledger and own_ledger.is_file() and own_ledger.stat().st_size > 0 and own_ledger.read_text("utf-8", "ignore").strip():
        return "PENDING", f"{own_ledger.name} baseline recorded (awaiting .qa/dmaic-report.json)"
    return "MISSING", "missing .qa/dmaic-report.json (Stage 6 comparative % claims must read 'pilot — baseline pending')"


def _has_prd_metric(spec: Path | None) -> bool:
    if not spec or not (spec / "prd.md").is_file():
        return False
    txt = (spec / "prd.md").read_text("utf-8", "ignore")
    return bool(re.search(r"^\s*(?:#{1,3}\s.*(?:Outcome|Metric|Baseline)|(?:\*\*)?(?:Baseline|Outcome|Target\s+Metric)(?:\*\*)?:)", txt, re.M | re.I))


def check_prfaq(spec: Path | None, track: str) -> str | None:
    if track not in ("T3", "T4"):
        return None
    if not spec or not (spec / "pr-faq.md").is_file():
        return f"missing pr-faq.md ({'full PR/FAQ' if track == 'T4' else 'mini PR/FAQ'} required at Stage 1 for {track})"
    txt = (spec / "pr-faq.md").read_text("utf-8", "ignore")
    if not txt.strip():
        return "pr-faq.md is empty"
    if track == "T4":
        has_faq = bool(re.search(r"^#{1,3}\s.*(?:FAQ|Questions)", txt, re.M | re.I))
        has_tenets = bool(re.search(r"^#{1,3}\s.*Tenets|unless you know better", txt, re.M | re.I))
        has_promise = bool(re.search(r"(?:qa-walk|Promise|Step\s*ID)", txt, re.I))
        miss = [k for k, ok in (("Customer/Internal FAQ sections", has_faq), ("Tenets", has_tenets), ("Promise->qa-walk mapping", has_promise)) if not ok]
        if miss:
            return "T4 full pr-faq.md incomplete (missing " + ", ".join(miss) + ")"
    elif len([ln for ln in txt.splitlines() if ln.strip()]) < 3:
        return "T3 mini pr-faq.md too short (< 3 non-empty lines)"
    return None


def _row(sid: int, name: str, status: str, detail: str, nxt: str = "") -> dict:
    return {"id": sid, "name": name, "status": status, "detail": detail, "next": nxt}


def _only_ref_ok(alias: str, refs_dir: Path) -> tuple[bool, str]:
    _, _, ref_rel = STATION_ALIASES[alias]
    for base in (refs_dir, REPO_ROOT, REPO_ROOT / "skills", REPO_ROOT.parent):
        cand = base / Path(ref_rel).name if base == refs_dir else base / ref_rel
        if cand.is_file():
            return True, ref_rel
    return False, f"missing station reference {ref_rel}"


def check_stations(spec: Path | None, repo: Path, track: str, refs_dir: Path = MANUF_REFS, only: str | None = None) -> list[dict]:
    sp, ptree, st = spec or Path("<spec>"), compute_product_tree(repo), []
    miss_refs = missing_station_refs(refs_dir)
    only_sid = STATION_ALIASES[only][0] if only else None

    def skipped(sid: int, name: str) -> dict:
        return _row(sid, name, "SKIP", f"skipped (--only {only})")

    # Stage 1: What & Why (PR/FAQ + PRD + Baseline)
    if only_sid is not None and only_sid != 1:
        st.append(skipped(1, "What & Why"))
    elif only_sid != 1 and track in ("T0", "T1", "T2"):
        if track == "T2":
            has_prd = bool(spec and (spec / "prd.md").is_file() and (spec / "prd.md").stat().st_size > 0)
            st.append(_row(1, "What & Why", "PASS" if has_prd else "MISSING", "prd.md present (T2)" if has_prd else "missing prd.md (T2)", f"Author {sp}/prd.md"))
        else:
            st.append(_row(1, "What & Why", "SKIP", f"not required for {track}"))
    elif only == "prd":
        prd = (spec / "prd.md") if spec else (repo / "prd.md")
        st.append(_row(1, "What & Why", "READY" if prd.is_file() and prd.stat().st_size > 0 else "MISSING",
                       f"{prd.name} ready for polish (station-prd.md)" if prd.is_file() else "missing prd.md",
                       f"Author {prd} using station-prd.md"))
    else:
        pf = next((p for p in (((spec / "pr-faq.md") if spec else None), repo / "pr-faq.md", repo / "launch/PR-FAQ.md") if p and p.is_file()), None)
        err = check_prfaq(pf.parent if pf else spec, "T4" if track == "T4" else "T3") if (not pf or pf.name == "pr-faq.md") else None
        st.append(_row(1, "What & Why", "MISSING" if not pf else ("BLOCKED" if err else ("READY" if only == "prfaq" else "PASS")),
                       err or f"{pf.name} valid", "Author/fix pr-faq.md per station-prfaq.md"))

    # Stage 2: How & Who (zen cut.py + product-walk + UX/UI craft manuals)
    cmd2 = f"python3 {WALKMAP} check {sp} && python3 {WALK_CHECK} {sp}"
    POLISH_S2_MANUAL = {"screen-design", "ui-ux", "filtering", "charts", "reporting"}
    if only_sid is not None and only_sid != 2:
        st.append(skipped(2, "How & Who"))
    elif only in POLISH_S2_MANUAL and not spec:
        ok_ref, detail_ref = _only_ref_ok(only, refs_dir)
        st.append(_row(2, "How & Who", "READY" if ok_ref else "BLOCKED",
                       f"manual ready ({only}); {Path(detail_ref).name} (no automated check ran)" if ok_ref else detail_ref,
                       f"Create {detail_ref}" if not ok_ref else ""))
    elif only_sid != 2 and track in ("T0", "T1"):
        st.append(_row(2, "How & Who", "SKIP", f"not required for {track}"))
    elif only == "zen":
        reps = sorted({r.resolve() for r in [*(spec.glob("zen-flow/**/report.json") if spec else []), *repo.glob("zen-flow/**/report.json")]})
        bad = [f"{r.parent.name}:{(_safe_json(r) or {}).get('verdict', 'BAD')}" for r in reps if (_safe_json(r) or {}).get("verdict") not in ("TRIM", "FOLD", "RESHAPE")]
        st.append(_row(2, "How & Who", "MISSING" if not reps else ("BLOCKED" if bad else "PASS"),
                       "no zen-flow/**/report.json" if not reps else (", ".join(bad) if bad else f"{len(reps)} flow report(s) TRIM/FOLD/RESHAPE"),
                       f"python3 {REPO_ROOT / 'scripts/cut.py'} {sp}/zen-flow/<job>/inventory.json --map {sp}/walk/map.json --out {sp}/zen-flow/<job>"))
    else:
        errs2 = []
        if track in ("T3", "T4") and only != "walk":
            reps = sorted({r.resolve() for r in [*(spec.glob("zen-flow/**/report.json") if spec else []), *repo.glob("zen-flow/**/report.json")]})
            bad = [f"{r.parent.name}:{(_safe_json(r) or {}).get('verdict', 'BAD')}" for r in reps if (_safe_json(r) or {}).get("verdict") not in ("TRIM", "FOLD", "RESHAPE")]
            if not reps:
                errs2.append("no zen-flow/**/report.json")
            elif bad:
                errs2.append("zen=" + ",".join(bad))
        if not spec or not (spec / "walk/counts.json").is_file():
            errs2.append("missing walk/counts.json")
        else:
            for chk, argv in (((spec / "walk/map.json").is_file() and WALKMAP.is_file(), [sys.executable, str(WALKMAP), "check", str(spec)]),
                              (WALK_CHECK.is_file(), [sys.executable, str(WALK_CHECK), str(spec)])):
                if chk:
                    rc, out = _run(argv)
                    if rc != 0:
                        errs2.append((out.splitlines()[-1] if out else Path(argv[1]).name + " failed"))
        man = _safe_json(spec / "manifest.json") if spec else None
        need_ui = (only != "walk") and (track in ("T3", "T4")) and not (man is not None and not (man.get("ui_screens") or []) and not ((spec or repo) / "design").is_dir())
        if need_ui:
            ddir, uif = (spec or repo) / "design", (spec or repo) / "ui-flow.md"
            brief = (ddir / "TASTE-BRIEF.md").is_file() or (ddir / "taste-brief.md").is_file()
            locked = uif.is_file() and bool(LOCK_RE.search(uif.read_text("utf-8", "ignore")))
            has_f = ddir.is_dir() and any(ddir.iterdir())
            for lbl, ok in (("design/ files", has_f), ("TASTE-BRIEF.md", brief), ("ui-flow.md Locked:", locked)):
                if not ok:
                    errs2.append(f"missing {lbl}")
            if miss_refs:
                errs2.append("station refs: " + ", ".join(miss_refs))
        st.append(_row(2, "How & Who", "BLOCKED" if errs2 and not all(e.startswith(("missing walk", "no zen")) for e in errs2) else ("MISSING" if errs2 else "PASS"),
                       "; ".join(errs2)[:140] if errs2 else "cut + walk + design + 13 refs ok", cmd2))

    # Stage 3: Build It (Formal Plan Mode + Rigor + Ponytail + Eng + Security + Pack QA)
    POLISH_S3_MANUAL = {"ponytail", "arch", "eng", "ops", "tests", "security"}
    if only_sid is not None and only_sid != 3:
        st.append(skipped(3, "Build It (Rigor)"))
    elif only in POLISH_S3_MANUAL and not spec:
        ok_ref, detail_ref = _only_ref_ok(only, refs_dir)
        st.append(_row(3, "Build It (Rigor)", "READY" if ok_ref else "BLOCKED",
                       f"manual ready ({only}); {Path(detail_ref).name} (no automated check ran)" if ok_ref else detail_ref,
                       f"Create {detail_ref}" if not ok_ref else ""))
    elif only == "rigor":
        rst, rdet = _check_rigor(repo, spec, require_plan=False)
        st.append(_row(3, "Build It (Rigor)", rst, rdet, "Run /rigor + python3 scripts/rigor-run.py .rigor.md"))
    elif only_sid != 3 and track == "T0":
        st.append(_row(3, "Build It (Rigor)", "SKIP", "T0 exempt"))
    elif only_sid != 3 and track == "T1":
        rst, rdet = _check_rigor(repo, spec, require_plan=False)
        st.append(_row(3, "Build It (Rigor)", rst, rdet, "Run /rigor + python3 scripts/rigor-run.py .rigor.md"))
    elif not spec or not (spec / "manifest.json").is_file():
        st.append(_row(3, "Build It (Rigor)", "MISSING", "missing manifest.json", f"Author pack + plan.md + .rigor.md + bash {PACK_VAL} {sp}"))
    else:
        errs3 = []
        if miss_refs:
            errs3.append("station refs: " + ", ".join(miss_refs))
        rst, rdet = _check_rigor(repo, spec, require_plan=True)
        if rst != "PASS":
            errs3.append(rdet)
        if PACK_VAL.is_file():
            rc, out = _run(["bash", str(PACK_VAL), str(spec)])
            if rc != 0:
                errs3.append((out.splitlines()[0] if out else "pack-validate failed")[:90])
        dqa = _safe_json(spec / ".qa/design-qa.json")
        if not dqa or RANK.get(str(dqa.get("grade")), -1) < RANK["A"]:
            errs3.append("missing .qa/design-qa.json" if not dqa else f"design-qa grade {dqa.get('grade')} < A")
        cmd3 = f"Run /rigor + rigor-run.py .rigor.md && bash {PACK_VAL} {sp} && bash {QA_STAMP} write design-qa {sp} A"
        st.append(_row(3, "Build It (Rigor)", "BLOCKED", "; ".join(errs3)[:180], cmd3) if errs3 else _row(3, "Build It (Rigor)", "PASS", f"VALID + rigor green + design-qa {dqa.get('grade')}"))

    # Stage 4: Iterate & Field (Click-QA + Stamp)
    if only_sid is not None and only_sid != 4:
        st.append(skipped(4, "Iterate & Field"))
    elif only_sid != 4 and track == "T0":
        st.append(_row(4, "Iterate & Field", "SKIP", "T0 exempt"))
    else:
        bqa = (spec / ".qa") if spec else (repo / ".qa")
        rep, mqa = _safe_json(bqa / "qa-walk-report.json"), _safe_json(spec / ".qa/manuf-qa.json") if spec else None
        need_w = True if only_sid == 4 else (track in ("T1", "T3", "T4"))
        need_s = False if (only_sid == 4 and not spec) else (track in ("T2", "T3", "T4"))
        cmd4 = f"node {REPO_ROOT / 'scripts/qa-walk-runner.mjs'} {bqa}/qa-manifest.json && bash scripts/manuf-qa-stamp.sh write manuf-qa {sp} A --from-report={bqa}/qa-walk-report.json"
        miss4 = [k for k, need in ((".qa/qa-walk-report.json", need_w and not rep), (".qa/manuf-qa.json", need_s and not mqa)) if need]
        if miss4:
            st.append(_row(4, "Iterate & Field", "MISSING", "missing " + " & ".join(miss4), cmd4))
        else:
            errs4 = []
            if need_w and rep:
                s = rep.get("summary") or {}
                if rep.get("mode") == "validate-only":
                    errs4.append("report is validate-only")
                errs4 += [f"{k}={s[k]}" for k in ("failed", "flaky", "p0_not_verified", "coverage_gaps", "unallowlisted_scripts") if int(s.get(k, 0) or 0) > 0]
                if RANK.get(str(rep.get("computed_grade")), -1) < RANK["A"]:
                    errs4.append(f"computed_grade={rep.get('computed_grade')}")
                if rep.get("product_tree") != ptree:
                    errs4.append("qa-walk-report product_tree stale")
            if need_s and mqa:
                if RANK.get(str(mqa.get("grade")), -1) < RANK["A"]:
                    errs4.append(f"manuf-qa grade={mqa.get('grade')}")
                if not HEX40.match(str(mqa.get("commit") or "")):
                    errs4.append("manuf-qa commit invalid")
                if mqa.get("product_tree") != ptree:
                    errs4.append("manuf-qa product_tree stale")
            lbl = (mqa or rep or {}).get("grade") or (rep or {}).get("computed_grade")
            st.append(_row(4, "Iterate & Field", "BLOCKED", "; ".join(errs4)[:140], cmd4) if errs4 else _row(4, "Iterate & Field", "PASS", f"grade={lbl} product_tree={ptree[:8]}"))

    # Stage 5: Baseline & DMAIC Proof (lives in .qa/ so product_tree never goes stale!)
    cmd5 = f"python3 {REPO_ROOT / 'scripts/dmaic-check.py'} compare --pre ... --post ... --better lower --json --out {sp}/.qa/dmaic-report.json"
    if only_sid is not None and only_sid != 5:
        st.append(skipped(5, "DMAIC Proof"))
    elif only_sid != 5 and (track in ("T0", "T1") or (track == "T2" and not _has_prd_metric(spec))):
        st.append(_row(5, "DMAIC Proof", "SKIP", f"not required ({track})"))
    else:
        dst, ddet = _check_dmaic(repo, spec)
        st.append(_row(5, "DMAIC Proof", dst, ddet, cmd5))

    # Stage 6: Adoption & Launch
    ldir = next((p for p in (repo / "launch", (spec / "launch") if spec else None) if p and p.is_dir()), None)
    if only_sid is not None and only_sid != 6:
        st.append(skipped(6, "Adoption & Launch"))
    elif only == "adoption" and not ldir:
        ok_ref, detail_ref = _only_ref_ok("adoption", refs_dir)
        st.append(_row(6, "Adoption & Launch", "READY" if ok_ref else "BLOCKED",
                       f"manual ready (adoption); {Path(detail_ref).name} (no automated check ran)" if ok_ref else detail_ref))
    elif only_sid != 6 and track != "T4" and not ldir:
        st.append(_row(6, "Adoption & Launch", "SKIP", f"no launch/ ({track})"))
    else:
        tgt = ldir or (repo / "launch")
        spec_arg = f" --spec {spec}" if spec else ""
        cmd6 = f"node {REPO_ROOT / 'scripts/launch-preflight.mjs'} --dir {tgt}{spec_arg} --out {tgt}/preflight-report.json"
        rep_p = next((p for p in ((ldir / "preflight-report.json") if ldir else None, repo / ".launch/preflight-report.json") if p and p.is_file()), None)
        lrep = _safe_json(rep_p) if rep_p else None
        if not ldir or not lrep:
            st.append(_row(6, "Adoption & Launch", "MISSING", "missing launch/preflight-report.json", cmd6))
        else:
            dt, cur_dt = (lrep.get("docs_tree") or {}).get("sha256"), compute_docs_tree(ldir)
            if int(lrep.get("failed", 1)) > 0 or dt != cur_dt:
                st.append(_row(6, "Adoption & Launch", "BLOCKED", "docs_tree stale" if dt != cur_dt else f"failed={lrep.get('failed')}", cmd6))
            else:
                st.append(_row(6, "Adoption & Launch", "PASS", f"{lrep.get('passed', 0)} passed docs_tree={cur_dt[:8]}"))
    return st


def _write_valid_receipt(repo: Path, rfile: Path, rr) -> None:
    rtext = rfile.read_text("utf-8")
    now = time.time() + 1.0
    lines = [f"# rigor-receipt v2\t{rr.answers_sha(rtext)}\t{now:.3f}\t2026-12-26T00:00:00",
             "id\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail"]
    for iid, chk in rr.items(rtext):
        kind = "REVIEW" if chk.startswith(("REVIEW:", "HUMAN:")) else "AUTO"
        st_v = "SIGNED" if kind in ("REVIEW", "HUMAN") else "PASS"
        lines.append(f"{iid}\t{kind}\t{st_v}\t0\t0.0\t{rr.check_hash(chk)}\t{chk[:40]}\tok")
    (rfile.parent / ".rigor.receipt.tsv").write_text("\n".join(lines) + "\n")


def _good_dmaic(**kw) -> dict:
    d = {"command": "compare", "better": "lower", "verdict": "IMPROVED", "alpha": 0.05,
         "n_pre": 25, "n_post": 25, "ci_95": [-4.2, -1.1], "data_sha256": "a" * 64,
         "p90_regressed": False, "zero_variance": False, "autocorr_warn": False}
    d.update(kw)
    return d


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        refs = Path(tmp) / "refs"
        refs.mkdir()
        for name in REQUIRED_STATION_REFS:
            (refs / name).write_text("# ref\n")
        fake_gate = Path(tmp) / "rigor-gate.sh"
        fake_gate.write_text("#!/usr/bin/env bash\nexit 0\n")
        fake_gate.chmod(0o755)
        fake_rr = Path(tmp) / "rigor-run.py"
        fake_rr.write_text(
            "import hashlib, re\n"
            "def answers_sha(t): return hashlib.sha256(t.split('## Run log')[0].encode()).hexdigest()\n"
            "def check_hash(c): return hashlib.sha256(c.encode()).hexdigest()[:16]\n"
            "def kind(c):\n"
            "  m = re.match(r'^([A-Z]+)\\b', c)\n"
            "  return m.group(1) if m and m.group(1) in ('HUMAN','REVIEW','UNRUN','UNCHECKED') else 'AUTO'\n"
            "def items(t):\n"
            "  return [('F1', 'REVIEW: check' if 'REVIEW: check' in t else 'echo ok')]\n"
        )
        old = (globals()["WALK_CHECK"], globals()["PACK_VAL"], globals()["RIGOR_GATE"], globals()["RIGOR_RUN"])
        try:
            globals()["WALK_CHECK"], globals()["PACK_VAL"], globals()["RIGOR_GATE"], globals()["RIGOR_RUN"] = Path("/none"), Path("/none"), fake_gate, fake_rr
            rr = _load_rigor_run()

            repo = Path(tmp) / "app"
            spec = repo / "specs/001-demo"
            for d in (repo / "src", spec / "zen-flow/j1", spec / "walk", spec / "design", spec / "components", spec / ".qa", repo / "launch"):
                d.mkdir(parents=True)
            (repo / ".gitignore").write_text("*.tmp\n")
            (repo / "src/app.js").write_text("console.log('v1');\n")
            (spec / "zen-flow/j1/report.json").write_text(json.dumps({"verdict": "TRIM"}))
            (spec / "walk/counts.json").write_text(json.dumps({"not_needed": "ok"}))
            (spec / "prd.md").write_text("Track: T4\nLocked: 2026-12-25 by the owner\n## Outcomes\nBaseline pending\n")
            (spec / "pr-faq.md").write_text("# Launch PR/FAQ\n\n## Customer FAQ\nQ: What?\nA: Value.\n\n## Internal FAQ\nPromise -> qa-walk Step ID: `01-login`\n\n## Appendix 1 — Tenets\n1. Speed (unless you know better).\n")
            (spec / "design/TASTE-BRIEF.md").write_text("# Brief\n")
            (spec / "design/home.html").write_text("<main>ok</main>\n")
            (spec / "ui-flow.md").write_text("Locked: 2026-12-25 by the owner\n")
            (spec / "manifest.json").write_text(json.dumps({"components": [{"id": "C1"}], "ui_screens": [{"id": "S1"}]}))
            (spec / "plan.md").write_text("# Plan\nLocked scope.\n")
            (spec / ".rigor.md").write_text("# Rigor\n- F1 ok — `echo ok`\n")
            (spec / ".qa/dmaic-report.json").write_text(json.dumps(_good_dmaic()))
            (repo / "launch/HELP.md").write_text("# Help\n")
            for c in ("init", "config user.email t@e.c", "config user.name T", "add -A", "commit -qm init"):
                subprocess.run(["git", "-C", str(repo), *c.split()], check=True, stdout=subprocess.DEVNULL)
            _write_valid_receipt(repo, spec / ".rigor.md", rr)
            sha = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
            pt, dt = compute_product_tree(repo), compute_docs_tree(repo / "launch")
            # M1: leading dot preserved in product_tree!
            assert ".gitignore" in _prod_rels(repo)
            (spec / ".qa/design-qa.json").write_text(json.dumps({"grade": "A", "commit": sha}))
            (spec / ".qa/qa-walk-report.json").write_text(json.dumps({"mode": "run", "computed_grade": "A+++", "product_tree": pt, "summary": {"failed": 0, "flaky": 0, "p0_not_verified": 0, "coverage_gaps": 0, "unallowlisted_scripts": 0}}))
            (spec / ".qa/manuf-qa.json").write_text(json.dumps({"grade": "A+++", "commit": sha, "product_tree": pt}))
            (repo / "launch/preflight-report.json").write_text(json.dumps({"passed": 5, "failed": 0, "docs_tree": {"sha256": dt}}))

            assert all(x["status"] == "PASS" for x in check_stations(spec, repo, "T4", refs))

            # C1: 5 forged/stale rigor receipts MUST ALL BLOCK!
            rec = spec / ".rigor.receipt.tsv"
            rec.write_text("")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{'0'*64}\t1\t1970\nid\tkind\tstatus\t\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+1:.1f}\tnow\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1 AUTO FAIL\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+1:.1f}\tnow\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\n#F1\tAUTO\tFAIL\t1\t0\t{rr.check_hash('echo ok')}\tchk\tfail\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t1\t1970\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1\tAUTO\tPASS\t0\t0\t{rr.check_hash('echo ok')}\tchk\tok\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            _write_valid_receipt(repo, spec / ".rigor.md", rr)

            # H4 + L2: missing plan.md or lowercase [needs clarification] blocks T4
            (spec / "plan.md").write_text("[needs clarification: x]\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            (spec / "plan.md").unlink()
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            (spec / "plan.md").write_text("# Plan\nLocked.\n")
            _write_valid_receipt(repo, spec / ".rigor.md", rr)
            pt = compute_product_tree(repo)
            (spec / ".qa/qa-walk-report.json").write_text(json.dumps({"mode": "run", "computed_grade": "A+++", "product_tree": pt, "summary": {"failed": 0, "flaky": 0, "p0_not_verified": 0, "coverage_gaps": 0, "unallowlisted_scripts": 0}}))
            (spec / ".qa/manuf-qa.json").write_text(json.dumps({"grade": "A+++", "commit": sha, "product_tree": pt}))

            # N10: duplicate PASS after FAIL, future start timestamp, and mismatched kind/status MUST BLOCK!
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+1:.1f}\tnow\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1\tAUTO\tFAIL\t1\t0\t{rr.check_hash('echo ok')}\tchk\tfail\nF1\tAUTO\tPASS\t0\t0\t{rr.check_hash('echo ok')}\tchk\tok\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+99999:.1f}\tfut\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1\tAUTO\tPASS\t0\t0\t{rr.check_hash('echo ok')}\tchk\tok\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+1:.1f}\tnow\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1\tAUTO\tSIGNED\t0\t0\t{rr.check_hash('echo ok')}\tchk\tok\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            # N10 residual: REVIEW row relabelled AUTO/PASS (even with matching check_sha!) MUST BLOCK!
            (spec / ".rigor.md").write_text("# Rigor\n- F1 ok — `REVIEW: check`\n")
            rec.write_text(f"# rigor-receipt v2\t{rr.answers_sha((spec/'.rigor.md').read_text())}\t{time.time()+1:.1f}\tnow\nid\tkind\tstatus\trc\tsecs\tcheck_sha\tcheck\tdetail\nF1\tAUTO\tPASS\t0\t0\t{rr.check_hash('REVIEW: check')}\tchk\tok\n")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            (spec / ".rigor.md").write_text("# Rigor\n- F1 ok — `echo ok`\n")
            # N9: touching .session/ file MUST NOT stale a valid receipt
            _write_valid_receipt(repo, spec / ".rigor.md", rr)
            (repo / ".session/x").mkdir(parents=True, exist_ok=True)
            sess_f = repo / ".session/x/resume.md"
            sess_f.write_text("autosave\n")
            os.utime(sess_f, (time.time() + 10, time.time() + 10))
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "PASS"
            # Verify compatibility with REAL rigor-run.py if installed
            real_rr = Path.home() / ".claude/scripts/rigor-run.py"
            if real_rr.is_file():
                globals()["RIGOR_RUN"] = real_rr
                real_mod = _load_rigor_run()
                real_rigor = Path(tmp) / "real-check/.rigor.md"
                real_rigor.parent.mkdir(parents=True, exist_ok=True)
                real_rigor.write_text("# Rigor\nRules cited: none\n## 1. Objective, then flawless\nOBJECTIVE: x\nFLAWLESS:\n- F1 ok — `echo ok`\n## 2. Must / must not\nMUST:\n- x\nMUST NOT\n| # | a | b | c |\n|---|---|---|---|\n| 1 | bad | fatal | `true` |\n## Run log\n")
                real_pairs = real_mod.items(real_rigor.read_text("utf-8"))
                assert real_pairs and all(len(p) == 2 for p in real_pairs)
                globals()["RIGOR_RUN"] = fake_rr
            _write_valid_receipt(repo, spec / ".rigor.md", rr)

            # C2 residual: impossible CI, missing safety booleans, string "true", bogus commit MUST BLOCK!
            dr = spec / ".qa/dmaic-report.json"
            for bad_rep in (
                _good_dmaic(verdict="REGRESSED"),
                {"verdict": "SHIFT_DETECTED"},
                {"command": "spc", "verdict": "IN_CONTROL"},
                _good_dmaic(alpha=0.6),
                _good_dmaic(n_pre=10),
                _good_dmaic(p90_regressed=True),
                _good_dmaic(p90_regressed="true"),
                _good_dmaic(ci_95=[1.0, 2.0]),
                _good_dmaic(ci_95=[-1.0, 1.0]),
                _good_dmaic(ci_95=[-1.0, -3.0]),
                {k: v for k, v in _good_dmaic().items() if k != "p90_regressed"},
                _good_dmaic(commit="0" * 40),
            ):
                dr.write_text(json.dumps(bad_rep))
                assert check_stations(spec, repo, "T4", refs)[4]["status"] == "BLOCKED", bad_rep
            # N7 + R1: autocorr_warn and p90_inconclusive print visibly in PASS detail
            dr.write_text(json.dumps(_good_dmaic(autocorr_warn=True, p90_inconclusive=True)))
            ac_row = check_stations(spec, repo, "T4", refs)[4]
            assert ac_row["status"] == "PASS" and "AUTOCORR_WARN" in ac_row["detail"] and "P90_INCONCLUSIVE" in ac_row["detail"]
            # C3: repo-level report MUST NOT satisfy or pollute a spec!
            dr.unlink()
            (repo / ".qa").mkdir(exist_ok=True)
            (repo / ".qa/dmaic-report.json").write_text(json.dumps(_good_dmaic()))
            assert check_stations(spec, repo, "T4", refs)[4]["status"] == "MISSING"
            (repo / ".qa/dmaic-report.json").unlink()
            # C3: zero-byte ledger & unrelated specs/manuf-v2 ledger MUST NOT PASS!
            (repo / "specs/manuf-v2").mkdir(parents=True)
            (repo / "specs/manuf-v2/baseline-and-proof.md").write_text("# Unrelated\n")
            assert check_stations(spec, repo, "T4", refs)[4]["status"] == "MISSING"
            (spec / "baseline-and-proof.md").write_text("")
            assert check_stations(spec, repo, "T4", refs)[4]["status"] == "MISSING"
            (spec / "baseline-and-proof.md").write_text("# Own baseline\nPending\n")
            assert check_stations(spec, repo, "T4", refs)[4]["status"] == "PENDING"
            (spec / "baseline-and-proof.md").unlink()
            dr.write_text(json.dumps(_good_dmaic()))
            # Disagreeing dual report files block
            (spec / "dmaic-report.json").write_text(json.dumps(_good_dmaic(verdict="NO_CLEAR_SHIFT")))
            assert check_stations(spec, repo, "T4", refs)[4]["status"] == "BLOCKED"
            (spec / "dmaic-report.json").unlink()

            # L1: missing RIGOR_GATE blocks (never skips!)
            globals()["RIGOR_GATE"] = Path("/none")
            assert check_stations(spec, repo, "T4", refs)[2]["status"] == "BLOCKED"
            globals()["RIGOR_GATE"] = fake_gate

            # L3: manual-only polish returns READY (not PASS) + zero-spec dmaic returns MISSING
            live_repo = Path(tmp) / "live-app"
            (live_repo / "web/src").mkdir(parents=True)
            (live_repo / "web/src/login.tsx").write_text("export default () => null;\n")
            for c in ("init", "config user.email t@e.c", "config user.name T", "add -A", "commit -qm init"):
                subprocess.run(["git", "-C", str(live_repo), *c.split()], check=True, stdout=subprocess.DEVNULL)
            assert [x["status"] for x in check_stations(None, live_repo, "T0", refs, only="security")] == ["SKIP", "SKIP", "READY", "SKIP", "SKIP", "SKIP"]
            assert [x["status"] for x in check_stations(None, live_repo, "T0", refs, only="screen-design")] == ["SKIP", "READY", "SKIP", "SKIP", "SKIP", "SKIP"]
            assert [x["status"] for x in check_stations(None, live_repo, "T0", refs, only="adoption")] == ["SKIP", "SKIP", "SKIP", "SKIP", "SKIP", "READY"]
            assert [x["status"] for x in check_stations(None, live_repo, "T0", refs, only="dmaic")] == ["SKIP", "SKIP", "SKIP", "SKIP", "MISSING", "SKIP"]

            # T2 with no metric skips Stage 5 (L4)
            (spec / "prd.md").write_text("Track: T2\nLocked: 2026-12-25 by the owner\n")
            (spec / "manifest.json").write_text(json.dumps({"components": [{"id": "C1"}], "ui_screens": []}))
            shutil.rmtree(spec / "design")
            dr.unlink()
            assert check_stations(spec, repo, "T2", refs)[4]["status"] == "SKIP"
        finally:
            globals()["WALK_CHECK"], globals()["PACK_VAL"], globals()["RIGOR_GATE"], globals()["RIGOR_RUN"] = old
    print("manuf-line self-test ok")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Check /manuf v2 Stages 1..6 conveyor gates.")
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--repo")
    ap.add_argument("--track", choices=("T0", "T1", "T2", "T3", "T4"))
    ap.add_argument("--only", choices=sorted(STATION_ALIASES))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    only = a.only.lower() if a.only else None
    spec = Path(a.spec).resolve() if a.spec else None
    if spec and not (spec / "manifest.json").is_file() and not (spec / "prd.md").is_file() and not (spec / "walk").is_dir() and not (spec / "zen-flow").is_dir() and (spec / ".git").exists():
        repo, spec = resolve_repo_root(spec), None
    else:
        repo = resolve_repo_root(Path(a.repo).resolve() if a.repo else (spec or Path.cwd()))
        if not spec and not only:
            dirs = [d for d in sorted((repo / "specs").glob("[0-9]*-*")) if d.is_dir()] if (repo / "specs").is_dir() else []
            spec = dirs[-1] if dirs else None
    track = a.track or infer_track(spec, repo)
    stations = check_stations(spec, repo, track, only=only)
    blocked = next((s for s in stations if s["status"] in BAD_STATUSES), None)
    meta = STATION_ALIASES[only] if only else None
    if a.json:
        payload = {"repo": str(repo), "spec": str(spec) if spec else None, "track": track, "only": only, "stations": stations, "ok": blocked is None}
        if meta:
            payload["workstation"] = {"stage": f"Stage {meta[0]}", "skills": meta[1], "reference": meta[2], "feedback_contract": "Keep · Fix (P0-P3) · Cut · Delight lift"}
        print(json.dumps(payload, indent=2))
    else:
        print(f"manuf-line · track={track}" + (f" · only={only}" if only else "") + f" · spec={spec or 'none'} · repo={repo.name}")
        if meta:
            print(f"Workstation: Stage {meta[0]} ({meta[1]}) · Ref: {meta[2]}")
            print("Checklist:   Keep · Fix (P0-P3) · Cut · Delight lift")
        for s in stations:
            print(f"  Stage {s['id']} {s['name']:18s} | {s['status']:7s} | {s['detail']}")
        if blocked and blocked["next"]:
            print(f"NEXT (Stage {blocked['id']}): {blocked['next']}")
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
