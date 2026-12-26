# Adopt manuf on one real feature

Delight: Run one command and see the exact next stage gate
Done: All required stage gates pass or explicitly record PENDING baseline

Verdict: **FOLD**

The trimmed path fits caps, but the from-scratch model folds it into fewer places without dropping a harm or rewriting the domain model. Ship the folded path.

## Path

- terminal · Select track T0..T4 and run manuf-line · delight
- terminal · Verify outputs with stage gates · done

## Cuts

- Draw extra screens before cutting · edge
- Repeat manual review checklist · super-edge

## Counts

- Current kept: 3 steps, 2 places, 2 before delight
- Scratch kept: 2 steps, 1 places, 1 before delight

## Fold

Fold `docs -> terminal` (2 places) into `terminal` (1 places). No architectural rewrite; every named harm stays.
