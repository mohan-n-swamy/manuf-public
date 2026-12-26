#!/usr/bin/env python3
"""Unit and integration tests for qa-walk-init.py and qa-walk-runner.mjs.

Proves:
  1. Clean run earns grade A.
  2. Defect 1 (Refusal / Negative RBAC leak + client refusal write) turns RED (C).
  3. Defect 2 (Broken runtime: pageerror, 500, broken image, reload non-persistence) turns RED (C).
  4. Defect 3 (Forbidden / dummy copy: undefined, bracket placeholder, domain ban) turns RED (C).
  5. Un-allowlisted browser script fails (C); allowlisting clears it.
  6. P0 not_verified blocks (C); missing owner blocks (C); P2 with owner allowed.
  7. Flaky step (fails attempt 1, passes attempt 2) caps below A (B, exit 1).
  8. product_tree SHA-256 ignores .qa/ and launch/, detects uncommitted + committed product edits,
     and matches the canonical Python algorithm byte-for-byte.
  9. Control-flow DSL (if/loop) in manifest is rejected (F).
 10. Coverage diff catches uncovered routes, roles, and must_not IDs (C).
 11. qa-walk-init.py scaffolds a valid manifest + hooks from map.json, zen-flow/, routes.ts, and design/.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
INIT_PY = HERE / "qa-walk-init.py"
RUNNER_MJS = HERE / "qa-walk-runner.mjs"


def py_product_tree_hash(repo_root: Path) -> str:
    """Independent Python implementation of canonical product_tree SHA-256 to verify byte parity."""
    tracked = subprocess.check_output(["git", "-C", str(repo_root), "ls-files", "-z"]).decode("utf-8")
    untracked = subprocess.check_output(
        ["git", "-C", str(repo_root), "ls-files", "-o", "--exclude-standard", "-z"]
    ).decode("utf-8")
    rels = set()
    for chunk in (tracked, untracked):
        for rel in chunk.split("\0"):
            if not rel:
                continue
            parts = rel.split("/")
            if rel == "launch" or rel.startswith("launch/"):
                continue
            if any(p in {".qa", ".git", "node_modules", "__pycache__"} for p in parts):
                continue
            if (repo_root / rel).is_file():
                rels.add(rel)
    outer = hashlib.sha256()
    for rel in sorted(rels):
        fsha = hashlib.sha256((repo_root / rel).read_bytes()).hexdigest()
        outer.update(f"{rel}\0{fsha}\n".encode("utf-8"))
    return outer.hexdigest()


def init_git_repo(root: Path) -> None:
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "qa@test.local"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "QA Test"], check=True)


def base_manifest() -> dict:
    return {
        "schema_version": 1,
        "meta": {
            "app": "demo-app",
            "base_url": "http://127.0.0.1:4100",
            "env": "local",
            "seed_modes": ["blank", "seeded"],
            "hooks_file": ".qa/qa-hooks.mjs",
        },
        "viewports": [
            {"id": "mob", "width": 390, "height": 844},
            {"id": "desk", "width": 1440, "height": 900},
        ],
        "overflow_sweep": {"enabled": False},
        "themes": {"modes": ["light", "dark"]},
        "allowlisted_scripts": [],
        "coverage_waivers": {"routes": [], "roles": [], "must_nots": []},
        "global_oracles": {
            "forbidden_text_regex": [
                r"\b(undefined|NaN|lorem ipsum|sampleData|fakeUser|TODO)\b",
                r"\[object Object\]",
                r"\[[^\]]+'s (name|email|phone|contact)\]",
                r"\bAadhaar\b",
            ],
            "check_images_loaded": True,
            "n_plus_one_bans": [{"path_re": r"/v1/items/[^/]+/detail$", "max_calls": 0}],
        },
        "roles": [
            {"id": "owner", "label": "Owner", "auth_hook": "login_owner"},
            {"id": "worker", "label": "Worker", "auth_hook": "login_worker"},
        ],
        "screens": [
            {
                "id": "ADM-01",
                "name": "Admins",
                "route": "/admins",
                "devices": ["desk"],
                "allowed_roles": ["owner"],
                "denied_roles": ["worker"],
                "denied_expect": {"text_re": "not for your role"},
                "must_show": ["Admins"],
                "must_not_show": ["BGV"],
            }
        ],
        "steps": [
            {
                "id": "01-approve",
                "journey": "core",
                "role": "owner",
                "screen": "ADM-01",
                "viewport": "desk",
                "kind": "action",
                "act": [{"op": "goto", "route": "/admins"}],
                "assert": {
                    "text_re": ["Approved"],
                    "api_writes": [{"method": "POST", "path_re": r"/v1/approve$", "status": [200]}],
                    "reload_persist": {"text_re": ["Approved"], "absent_re": ["Pending"]},
                },
            },
            {
                "id": "02-refusal",
                "journey": "refusal",
                "role": "owner",
                "screen": "ADM-01",
                "viewport": "desk",
                "kind": "refusal",
                "zero_writes": True,
                "covers_must_not": ["MN-1"],
                "act": [{"op": "goto", "route": "/admins"}],
                "assert": {"text_re": ["later than now"]},
            },
            {
                "id": "03-rbac",
                "journey": "rbac",
                "role": "worker",
                "screen": "ADM-01",
                "viewport": "desk",
                "kind": "negative_rbac",
                "act": [{"op": "goto", "route": "/admins"}],
                "assert": {},
            },
        ],
        "not_verified": [
            {
                "id": "NV-1",
                "category": "external_oauth",
                "severity": "P2",
                "owner": "owner",
                "reason": "Synthetic session used",
                "manual_check": "Sign in once with real Google account",
            }
        ],
    }


def clean_traces() -> dict:
    return {
        "01-approve": {
            "console_errors": [],
            "page_errors": [],
            "responses": [{"method": "POST", "path": "/v1/approve", "status": 200}],
            "body_text": "Admins — Approved",
            "images": [{"src": "/avatar.png", "alt": "Selfie", "complete": True, "naturalWidth": 320}],
            "reload_obs": {"body_text": "Admins — Approved", "page_errors": []},
        },
        "02-refusal": {
            "console_errors": [],
            "page_errors": [],
            "responses": [{"method": "GET", "path": "/v1/admins", "status": 200}],
            "body_text": "Refused: time is later than now",
            "images": [],
        },
        "03-rbac": {
            "console_errors": [],
            "page_errors": [],
            "responses": [],
            "body_text": "This screen is not for your role",
            "images": [],
            "negative_rbac": {
                "denied_text_matched": True,
                "privileged_controls_found": [],
                "api_status": 403,
                "expect_api_status": [403, 404],
            },
        },
    }


def run_runner(repo: Path, manifest: dict, traces: dict | None = None, validate_only: bool = False) -> tuple[int, dict, str]:
    qa_dir = repo / ".qa"
    qa_dir.mkdir(parents=True, exist_ok=True)
    mpath = qa_dir / "qa-manifest.json"
    rpath = qa_dir / "qa-walk-report.json"
    mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    cmd = ["node", str(RUNNER_MJS), str(mpath), "--repo", str(repo), "--report", str(rpath)]
    if validate_only:
        cmd.append("--validate-only")
    elif traces is not None:
        tpath = qa_dir / "traces.json"
        tpath.write_text(json.dumps(traces, indent=2), encoding="utf-8")
        cmd.extend(["--replay-traces", str(tpath)])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    report = json.loads(rpath.read_text(encoding="utf-8")) if rpath.is_file() else {}
    return proc.returncode, report, proc.stdout + proc.stderr


class TestQaWalk(unittest.TestCase):
    def _make_repo(self) -> Path:
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        root = Path(td.name)
        init_git_repo(root)
        (root / "src").mkdir()
        (root / "src/app.js").write_text("export const v = 1;\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "src/app.js"], check=True)
        subprocess.run(["git", "-C", str(root), "commit", "-q", "-m", "init"], check=True)
        return root

    def test_01_clean_run_earns_grade_A(self):
        repo = self._make_repo()
        rc, rep, out = run_runner(repo, base_manifest(), clean_traces())
        self.assertEqual(rc, 0, out)
        self.assertEqual(rep["computed_grade"], "A")
        self.assertEqual(rep["summary"]["passed"], 3)
        self.assertEqual(rep["summary"]["failed"], 0)
        self.assertEqual(rep["summary"]["flaky"], 0)

    def test_02_defect1_negative_rbac_and_refusal_write_turn_red(self):
        repo = self._make_repo()
        # (a) Negative RBAC leak (API 200 + privileged button visible)
        tr = clean_traces()
        tr["03-rbac"]["negative_rbac"] = {
            "denied_text_matched": False,
            "privileged_controls_found": ["Grant role"],
            "api_status": 200,
            "expect_api_status": [403, 404],
        }
        rc, rep, _ = run_runner(repo, base_manifest(), tr)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "refusal_rbac" and d["severity"] == "P0" for d in rep["defects"]))

        # (b) Client refusal step leaks a POST write
        tr2 = clean_traces()
        tr2["02-refusal"]["responses"].append({"method": "POST", "path": "/v1/resolve", "status": 200})
        rc2, rep2, _ = run_runner(repo, base_manifest(), tr2)
        self.assertEqual(rc2, 1)
        self.assertEqual(rep2["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "refusal_rbac" and "unexpected write" in d["message"] for d in rep2["defects"]))

    def test_03_defect2_broken_runtime_image_and_reload_turn_red(self):
        repo = self._make_repo()
        # (a) pageerror + 500
        tr = clean_traces()
        tr["01-approve"]["page_errors"] = ["TypeError: cannot read properties of undefined"]
        tr["01-approve"]["responses"].append({"method": "GET", "path": "/v1/boom", "status": 500})
        rc, rep, _ = run_runner(repo, base_manifest(), tr)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "runtime_blank" and d["severity"] == "P0" for d in rep["defects"]))

        # (b) broken image naturalWidth == 0
        tr2 = clean_traces()
        tr2["01-approve"]["images"] = [{"src": "/selfie.jpg", "alt": "Today's selfie", "complete": True, "naturalWidth": 0}]
        rc2, rep2, _ = run_runner(repo, base_manifest(), tr2)
        self.assertEqual(rc2, 1)
        self.assertEqual(rep2["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "runtime_blank" and "broken image" in d["message"] for d in rep2["defects"]))

        # (c) reload non-persistence
        tr3 = clean_traces()
        tr3["01-approve"]["reload_obs"] = {"body_text": "Admins — Pending", "page_errors": []}
        rc3, rep3, _ = run_runner(repo, base_manifest(), tr3)
        self.assertEqual(rc3, 1)
        self.assertEqual(rep3["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "reload_persist" and d["severity"] == "P0" for d in rep3["defects"]))

    def test_04_defect3_forbidden_copy_turns_red(self):
        repo = self._make_repo()
        for bad_text in (
            "Admins — Approved (undefined)",
            "Contact [site supervisor's email] — Approved",
            "Enter Aadhaar number — Approved",
        ):
            tr = clean_traces()
            tr["01-approve"]["body_text"] = bad_text
            rc, rep, _ = run_runner(repo, base_manifest(), tr)
            self.assertEqual(rc, 1, bad_text)
            self.assertEqual(rep["computed_grade"], "C", bad_text)
            self.assertTrue(any(d["oracle"] == "forbidden_copy" and d["severity"] == "P0" for d in rep["defects"]), bad_text)

    def test_05_unallowlisted_browser_script_fails_then_allowlist_passes(self):
        repo = self._make_repo()
        rogue = repo / "tools/ad-hoc-walk.mjs"
        rogue.parent.mkdir(parents=True, exist_ok=True)
        rogue.write_text("import { chromium } from 'playwright-core';\nconsole.log(chromium);\n", encoding="utf-8")

        m = base_manifest()
        rc, rep, _ = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertEqual(rep["unallowlisted_scripts"], ["tools/ad-hoc-walk.mjs"])

        m["allowlisted_scripts"] = ["tools/ad-hoc-walk.mjs"]
        rc2, rep2, out2 = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(rep2["unallowlisted_scripts"], [])
        self.assertEqual(rep2["computed_grade"], "B")  # validate-only never earns A

    def test_06_p0_not_verified_and_missing_owner_block(self):
        repo = self._make_repo()
        m1 = base_manifest()
        m1["not_verified"].append({
            "id": "NV-P0",
            "category": "prod_only_infra",
            "severity": "P0",
            "owner": "owner",
            "reason": "Payment webhook unverified",
            "manual_check": "Run live webhook probe",
        })
        rc, rep, _ = run_runner(repo, m1, clean_traces())
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertEqual(rep["summary"]["p0_not_verified"], 1)

        m2 = base_manifest()
        m2["not_verified"] = [{
            "id": "NV-NO-OWNER",
            "category": "external_oauth",
            "severity": "P2",
            "owner": "",
            "reason": "Synthetic auth",
            "manual_check": "Login once",
        }]
        rc2, rep2, _ = run_runner(repo, m2, clean_traces())
        self.assertEqual(rc2, 1)
        self.assertEqual(rep2["computed_grade"], "C")
        self.assertTrue(any("missing required owner" in d["message"] for d in rep2["defects"]))

    def test_07_flaky_step_caps_below_A(self):
        repo = self._make_repo()
        tr = clean_traces()
        tr["01-approve"] = {
            "attempts": [
                {
                    "console_errors": [],
                    "page_errors": [],
                    "responses": [{"method": "POST", "path": "/v1/approve", "status": 503}],
                    "body_text": "Temporary failure",
                    "images": [],
                },
                clean_traces()["01-approve"],
            ]
        }
        rc, rep, _ = run_runner(repo, base_manifest(), tr)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["summary"]["flaky"], 1)
        self.assertEqual(rep["summary"]["failed"], 0)
        self.assertEqual(rep["computed_grade"], "B")

    def test_08_product_tree_hash_ignores_qa_and_launch_detects_product_edits(self):
        repo = self._make_repo()
        rc0, rep0, _ = run_runner(repo, base_manifest(), validate_only=True)
        self.assertEqual(rc0, 0)
        h0 = rep0["product_tree"]
        self.assertEqual(h0, py_product_tree_hash(repo))

        # Mutate .qa/, specs/*/.qa/, and launch/ — product_tree MUST stay identical
        (repo / ".qa/manuf-qa.json").write_text('{"grade":"A"}\n', encoding="utf-8")
        (repo / "specs/001/.qa").mkdir(parents=True, exist_ok=True)
        (repo / "specs/001/.qa/manuf-qa.json").write_text('{"grade":"A"}\n', encoding="utf-8")
        (repo / "launch").mkdir(exist_ok=True)
        (repo / "launch/PR-FAQ.md").write_text("# Launch PR/FAQ\n", encoding="utf-8")
        rc1, rep1, _ = run_runner(repo, base_manifest(), validate_only=True)
        self.assertEqual(rc1, 0)
        self.assertEqual(rep1["product_tree"], h0)

        # Uncommitted edit to product file MUST change product_tree
        (repo / "src/app.js").write_text("export const v = 2;\n", encoding="utf-8")
        rc2, rep2, _ = run_runner(repo, base_manifest(), validate_only=True)
        self.assertEqual(rc2, 0)
        h_edited = rep2["product_tree"]
        self.assertNotEqual(h_edited, h0)
        self.assertEqual(h_edited, py_product_tree_hash(repo))

        # Committing that edit keeps the exact same product_tree
        subprocess.run(["git", "-C", str(repo), "add", "src/app.js"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "v2"], check=True)
        rc3, rep3, _ = run_runner(repo, base_manifest(), validate_only=True)
        self.assertEqual(rc3, 0)
        self.assertEqual(rep3["product_tree"], h_edited)

    def test_09_rejects_control_flow_dsl_if_and_loop(self):
        repo = self._make_repo()
        m = base_manifest()
        m["steps"][0]["if"] = "role == 'owner'"
        rc, rep, _ = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "F")
        self.assertTrue(any("forbidden control-flow DSL" in d["message"] for d in rep["defects"]))

    def test_10_coverage_diff_catches_uncovered_route_role_and_must_not(self):
        repo = self._make_repo()
        (repo / "web/src/shell").mkdir(parents=True)
        (repo / "web/src/shell/routes.ts").write_text(
            "S('ADM-01', '/admins');\nS('ADM-99', '/secret-audit');\n", encoding="utf-8"
        )
        (repo / "walk").mkdir()
        (repo / "walk/map.json").write_text(json.dumps({
            "people": [{"id": "owner"}, {"id": "worker"}, {"id": "auditor"}],
            "must_not": [{"id": "MN-1"}, {"id": "MN-99"}],
        }), encoding="utf-8")
        m = base_manifest()
        m["meta"]["routes_file"] = "web/src/shell/routes.ts"
        m["meta"]["map_file"] = "walk/map.json"
        rc, rep, _ = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertEqual(rep["coverage"]["missing_routes"], ["/secret-audit"])
        self.assertEqual(rep["coverage"]["missing_roles"], ["auditor"])
        self.assertEqual(rep["coverage"]["missing_must_nots"], ["MN-99"])
        self.assertEqual(rep["summary"]["coverage_gaps"], 3)

    def test_11_qa_walk_init_scaffolds_valid_manifest_and_hooks(self):
        repo = self._make_repo()
        pack = repo / "specs/001-demo"
        (pack / "walk").mkdir(parents=True)
        (pack / "zen-flow/01-approve").mkdir(parents=True)
        (pack / "design").mkdir(parents=True)
        (repo / "web/src/shell").mkdir(parents=True)
        (repo / "web/src/shell/routes.ts").write_text("S('ADM-01', '/admins');\n", encoding="utf-8")
        (pack / "design/ADM-01-admins.html").write_text("<html></html>", encoding="utf-8")
        (pack / "walk/map.json").write_text(json.dumps({
            "product": "Demo",
            "people": [{"id": "owner", "name": "Owner"}, {"id": "worker", "name": "Worker"}],
            "screens": [{"id": "ADM-01", "name": "Admins", "device": "desk"}],
            "must_not": [{"id": "MN-1", "refused_at": ["ADM-01"], "screen_says": "Prohibited"}],
        }), encoding="utf-8")
        (pack / "zen-flow/01-approve/inventory.json").write_text(json.dumps({
            "job": "approve", "delight": "approved", "done": "saved",
            "scratch": [{"id": "s1", "name": "click approve", "kind": "click", "tag": "done"}],
        }), encoding="utf-8")

        proc = subprocess.run(
            ["python3", str(INIT_PY), str(pack)],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        mpath = pack / ".qa/qa-manifest.json"
        hpath = pack / ".qa/qa-hooks.mjs"
        self.assertTrue(mpath.is_file())
        self.assertTrue(hpath.is_file())

        val = subprocess.run(
            ["node", str(RUNNER_MJS), str(mpath), "--repo", str(repo), "--validate-only"],
            capture_output=True, text=True,
        )
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)

    def test_12_missing_hook_export_fails_validation(self):
        repo = self._make_repo()
        (repo / ".qa").mkdir(exist_ok=True)
        (repo / ".qa/qa-hooks.mjs").write_text("export async function login_owner() {}\n", encoding="utf-8")
        rc, rep, _ = run_runner(repo, base_manifest(), validate_only=True)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "F")
        self.assertTrue(any('hook "login_worker"' in d["message"] for d in rep["defects"]))

    def test_13_split_router_glob_screen_id_merge_and_param_vars(self):
        repo = self._make_repo()
        (repo / "web/src/routes").mkdir(parents=True)
        (repo / "web/src/router.tsx").write_text(
            '<Route path="/settings/upkeep/ticketing" element={<ProtectedScreen screenId="s_cpo_policy_admin"><A /></ProtectedScreen>} />\n'
            '<Route path="/stores/:storeId" element={<ProtectedScreen screenId="s_store"><B /></ProtectedScreen>} />\n',
            encoding="utf-8",
        )
        (repo / "web/src/routes/ch1.ts").write_text(
            "export const CH1 = [{ screenId: 's_ch1_intake', paths: ['/ch1/intake', '/ch1/summary'] }];\n",
            encoding="utf-8",
        )
        (repo / "walk").mkdir()
        (repo / "walk/map.json").write_text(json.dumps({
            "product": "SplitApp",
            "people": [{"id": "admin", "name": "Admin"}],
            "screens": [{"id": "s_cpo_policy_admin", "name": "Policy Admin", "device": "desk"}],
            "must_not": [],
        }), encoding="utf-8")

        proc = subprocess.run(
            [
                "python3", str(INIT_PY), str(repo),
                "--routes", "web/src/router.tsx",
                "--routes", "web/src/routes/**/*.ts",
                "--map", str(repo / "walk/map.json"),
                "--force",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        m = json.loads((repo / ".qa/qa-manifest.json").read_text(encoding="utf-8"))
        by_id = {s["id"]: s["route"] for s in m["screens"]}
        # Merged on screenId (no fallback /s-cpo-policy-admin duplicate)
        self.assertEqual(by_id["s_cpo_policy_admin"], "/settings/upkeep/ticketing")
        self.assertNotIn("/s-cpo-policy-admin", [s["route"] for s in m["screens"]])
        # Parameterized route converted to {{storeId}}
        self.assertEqual(by_id["s_store"], "/stores/{{storeId}}")
        # Split router manifest routes discovered
        routes_set = {s["route"] for s in m["screens"]}
        self.assertIn("/ch1/intake", routes_set)
        self.assertIn("/ch1/summary", routes_set)

        val = subprocess.run(
            ["node", str(RUNNER_MJS), str(repo / ".qa/qa-manifest.json"), "--repo", str(repo), "--validate-only"],
            capture_output=True, text=True,
        )
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        rep = json.loads((repo / ".qa/qa-walk-report.json").read_text(encoding="utf-8"))
        self.assertEqual(rep["summary"]["coverage_gaps"], 0)

    def test_14_playwright_config_ignored_and_allowlist_glob(self):
        repo = self._make_repo()
        (repo / "web/e2e/nested").mkdir(parents=True)
        (repo / "tools").mkdir()
        (repo / "web/playwright.config.ts").write_text("import { defineConfig } from '@playwright/test';\nexport default defineConfig({});\n", encoding="utf-8")
        (repo / "web/e2e/smoke.spec.ts").write_text("import { test } from '@playwright/test';\n", encoding="utf-8")
        (repo / "web/e2e/nested/cpo.spec.ts").write_text("import { test } from '@playwright/test';\n", encoding="utf-8")
        (repo / "tools/rogue.mjs").write_text("import { chromium } from 'playwright-core';\n", encoding="utf-8")

        m = base_manifest()
        m["allowlisted_scripts"] = ["web/e2e/**"]
        rc, rep, _ = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc, 1)
        # playwright.config.ts auto-ignored, web/e2e/** glob allowlisted, only rogue flagged
        self.assertEqual(rep["unallowlisted_scripts"], ["tools/rogue.mjs"])

        (repo / "tools/rogue.mjs").unlink()
        rc2, rep2, out2 = run_runner(repo, m, validate_only=True)
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(rep2["unallowlisted_scripts"], [])

    def test_15_identical_light_dark_png_hashes_fail_theme_parity(self):
        repo = self._make_repo()
        tr_bad = clean_traces()
        tr_bad["01-approve"]["theme_shot_hashes"] = {"light": "abc123", "dark": "abc123"}
        rc, rep, _ = run_runner(repo, base_manifest(), tr_bad)
        self.assertEqual(rc, 1)
        self.assertEqual(rep["computed_grade"], "C")
        self.assertTrue(any(d["oracle"] == "theme_parity" for d in rep["defects"]))

        tr_ok = clean_traces()
        tr_ok["01-approve"]["theme_shot_hashes"] = {"light": "abc123", "dark": "def456"}
        rc2, rep2, out2 = run_runner(repo, base_manifest(), tr_ok)
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(rep2["computed_grade"], "A")

    def test_16_overflow_sweep_disabled_blocks_A_plus_plus_plus(self):
        repo = self._make_repo()
        m_off = base_manifest()
        m_off["meta"]["env"] = "prod"
        m_off["overflow_sweep"] = {"enabled": False}
        rc, rep, out = run_runner(repo, m_off, clean_traces())
        self.assertEqual(rc, 0, out)
        self.assertEqual(rep["computed_grade"], "A")
        self.assertTrue(any("overflow_sweep disabled" in r for r in rep["grade_reasons"]))

        m_on = base_manifest()
        m_on["meta"]["env"] = "prod"
        m_on["overflow_sweep"] = {"enabled": True}
        rc2, rep2, out2 = run_runner(repo, m_on, clean_traces())
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(rep2["computed_grade"], "A+++")


if __name__ == "__main__":
    unittest.main(verbosity=2)
