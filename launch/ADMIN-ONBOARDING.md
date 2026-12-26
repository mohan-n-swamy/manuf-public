# Maintainer Onboarding — `manuf` v2.0

How to maintain, extend, and safely release updates to `manuf-public`.

## 1. Local Setup (Zero Credentials)

```bash
git clone https://github.com/mohan-n-swamy/manuf-public.git
cd manuf-public
cp .env.example .env   # optional — scripts work without .env
PYTHONDONTWRITEBYTECODE=1 bash scripts/demo.sh
```

## 2. Adding or Updating a Workstation Manual

1. Add or edit `references/station-<name>.md` (`<= 130` lines, ending with `## DO-CONFIRM Checks`).
2. Register the file in `REQUIRED_STATION_REFS` and `STATION_ALIASES` inside `scripts/manuf-line.py`.
3. Run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/manuf-line.py --self-test`.
4. Update `WORKFLOW.md`, `SKILL.md`, and `README.md` if the user-facing alias list changed.

## 3. Release & Launch Safety Checklist

- Run `node scripts/launch-preflight.mjs --dir launch --spec specs/001-manuf-v2` before tagging a release.
- Keep `launch/announce-draft.eml` marked `X-Status: DRAFT` until a human reviews and approves sending.
- Run `python3 scripts/dmaic-check.py` once `n >= 20` independent adopter ships exist; never publish unproved comparative `%` hero numbers.
- Never commit `.env`, private hostnames, customer data, or employer identifiers.

## 4. Rollback

Revert the offending commit (`git revert <sha>`) and re-run `.github/workflows/manuf-gates.yml`. No database or external service state needs restoration.
