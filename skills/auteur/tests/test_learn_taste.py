#!/usr/bin/env python3
"""Tests for approval-gated learn_taste.py (and learned-taste-lint.sh).

Adapted from emilkowalski/skills learn-taste (https://github.com/emilkowalski/skills @82d613b), MIT.

Verifies:
  1. Proposal created from recorded Owner correction (candidate stored, surface untouched).
  2. Apply without approval refused (exit != 0, target file sha256 unchanged).
  3. Approval by non-Owner name refused (exit != 0, inline and standalone).
  4. Approved apply writes exact rule (and lint check) into a temp copy of the design surface.
  5. Non-Owner correction refused and never promoted.
  6. Prune marks rejected and stale candidates without losing append-only history.
  7. learned-taste-lint.sh catches the approved lint pattern and exits 0 on clean input.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEARN_TASTE = HERE.parent / "scripts" / "learn_taste.py"
LINT_SH = HERE.parent / "scripts" / "learned-taste-lint.sh"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_lt(store: Path, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "TASTE_CANDIDATES_PATH": str(store), "HOME": str(store.parent)}
    return subprocess.run(
        [sys.executable, str(LEARN_TASTE), "--store", str(store), *args],
        capture_output=True,
        text=True,
        env=env,
    )


def run_raw(store: Path, argv: list[str]) -> subprocess.CompletedProcess[str]:
    """Run with caller-controlled argv (no injected --store); env still isolated."""
    env = {**os.environ, "TASTE_CANDIDATES_PATH": str(store.parent / "env-decoy.jsonl"), "HOME": str(store.parent)}
    return subprocess.run([sys.executable, str(LEARN_TASTE), *argv], capture_output=True, text=True, env=env)


def main() -> int:
    start = time.time()
    real_default = Path.home() / ".local" / "state" / "auteur" / "taste-candidates.jsonl"
    with tempfile.TemporaryDirectory(prefix="learn-taste-test-") as td:
        root = Path(td)
        store = root / "candidates.jsonl"
        surface = root / "surface"
        surface.mkdir()
        design_md = surface / "DESIGN.md"
        design_md.write_text("# DESIGN\n\n## Surfaces\n\nExisting rule.\n", encoding="utf-8")
        initial_sha = sha256(design_md)

        # 1. Proposal from Owner correction
        r1 = run_lt(
            store,
            "propose",
            "--source", "Owner",
            "--quote", "no, semi-transparent shadow, not a border",
            "--rule", "Raised surfaces use shadow-raised, never a solid border.",
            "--why", "Solid borders look flat and heavy; shadows adapt to both themes.",
            "--section", "Surfaces",
            "--date", "2026-12-22",
        )
        assert r1.returncode == 0, f"case 1 failed: {r1.stdout} {r1.stderr}"
        assert store.is_file(), "propose must write to --store"
        cid = r1.stdout.split()[1]
        assert sha256(design_md) == initial_sha, "propose must not touch design surface"
        print(f"PASS 1. propose-from-Owner (id={cid}, surface unchanged)")

        # 2. Apply without approval MUST fail and leave DESIGN.md checksum identical
        r2 = run_lt(store, "apply", cid, "--surface-dir", str(surface))
        assert r2.returncode != 0, "case 2 must exit non-zero without approval"
        after_r2_sha = sha256(design_md)
        assert after_r2_sha == initial_sha, "case 2 changed DESIGN.md!"
        print(f"PASS 2. unapproved-apply-refused (exit={r2.returncode}, sha256={initial_sha[:12]}=={after_r2_sha[:12]})")

        # 3. Approval by non-Owner name MUST fail (both approve and inline apply)
        r3a = run_lt(store, "approve", cid, "--approved-by", "alice")
        assert r3a.returncode != 0, "case 3a must refuse non-Owner approver"
        r3b = run_lt(store, "apply", cid, "--surface-dir", str(surface), "--approve", "--approved-by", "claude")
        assert r3b.returncode != 0, "case 3b must refuse non-Owner inline approver"
        assert sha256(design_md) == initial_sha, "case 3 changed DESIGN.md!"
        print(f"PASS 3. non-Owner-approval-refused (approve_exit={r3a.returncode}, inline_exit={r3b.returncode})")

        # 4. Approved apply writes exactly the approved rule into temp surface copy
        r4 = run_lt(store, "apply", cid, "--surface-dir", str(surface), "--approve", "--approved-by", "Owner")
        assert r4.returncode == 0, f"case 4 failed: {r4.stdout} {r4.stderr}"
        updated = design_md.read_text(encoding="utf-8")
        assert "Raised surfaces use shadow-raised, never a solid border." in updated
        assert f"<!-- {cid} 2026-12-22:" in updated
        assert sha256(design_md) != initial_sha
        print(f"PASS 4. approved-apply-writes-rule (sha256 {initial_sha[:12]} -> {sha256(design_md)[:12]})")

        # 5. Non-Owner correction MUST NOT be promoted
        r5 = run_lt(
            store,
            "propose",
            "--source", "reviewer-bot",
            "--quote", "make buttons neon green",
            "--rule", "Use neon green buttons.",
            "--why", "Looks cool.",
        )
        assert r5.returncode != 0, "case 5 must refuse non-Owner source"
        listed = json.loads(run_lt(store, "list", "--json").stdout)
        assert all(c["source"] == "Owner" for c in listed)
        assert len(listed) == 1
        print(f"PASS 5. non-Owner-correction-refused (exit={r5.returncode}, candidates={len(listed)})")

        # 6. Lint check candidate + learned-taste-lint.sh
        r6p = run_lt(
            store,
            "propose",
            "--source", "Owner",
            "--quote", "stop using border-radius: 9999px on cards",
            "--rule", "Cards never use pill border-radius.",
            "--why", "Breaks rectilinear card geometry.",
            "--lint-id", "card-pill-radius",
            "--lint-pattern", r"border-radius:\s*9999px",
            "--lint-sev", "HIGH",
            "--date", "2026-12-22",
        )
        assert r6p.returncode == 0, f"case 6 propose failed: {r6p.stderr}"
        lcid = r6p.stdout.split()[1]
        r6a = run_lt(store, "apply", lcid, "--surface-dir", str(surface), "--approve", "--approved-by", "Owner")
        assert r6a.returncode == 0, f"case 6 apply failed: {r6a.stderr}"
        rules_tsv = surface / "learned-lint-rules.tsv"
        bad_css = root / "bad.css"
        good_css = root / "good.css"
        bad_css.write_text(".card { border-radius: 9999px; }\n", encoding="utf-8")
        good_css.write_text(".card { border-radius: 4px; }\n", encoding="utf-8")
        rb = subprocess.run(["bash", str(LINT_SH), str(rules_tsv), str(bad_css)], capture_output=True, text=True)
        rg = subprocess.run(["bash", str(LINT_SH), str(rules_tsv), str(good_css)], capture_output=True, text=True)
        assert rb.returncode == 1 and "card-pill-radius" in rb.stdout, f"lint bad failed: {rb.returncode} {rb.stdout}"
        assert rg.returncode == 0, f"lint good failed: {rg.returncode} {rg.stdout}"
        print("PASS 6. approved-lint-rule-executes (bad exit=1, good exit=0)")

        # 7. Prune rejected and stale candidates
        r7_stale = run_lt(
            store, "propose", "--source", "Owner",
            "--quote", "old tweak", "--rule", "Old rule.", "--why", "Old.",
            "--date", "2026-01-01",
        )
        stale_id = r7_stale.stdout.split()[1]
        r7_rej = run_lt(
            store, "propose", "--source", "Owner",
            "--quote", "one-off card color", "--rule", "Blue card.", "--why", "Launch.",
            "--date", "2026-12-22",
        )
        rej_id = r7_rej.stdout.split()[1]
        run_lt(store, "reject", rej_id, "--reason", "one-off")
        r7_pr = run_lt(store, "prune", "--max-age-days", "90")
        assert r7_pr.returncode == 0
        after_prune = {c["id"]: c["status"] for c in json.loads(run_lt(store, "list", "--json").stdout)}
        assert after_prune[stale_id] == "pruned" and after_prune[rej_id] == "pruned"
        assert after_prune[cid] == "applied" and after_prune[lcid] == "applied"
        print("PASS 7. prune-marks-stale-and-rejected (applied kept)")

        # 8. --store before AND after subcommand both honored; real HOME default never touched
        pre = root / "pre.jsonl"
        post = root / "post.jsonl"
        base = ["--source", "Owner", "--quote", "q", "--rule", "R.", "--why", "W.", "--date", "2026-12-22"]
        r8a = run_raw(store, ["--store", str(pre), "propose", *base])
        r8b = run_raw(store, ["propose", *base, "--store", str(post)])
        assert r8a.returncode == 0, f"case 8a failed: {r8a.stdout} {r8a.stderr}"
        assert r8b.returncode == 0, f"case 8b failed: {r8b.stdout} {r8b.stderr}"
        assert pre.is_file(), "--store before subcommand ignored"
        assert post.is_file(), "--store after subcommand ignored"
        assert not (root / ".local").exists(), "default store under HOME was touched"
        assert not (root / "env-decoy.jsonl").exists(), "--store lost to env default"
        print("PASS 8. store-before-and-after-subcommand (default HOME store untouched)")

    assert not real_default.exists() or real_default.stat().st_mtime < start, "real default store touched"
    print("learn-taste self-test: 8/8 passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
