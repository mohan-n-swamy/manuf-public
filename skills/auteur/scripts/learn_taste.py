#!/usr/bin/env python3
"""Approval-gated taste learning loop for auteur.

Adapted from emilkowalski/skills learn-taste (https://github.com/emilkowalski/skills @82d613b), MIT.

Turns Owner's explicit UI corrections into proposed design rules or deterministic
lint checks. Nothing is written into any design surface without recorded approval
attributed to Owner (`--approved-by Owner`).

History is append-only (E5): the candidate store is a JSONL event log and each
candidate's current state is derived by folding events for its id.

Usage:
  learn_taste.py propose --source Owner --quote "..." --rule "..." --why "..."
                         [--why-inferred] [--target rule|lint] [--file DESIGN.md]
                         [--section Surfaces] [--lint-id NAME --lint-pattern REGEX --lint-sev HIGH]
                         [--date YYYY-MM-DD] [--store PATH]
  learn_taste.py list [--status proposed|approved|applied|rejected|pruned] [--store PATH]
  learn_taste.py approve <id> --approved-by Owner [--note "..."] [--store PATH]
  learn_taste.py apply <id> --surface-dir DIR [--approve --approved-by Owner] [--store PATH]
  learn_taste.py reject <id> [--reason "..."] [--store PATH]
  learn_taste.py prune [--max-age-days 90] [--dry-run] [--store PATH]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_STORE = Path.home() / ".local/state/auteur/taste-candidates.jsonl"
ALLOWED_APPROVER = "owner"
ALLOWED_SEVS = ("CRIT", "HIGH", "MED", "LOW")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def today_iso() -> str:
    return dt.date.today().isoformat()


def sha256_file(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_Owner(name: str | None) -> bool:
    return (name or "").strip().lower() == ALLOWED_APPROVER


def load_events(store: Path) -> list[dict[str, object]]:
    if not store.is_file():
        return []
    out: list[dict[str, object]] = []
    for line in store.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        out.append(json.loads(line))
    return out


def append_event(store: Path, event: dict[str, object]) -> None:
    store.parent.mkdir(parents=True, exist_ok=True)
    with store.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")


def fold_candidates(events: list[dict[str, object]]) -> dict[str, dict[str, object]]:
    state: dict[str, dict[str, object]] = {}
    for ev in events:
        cid = str(ev.get("id", ""))
        if not cid:
            continue
        kind = ev.get("event")
        if kind == "proposed":
            rec = dict(ev)
            rec["status"] = "proposed"
            rec["approved_by"] = None
            rec["approved_at"] = None
            rec["applied_to"] = None
            state[cid] = rec
        elif cid in state:
            if kind == "approved":
                state[cid]["status"] = "approved"
                state[cid]["approved_by"] = ev.get("approved_by")
                state[cid]["approved_at"] = ev.get("at")
            elif kind == "applied":
                state[cid]["status"] = "applied"
                state[cid]["applied_to"] = ev.get("target")
                state[cid]["applied_at"] = ev.get("at")
            elif kind == "rejected":
                state[cid]["status"] = "rejected"
                state[cid]["rejected_reason"] = ev.get("reason", "")
                state[cid]["rejected_at"] = ev.get("at")
            elif kind == "pruned":
                state[cid]["status"] = "pruned"
                state[cid]["pruned_reason"] = ev.get("reason", "")
                state[cid]["pruned_at"] = ev.get("at")
    return state


def make_id(date_str: str, source: str, quote: str, rule: str) -> str:
    digest = hashlib.sha256(f"{source}|{quote}|{rule}".encode("utf-8")).hexdigest()[:6]
    return f"LT-{date_str.replace('-', '')}-{digest}"


def _format_rule_block(cand: dict[str, object]) -> str:
    cid = cand["id"]
    rule = str(cand["rule"]).strip()
    why = str(cand["why"]).strip()
    if cand.get("why_inferred"):
        why = f"*inferred:* {why}"
    quote = str(cand["quote"]).replace("\n", " ").strip()
    date_str = str(cand["date"])
    return (
        f"- **{rule}**\n"
        f"  Why: {why}\n"
        f"  <!-- {cid} {date_str}: \"{quote}\" -->\n"
    )


def _insert_into_markdown(target: Path, section: str, block: str, cid: str) -> None:
    if target.is_file():
        text = target.read_text(encoding="utf-8")
    else:
        text = "# DESIGN\n"
    if f"<!-- {cid} " in text:
        return  # idempotent
    heading_re = re.compile(rf"^##\s+{re.escape(section)}\s*$", re.M)
    m = heading_re.search(text)
    if m:
        next_h = re.search(r"^##\s+", text[m.end():], re.M)
        insert_pos = m.end() + next_h.start() if next_h else len(text)
        prefix = text[:insert_pos].rstrip("\n") + "\n\n"
        suffix = text[insert_pos:].lstrip("\n")
        new_text = prefix + block + ("\n" + suffix if suffix else "")
    else:
        new_text = text.rstrip("\n") + f"\n\n## {section}\n\n{block}"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(new_text, encoding="utf-8")


def _append_lint_rule(target: Path, cand: dict[str, object]) -> None:
    cid = str(cand["id"])
    lint_id = str(cand["lint_id"]).strip()
    sev = str(cand["lint_sev"]).upper()
    pattern = str(cand["lint_pattern"]).replace("\t", " ")
    quote = str(cand["quote"]).replace("\t", " ").replace("\n", " ").strip()
    date_str = str(cand["date"])
    # Validate regex before writing
    re.compile(pattern)
    if target.is_file():
        existing = target.read_text(encoding="utf-8")
        if f"\t{cid}" in existing or existing.startswith(f"{lint_id}\t"):
            return
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        existing = "# id\tsev\tpattern\tquote\tdate\tcandidate_id\n"
    row = f"{lint_id}\t{sev}\t{pattern}\t{quote}\t{date_str}\t{cid}\n"
    target.write_text(existing.rstrip("\n") + "\n" + row, encoding="utf-8")


def cmd_propose(args: argparse.Namespace) -> int:
    if not is_Owner(args.source):
        print(
            f"refused: only Owner's explicit corrections can be promoted (got source={args.source!r})",
            file=sys.stderr,
        )
        return 1
    if not args.quote.strip():
        print("refused: --quote must contain Owner's exact words", file=sys.stderr)
        return 1
    if not args.rule.strip():
        print("refused: --rule must not be empty", file=sys.stderr)
        return 1

    kind = args.target
    if args.lint_pattern:
        kind = "lint"
        try:
            re.compile(args.lint_pattern)
        except re.error as e:
            print(f"refused: invalid --lint-pattern regex: {e}", file=sys.stderr)
            return 1
        if not args.lint_id:
            print("refused: --lint-id is required when --lint-pattern is set", file=sys.stderr)
            return 1
    elif kind == "lint":
        print("refused: --target lint requires --lint-id and --lint-pattern", file=sys.stderr)
        return 1

    date_str = args.date or today_iso()
    try:
        dt.date.fromisoformat(date_str)
    except ValueError:
        print(f"refused: invalid --date {date_str!r} (expected YYYY-MM-DD)", file=sys.stderr)
        return 1

    cid = make_id(date_str, "Owner", args.quote, args.rule)
    store = Path(args.store)
    existing = fold_candidates(load_events(store))
    if cid in existing:
        print(f"duplicate: candidate {cid} already exists (status={existing[cid]['status']})")
        return 0

    target_file = args.file or ("learned-lint-rules.tsv" if kind == "lint" else "DESIGN.md")
    event = {
        "event": "proposed",
        "id": cid,
        "at": utc_now(),
        "date": date_str,
        "source": "Owner",
        "quote": args.quote.strip(),
        "rule": args.rule.strip(),
        "why": args.why.strip(),
        "why_inferred": bool(args.why_inferred),
        "kind": kind,
        "target_file": target_file,
        "section": args.section,
        "lint_id": args.lint_id or "",
        "lint_pattern": args.lint_pattern or "",
        "lint_sev": (args.lint_sev or "MED").upper(),
    }
    append_event(store, event)
    print(f"PROPOSED {cid} [{kind}] -> {target_file} (awaiting Owner approval; nothing written to design surface)")
    print(f"  quote: {event['quote']}")
    print(f"  rule:  {event['rule']}")
    print(f"  why:   {'*inferred* ' if event['why_inferred'] else ''}{event['why']}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    store = Path(args.store)
    cands = fold_candidates(load_events(store))
    rows = [c for c in cands.values() if not args.status or c["status"] == args.status]
    if args.as_json:
        print(json.dumps(rows, indent=2))
        return 0
    if not rows:
        print("(no matching candidates)")
        return 0
    for c in rows:
        print(f"{c['id']}  {c['status']:<9}  {c['kind']:<4}  {c['date']}  {c['target_file']}  :: {c['rule']}")
    return 0


def cmd_approve(args: argparse.Namespace) -> int:
    if not is_Owner(args.approved_by):
        print(
            f"refused: approval must be attributed to 'Owner' (got {args.approved_by!r})",
            file=sys.stderr,
        )
        return 1
    store = Path(args.store)
    cands = fold_candidates(load_events(store))
    cand = cands.get(args.id)
    if not cand:
        print(f"refused: unknown candidate {args.id}", file=sys.stderr)
        return 1
    if not is_Owner(str(cand.get("source"))):
        print(f"refused: candidate {args.id} source is {cand.get('source')!r}, not 'Owner'", file=sys.stderr)
        return 1
    append_event(
        store,
        {
            "event": "approved",
            "id": args.id,
            "at": utc_now(),
            "approved_by": "Owner",
            "note": args.note or "",
        },
    )
    print(f"APPROVED {args.id} by Owner")
    return 0


def cmd_apply(args: argparse.Namespace) -> int:
    store = Path(args.store)
    cands = fold_candidates(load_events(store))
    cand = cands.get(args.id)
    if not cand:
        print(f"refused: unknown candidate {args.id}", file=sys.stderr)
        return 1
    if not is_Owner(str(cand.get("source"))):
        print(f"refused: candidate {args.id} source is {cand.get('source')!r}, not 'Owner'", file=sys.stderr)
        return 1

    if args.approved_by is not None and not is_Owner(args.approved_by):
        print(
            f"refused: approval must be attributed to 'Owner' (got {args.approved_by!r})",
            file=sys.stderr,
        )
        return 1

    if args.approve:
        if not is_Owner(args.approved_by):
            print("refused: --approve requires --approved-by Owner", file=sys.stderr)
            return 1
        append_event(
            store,
            {
                "event": "approved",
                "id": args.id,
                "at": utc_now(),
                "approved_by": "Owner",
                "note": "inline approve+apply",
            },
        )
        cand["status"] = "approved"
        cand["approved_by"] = "Owner"

    if not is_Owner(str(cand.get("approved_by"))):
        print(
            f"refused: candidate {args.id} is not approved by Owner (status={cand['status']}); "
            "pass --approve --approved-by Owner or run `approve` first",
            file=sys.stderr,
        )
        return 1

    if cand["status"] in ("rejected", "pruned"):
        print(f"refused: candidate {args.id} is {cand['status']}", file=sys.stderr)
        return 1

    surface_dir = Path(args.surface_dir).resolve()
    target = (surface_dir / str(cand["target_file"])).resolve()
    if surface_dir not in target.parents and target != surface_dir:
        print(f"refused: target {target} escapes --surface-dir {surface_dir}", file=sys.stderr)
        return 1

    before = sha256_file(target)
    if cand["kind"] == "lint":
        _append_lint_rule(target, cand)
    else:
        _insert_into_markdown(target, str(cand["section"]), _format_rule_block(cand), str(cand["id"]))
    after = sha256_file(target)

    append_event(
        store,
        {
            "event": "applied",
            "id": args.id,
            "at": utc_now(),
            "target": str(target),
            "sha256_before": before,
            "sha256_after": after,
        },
    )
    print(f"APPLIED {args.id} [{cand['kind']}] -> {target}")
    print(f"  sha256_before={before}")
    print(f"  sha256_after={after}")
    return 0


def cmd_reject(args: argparse.Namespace) -> int:
    store = Path(args.store)
    cands = fold_candidates(load_events(store))
    if args.id not in cands:
        print(f"refused: unknown candidate {args.id}", file=sys.stderr)
        return 1
    append_event(
        store,
        {"event": "rejected", "id": args.id, "at": utc_now(), "reason": args.reason or ""},
    )
    print(f"REJECTED {args.id}")
    return 0


def cmd_prune(args: argparse.Namespace) -> int:
    store = Path(args.store)
    cands = fold_candidates(load_events(store))
    cutoff = dt.date.today() - dt.timedelta(days=args.max_age_days)
    pruned: list[tuple[str, str]] = []
    for cid, c in cands.items():
        status = c["status"]
        if status == "rejected":
            pruned.append((cid, "rejected"))
        elif status == "proposed":
            try:
                cdate = dt.date.fromisoformat(str(c["date"]))
            except ValueError:
                continue
            if cdate < cutoff:
                pruned.append((cid, f"stale (> {args.max_age_days}d since {c['date']})"))
    if not pruned:
        print("PRUNE: 0 candidates to prune")
        return 0
    for cid, reason in pruned:
        if args.dry_run:
            print(f"WOULD PRUNE {cid} ({reason})")
        else:
            append_event(store, {"event": "pruned", "id": cid, "at": utc_now(), "reason": reason})
            print(f"PRUNED {cid} ({reason})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Approval-gated learn-taste loop for auteur")
    ap.add_argument("--store", default=os.environ.get("TASTE_CANDIDATES_PATH") or str(DEFAULT_STORE))
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("propose", help="record a candidate from Owner's explicit correction")
    p.add_argument("--source", required=True, help="must be 'Owner'")
    p.add_argument("--quote", required=True, help="exact quote of Owner's correction")
    p.add_argument("--rule", required=True, help="generalized rule statement")
    p.add_argument("--why", required=True, help="reason for the rule")
    p.add_argument("--why-inferred", action="store_true", help="mark why as inferred pending confirmation")
    p.add_argument("--target", choices=("rule", "lint"), default="rule")
    p.add_argument("--file", default="", help="relative target file inside surface-dir")
    p.add_argument("--section", default="Surfaces", help="markdown section for rule entries")
    p.add_argument("--lint-id", default="", help="short rule id for lint entries")
    p.add_argument("--lint-pattern", default="", help="regex pattern for lint entries (prefers lint over prose)")
    p.add_argument("--lint-sev", choices=ALLOWED_SEVS, default="MED")
    p.add_argument("--date", default="", help="YYYY-MM-DD (default today)")
    p.add_argument("--store", default=argparse.SUPPRESS)
    p.set_defaults(func=cmd_propose)

    l = sub.add_parser("list", help="list candidates and their derived status")
    l.add_argument("--status", choices=("proposed", "approved", "applied", "rejected", "pruned"))
    l.add_argument("--json", action="store_true", dest="as_json")
    l.add_argument("--store", default=argparse.SUPPRESS)
    l.set_defaults(func=cmd_list)

    a = sub.add_parser("approve", help="record Owner's explicit approval for a candidate")
    a.add_argument("id")
    a.add_argument("--approved-by", required=True)
    a.add_argument("--note", default="")
    a.add_argument("--store", default=argparse.SUPPRESS)
    a.set_defaults(func=cmd_approve)

    aply = sub.add_parser("apply", help="write an approved candidate into --surface-dir")
    aply.add_argument("id")
    aply.add_argument("--surface-dir", required=True, help="design surface directory (never writes unapproved)")
    aply.add_argument("--approve", action="store_true", help="approve inline before applying (requires --approved-by Owner)")
    aply.add_argument("--approved-by", default=None)
    aply.add_argument("--store", default=argparse.SUPPRESS)
    aply.set_defaults(func=cmd_apply)

    rj = sub.add_parser("reject", help="mark a candidate rejected")
    rj.add_argument("id")
    rj.add_argument("--reason", default="")
    rj.add_argument("--store", default=argparse.SUPPRESS)
    rj.set_defaults(func=cmd_reject)

    pr = sub.add_parser("prune", help="prune rejected and stale proposed candidates")
    pr.add_argument("--max-age-days", type=int, default=90)
    pr.add_argument("--dry-run", action="store_true")
    pr.add_argument("--store", default=argparse.SUPPRESS)
    pr.set_defaults(func=cmd_prune)

    return ap


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
