# High-Level Design — `manuf` Portable Workflow

## Architecture

```mermaid
flowchart TD
  User["Engineer or AI Coding Agent"] --> Entry["SKILL.md + WORKFLOW.md"]
  Entry --> Line["scripts/manuf-line.py\n(Track T0..T4 + --only polish)"]
  Line --> S1["Stage 1: prd.md / pr-faq.md / plan.md / .rigor.md"]
  Line --> S2["Stage 2: scripts/cut.py + walk + UX manuals"]
  Line --> S3["Stage 3: Ponytail + Eng/Ops + Security manuals"]
  Line --> S4["Stage 4: scripts/qa-walk-runner.mjs"]
  Line --> S5["Stage 5: scripts/dmaic-check.py"]
  Line --> S6["Stage 6: scripts/launch-preflight.mjs"]
  S5 -- "verdict === IMPROVED (n>=20)" --> S6
  S5 -- "no shift / conflict" --> S1
```

## Key Design Decisions & Rejected Alternatives

- **One lean conductor + 14 station manuals (chosen):** Keeps context small and lets experts upgrade one station independently.
- **Single giant prompt file (rejected):** Agents skim past middle rules and lose nuance across contradictory goals (`add edge cases` vs `cut steps`).
- **Third-party Python stats packages (rejected):** Adding `scipy`/`numpy` breaks 5-minute zero-setup cloning; `dmaic-check.py` uses pure Python stdlib verified against analytical and `scipy` reference cases.
- **Prose-only launch claim policy (rejected):** Policies decay under release pressure; `launch-preflight.mjs` enforces `stage5-claim-gate` mechanically.
