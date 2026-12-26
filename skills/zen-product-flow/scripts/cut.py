#!/usr/bin/env python3
"""Decide the zen product flow. The model tags. This script cuts.

Usage:
  python3 cut.py inventory.json --out zen-flow [--mode transactional|admin|nav] [--max-inputs 7] [--map walk/map.json]
  python3 cut.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

TAGS = {"delight", "done", "harm", "edge", "super-edge", "neither"}
KINDS = {"screen", "click", "field", "decision", "permission", "confirm", "wait", "branch"}
ARCH = {"", "object", "state", "handoff", "early-data", "role", "edge-type"}
SOFT = {"permission", "confirm", "wait"}
KEEP = {"delight", "done", "harm"}
MODES = {"transactional", "admin", "nav"}
CAP_BEFORE = 3
CAP_PLACES = 5
CAP_ADMIN_PLACES = 3
CAP_NAV_PLACES = 7
DEFAULT_MAX_INPUTS = 7


class Invalid(Exception):
    pass


def _must_not_index(map_data: dict) -> dict[str, dict]:
    raw = map_data.get("must_not")
    if not isinstance(raw, list):
        raise Invalid("map.json: must_not must be a list")
    idx: dict[str, dict] = {}
    for entry in raw:
        if isinstance(entry, dict) and str(entry.get("id") or "").strip():
            idx[str(entry["id"]).strip()] = entry
    return idx


def _step(raw: dict, where: str, must_not: dict[str, dict] | None = None) -> dict:
    need = ("id", "name", "kind", "tag", "harm", "before_delight", "place", "arch")
    missing = [k for k in need if k not in raw]
    if missing:
        raise Invalid(f"{where}: missing {', '.join(missing)}")
    tag = raw["tag"]
    kind = raw["kind"]
    arch = raw["arch"] or ""
    if tag not in TAGS:
        raise Invalid(f"{where} {raw['id']}: bad tag {tag}")
    if kind not in KINDS:
        raise Invalid(f"{where} {raw['id']}: bad kind {kind}")
    if arch not in ARCH:
        raise Invalid(f"{where} {raw['id']}: bad arch {arch}")
    harm = str(raw["harm"]).strip()
    harm_ref = str(raw.get("harm_ref") or "").strip()
    if harm and tag != "harm":
        raise Invalid(f"{where} {raw['id']}: harm text is only allowed when the tag is harm")
    if tag == "harm":
        kind_name, _, rest = harm.partition(":")
        if kind_name not in ("money", "health", "legal", "loss") or not rest.strip():
            raise Invalid(
                f"{where} {raw['id']}: harm must be money, health, legal, or loss, then a colon and the reason"
            )
        if must_not is not None:
            if not harm_ref:
                raise Invalid(f"{where} {raw['id']}: harm step requires harm_ref resolving to map.json must_not")
            entry = must_not.get(harm_ref)
            if not entry:
                raise Invalid(f"{where} {raw['id']}: harm_ref '{harm_ref}' not found in map.json must_not")
            rb = str(entry.get("ruled_by") or "").strip()
            if not rb or rb.lower().startswith("draft:"):
                raise Invalid(f"{where} {raw['id']}: must_not '{harm_ref}' lacks non-draft ruled_by")
    if not isinstance(raw["before_delight"], bool):
        raise Invalid(f"{where} {raw['id']}: before_delight must be true or false")
    return {
        "id": str(raw["id"]),
        "name": str(raw["name"]),
        "kind": kind,
        "tag": tag,
        "harm": harm,
        "harm_ref": harm_ref,
        "before_delight": raw["before_delight"],
        "place": str(raw["place"]),
        "arch": arch,
    }


def load(data: dict, mode: str = "transactional", map_data: dict | None = None) -> dict:
    if mode not in MODES:
        raise Invalid(f"bad mode {mode}")
    req_keys = ("job", "delight", "done") if mode == "transactional" else ("job", "done") if mode == "admin" else ("job",)
    for key in req_keys:
        if not str(data.get(key, "")).strip():
            raise Invalid(f"missing {key}")
    if "current" not in data:
        raise Invalid("missing current")
    must_not = _must_not_index(map_data) if map_data is not None else None
    current = [_step(s, "current", must_not) for s in data["current"]]
    scratch = [_step(s, "scratch", must_not) for s in data.get("scratch") or []]
    return {
        "job": str(data.get("job") or "").strip(),
        "delight": str(data.get("delight") or "").strip(),
        "done": str(data.get("done") or "").strip(),
        "current": current,
        "scratch": scratch,
        "has_scratch": bool(data.get("scratch")),
    }


def cut(steps: list[dict]) -> tuple[list[dict], list[dict]]:
    kept, gone = [], []
    for s in steps:
        reason = ""
        if s["tag"] in ("edge", "super-edge", "neither"):
            reason = s["tag"]
        elif s["kind"] in SOFT and not (s["tag"] == "harm" and s["harm"]):
            reason = s["kind"]
        elif s["tag"] not in KEEP:
            reason = s["tag"]
        if reason:
            gone.append({**s, "reason": reason})
        else:
            kept.append(s)
    return kept, gone


def measure(steps: list[dict]) -> dict:
    places = []
    before = []
    fields_by_place: dict[str, int] = {}
    for s in steps:
        if s["place"] not in places:
            places.append(s["place"])
        if s["before_delight"] and s["place"] not in before:
            before.append(s["place"])
        if s["kind"] == "field":
            fields_by_place[s["place"]] = fields_by_place.get(s["place"], 0) + 1
    harms = []
    for s in steps:
        if s["tag"] == "harm" and s["harm"] and s["harm"] not in harms:
            harms.append(s["harm"])
    return {
        "steps": len(steps),
        "places": len(places),
        "before_delight": len(before),
        "place_ids": places,
        "fields_by_place": fields_by_place,
        "harms": harms,
        "has_delight": any(s["tag"] == "delight" for s in steps),
        "has_done": any(s["tag"] == "done" for s in steps),
    }


def caps(m: dict, mode: str = "transactional", max_inputs: int = DEFAULT_MAX_INPUTS) -> list[str]:
    bad = []
    if mode == "transactional":
        if m["before_delight"] > CAP_BEFORE:
            bad.append(f"{m['before_delight']} places before delight (cap {CAP_BEFORE})")
        if m["places"] > CAP_PLACES:
            bad.append(f"{m['places']} places in the job (cap {CAP_PLACES})")
        if not m["has_delight"]:
            bad.append("no delight step kept")
        if not m["has_done"]:
            bad.append("no done step kept")
    elif mode == "admin":
        if m["places"] > CAP_ADMIN_PLACES:
            bad.append(f"{m['places']} places in admin flow (cap {CAP_ADMIN_PLACES})")
        if not m["has_done"]:
            bad.append("no done step kept")
    elif mode == "nav":
        if m["places"] > CAP_NAV_PLACES:
            bad.append(f"{m['places']} places in nav (cap {CAP_NAV_PLACES})")
        if m["steps"] == 0:
            bad.append("no nav step kept")
    if max_inputs > 0:
        for place, count in m["fields_by_place"].items():
            if count > max_inputs:
                bad.append(f"place '{place}' has {count} field inputs (cap {max_inputs})")
    return bad


def _arch_classes(steps: list[dict]) -> list[str]:
    out = []
    for s in steps:
        if s["arch"] and s["arch"] not in out:
            out.append(s["arch"])
    return out


def decide(doc: dict, mode: str = "transactional", max_inputs: int = DEFAULT_MAX_INPUTS) -> dict:
    kept_c, cut_c = cut(doc["current"])
    cur = measure(kept_c)
    cur_caps = caps(cur, mode=mode, max_inputs=max_inputs)
    if not doc["has_scratch"]:
        return {
            "verdict": "INCOMPLETE",
            "why": "No from-scratch model. Zoom out, then rerun.",
            "path": kept_c,
            "cuts": cut_c,
            "current": cur,
            "caps": cur_caps,
            "arch": _arch_classes(doc["current"]),
            "scratch": None,
        }
    kept_s, cut_s = cut(doc["scratch"])
    scr = measure(kept_s)
    scr_caps = caps(scr, mode=mode, max_inputs=max_inputs)
    cut_ids = {c["id"] for c in cut_c}
    forced = [
        s for s in doc["current"]
        if s["arch"]
        and s["tag"] not in ("edge", "super-edge")
        and (s["id"] in cut_ids or sum(k["place"] == s["place"] for k in kept_c) > sum(k["place"] == s["place"] for k in kept_s))
    ]
    classes = _arch_classes(forced)
    # A kept step with no arch must still be on the scratch path. Matching the
    # place is not enough: parking it on a place scratch already keeps hides it.
    plain = [s["place"] for s in kept_c if not s["arch"]]
    if any(plain.count(p) > sum(s["place"] == p for s in kept_s) for p in set(plain)):
        classes = []
    # Nor may a kept step slip past delight: unless the class already accounts
    # for it, its place must still come before delight on the scratch path.
    if mode == "transactional":
        early = {s["place"] for s in kept_s if s["before_delight"]}
        if any(s["before_delight"] and s["place"] not in early and s not in forced for s in kept_c):
            classes = []
    dropped = [h for h in cur["harms"] if h not in scr["harms"]]
    better = (
        scr["steps"] < cur["steps"]
        or scr["places"] < cur["places"]
        or scr["before_delight"] < cur["before_delight"]
    )
    worse = (
        scr["steps"] > cur["steps"]
        or scr["places"] > cur["places"]
        or scr["before_delight"] > cur["before_delight"]
    )
    current_ok = not cur_caps
    scratch_ok = not scr_caps
    if current_ok:
        if (
            mode in ("transactional", "admin")
            and scratch_ok
            and not dropped
            and not worse
            and not classes
            and scr["places"] < cur["places"]
        ):
            return {
                "verdict": "FOLD",
                "why": "The trimmed path fits caps, but the from-scratch model folds it into fewer places without dropping a harm or rewriting the domain model. Ship the folded path.",
                "path": kept_s,
                "cuts": cut_c,
                "current": cur,
                "scratch": scr,
                "caps": scr_caps,
                "arch": [],
                "arch_steps": [],
            }
        return {
            "verdict": "TRIM",
            "why": "The trimmed path reaches delight and done. No architectural change.",
            "path": kept_c,
            "cuts": cut_c,
            "current": cur,
            "scratch": scr,
            "caps": cur_caps,
            "arch": [],
            "arch_steps": [],
        }
    if dropped:
        return {
            "verdict": "BLOCKED",
            "why": "From-scratch model drops a named harm: " + "; ".join(dropped),
            "path": kept_c,
            "cuts": cut_c,
            "current": cur,
            "scratch": scr,
            "caps": cur_caps,
            "arch": classes[:1],
            "arch_steps": [s["name"] for s in forced if not classes or s["arch"] == classes[0]],
        }
    if len(classes) > 1:
        verdict, path, use_caps = "FAIL", kept_c, cur_caps
        why = "Trim still fails. The from-scratch model removes more than one class: " + ", ".join(classes) + ". Name the one cheapest class."
    elif len(classes) == 1 and scratch_ok and not worse:
        verdict, path, use_caps = "RESHAPE", kept_s, scr_caps
        why = f"Trim still fails. The smallest change that passes is class {classes[0]}. Every named harm stays."
    elif not classes:
        verdict, path, use_caps = "FAIL", kept_c, cur_caps
        why = "Trim still fails, and the shorter model names no class. Do not hack the tags. Name the one model class, or cut a real step."
    else:
        verdict, path, use_caps = "FAIL", kept_c, cur_caps or scr_caps
        why = "Neither model passes. Do not drop a named harm to clear a cap. Put the harm on the same place as the action, then rerun."
    if verdict == "FAIL" and (cur["harms"] or (scr and scr["harms"])) and "cap" in why:
        why = "A cap is blocking a named harm. Do not drop the harm. Put it on the same place as the action, then rerun."
    return {
        "verdict": verdict,
        "why": why,
        "path": path,
        "cuts": cut_c,
        "current": cur,
        "scratch": scr,
        "caps": use_caps,
        "arch": classes[:1],
        "arch_steps": [s["name"] for s in forced if classes and s["arch"] == classes[0]],
    }


def render(doc: dict, result: dict) -> str:
    lines = [
        f"# {doc['job']}",
        "",
        f"Delight: {doc['delight'] or 'n/a (admin/nav mode)'}",
        f"Done: {doc['done'] or 'n/a (nav mode)'}",
        "",
        f"Verdict: **{result['verdict']}**",
        "",
        result["why"],
        "",
        "## Path",
        "",
    ]
    for s in result["path"]:
        lines.append(f"- {s['place']} · {s['name']} · {s['tag']}")
    lines += ["", "## Cuts", ""]
    cuts = [c for c in result["cuts"] if c.get("reason") != "left-on-scratch"]
    if not cuts:
        lines.append("- none")
    for c in cuts:
        lines.append(f"- {c['name']} · {c['reason']}")
    cur = result["current"]
    lines += [
        "",
        "## Counts",
        "",
        f"- Current kept: {cur['steps']} steps, {cur['places']} places, {cur['before_delight']} before delight",
    ]
    if result.get("scratch"):
        scr = result["scratch"]
        lines.append(
            f"- Scratch kept: {scr['steps']} steps, {scr['places']} places, {scr['before_delight']} before delight"
        )
    if result["caps"]:
        lines += ["", "## Caps", ""]
        for c in result["caps"]:
            lines.append(f"- {c}")
    if result["verdict"] == "FOLD":
        scr_meta = result.get("scratch") or {}
        folded_from = " -> ".join(cur.get("place_ids") or [])
        folded_to = " -> ".join(scr_meta.get("place_ids") or [])
        lines += [
            "",
            "## Fold",
            "",
            f"Fold `{folded_from}` ({cur['places']} places) into `{folded_to}` ({scr_meta.get('places', 0)} places). No architectural rewrite; every named harm stays.",
        ]
    elif result["verdict"] == "RESHAPE":
        klass = result["arch"][0]
        names = ", ".join(result.get("arch_steps") or [])
        lines += [
            "",
            "## Architecture",
            "",
            f"One change. Remove class `{klass}`. Steps it removes: {names}.",
            "Draw the path above on that model. Do not keep the old objects beside it.",
        ]
    elif result["arch"] and result["verdict"] == "TRIM":
        lines += [
            "",
            "## Architecture",
            "",
            "No change. The shorter path does not need a new model.",
        ]
    return "\n".join(lines) + "\n"


def run(
    data: dict,
    out: Path | None,
    mode: str = "transactional",
    max_inputs: int = DEFAULT_MAX_INPUTS,
    map_data: dict | None = None,
) -> int:
    doc = load(data, mode=mode, map_data=map_data)
    result = decide(doc, mode=mode, max_inputs=max_inputs)
    text = render(doc, result)
    payload = {
        "verdict": result["verdict"],
        "why": result["why"],
        "caps": result["caps"],
        "arch": result["arch"],
        "path": result["path"],
        "cuts": [c for c in result["cuts"] if c.get("reason") != "left-on-scratch"],
    }
    if out:
        out.mkdir(parents=True, exist_ok=True)
        (out / "report.md").write_text(text)
        (out / "report.json").write_text(json.dumps(payload, indent=2) + "\n")
    sys.stdout.write(text)
    if result["verdict"] in ("FAIL", "INCOMPLETE", "BLOCKED"):
        return 1
    return 0


FIXTURE = {
    "job": "book a test",
    "delight": "sees a slot held",
    "done": "booking is confirmed",
    "current": [
        {"id": "1", "name": "splash tour", "kind": "screen", "tag": "neither", "harm": "", "before_delight": True, "place": "welcome", "arch": ""},
        {"id": "2", "name": "create account", "kind": "screen", "tag": "done", "harm": "", "before_delight": True, "place": "account", "arch": "object"},
        {"id": "3", "name": "date of birth", "kind": "field", "tag": "edge", "harm": "", "before_delight": True, "place": "profile", "arch": ""},
        {"id": "4", "name": "abroad and a minor", "kind": "branch", "tag": "super-edge", "harm": "", "before_delight": True, "place": "edge", "arch": "edge-type"},
        {"id": "5", "name": "pick test", "kind": "screen", "tag": "delight", "harm": "", "before_delight": True, "place": "pick", "arch": ""},
        {"id": "6", "name": "pick slot", "kind": "screen", "tag": "delight", "harm": "", "before_delight": True, "place": "slot", "arch": ""},
        {"id": "7", "name": "confirm dialog", "kind": "confirm", "tag": "neither", "harm": "", "before_delight": False, "place": "pay", "arch": ""},
        {"id": "8", "name": "pay", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "pay", "arch": ""},
        {"id": "9", "name": "charge check", "kind": "screen", "tag": "harm", "harm": "money: charge the card", "before_delight": False, "place": "pay", "arch": ""},
    ],
    "scratch": [
        {"id": "a", "name": "pick test", "kind": "screen", "tag": "delight", "harm": "", "before_delight": True, "place": "pick", "arch": ""},
        {"id": "b", "name": "pick slot", "kind": "screen", "tag": "delight", "harm": "", "before_delight": True, "place": "slot", "arch": ""},
        {"id": "c", "name": "pay", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "pay", "arch": ""},
        {"id": "d", "name": "charge check", "kind": "field", "tag": "harm", "harm": "money: charge the card", "before_delight": False, "place": "pay", "arch": ""},
    ],
}


def _over_cap() -> dict:
    """Same job, with two extra object screens so trim no longer fits."""
    doc = json.loads(json.dumps(FIXTURE))
    doc["current"][1:1] = [
        {"id": "2b", "name": "profile", "kind": "screen", "tag": "done", "harm": "", "before_delight": True, "place": "profile-screen", "arch": "object"},
        {"id": "2c", "name": "workspace", "kind": "screen", "tag": "done", "harm": "", "before_delight": True, "place": "workspace", "arch": "object"},
    ]
    return doc


def self_test() -> int:
    result = decide(load(FIXTURE))
    assert result["verdict"] == "TRIM", result["verdict"]
    reasons = {c["reason"] for c in result["cuts"]}
    assert "super-edge" in reasons and "edge" in reasons and "neither" in reasons
    reshaped = decide(load(_over_cap()))
    assert reshaped["verdict"] == "RESHAPE", reshaped["verdict"]
    assert reshaped["arch"] == ["object"]
    assert "create account" in reshaped["arch_steps"]
    hid = _over_cap()
    hid["current"][2]["arch"] = ""  # workspace stays kept, and scratch has no such place
    assert decide(load(hid))["verdict"] == "FAIL"
    moved = _over_cap()
    moved["current"][2].update(arch="", place="pay")  # parked on a place scratch keeps
    assert decide(load(moved))["verdict"] == "FAIL"
    parked = _over_cap()
    parked["current"][2].update(arch="state", place="pay")  # second class hidden on a kept place
    assert decide(load(parked))["verdict"] == "FAIL"
    for klass in ("", "state"):  # kept step moved after delight on its own place: plain, then a second class
        late = _over_cap()
        for i in (1, 2):
            late["current"][i]["arch"] = klass
            late["scratch"].append({**late["current"][i], "id": f"late{i}", "before_delight": False})
        assert decide(load(late))["verdict"] == "FAIL", klass
    bad = _over_cap()
    bad["scratch"] = [s for s in bad["scratch"] if s["tag"] != "harm"]
    assert decide(load(bad))["verdict"] == "BLOCKED"
    bare = dict(FIXTURE)
    bare.pop("scratch")
    assert decide(load(bare))["verdict"] == "INCOMPLETE"
    try:
        load({**FIXTURE, "current": [{**FIXTURE["current"][8], "harm": "x"}]})
        raise SystemExit("harm 'x' was accepted")
    except Invalid:
        pass
    two = _over_cap()
    two["current"].append({
        "id": "10", "name": "second class", "kind": "screen", "tag": "done",
        "harm": "", "before_delight": False, "place": "extra", "arch": "state",
    })
    assert decide(load(two))["verdict"] == "FAIL"
    no_arch = _over_cap()
    for step in no_arch["current"]:
        step["arch"] = ""
    assert decide(load(no_arch))["verdict"] == "FAIL"
    retagged = json.loads(json.dumps(FIXTURE))
    retagged["current"][1]["tag"] = "neither"
    assert decide(load(retagged))["verdict"] == "TRIM"
    try:
        load({**FIXTURE, "current": [{**FIXTURE["current"][3], "harm": "legal: x"}]})
        raise SystemExit("harm text on a non-harm tag was accepted")
    except Invalid:
        pass
    # 1. 42-field single-place exploit FAILS (does not pass TRIM or RESHAPE)
    stuffed = {
        "job": "mega form",
        "delight": "sees confirmation",
        "done": "saved",
        "current": (
            [{"id": "s1", "name": "form", "kind": "screen", "tag": "delight", "harm": "", "before_delight": True, "place": "one", "arch": ""}]
            + [{"id": f"f{i}", "name": f"field {i}", "kind": "field", "tag": "done", "harm": "", "before_delight": False, "place": "one", "arch": ""} for i in range(42)]
            + [{"id": "s2", "name": "save", "kind": "click", "tag": "done", "harm": "", "before_delight": False, "place": "one", "arch": ""}]
        ),
    }
    stuffed["scratch"] = json.loads(json.dumps(stuffed["current"]))
    stuffed_res = decide(load(stuffed))
    assert stuffed_res["verdict"] == "FAIL", stuffed_res
    assert any("42 field inputs (cap 7)" in c for c in stuffed_res["caps"]), stuffed_res["caps"]
    # 2. --map requires every harm step to carry harm_ref -> must_not with non-draft ruled_by
    sample_map = {"must_not": [{"id": "N1", "text": "charge without check", "ruled_by": "R-3"},
                               {"id": "N2", "text": "draft rule", "ruled_by": "draft:D1"}]}
    backed = json.loads(json.dumps(FIXTURE))
    backed["current"][8]["harm_ref"] = "N1"
    backed["scratch"][3]["harm_ref"] = "N1"
    assert decide(load(backed, map_data=sample_map))["verdict"] == "TRIM"
    for bad_ref in ("", "N999", "N2"):
        unbacked = json.loads(json.dumps(backed))
        unbacked["current"][8]["harm_ref"] = bad_ref
        try:
            load(unbacked, map_data=sample_map)
            raise SystemExit(f"unbacked harm_ref '{bad_ref}' was accepted with --map")
        except Invalid:
            pass
    # 3. --mode admin waives fake delight, enforces <=3 places
    admin_ok = {
        "job": "configure approval limits",
        "done": "limits saved",
        "current": [
            {"id": "a1", "name": "open master hub", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "hub", "arch": ""},
            {"id": "a2", "name": "edit rate", "kind": "field", "tag": "done", "harm": "", "before_delight": False, "place": "drawer", "arch": ""},
            {"id": "a3", "name": "save", "kind": "click", "tag": "done", "harm": "", "before_delight": False, "place": "drawer", "arch": ""},
        ],
        "scratch": [
            {"id": "s1", "name": "open hub", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "hub", "arch": ""},
            {"id": "s2", "name": "edit & save", "kind": "click", "tag": "done", "harm": "", "before_delight": False, "place": "drawer", "arch": ""},
        ],
    }
    assert decide(load(admin_ok, mode="admin"), mode="admin")["verdict"] == "TRIM"
    admin_4 = json.loads(json.dumps(admin_ok))
    admin_4["current"].extend([
        {"id": "a4", "name": "p3", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "p3", "arch": ""},
        {"id": "a5", "name": "p4", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "p4", "arch": ""},
    ])
    assert decide(load(admin_4, mode="admin"), mode="admin")["verdict"] == "FAIL"
    # 4. --mode nav caps places <=7 (7 passes, 8 fails)
    nav_7 = {
        "job": "primary sidebar",
        "current": [{"id": f"n{i}", "name": f"nav {i}", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": f"p{i}", "arch": ""} for i in range(7)],
        "scratch": [{"id": f"s{i}", "name": f"nav {i}", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": f"p{i}", "arch": ""} for i in range(6)],
    }
    assert decide(load(nav_7, mode="nav"), mode="nav")["verdict"] == "TRIM"
    nav_8 = json.loads(json.dumps(nav_7))
    nav_8["current"].append({"id": "n7", "name": "nav 7", "kind": "screen", "tag": "done", "harm": "", "before_delight": False, "place": "p7", "arch": ""})
    nav_8_res = decide(load(nav_8, mode="nav"), mode="nav")
    assert nav_8_res["verdict"] == "FAIL"
    assert any("8 places in nav (cap 7)" in c for c in nav_8_res["caps"]), nav_8_res["caps"]
    # 5. FOLD verdict: current fits caps (<=3/<=5) yet valid scratch folds into strictly fewer places (e.g. 2->1)
    fold_doc = {
        "job": "assign an available laptop to an employee",
        "delight": "sees employee name on laptop at 0120 Assigned",
        "done": "issue movement and audit event saved",
        "current": [
            {"id": "c1", "name": "open People tab", "kind": "screen", "tag": "neither", "harm": "", "before_delight": True, "place": "people", "arch": "handoff"},
            {"id": "c2", "name": "click Assign link", "kind": "click", "tag": "neither", "harm": "", "before_delight": True, "place": "inventory", "arch": "handoff"},
            {"id": "c3", "name": "filter available laptops", "kind": "click", "tag": "delight", "harm": "", "before_delight": True, "place": "inventory", "arch": ""},
            {"id": "c4", "name": "open asset drawer", "kind": "click", "tag": "delight", "harm": "", "before_delight": True, "place": "asset_drawer", "arch": ""},
            {"id": "c5", "name": "check active employee and wipe gate", "kind": "decision", "tag": "harm", "harm": "loss: avoid issuing un-wiped or exited device", "harm_ref": "N1", "before_delight": True, "place": "asset_drawer", "arch": ""},
            {"id": "c6", "name": "click Assign", "kind": "click", "tag": "done", "harm": "", "before_delight": False, "place": "asset_drawer", "arch": ""},
        ],
        "scratch": [
            {"id": "s1", "name": "pick available laptop inside drawer", "kind": "click", "tag": "delight", "harm": "", "before_delight": True, "place": "asset_drawer", "arch": ""},
            {"id": "s2", "name": "check active employee and wipe gate", "kind": "decision", "tag": "harm", "harm": "loss: avoid issuing un-wiped or exited device", "harm_ref": "N1", "before_delight": True, "place": "asset_drawer", "arch": ""},
            {"id": "s3", "name": "click Assign", "kind": "click", "tag": "done", "harm": "", "before_delight": False, "place": "asset_drawer", "arch": ""},
        ],
    }
    fold_res = decide(load(fold_doc, map_data=sample_map))
    assert fold_res["verdict"] == "FOLD", fold_res
    assert fold_res["current"]["places"] == 2 and fold_res["scratch"]["places"] == 1
    assert {s["place"] for s in fold_res["path"]} == {"asset_drawer"}
    assert len(fold_res["cuts"]) == 2
    assert any(s["tag"] == "harm" for s in fold_res["path"])
    # Scratch dropping a harm cannot trigger FOLD; falls back to TRIM on current
    fold_drop = json.loads(json.dumps(fold_doc))
    fold_drop["scratch"] = [s for s in fold_drop["scratch"] if s["tag"] != "harm"]
    assert decide(load(fold_drop, map_data=sample_map))["verdict"] == "TRIM"
    print("self-test ok")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Cut a customer path to delight and done.")
    p.add_argument("inventory", nargs="?")
    p.add_argument("--out")
    p.add_argument("--mode", choices=sorted(MODES), default="transactional")
    p.add_argument("--max-inputs", type=int, default=DEFAULT_MAX_INPUTS)
    p.add_argument("--map", dest="map_path")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.inventory:
        p.error("inventory.json is required")
    data = json.loads(Path(args.inventory).read_text())
    map_data = json.loads(Path(args.map_path).read_text()) if args.map_path else None
    out = Path(args.out) if args.out else None
    return run(data, out, mode=args.mode, max_inputs=args.max_inputs, map_data=map_data)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Invalid as exc:
        print(f"invalid: {exc}", file=sys.stderr)
        sys.exit(2)
