#!/usr/bin/env python3
"""Gate 1 deterministic checker for Director's Treatment markdown files.

Pure stdlib Python. Exits 0 on zero FAIL rows, 1 on any FAIL.
No default 90 s runtime cap — enforces story hooks, close hold, desktop+mobile
surface rules, readability floors, canonical logo SHA lock, and banned terms.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

KNOWN_CANONICAL_SHAS = {
    "manuf-mark.svg": "203b12cddd130826451f33978ffe4ead78bc344aee104d86e4096a486c1767ec",
}

PURGED_LOGO_PREFIXES: tuple[str, ...] = (
    "deadbeefcafebabe",  # synthetic test sentinel; pass project-specific prefixes via --purged-sha or custom config
)

BANNED_COPY_RE = re.compile(
    r"\b(unlock|seamless|supercharge|game[- ]changer|effortless|revolutionize|next[- ]level|24[- ]roles?)\b",
    re.IGNORECASE,
)
BANNED_VISUAL_REF_RE = re.compile(r"(legacy-mark|placeholder-logo)", re.IGNORECASE)
PO_DELAY_RE = re.compile(r"(po[- ]delay|19\.8\s*d)", re.IGNORECASE)
TIMECODE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*[–\-—to]+\s*(\d+(?:\.\d+)?)")
SHA64_RE = re.compile(r"\b([0-9a-f]{64})\b", re.IGNORECASE)


def parse_beats(md: str) -> list[dict[str, str]]:
    """Parse rows of the Shot-by-Shot Beat Sheet markdown table."""
    lines = md.splitlines()
    in_section = False
    headers: list[str] = []
    rows: list[dict[str, str]] = []
    for line in lines:
        s = line.strip()
        if s.startswith("## "):
            in_section = "beat sheet" in s.lower() or "shot-by-shot" in s.lower()
            headers = []
            continue
        if not in_section or not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not headers:
            headers = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-+:?", c.replace(" ", "")) for c in cells):
            continue
        if len(cells) < 4:
            continue
        row = {headers[i]: cells[i] if i < len(cells) else "" for i in range(len(headers))}
        rows.append(row)
    return rows


def cell_get(row: dict[str, str], *keys: str) -> str:
    for k in keys:
        for hk, hv in row.items():
            if k in hk:
                return hv
    return ""


def parse_timecode(tc: str) -> tuple[float, float] | None:
    m = TIMECODE_RE.search(tc.replace(",", ""))
    if not m:
        return None
    return float(m.group(1)), float(m.group(2))


def parse_first_num(val: str) -> float | None:
    m = re.search(r"(\d+(?:\.\d+)?)", val)
    return float(m.group(1)) if m else None


def word_count(text: str) -> int:
    cleaned = re.sub(r'[`*"“”\'.,:;!?()\[\]—–\-/|+]+', " ", text)
    words = [w for w in cleaned.split() if re.search(r"[A-Za-z0-9]", w)]
    return len(words)


def check_treatment(path: Path, expected_canonical_shas: list[str]) -> tuple[list[tuple[str, str, str]], int]:
    md = path.read_text(encoding="utf-8", errors="replace")
    lower = md.lower()
    results: list[tuple[str, str, str]] = []

    def add(cid: str, status: str, detail: str) -> None:
        results.append((cid, status, detail))

    # 1. Required sections
    required_sections = [
        ("Governing Concept", ("governing concept", "narrative arc")),
        ("Visual & Sonic Style Lock", ("visual & sonic style lock", "style lock")),
        ("Shot-by-Shot Beat Sheet", ("beat sheet", "shot-by-shot")),
        ("Logo Lock", ("logo lock",)),
        ("Banned List", ("banned list",)),
    ]
    missing = [name for name, keys in required_sections if not any(k in lower for k in keys)]
    add(
        "SECTIONS",
        "PASS" if not missing else "FAIL",
        "All required sections present" if not missing else f"Missing: {', '.join(missing)}",
    )

    # 2. Engine declared
    has_engine = bool(re.search(r"\*\*engine:\*\*\s*(hyperframes|remotion)", lower))
    add(
        "ENGINE",
        "PASS" if has_engine else "FAIL",
        "Engine declared (HyperFrames/Remotion)" if has_engine else "Missing **Engine:** declaration",
    )

    # 3. Runtime & beat sheet parsing (no default 90 s cap!)
    rt_match = re.search(r"\*\*planned runtime:\*\*\s*(\d+(?:\.\d+)?)\s*s", lower)
    planned_rt = float(rt_match.group(1)) if rt_match else None
    beats = parse_beats(md)
    if not beats:
        add("BEATS-TABLE", "FAIL", "No beat rows parsed under Shot-by-Shot Beat Sheet")
        return results, 1
    add("BEATS-TABLE", "PASS", f"Parsed {len(beats)} beat rows")

    parsed_tc: list[tuple[str, float, float, dict[str, str]]] = []
    tc_errors = []
    for idx, row in enumerate(beats, 1):
        bid = cell_get(row, "beat") or f"R{idx}"
        tc = parse_timecode(cell_get(row, "timecode"))
        if not tc:
            tc_errors.append(f"{bid}: bad timecode '{cell_get(row, 'timecode')}'")
            continue
        start, end = tc
        if end <= start:
            tc_errors.append(f"{bid}: end <= start ({start}-{end})")
            continue
        parsed_tc.append((bid, start, end, row))

    if tc_errors:
        add("TIMECODES", "FAIL", "; ".join(tc_errors))
    else:
        gaps = []
        for i in range(1, len(parsed_tc)):
            prev_id, _, prev_end, _ = parsed_tc[i - 1]
            cur_id, cur_start, _, _ = parsed_tc[i]
            if abs(cur_start - prev_end) > 0.15:
                gaps.append(f"{prev_id}({prev_end})->{cur_id}({cur_start})")
        total_end = parsed_tc[-1][2] if parsed_tc else 0.0
        if gaps:
            add("TIMECODES", "FAIL", f"Non-contiguous beats: {', '.join(gaps)}")
        elif planned_rt is not None and abs(total_end - planned_rt) > 0.6:
            add("TIMECODES", "FAIL", f"Last beat ends at {total_end:.1f}s != planned runtime {planned_rt:.1f}s")
        else:
            note = f"Contiguous 0.0–{total_end:.1f}s (no 90 s cap applied)"
            add("TIMECODES", "PASS", note)

    # 4. Hook inside 0–3 s
    hook_beats = [
        (bid, s, e, r)
        for bid, s, e, r in parsed_tc
        if ("hook" in cell_get(r, "purpose").lower() or s <= 0.5) and s <= 0.5
    ]
    if not hook_beats:
        add("HOOK-3S", "FAIL", "No hook beat starting <= 0.5 s")
    else:
        bid, s, e, r = hook_beats[0]
        visual = cell_get(r, "visual", "layout").lower()
        if "logo fade" in visual and len(visual.split()) < 8:
            add("HOOK-3S", "FAIL", f"{bid} looks like a slow logo fade opener")
        elif e <= 3.0 or "hook" in cell_get(r, "purpose").lower():
            add("HOOK-3S", "PASS", f"{bid} opens at {s:.1f}–{e:.1f}s ({cell_get(r, 'purpose')})")
        else:
            add("HOOK-3S", "FAIL", f"{bid} does not clearly land a hook inside 0–3 s")

    # 5. Payoff / Close beat
    if parsed_tc:
        bid, s, e, r = parsed_tc[-1]
        purp = cell_get(r, "purpose").lower()
        dur = e - s
        if ("close" in purp or "payoff" in purp or "end" in purp) and dur >= 4.0:
            add("CLOSE-PAYOFF", "PASS", f"{bid} ({s:.1f}–{e:.1f}s, {dur:.1f}s) holds close/payoff >= 4.0 s")
        else:
            add("CLOSE-PAYOFF", "FAIL", f"Final beat {bid} must be close/payoff >= 4.0 s (got purpose='{purp}', dur={dur:.1f}s)")

    # 6. Desktop AND mobile real-screen coverage + readability minimums
    mobile_exc = re.search(r"mobile exception:\s*(.+)", lower)
    has_mobile_exc = bool(mobile_exc and "<reason>" not in mobile_exc.group(1) and len(mobile_exc.group(1).strip()) > 3)
    desktop_shots = []
    mobile_shots = []
    read_fails = []
    read_warns = []
    hold_fails = []
    proof_text_only = []
    dense_cards = []
    po_hits = []

    for bid, s, e, r in parsed_tc:
        dur = e - s
        surface = cell_get(r, "surface").lower()
        screen = cell_get(r, "screen source", "source").lower()
        purp = cell_get(r, "purpose").lower()
        on_screen = cell_get(r, "on-screen", "text")
        vo = cell_get(r, "vo")
        has_real_screen = screen not in ("", "none", "n/a", "-") and "none (" not in screen

        is_desk = "desktop" in surface
        is_mob = "mobile" in surface
        if is_desk and has_real_screen:
            desktop_shots.append(bid)
        if is_mob and has_real_screen:
            mobile_shots.append(bid)

        # Readability checks when a real screen is shown
        rw = parse_first_num(cell_get(r, "render width", "width"))
        eff = parse_first_num(cell_get(r, "effective ui", "ui px"))
        if is_desk and has_real_screen:
            if rw is not None and rw < 1152:
                read_fails.append(f"{bid} desktop width {rw:.0f}px < 1152px")
            if eff is not None and eff < 12.0:
                read_fails.append(f"{bid} desktop UI text {eff:.1f}px < 12.0px")
        if is_mob and has_real_screen:
            if rw is not None and rw < 320:
                read_fails.append(f"{bid} mobile width {rw:.0f}px < 320px")
            elif rw is not None and rw < 360 and "pair" not in cell_get(r, "visual", "layout").lower() and "duo" not in cell_get(r, "visual", "layout").lower() and "trio" not in cell_get(r, "visual", "layout").lower():
                read_warns.append(f"{bid} single mobile width {rw:.0f}px < 360px preferred")
            if eff is not None and eff < 13.0:
                read_fails.append(f"{bid} mobile UI text {eff:.1f}px < 13.0px")
        if (is_desk or is_mob) and has_real_screen and rw is None and eff is None:
            read_warns.append(f"{bid} missing render width / effective UI px")

        # Hold minimums
        if has_real_screen and dur < 2.7:
            hold_fails.append(f"{bid} screen hold {dur:.1f}s < 2.7s")
        elif not has_real_screen and dur < 1.8:
            hold_fails.append(f"{bid} beat hold {dur:.1f}s < 1.8s")

        # Proof beats should show real pixels
        if "proof" in purp and not has_real_screen:
            proof_text_only.append(bid)

        # On-screen text density (ignore URL/lockup placeholders in end card)
        wc = word_count(on_screen)
        if wc > 14 and "close" not in purp:
            dense_cards.append(f"{bid}({wc}w)")

        # Banned terms inside VO/on-screen copy (not the banned-list doc section!)
        copy_blob = f"{vo} {on_screen}"
        m_ban = BANNED_COPY_RE.search(copy_blob)
        if m_ban:
            add("BANNED-COPY", "FAIL", f"{bid} contains banned phrase '{m_ban.group(0)}'")
        m_vis = BANNED_VISUAL_REF_RE.search(f"{screen} {cell_get(r, 'visual', 'layout')}")
        if m_vis:
            add("BANNED-VISUAL", "FAIL", f"{bid} references purged/banned visual '{m_vis.group(0)}'")
        if PO_DELAY_RE.search(copy_blob):
            po_hits.append(bid)

    add(
        "SURFACE-DESKTOP",
        "PASS" if desktop_shots else "FAIL",
        f"{len(desktop_shots)} beat(s): {', '.join(desktop_shots)}" if desktop_shots else "No real desktop screen shot planned",
    )
    if mobile_shots:
        add("SURFACE-MOBILE", "PASS", f"{len(mobile_shots)} beat(s): {', '.join(mobile_shots)}")
    elif has_mobile_exc:
        add("SURFACE-MOBILE", "WARN", f"Exception recorded: {mobile_exc.group(1).strip()}")
    else:
        add("SURFACE-MOBILE", "FAIL", "No real mobile screen shot planned (and no 'Mobile exception:' recorded)")

    if read_fails:
        add("READABILITY", "FAIL", "; ".join(read_fails))
    elif read_warns:
        add("READABILITY", "WARN", "; ".join(read_warns))
    else:
        add("READABILITY", "PASS", "All planned screen shots meet width and effective UI px minimums")

    add(
        "HOLD-MINS",
        "PASS" if not hold_fails else "FAIL",
        "All beats meet hold minimums" if not hold_fails else "; ".join(hold_fails),
    )
    add(
        "PROOF-PIXELS",
        "PASS" if not proof_text_only else "WARN",
        "All proof beats show real product screens" if not proof_text_only else f"Text-only proof beat(s): {', '.join(proof_text_only)}",
    )
    add(
        "TEXT-DENSITY",
        "PASS" if not dense_cards else "WARN",
        "On-screen copy <= 14 words per beat" if not dense_cards else f"Dense card(s) >14 words: {', '.join(dense_cards)}",
    )
    if po_hits:
        st = "PASS" if len(po_hits) == 1 else "WARN"
        add("PO-DELAY-TONE", st, f"PO-delay referenced in {len(po_hits)} beat(s): {', '.join(po_hits)} (keep <= 1 light beat)")

    # 7. Logo SHA-256 lock
    logo_sec_m = re.search(r"logo lock.*?(?=\n-\s*\*\*|\n##\s|\Z)", md, re.IGNORECASE | re.DOTALL)
    logo_sec = logo_sec_m.group(0) if logo_sec_m else md
    found_shas = [s.lower() for s in SHA64_RE.findall(logo_sec)]
    purged_hits = [s for s in found_shas if s[:16] in PURGED_LOGO_PREFIXES]
    if purged_hits:
        add("LOGO-SHA", "FAIL", f"Purged legacy logo SHA present: {', '.join(s[:12] for s in purged_hits)}")
    elif not found_shas:
        add("LOGO-SHA", "FAIL", "No 64-hex canonical logo SHA-256 found in Logo lock section")
    else:
        canon_set = set(KNOWN_CANONICAL_SHAS.values()) | {s.lower() for s in expected_canonical_shas}
        canon_hits = [s for s in found_shas if s in canon_set]
        other_shas = [s for s in found_shas if s not in canon_set]
        if expected_canonical_shas and not any(s.lower() in found_shas for s in expected_canonical_shas):
            add("LOGO-SHA", "FAIL", f"Required canonical SHA not present in Logo lock: {expected_canonical_shas[0][:12]}...")
        elif not canon_hits and expected_canonical_shas == []:
            # Unknown project logo: accept non-purged 64-hex SHA but mark WARN unless verified
            add("LOGO-SHA", "WARN", f"Logo SHA recorded ({found_shas[0][:12]}...), not in built-in table — pass --canonical-sha to pin")
        elif other_shas:
            # Derivative/outlined SVG flagged visibly
            add(
                "LOGO-SHA",
                "WARN",
                f"Canonical SHA locked ({canon_hits[0][:12]}...), derivative/extra SHA flagged: {', '.join(s[:12] for s in other_shas)}",
            )
        else:
            add("LOGO-SHA", "PASS", f"Canonical SHA(s) locked cleanly: {', '.join(s[:12] for s in canon_hits)}")

    fails = sum(1 for _, st, _ in results if st == "FAIL")
    return results, fails


def main() -> int:
    ap = argparse.ArgumentParser(description="Gate 1 Director's Treatment checker")
    ap.add_argument("treatment", type=Path, help="Path to DIRECTOR-TREATMENT.md")
    ap.add_argument("--canonical-sha", action="append", default=[], help="Expected canonical 64-hex SHA-256 (repeatable)")
    args = ap.parse_args()

    if not args.treatment.is_file():
        print(f"ERROR: file not found: {args.treatment}", file=sys.stderr)
        return 1

    results, fails = check_treatment(args.treatment, args.canonical_sha)
    warns = sum(1 for _, st, _ in results if st == "WARN")
    passes = sum(1 for _, st, _ in results if st == "PASS")

    print(f"# Gate 1 Treatment Check — {args.treatment.name}")
    print()
    print("| Check | Status | Detail |")
    print("|---|---|---|")
    for cid, status, detail in results:
        safe_detail = detail.replace("|", "\\|")
        print(f"| `{cid}` | **{status}** | {safe_detail} |")
    print()
    print(f"Summary: {passes} PASS, {warns} WARN, {fails} FAIL")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
