#!/usr/bin/env python3
"""Scaffold .qa/qa-manifest.json and stub .qa/qa-hooks.mjs from map.json, zen-flow/, design/, and routes.

Usage:
    qa-walk-init.py <repo-or-pack> [--map <map.json>] [--zen-flow <dir>] [--routes <file-or-glob> ...]
                    [--design <dir>] [--out <qa-dir>] [--base-url <url>] [--env local|staging|prod] [--force]
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

DEFAULT_FORBIDDEN_REGEX = [
    r"\b(undefined|NaN|lorem ipsum|sampleData|fakeUser|TODO)\b",
    r"\[object Object\]",
    r"\[[^\]]+'s (name|email|phone|contact)\]",
]

RE_FIELDOPS_ROUTE = re.compile(r"""S\(\s*['"]([A-Z]+-\d+)['"]\s*,\s*['"]([^'"]+)['"]""")
RE_JSX_ROUTE_SCREEN = re.compile(
    r"""<Route\b[^>]*\bpath\s*=\s*['"](/[^'"\s]*)['"][^>]*screenId\s*=\s*['"]([A-Za-z0-9_-]+)['"]""",
    re.S,
)
RE_MANIFEST_PATH = re.compile(
    r"""screenId\s*:\s*['"]([A-Za-z0-9_-]+)['"][^{}]{0,240}?\bpath\s*:\s*['"](/[^'"\s]*)['"]""",
    re.S,
)
RE_MANIFEST_PATHS = re.compile(
    r"""screenId\s*:\s*['"]([A-Za-z0-9_-]+)['"][^{}]{0,240}?\bpaths\s*:\s*\[([^\]]+)\]""",
    re.S,
)
RE_GENERIC_PATH = re.compile(r"""\bpath\s*[:=]\s*['"](/[^'"\s]*)['"]""")
RE_QUOTED_ROUTE = re.compile(r"""['"](/[^'"\s]*)['"]""")
RE_COLON_PARAM = re.compile(r""":([A-Za-z_][A-Za-z0-9_]*)""")


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40] or "step"


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _param_to_var(route: str) -> str:
    """Convert Express/React Router ':storeId' segments into '{{storeId}}' template placeholders."""
    return RE_COLON_PARAM.sub(r"{{\1}}", route)


def find_repo_root(start: Path) -> Path:
    cur = start.resolve()
    for p in (cur, *cur.parents):
        if (p / ".git").exists():
            return p
    return cur


def discover_route_files(target: Path, repo_root: Path) -> list[Path]:
    candidates = [
        repo_root / "web/src/shell/routes.ts",
        repo_root / "web/src/router.tsx",
        repo_root / "web/src/routes.ts",
        repo_root / "web/src/routes.tsx",
        repo_root / "src/shell/routes.ts",
        repo_root / "src/routes.ts",
        repo_root / "src/routes.tsx",
        repo_root / "apps/web/src/routes.tsx",
        target / "routes.ts",
    ]
    found = [c for c in candidates if c.is_file()]
    if found:
        return found[:1]
    return []


def expand_route_specs(specs: list[str], repo_root: Path) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    for spec in specs:
        if any(ch in spec for ch in ("*", "?", "[")):
            pat = spec if Path(spec).is_absolute() else str(repo_root / spec)
            matches = sorted(Path(p) for p in glob.glob(pat, recursive=True))
            for m in matches:
                if m.is_file() and m.resolve() not in seen:
                    seen.add(m.resolve())
                    files.append(m)
        else:
            p = Path(spec) if Path(spec).is_absolute() else (repo_root / spec)
            if p.is_dir():
                for child in sorted(p.rglob("*")):
                    if child.is_file() and child.suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs"}:
                        if child.resolve() not in seen:
                            seen.add(child.resolve())
                            files.append(child)
            elif p.is_file() and p.resolve() not in seen:
                seen.add(p.resolve())
                files.append(p)
    return files


def parse_routes_from_files(route_files: list[Path]) -> list[tuple[str, str]]:
    """Extract (screen_id, route) pairs supporting FieldApp S(), JSX screenId, route manifests, and generic path."""
    found: list[tuple[str, str]] = []
    seen_routes: set[str] = set()

    def add(sid: str, route: str) -> None:
        if not route or "*" in route or route in seen_routes:
            return
        seen_routes.add(route)
        found.append((sid, route))

    # First pass: explicit ID -> route mappings across all files
    for rf in route_files:
        text = rf.read_text(encoding="utf-8", errors="ignore")
        for m in RE_FIELDOPS_ROUTE.finditer(text):
            add(m.group(1), m.group(2))
        for m in RE_JSX_ROUTE_SCREEN.finditer(text):
            add(m.group(2), m.group(1))
        for m in RE_MANIFEST_PATH.finditer(text):
            add(m.group(1), m.group(2))
        for m in RE_MANIFEST_PATHS.finditer(text):
            sid = m.group(1)
            for pm in RE_QUOTED_ROUTE.finditer(m.group(2)):
                add(sid, pm.group(1))

    # Second pass: generic path="/..." or path: '/...' not already captured with a screenId
    idx = 1
    for rf in route_files:
        text = rf.read_text(encoding="utf-8", errors="ignore")
        for m in RE_GENERIC_PATH.finditer(text):
            route = m.group(1)
            if route not in seen_routes and "*" not in route:
                add(f"SCR-{idx:02d}", route)
                idx += 1

    return found


def load_map(map_path: Path | None) -> dict:
    if not map_path or not map_path.is_file():
        return {}
    return json.loads(map_path.read_text(encoding="utf-8"))


def load_zen_flows(zen_dir: Path | None) -> list[tuple[str, dict]]:
    if not zen_dir or not zen_dir.is_dir():
        return []
    flows: list[tuple[str, dict]] = []
    for inv in sorted(zen_dir.glob("*/inventory.json")):
        try:
            flows.append((inv.parent.name, json.loads(inv.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            continue
    return flows


def discover_mocks(design_dir: Path | None, repo_root: Path) -> dict[str, str]:
    if not design_dir or not design_dir.is_dir():
        return {}
    mocks: dict[str, str] = {}
    for html in sorted(design_dir.rglob("*.html")):
        m = re.match(r"([A-Z]+-\d+)", html.stem)
        if m:
            mocks[m.group(1)] = _rel(html, repo_root)
    return mocks


def build_manifest(
    target: Path,
    repo_root: Path,
    map_path: Path | None,
    zen_dir: Path | None,
    route_specs: list[str],
    route_files: list[Path],
    design_dir: Path | None,
    base_url: str,
    env: str,
) -> tuple[dict, list[str]]:
    mdata = load_map(map_path)
    zflows = load_zen_flows(zen_dir)
    route_pairs = parse_routes_from_files(route_files) if route_files else []
    mocks = discover_mocks(design_dir, repo_root)

    # Roles from map.json#people or fallback defaults
    people = mdata.get("people") or []
    roles: list[dict] = []
    hook_names: list[str] = ["bootEnv"]
    if people:
        for p in people:
            rid = str(p.get("id") or _slug(str(p.get("name", "user"))))
            hname = "login_" + re.sub(r"[^a-zA-Z0-9_]", "_", rid)
            hook_names.append(hname)
            roles.append({
                "id": rid,
                "label": str(p.get("name") or rid),
                "auth_hook": hname,
                "scope": str(p.get("context") or "default")[:120],
            })
    else:
        roles = [
            {"id": "admin", "label": "Admin", "auth_hook": "login_admin", "scope": "all"},
            {"id": "user", "label": "Standard User", "auth_hook": "login_user", "scope": "self"},
        ]
        hook_names.extend(["login_admin", "login_user"])

    primary_role = roles[0]["id"]
    secondary_role = roles[-1]["id"] if len(roles) > 1 else primary_role

    # Merge map.json#screens with router pairs by screen ID (supporting multiple routes per screenId)
    routes_by_id: dict[str, list[str]] = {}
    for sid, route in route_pairs:
        routes_by_id.setdefault(sid, []).append(route)

    screens: list[dict] = []
    seen_ids: set[str] = set()
    seen_routes: set[str] = set()

    for sc in mdata.get("screens") or []:
        sid = str(sc.get("id") or _slug(str(sc.get("name", "screen"))))
        matched = routes_by_id.get(sid) or []
        raw_route = matched[0] if matched else f"/{_slug(sid)}"
        route = _param_to_var(raw_route)
        dev = str(sc.get("device") or "both").lower()
        devices = ["mob"] if dev == "phone" else ["desk"] if dev == "desk" else ["mob", "desk"]
        entry = {
            "id": sid,
            "name": str(sc.get("name") or sid),
            "route": route,
            "devices": devices,
            "allowed_roles": [primary_role],
            "denied_roles": [secondary_role] if secondary_role != primary_role else [],
            "denied_expect": {"text_re": "not for your role|access denied|forbidden|sign in"},
            "states": ["empty", "loading", "populated", "error", "refusal"],
            "must_show": [],
            "must_not_show": [],
        }
        if sid in mocks:
            entry["mock_html"] = mocks[sid]
        screens.append(entry)
        seen_ids.add(sid)
        seen_routes.add(raw_route)
        seen_routes.add(route)

    for sid, raw_route in route_pairs:
        route = _param_to_var(raw_route)
        if raw_route in seen_routes or route in seen_routes:
            continue
        unique_id = sid if sid not in seen_ids else f"{sid}_{_slug(raw_route)}"
        entry = {
            "id": unique_id,
            "name": sid,
            "route": route,
            "devices": ["mob", "desk"],
            "allowed_roles": [primary_role],
            "denied_roles": [secondary_role] if secondary_role != primary_role else [],
            "denied_expect": {"text_re": "not for your role|access denied|forbidden|sign in"},
            "states": ["empty", "populated", "error"],
            "must_show": [],
            "must_not_show": [],
        }
        if sid in mocks:
            entry["mock_html"] = mocks[sid]
        screens.append(entry)
        seen_ids.add(unique_id)
        seen_routes.add(raw_route)
        seen_routes.add(route)

    if not screens:
        screens.append({
            "id": "HOME",
            "name": "Home",
            "route": "/",
            "devices": ["mob", "desk"],
            "allowed_roles": [primary_role],
            "denied_roles": [],
            "states": ["empty", "populated"],
            "must_show": [],
            "must_not_show": [],
        })

    # Steps: 1) real-login check, 2) zen-flow journeys, 3) must_not refusal steps
    steps: list[dict] = [
        {
            "id": "00-auth",
            "journey": "real-login",
            "seed_mode": "seeded",
            "role": primary_role,
            "screen": screens[0]["id"],
            "viewport": screens[0]["devices"][0],
            "state": "populated",
            "kind": "auth",
            "act": [{"op": "goto", "route": screens[0]["route"]}],
            "assert": {"text_re": [], "absent_re": []},
            "shot": {"slug": "real-login", "themes": ["light", "dark"], "full_page": False},
        }
    ]

    seq = 1
    for flow_name, inv in zflows:
        scratch = inv.get("scratch") or []
        steps.append({
            "id": f"{seq:02d}-zen-{_slug(flow_name)}",
            "journey": flow_name,
            "seed_mode": "seeded",
            "role": primary_role,
            "screen": screens[0]["id"],
            "viewport": screens[0]["devices"][0],
            "state": "populated",
            "kind": "action",
            "notes": f"Delight: {inv.get('delight', '')} | Done: {inv.get('done', '')} ({len(scratch)} scratch steps)",
            "act": [{"op": "goto", "route": screens[0]["route"]}],
            "assert": {"text_re": [], "absent_re": [], "reload_persist": {"text_re": [], "absent_re": []}},
            "shot": {"slug": _slug(flow_name), "themes": ["light", "dark"], "full_page": False},
        })
        seq += 1

    for mn in mdata.get("must_not") or []:
        mn_id = str(mn.get("id") or f"MN-{seq}")
        ref_places = mn.get("refused_at") or []
        screen_id = next((r for r in ref_places if r in seen_ids), screens[0]["id"])
        screen_route = next((s["route"] for s in screens if s["id"] == screen_id), screens[0]["route"])
        say = str(mn.get("screen_says") or "").strip()
        steps.append({
            "id": f"{seq:02d}-ref-{_slug(mn_id)}",
            "journey": "must-not-refusals",
            "seed_mode": "seeded",
            "role": primary_role,
            "screen": screen_id,
            "viewport": "desk",
            "state": "refusal",
            "kind": "refusal",
            "covers_must_not": [mn_id],
            "zero_writes": True,
            "expect_status": [400, 403, 409, 422],
            "act": [{"op": "goto", "route": screen_route}],
            "assert": {"text_re": [re.escape(say[:60])] if say else [], "absent_re": []},
            "shot": {"slug": f"refusal-{_slug(mn_id)}", "themes": ["light"], "full_page": False},
        })
        seq += 1

    meta: dict = {
        "app": str(mdata.get("product") or target.name),
        "base_url": base_url,
        "env": env,
        "seed_modes": ["blank", "seeded"],
        "hooks_file": ".qa/qa-hooks.mjs",
    }
    if map_path and map_path.is_file():
        meta["map_file"] = _rel(map_path, repo_root)
    if len(route_specs) == 1 and not any(ch in route_specs[0] for ch in ("*", "?", "[")) and len(route_files) == 1:
        meta["routes_file"] = _rel(route_files[0], repo_root)
    elif route_specs:
        meta["routes_files"] = [
            s if any(ch in s for ch in ("*", "?", "[")) else _rel(Path(s) if Path(s).is_absolute() else (repo_root / s), repo_root)
            for s in route_specs
        ]
    elif len(route_files) == 1:
        meta["routes_file"] = _rel(route_files[0], repo_root)

    manifest = {
        "schema_version": 1,
        "meta": meta,
        "viewports": [
            {"id": "mob", "width": 390, "height": 844},
            {"id": "desk", "width": 1440, "height": 900},
        ],
        "overflow_sweep": {"enabled": True, "step": 40, "min": 320, "max": 1920},
        "themes": {"modes": ["light", "dark"], "toggle_selector": "button[aria-label*='theme' i]", "attr": "data-theme"},
        "allowlisted_scripts": [],
        "coverage_waivers": {"routes": [], "roles": [], "must_nots": []},
        "global_oracles": {
            "forbidden_text_regex": list(DEFAULT_FORBIDDEN_REGEX),
            "check_images_loaded": True,
            "check_pwa_assets": [],
            "n_plus_one_bans": [],
            "server_log_path": "",
        },
        "roles": roles,
        "screens": screens,
        "steps": steps,
        "not_verified": [
            {
                "id": "NV-1",
                "category": "external_oauth",
                "severity": "P2",
                "owner": "owner",
                "reason": "Synthetic test sessions used; live IdP OAuth issuance not exercised in automated run",
                "manual_check": "Complete one real SSO sign-in on staging/prod post-deploy",
            }
        ],
    }
    return manifest, hook_names


def build_hooks_stub(hook_names: list[str]) -> str:
    lines = [
        "// Thin project hooks for qa-walk-runner.mjs (keep <= 150 LOC).",
        "// Export named async functions ONLY for env boot, auth minting, out-of-band triggers, and read-only DB assertions.",
        "",
    ]
    for name in dict.fromkeys(hook_names):
        if name == "bootEnv":
            lines.append(
                "export async function bootEnv({ seedMode, baseUrl }) {\n"
                "  // Optional: start/reset blank or seeded test DB/server before steps run.\n"
                "  return { baseUrl, vars: {} };\n"
                "}\n"
            )
        else:
            lines.append(
                f"export async function {name}({{ page, context, baseUrl, vars }}) {{\n"
                f"  // Mint or sign in session for {name.removeprefix('login_')}.\n"
                "  return { headers: {} };\n"
                "}\n"
            )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold .qa/qa-manifest.json and .qa/qa-hooks.mjs")
    ap.add_argument("target", help="Repo root or spec pack directory (e.g. specs/001-feature)")
    ap.add_argument("--map", dest="map_path", default="", help="Path to walk/map.json")
    ap.add_argument("--zen-flow", dest="zen_flow", default="", help="Path to zen-flow/ directory")
    ap.add_argument(
        "--routes",
        dest="routes_specs",
        action="append",
        default=[],
        help="Path, directory, or glob to app router file(s); repeatable (e.g. --routes web/src/router.tsx --routes 'web/src/routes/**/*.tsx')",
    )
    ap.add_argument("--design", dest="design_dir", default="", help="Path to design/ directory")
    ap.add_argument("--out", dest="out_dir", default="", help="Output .qa directory (default: <target>/.qa)")
    ap.add_argument("--base-url", default="http://127.0.0.1:3000")
    ap.add_argument("--env", choices=("local", "staging", "prod"), default="local")
    ap.add_argument("--force", action="store_true", help="Overwrite existing manifest/hooks")
    args = ap.parse_args()

    target = Path(args.target).resolve()
    if not target.is_dir():
        print(f"error: target directory not found: {target}", file=sys.stderr)
        return 2

    repo_root = find_repo_root(target)
    map_path = Path(args.map_path) if args.map_path else (target / "walk/map.json" if (target / "walk/map.json").is_file() else None)
    zen_dir = Path(args.zen_flow) if args.zen_flow else (
        target / "zen-flow" if (target / "zen-flow").is_dir() else (
            repo_root / "docs/zen-redesign/zen-flow" if (repo_root / "docs/zen-redesign/zen-flow").is_dir() else None
        )
    )
    if args.routes_specs:
        route_files = expand_route_specs(args.routes_specs, repo_root)
    else:
        route_files = discover_route_files(target, repo_root)
    design_dir = Path(args.design_dir) if args.design_dir else (target / "design" if (target / "design").is_dir() else None)

    out_dir = Path(args.out_dir).resolve() if args.out_dir else (target / ".qa")
    manifest_path = out_dir / "qa-manifest.json"
    hooks_path = out_dir / "qa-hooks.mjs"

    if not args.force and (manifest_path.exists() or hooks_path.exists()):
        print(f"error: {manifest_path} or {hooks_path} already exists (pass --force to overwrite)", file=sys.stderr)
        return 2

    manifest, hook_names = build_manifest(
        target=target,
        repo_root=repo_root,
        map_path=map_path,
        zen_dir=zen_dir,
        route_specs=args.routes_specs,
        route_files=route_files,
        design_dir=design_dir,
        base_url=args.base_url,
        env=args.env,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    hooks_path.write_text(build_hooks_stub(hook_names), encoding="utf-8")
    print(f"WROTE {manifest_path} ({len(manifest['roles'])} roles, {len(manifest['screens'])} screens, {len(manifest['steps'])} steps)")
    print(f"WROTE {hooks_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
