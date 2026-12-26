# Checklist — writing-style

Source sha: f9a78f8c89b59717
Manual completion checklist for the `writing-style` skill. Each item quotes the SKILL.md words it
enforces. Lint fails if those words change, and if SKILL.md changes at all since the stamp.

Scope: every writing-style row in `rig-consolidation/slices/MECHANISMS/evidence/obligations.tsv`
that is HIGH, EXPLICIT, not HUMAN, and due on skill use, before done, at each edit, or before
the first edit, as the rows were handed
to this build (the inventory file itself was not read here). Row → item: 1495 → F1 · 1509 → F2
· 1496, 1499 → F3 · 1504, 1506 → F4 · 1515 → F5 · 1517 → F6 · 1507 → N1
· 1502 → F7 · 1503 → F8.

Rows 1502 and 1503 remain REVIEW: whether a reader has the point or must infer it needs
semantic judgment, not a keyword or tool-call check. Review every relevant edit since
binding, including subagent and Bash writes and intermediate drafts, not only the final
piece. Literal quotations and examples are not themselves violations. Neither new row is
excluded. F8 keeps the source's P precedence and named exceptions; it does not impose an
unconditional answer-first rule where P permits a different opening.

Decision 2026-09-28: row 1496 joins F3. The Sign Test runs last, just before
publish, after Voice/Mechanics and every other pass.

Every item is REVIEW, and none is AUTO. This skill binds on any writing task. Most drafts reach
the reader in a reply, not a file. SKILL.md allows a genre exception named per case (line 82).
It also lets any rule that cannot serve P be dropped for the case, if the reason is said (line
10). Mode 2, the default, writes no draft at all. No tool call shows any of this. A pattern check
would also fire on this file and on any document that quotes the bad examples. So nothing here
blocks a Stop mid-session. The items are asked only when a reply claims done.

How to answer: each question is about a piece this session wrote or rewrote for the world. If
the session only asked coaching questions (Mode 2), only commented on Owner's text (Mode 3), or
only replied in caveman, answer n/a and name the mode. A rule dropped for the case, with the
reason said to Owner, counts as answered.

## 1. Done means

FLAWLESS:

- F1 the purpose line came before the draft, then pass 1, then the second pass — source: "Write the four-part one-liner in the doctrine" — `REVIEW: Before the first line of the draft, was the four-part purpose line from the doctrine's P written: who it is for, what they already know, what they must leave knowing or able to do, and how we will know it worked? After it, was pass 1 written, then the Canon 6 second pass read as a stranger, with only pass 2 shown?`
- F2 the piece leads with its answer and holds one thought — source: "Lead with the answer (P). One single thought per document." — `REVIEW: Does sentence one of the delivered piece give the answer, and does the piece hold one single thought? If the answer comes later, is one of the named exceptions in the doctrine's P written on the piece (condolence, humor where the turn is the delivery, a story the reader must live in order, an opening that would not help this reader)?`
- F3 the draft passes the Sign Test — source: "Would this land with no byline and no likes?" source: "Hard gate, last before publish." — `REVIEW: Was the Sign Test run last, after Voice/Mechanics and every other pass, just before publish: would it land with no byline and no likes? Is it free of both failures, making it about the writer (mirror-I, insight timestamps, clever lines kept because the writer enjoys them) and a victory lap at the close? Where the answer was no, was the draft started again rather than patched?`
- F4 the draft passed the Convention Gate before delivery — source: "The Convention Gate (C1) — run before delivery" source: "complete, correctly punctuated sentences" — `REVIEW: Before delivery, was the Convention Gate run on the draft? Does the draft use complete, correctly punctuated sentences, standard capitalisation, conventional paragraphs, headings that describe rather than tease, and standard English words chosen for accuracy?`
- F5 the draft was sent to help the reader, not to show coverage — source: "Show I thought of everything" — `REVIEW: Before sending, could the sentence I am sending this because ... be finished with help them solve something? If the draft was there to show that everything was thought of, was half of it cut?`
- F6 a problem the reader had not agreed got a one-page problem, not the answer — source: "send one-page problem, not six-page answer" — `REVIEW: Had the reader agreed the problem before this was sent? If not, was a one-page statement of the problem sent instead of the full answer?`
- F7 each edit gives the reader the point without making them derive missing meaning — source: "do they HAVE the point or must they derive it?" — `REVIEW: For every relevant writing edit since binding, including intermediate drafts, subagent edits and Bash writes, did the words give the intended reader the point outright rather than leave part of the message for them to derive? Did omissions remove only what the reader did not need, rather than meaning needed to understand the point?`
- F8 each edit puts the answer ahead of a curiosity gap — source: "lead-with-the-answer beats the curiosity gap, always" source: "Withhold the mechanism, never the point." — `REVIEW: For every relevant writing edit since binding, including intermediate drafts, subagent edits and Bash writes, did the opening give the answer instead of delaying it to create curiosity, and did any withheld explanation concern the mechanism rather than the point? If the opening delayed the answer, was a named P exception written on the piece, with the answer still stated in words rather than left to inference?`

## 2. Must not

MUST NOT:

| # | Must never happen | Source | Check |
|---|---|---|---|
| 1 | A draft goes out with a Convention Gate failure and no genre exception named for the case | source: "Fail the draft on any of these" | `REVIEW: Is the delivered draft free of every failure in the list under that line in SKILL.md: one-line paragraphs or fragments used for pace, all-lowercase affect, emoji as punctuation, engagement bait, a hook opening that delays the subject past the first 60 words, dropped punctuation or broken grammar for effect, and trend vocabulary that will not survive two years? Where one appears, was a genre exception named for that case (a chat message, a newsletter subtitle), and not justified by reach?` |

## 3. End

To sign the items, write a review file that answers each question and names F1 to F8 and N1, then record that review in your PR or review log.
