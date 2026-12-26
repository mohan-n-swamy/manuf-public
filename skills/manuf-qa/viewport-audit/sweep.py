#!/usr/bin/env python3
"""Rendered width sweep (320-1920 px) for golden-rule U5 (mobile-first).

Adapted from jakubkrehel/skills viewport-audit (https://github.com/jakubkrehel/skills @2c72762), MIT.

Usage:
    sweep.py <base-url> <route> [route...] [--step 40] [--at 375,639,640] [--json] [--no-clipped]

Uses the system Playwright browser venv ($HOME/.local/share/browsers/venv/bin/python3)
automatically when available and the current interpreter lacks `playwright`.

Exit codes:
    0  clean (no horizontal overflow or clipped content at any swept width)
    1  overflow or clipped content found (prints width, selector, overflow px)
    2  usage or runtime error
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urljoin

DEFAULT_BROWSER_PY = Path.home() / ".local/share/browsers/venv/bin/python3"
HERE = Path(__file__).resolve().parent
MEASURE_JS = HERE / "measure.js"


def _ensure_playwright() -> None:
    try:
        import playwright.sync_api  # noqa: F401
        return
    except ImportError:
        if (
            DEFAULT_BROWSER_PY.is_file()
            and os.path.abspath(sys.executable) != os.path.abspath(str(DEFAULT_BROWSER_PY))
        ):
            os.execv(str(DEFAULT_BROWSER_PY), [str(DEFAULT_BROWSER_PY), __file__, *sys.argv[1:]])
        print("error: python playwright is not installed (checked default venv too)", file=sys.stderr)
        sys.exit(2)


def build_widths(step: int, extra: str) -> list[int]:
    if step <= 0:
        raise ValueError("--step must be > 0")
    grid = [320 + i * step for i in range((1920 - 320) // step + 1)]
    extras = [int(x) for x in extra.split(",") if x.strip()]
    return sorted(set([320, 375, 1920, *grid, *extras]))


def main() -> int:
    _ensure_playwright()
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser(description="Rendered viewport sweep (320-1920px)")
    ap.add_argument("base_url")
    ap.add_argument("routes", nargs="+")
    ap.add_argument("--step", type=int, default=40)
    ap.add_argument("--at", default="")
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--no-clipped", action="store_true", help="skip overflow-x:hidden/clip check")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--timeout-ms", type=int, default=20000)
    args = ap.parse_args()

    try:
        widths = build_widths(args.step, args.at)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    measure_src = MEASURE_JS.read_text(encoding="utf-8")
    report: dict[str, object] = {"base_url": args.base_url, "widths": widths, "routes": []}
    any_fail = False

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            ctx = browser.new_context(
                reduced_motion="reduce",
                viewport={"width": widths[0], "height": args.height},
            )
            ctx.add_init_script("Math.random = () => 0.5")
            ctx.add_init_script(measure_src)
            page = ctx.new_page()

            for route in args.routes:
                url = urljoin(args.base_url.rstrip("/") + "/", route.lstrip("/")) if not route.startswith("http") else route
                if route == "/":
                    url = args.base_url.rstrip("/") + "/"
                page.set_viewport_size({"width": widths[0], "height": args.height})
                page.goto(url, wait_until="networkidle", timeout=args.timeout_ms)
                page.evaluate("() => window.__viewportAudit.settle()")
                root_font = page.evaluate("() => getComputedStyle(document.documentElement).fontSize")

                route_findings: list[dict[str, object]] = []
                failing_widths: list[int] = []
                if not args.as_json:
                    print(f"{route} root font size {root_font}")

                for w in widths:
                    page.set_viewport_size({"width": w, "height": args.height})
                    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
                    res = page.evaluate(
                        "(checkClipped) => window.__viewportAudit.measure({ checkClipped })",
                        not args.no_clipped,
                    )
                    if not args.as_json:
                        for line in res["lines"]:
                            print(f"{route} {line}")
                    if res["failed"]:
                        any_fail = True
                        failing_widths.append(w)
                        if res["findings"]:
                            route_findings.extend(res["findings"])
                        elif res["scroll"] > 0:
                            route_findings.append({
                                "kind": "overflow",
                                "width": w,
                                "selector": "document.documentElement",
                                "overflowPx": res["scroll"],
                                "detail": f"document scrollWidth exceeds clientWidth by {res['scroll']}px",
                            })

                status = f"FAIL ({len(failing_widths)} width(s): {failing_widths[0]}..{failing_widths[-1]})" if failing_widths else "PASS (holds at every width)"
                if not args.as_json:
                    print(f"{route} {status}")
                report["routes"].append({  # type: ignore[union-attr]
                    "route": route,
                    "url": url,
                    "root_font_size": root_font,
                    "failed": bool(failing_widths),
                    "failing_widths": failing_widths,
                    "findings": route_findings,
                })
        finally:
            browser.close()

    if args.as_json:
        report["failed"] = any_fail
        print(json.dumps(report, indent=2))
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
