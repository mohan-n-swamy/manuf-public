---
name: engineering
pillar: effectiveness
description: |
  Software engineering excellence — manage complexity, design data systems, ship fast & stable, pragmatic craft (Philosophy of SW Design, DDIA, Accelerate/DORA, Pragmatic Programmer). SKIP: product discovery (product); non-software ops (operations). Triggers: "/engineering", "software design", "complexity", "deep modules", "DDIA", "replication", "DORA metrics", "DRY", "technical debt", "architecture".

---

> **BOUND BY THE COMMUNICATION DOCTRINE — `plain-English prose standards (BLUF, short sentences, concrete facts)`. Read it before applying anything below.**
> **P** give this reader the answer first, then the depth · **C1** one idea, then a period · **C2** simple words when they are exact; do not decorate · **C3** literal first, parallel only if exact · **C4** pieces and order, do not build the picture · **C5** end on the last thing they need · **C6** write, then pass through the canons, then produce.
> The rules are stated ONCE, in the doctrine. This skill cites the IDs and must not restate them. Writing to the world only. Session replies stay caveman. Any rule below that cannot serve P is decoration — drop it for that case and say so.

# Engineering — complexity · data systems · delivery · craft

Manage complexity, design for scale, ship fast-and-stable. Answer from the spine; load a chapter for depth.

## Fast-reference frameworks (the spine)
- **Philosophy of Software Design (Ousterhout)**: complexity = the enemy (**dependencies + obscurity**). **Deep modules** (simple interface, powerful implementation) > shallow; **information hiding**; **pull complexity downward** (into the module, away from users); **define errors out of existence**; **design it twice**; comments capture the *why*; strategic > tactical programming.
- **DDIA (Kleppmann)**: build for **reliability · scalability · maintainability**. Data models & storage (LSM vs B-trees); **replication** (leader/multi-leader/leaderless); **partitioning/sharding**; **transactions & isolation levels**; the **trouble with distributed systems** (faults, clocks); **consistency & consensus** (linearizability, quorums); batch vs **stream processing**.
- **Accelerate (DORA)**: speed AND stability are not a tradeoff. The **4 key metrics**: deployment frequency · lead time for changes · MTTR · change-fail rate. Driven by CI/CD, trunk-based dev, loosely-coupled architecture, and a **Westrum generative culture**.
- **Pragmatic Programmer**: **DRY**; orthogonality; **tracer bullets**; fix **broken windows**; good-enough software; design by contract; decoupling; care about your craft; provide options, not excuses.

## Book-Grounded Reference Layer (on-demand)
- **A Philosophy of Software Design** (`a-philosophy-of-software-design/`, 21 ch) — key: complexity · deep modules · information hiding · pull complexity down · define errors out of existence · design it twice · _(full 21 in dir)_ · glossary·patterns·cheatsheet
- **Designing Data-Intensive Applications** (`designing-data-intensive-applications/`, 12 ch) — reliable/scalable/maintainable · data models · storage · encoding · replication · partitioning · transactions · distributed trouble · consistency & consensus · batch · stream · future · glossary·patterns·cheatsheet
- **Accelerate** (`accelerate/`, 16 ch) — the 4 metrics · culture · technical practices · architecture · management practices · _(full 16 in dir)_ · glossary·patterns·cheatsheet
- **The Pragmatic Programmer** (`the-pragmatic-programmer/`, 8 ch) — philosophy · approach (DRY/orthogonality) · bend or break · while coding · _(full 8 in dir)_ · glossary·patterns·cheatsheet

## Maps to Owner's doctrine
- **Complexity = dependencies + obscurity** = restructure-over-patch + DRY (efficiency pillar); **deep modules** = the right substrate.
- **DORA 4 metrics** = data-fluency (measure) + deploy-vgate (stability); **Westrum generative** = Culture Code safety.
- **Design it twice / tracer bullets** = decision-making (multitrack) + rigor (V-gate before commit).

> Built via `/book-distill` 2026-06-07 (Codex synthesis).
