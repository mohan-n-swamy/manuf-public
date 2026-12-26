# Baseline & Stage 5 Proof Ledger — `manuf` v2.0

**Epistemic rule:** `N_post = 0` external public adopters exist at launch. No comparative percentage improvement is claimed anywhere in public launch copy.

| Stage | Metric | Baseline | Target (`n >= 20` independent ships) | Status |
|---|---|---|---|---|
| 1. What & Why | Walk rounds per feature | Pending adopter baseline | `<= 2` rounds | `PENDING` |
| 2. How & Who | Pre-design `cut.py` compression rate | Pending adopter baseline | `100%` of `T3`/`T4` jobs | `PENDING` |
| 3. Build It | `T1–T4` repos with `.rigor.md` + security check | Pending adopter baseline | `100%` | `PENDING` |
| 4. Iterate & Field | Escaped P0/P1 defects in 14 days post-launch | Pending adopter baseline | Lower vs pre-adoption (`--counter-*`) | `PENDING` |
| 5. DMAIC Proof | Specs with valid `.qa/dmaic-report.json` | `0` at launch | `100%` of comparative claims | `PENDING` |
| 6. Adoption | Launch packs passing `launch-preflight.mjs` | `1` (this self-launch) | `100%` | `PENDING` |

## Commands When `n >= 20` Independent Ships Exist

```bash
python3 scripts/dmaic-check.py power --sd 4.0 --delta 3.0 --alpha 0.05 --power 0.80 --json
python3 scripts/dmaic-check.py compare --pre <pre.csv> --post <post.csv> --better lower --out specs/001-manuf-v2/.qa/dmaic-report.json --json
python3 scripts/dmaic-check.py spc --values <series> --baseline-n 20 --out specs/001-manuf-v2/.qa/spc-report.json --json
```

## Next actions
- [ ] Collect anonymized adopter baseline metrics and run `dmaic-check.py` once `n >= 20` independent ships exist | owner: Maintainer | due: 2027-06-30 | proof: `specs/001-manuf-v2/.qa/dmaic-report.json` committed with honest verdict
