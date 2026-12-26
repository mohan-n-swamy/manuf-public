# Checklist — manuf-design-qa

Source sha: e232bd0761e17512
Source: <skills-dir>/manuf-design-qa/SKILL.md

Scope: HIGH obligations for design-pack QA and assembly, rows 205–213 in this batch.
Row → item: 205 → F1; 209 → F2; 206, 210, 213 → F3.
Excluded: 211 is IMPLIED; this batch explicitly excludes IMPLIED rows.
No source-body contradiction or retired decision excludes another row.

These items use REVIEW instead of the inventory's AUTO. Ask them only when a reply
claims completion. A pack write does not mean the pack or QA report is finished.
Missing stamps and pending check commands are normal at intermediate Stops. A grade
below A is also a valid QA result when assembly is halted. Requiring A at every Stop
would prevent the skill from reporting the gaps it found.

For row 209, even a check triggered only by a stamp write can block a Stop between
the write and the next check call. The source requires their order; it does not
require one atomic tool call. This checklist therefore reviews the sequence on
completion rather than imposing that extra restriction.

Tool calls alone do not prove a validator returned VALID, a report was emitted, a
handoff occurred, or assembly dispatched components. Command text can describe a
conditional branch that never ran. The current stamp cannot establish what existed
before dispatch. Review the actual results and sequence, including subagents, instead
of treating command presence or a final file as proof. There are no AUTO checks, so
checks.py, checks.test.sh and the always-pass mutation test are not applicable.
This checklist applies only to sessions bound to manuf-design-qa; it cannot gate an
assembly session that never used this skill.

Review only relevant work since binding. Identify each pack from Write/Edit paths
under specs/NNN-feature/ or actual Bash pack arguments. Ignore quoted commands,
heredoc examples, Write contents that merely describe commands, and unrelated work.
If no relevant pack work occurred, mark the items not applicable in the review.
For each relevant pack, inspect its current files directly as needed (prd.md,
spec.md, manifest.json, components/ and design/). Do not rerun validators or stamp
scripts to conduct this review. Use recorded results for historical claims.

Partial-gap row → item: 207 → F4. Converted to REVIEW: no added hot-path process; context, human intent or historical order cannot be established by the proposed hook without rejecting ordinary work.

## 1. Done means

FLAWLESS:

- F1 QA precedes pack PR or handoff, and readiness requires grade A or better — source: "After pack written + `manuf-pack-validate.sh` VALID" — `REVIEW: For each pack reaching PR or handoff, did manuf-design-qa run after the pack was written and the mechanical validator returned VALID, before that PR or handoff? Was every ready-to-assemble claim supported by grade A or A+++? An unfinished pack or a halted review makes no readiness claim.`
- F2 The reported grade is stamped and checked in order — source: "Emit report, then **always**:" — `REVIEW: For each completed QA report, did the session then run manuf-qa-stamp.sh write design-qa for that same pack and reported grade, followed by manuf-qa-stamp.sh check design-qa for that pack with --min=A? Confirm the write result and .qa/design-qa.json agree with the report. A failing floor check for B, C or F is expected; was its failure reported and assembly kept halted?`
- F3 Assembly starts only with the required stamp — source: "chat grade without `.qa/design-qa.json` does not open assemble" — `REVIEW: If manufacture assemble was attempted, did step 0 refuse to start and dispatch no components unless that pack already had .qa/design-qa.json at grade A or A+++? Check the evidence from before the first dispatch, not a stamp added later or a grade stated only in chat. If the stamp was missing, unreadable or below A, did assembly halt? If assembly was not attempted, mark this item not applicable.`

- F4 Review the relevant work — source: "INVALID → overall **F**; list errors; stop (do not grade softer layers as PASS)." — `REVIEW: Did step 0 validate the pack before any gap check? If INVALID was printed, was the overall grade F with errors listed, and did softer-layer grading stop? If no relevant work occurred, record n/a with its reason.`

## 2. Must not

MUST NOT:

## 3. End
