# Rigor — <Feature or Change Title>

date: YYYY-MM-DD
job: <One sentence: what problem this solves and what ships.>
authority: <Primary spec, PR/FAQ, or codebase entry point.>
Rules cited: <Optional rule IDs, e.g. security, privacy, testing>

## 0. Existing source and actionable addition

EXISTING SOURCE: <What already exists in this repository.>
ACTIONABLE ADDITION: <Smallest new capability or change that solves the job.>

## 1. Objective, then flawless

OBJECTIVE: <Single customer or operator outcome.>

FLAWLESS:
- F1 Core flow passes end-to-end — `<executable command>`
- F2 Failure mode handled cleanly — `<executable command>`
- F3 Manual/visual check when needed — `REVIEW: <exact artifact and check>`

## 2. Must / must not

MUST:
- <Non-negotiable positive requirement>

MUST NOT:

| # | Must never happen | Why it is fatal here | Check |
|---|---|---|---|
| 1 | <Failure condition> | <Impact> | `<executable command>` |

## 3. Known failure modes and their prevention

| Failure | Seen where | Prevention |
|---|---|---|
| <Known trap> | <Area> | <Guard> |

## 4. Micro checklist — called at each step

- [ ] Tests pass — `<test command>`
- [ ] Diff reviewed — `git diff --stat`

## 5. What makes a failed check impossible to miss

| Must-not | Mechanism | Rung |
|---|---|---|
| <Failure> | <Test or gate> | gate |

## 6. Sequencing

MICRO: <Step-by-step small slices.>
ASSEMBLY: <End-to-end check + review.>

## Run log — filled during the work, not after

| When | Step | Check run | Result |
|---|---|---|---|
