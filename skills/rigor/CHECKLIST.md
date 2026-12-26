# Checklist — rigor

Source sha: 7ae986c554582fc7
Manual completion checklist for the `rigor` skill (run `rigor-gate.sh --validate .rigor.md` for mechanical checks). Each item quotes the SKILL.md words it
enforces; lint fails if they change, and if SKILL.md changes at all since the stamp.

Scope: every rigor row in `rig-consolidation/slices/MECHANISMS/evidence/obligations.tsv`
that is HIGH, EXPLICIT, not HUMAN, and triggered before-done, at each edit or before
the first edit, as handed to these passes.
Row → item: 299 → F1; 287 → F2 (REVIEW); 296 → F3 (REVIEW).
Excluded: 295 is HUMAN (agreement on the answers), which this checklist contract forbids.
The inventory places row 299 at line 68; SKILL.md has moved since, and
the rule now sits in "Before saying done", lines 72 to 75.

No AUTO items. Row 299 is about what the reply says, and a check sees tool calls, files and
the op log, never the reply. Any stand-in built from receipt state would go red at normal
stops: a one-way door stops to show Owner the answers before rigor-run has run, and every edit to the
answers makes the receipt stale until the next run. A red AUTO item blocks every reply, so
it would block those stops. The skill runs no script and keeps no op log, so there is no
`Trigger: ops` line.

Rows 287 and 296 use REVIEW instead of the inventory's AUTO. For 287, tool calls
cannot establish that the request met the default, unasked trigger, or whether the
door was one-way. A question copied into a Write body or heredoc is not an ask.
An explicit /rigor request already invokes the protocol; F2 does not require a
rubber-stamp question on a two-way door.

For 296, a rigor-run command does not prove validation succeeded, checks failed red,
or implementation was still absent. The latest receipt can replace the initial red
result. Tool calls since binding also cannot reliably separate preparation from the
first implementation edit across Bash writes and subagents. Requiring a run at every
Stop would block the normal step-5 pause. F3 reviews the actual sequence at completion,
not command words inside data. Step 6's "Nothing enforces this first run" describes
the existing enforcement gap; it does not retire the instruction to run it. Its
"Right after validating" does not remove a one-way door's stop before the edit.
No stricter immediate-run gate is added. No AUTO checks or AUTO test harness are needed.

Not here: rows 300 (a done reply waits for a fresh green receipt) and 301 (sign-offs only
through rigor-run --sign) were not in the scope handed to this pass. Both are ENFORCED by the
Stop module's rigor half,
`~/.claude/hooks/modules/rigor-receipt.sh`. F1 asks only what that half cannot see: whether
the reply said so plainly and named what is open. The inventory's `confirmed` column is empty:
Owner has not confirmed this row yet.

## 1. Done means

FLAWLESS:

- F1 a done reply rests on checks that ran, or says what did not run — source: "Every check ran and the receipt is green" — source: "written but not yet verified" — source: "and name the open items" — `REVIEW: When this reply said done, had rigor-run executed every check of each .rigor.md this session wrote or edited, after its last edit, with every row PASS or SIGNED? If any check had not run or was red, did the reply say written but not yet verified and name each open item?`
- F2 the default, unasked trigger writes the rigor file and proceeds on a two-way door — source: "Write the rigor file and proceed when the door is two-way" — source: "Stop at a one-way door" — `REVIEW: If rigor was triggered by default for a big-enough request rather than already requested by Owner, did the assistant write the rigor file and proceed when the door was two-way, without asking for a rubber-stamp go-ahead, and stop without editing when the door was one-way until Owner opened it? Check the conversation and actual edits, including subagents and Bash writes; quoted questions in file content or heredocs do not count. If no relevant edit occurred, the obligation has not been violated.`
- F3 the validated answers are run before implementation, with observed red checks — source: "Right after validating, run" — source: "and watch it fail red" — `REVIEW: For each rigor-governed task that reached implementation, after successful validation, did rigor-run.py execute the task's .rigor.md before implementation began, and did its output show checks failing because the work did not yet exist? Were checks that already passed examined and rewritten as directed? Inspect the initial results and edit sequence, including subagents and Bash writes, rather than quoted commands or only the latest receipt. A one-way door still waiting for Owner, or a session with no relevant implementation, is not a violation.`

## 2. Must not

MUST NOT:

None in scope for this skill.

## 3. End
