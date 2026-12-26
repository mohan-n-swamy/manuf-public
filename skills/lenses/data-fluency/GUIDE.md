---
name: data-fluency
pillar: effectiveness
description: |
  Data lifecycle lens — frame the question, analyse honestly, pick the metric, communicate the insight (Thinking with Data, Art of Statistics, Lean Analytics, Storytelling with Data). SKIP: pure ETL/SQL plumbing; non-data decision (decide/council). Triggers: "/data-fluency", "what metric", "is this stat legit", "how to chart this", "correlation or causation", "what's the OMTM".

---

> **BOUND BY THE COMMUNICATION DOCTRINE — `plain-English prose standards (BLUF, short sentences, concrete facts)`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# Data Fluency — frame · analyse · metricize · communicate

A working lens over the full data lifecycle. Four complementary books, each owning one phase. Answer from the lens for speed; load a chapter when you need the source-grounded detail (Truth pillar: source→claim).

## The lifecycle (which book for which question)

| Phase | Question | Book |
|---|---|---|
| **Frame** | What are we actually asking? What's the deliverable? | Thinking with Data — **CoNVO** (Context · Need · Vision · Outcome) |
| **Analyse** | Is this true? How sure? What could fool me? | The Art of Statistics — correlation≠causation, intervals, p-values, Bayesian updating |
| **Metricize** | Which number matters now? | Lean Analytics — **OMTM**, vanity vs actionable, 5 stages, 6 models |
| **Communicate** | How does the audience see it instantly? | Storytelling with Data — context, preattentive attributes, declutter, the Big Idea |

## Fast-reference frameworks (the spine)
- **CoNVO** (frame any data request): Context · Need · Vision · Outcome. No analysis until all four are named.
- **OMTM — One Metric That Matters**: pick the single metric for your current stage; everything else is secondary. Beware **vanity metrics** (go-up-and-feel-good, not actionable).
- **Correlation ≠ causation**: a relationship is not a cause; hunt confounders before claiming why.
- **Signal vs noise / how sure**: never a point estimate without an interval; a p-value is not the probability you're right.
- **Storytelling**: lead with the **Big Idea** (one sentence), build a **storyboard**, use **preattentive attributes** (colour/size/position) to direct the eye, **declutter** ruthlessly.

---

## Book-Grounded Reference Layer (on-demand)

Each book is a sub-module: `<book>/chapters/*.md` + `<book>/{glossary,patterns,cheatsheet}.md`. Distilled via `/book-distill` (Codex synthesis) 2026-06-07.

### Thinking with Data — Max Shron (framing)
`thinking-with-data/` · CoNVO · arguments · patterns of reasoning · causality

### The Art of Statistics — David Spiegelhalter (analysis)
`art-of-statistics/` · PPDAC · regression · probability · hypothesis testing · Bayes

### Statistics Done Wrong — Alex Reinhart (analysis — the failure modes)
`statistics-done-wrong/` · how analyses mislead: power, p-hacking, base-rate fallacy, researcher freedom. Companion to Art of Statistics — read when vetting a claim for how it could be wrong.

### Lean Analytics — Croll & Yoskovitz (metrics)
`lean-analytics/` · OMTM · vanity vs actionable · 5 stages · 6 business models

### Storytelling with Data — Cole Nussbaumer Knaflic (communication)
`storytelling-with-data/` · context · preattentive attributes · declutter · Big Idea · storyboard

### Information Dashboard Design — Stephen Few (communication — dashboards)
`information-dashboard-design/` · at-a-glance monitoring · 13 mistakes · visual perception · eloquence through simplicity. Companion to Storytelling with Data for monitoring surfaces.

---

## Maps to Owner's doctrine
- **CoNVO** = rigor-protocol Map step + Design-First (frame before building); also bluf (Outcome first).
- **OMTM** = cost-gate (smallest sufficient) + Drucker's concentration (the one priority).
- **Correlation≠causation / confounders** = hypothesis-graph + probe-real-data.
- **Vanity metrics** = brutal-honesty (measure what's actionable, not what flatters).
- **Storytelling Big Idea** = BLUF; **declutter** = caveman.

> Built via `/book-distill` 2026-06-07. Fold-by-domain: 4 data books → 1 skill, not 4. Add future data books as new `<book>/` sub-modules; keep this lens as the front door.
