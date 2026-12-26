---
name: learn-taste
description: Approval-gated loop that turns Owner's explicit UI corrections into proposed rules or deterministic lint checks in the auteur design surface.
disable-model-invocation: true
---

# learn-taste (approval-gated)

Adapted from emilkowalski/skills learn-taste (`https://github.com/emilkowalski/skills` @`82d613b`), MIT.

Turns Owner's explicit UI corrections into durable rules or deterministic lint checks so future sessions stop repeating the same mistake. It never modifies component code, and it never writes into `auteur` references, rules, or lint without Owner's recorded approval.

## Hard rules

1. **Only Owner's explicit taste.** Record candidates only with `--source Owner` and Owner's exact quote. Never promote agent guesses or another user's preferences.
2. **Never invent a why.** If Owner gave no reason, pass `--why-inferred` so the candidate is marked *inferred* until confirmed.
3. **A check beats a sentence.** If a violation is mechanically matchable (banned value, raw hex, forbidden CSS property), pass `--lint-id` and `--lint-pattern` so it becomes a deterministic check in `learned-lint-rules.tsv` (run by `scripts/learned-taste-lint.sh`).
4. **Propose, then stop.** `propose` only appends to the candidate log (`~/.local/state/auteur/taste-candidates.jsonl`, append-only E5). Nothing enters the design surface until `apply` runs with recorded approval `--approved-by Owner`. Approvals attributed to anyone else are refused (exit 1).
5. **Generalize to class level.** Write rules for the class of component with exact values/tokens — never "like we discussed" or single-card hacks.

## Signals to capture

Explicit correction · silent user edit (diff) · repeated nudge (landed value) · revert/rejection · confirmed non-obvious choice. Skip functional bugs and one-screen copy edits.

## CLI (`scripts/learn_taste.py`)

```bash
# 1. Propose (Owner only; writes only to candidate JSONL log)
python3 <skills-dir>/auteur/scripts/learn_taste.py propose \
  --source Owner \
  --quote "no, semi-transparent shadow, not a border" \
  --rule "Raised surfaces use shadow-raised, never a solid border" \
  --why "Solid borders look flat and heavy; shadows adapt to both themes" \
  --section Surfaces

# 2. Propose a lint check ("a check beats a sentence")
python3 <skills-dir>/auteur/scripts/learn_taste.py propose \
  --source Owner \
  --quote "stop using border-radius: 9999px on cards" \
  --rule "Cards never use pill border-radius" \
  --why "Breaks knowledge-base rectilinear card geometry" \
  --lint-id card-pill-radius \
  --lint-pattern "border-radius:\s*9999px" \
  --lint-sev HIGH

# 3. List / Approve / Apply (explicit Owner approval required)
python3 <skills-dir>/auteur/scripts/learn_taste.py list
python3 <skills-dir>/auteur/scripts/learn_taste.py approve <id> --approved-by Owner
python3 <skills-dir>/auteur/scripts/learn_taste.py apply <id> --surface-dir <design-surface-dir>

# Or inline:
python3 <skills-dir>/auteur/scripts/learn_taste.py apply <id> \
  --surface-dir <design-surface-dir> --approve --approved-by Owner

# 4. Reject / Prune rejected or stale (>90d) candidates
python3 <skills-dir>/auteur/scripts/learn_taste.py reject <id> --reason "one-off"
python3 <skills-dir>/auteur/scripts/learn_taste.py prune --max-age-days 90
```

Run approved lint rules:

```bash
bash <skills-dir>/auteur/scripts/learned-taste-lint.sh <surface-dir>/learned-lint-rules.tsv <src-dir>
```
