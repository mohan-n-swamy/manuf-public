# Quick-Start Manual — `manuf` v2.0

For a new user who has never used `manuf` before.

## 1. Run the 30-Second Tour

```bash
git clone https://github.com/mohan-n-swamy/manuf-public.git
cd manuf-public
bash scripts/demo.sh
```

You need Python 3.12+ and Node.js 20+. Zero API keys or packages are required.

## 2. Pick the Right Track

- **Tiny fix (1–2 files, no DB/API/auth/UI-flow):** Skip `manuf` (`T0 Tiny`).
- **Refactor (3+ files, same feature):** Write `.rigor.md`, run Stage 3 and Stage 4 (`T1`).
- **Backend API/job/migration:** Stage 1 `prd.md`, Stage 3, Stage 4 (`T2`).
- **Feature slice (1–5 screens):** Mini PR/FAQ through Stage 5 (`T3`).
- **New product (2+ roles or 6+ screens):** Full Stages 1–6 (`T4`).

## 3. Use Single-Station Polish Mode

You do not need to rebuild a whole app to get feedback on one area:

```bash
python3 scripts/manuf-line.py . --only security
python3 scripts/manuf-line.py . --only ponytail
python3 scripts/manuf-line.py . --only dmaic
```

Each intervention returns: **Keep · Fix (P0–P3) · Cut · Delight lift**.

## 4. Check Before Claiming Impact

Run `scripts/dmaic-check.py` before printing any comparative outcome percentage in a doc, deck, or rollout email. Until `n >= 20` independent units exist per arm and `verdict === "IMPROVED"`, label interim copy `pilot — baseline pending`.

## 5. Common Questions

- **Why did `specs/001-manuf-v2 --only dmaic` print `PENDING`?** Because zero external adopter projects exist yet. Honest pending status beats invented benchmarks.
- **How do I add CI enforcement?** Copy `templates/github-actions-manuf-consumer.yml` into your repository (pinning a verified commit of `manuf-public`). `.github/workflows/manuf-gates.yml` runs CI for `manuf-public` itself.
