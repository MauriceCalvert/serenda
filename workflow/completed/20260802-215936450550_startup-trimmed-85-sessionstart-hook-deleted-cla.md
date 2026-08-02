## 2026-08-02 (21:59) — Startup trimmed 85%: SessionStart hook deleted, CLAUDE.md rewritten curt (#0272)

**Operator ruling 2026-08-02: "we're reading far too much at startup, trim aggressively."**

#0272 was filed as a list defect — the SessionStart hook cat four of the seven files
CLAUDE.md mandated, missing `way_of_working.md` (ranked FIRST, "governs everything
below"), `ontology.md` and `axes.md`. Root cause L017: the list existed TWICE, in
CLAUDE.md prose and in the hook's `for f in`, and only the first was authoritative. It
drifted twice by the same mechanism (`186a082e` added way_of_working, `0f4dd179` added
ontology+axes, neither opened `.claude/settings.json`; `a46ab308` added vocabulary to
BOTH, so the correct pattern was known and cheap throughout).

Reading the session's own hook output showed the larger half: the harness reported
`Output too large (40.2KB)`, persisted all 41,481 bytes to a file, and injected a ~2 KB
preview ending inside `laws.md` at A009. `vocabulary.md`, `chaz.md`, `bob.md` and ~95% of
`laws.md` were reaching NO session either — and had not since the payload outgrew the
~21 KB the hook's introducing commit explicitly assumed. The hook exits 0, so it was
reported as SUCCESS while delivering a fragment under a banner asserting "Their current
contents follow".

**The SessionStart hook is DELETED**, not corrected. Adding the three missing files would
have made the payload 70,793 bytes: more correct against CLAUDE.md, further past the
threshold, still truncated. CLAUDE.md is injected in full anyway, so a hook cat-ing files
CLAUDE.md already names WAS the second copy of the list — deleting it leaves exactly one
and closes L017 in the MECHANISM rather than the values. The E007 checker the finding
originally specified is moot: it would police a duplication that no longer exists.
`.claude/settings.json` keeps only the PreToolUse worktree guard, untouched.

**CLAUDE.md rewritten curt: 352 lines / 21,272 B -> 167 lines / 9,196 B.** Every rule
preserved; what went is rationale and prose duplicating docs that already own it (corpus
schema -> `canonical_entity_model.md`, finding format -> `workflow/README.md`). The "read
these now" preamble is replaced by a READ-WHEN TABLE: each pointer carries a trigger, so
a session reads `axes.md` when the work is genre-shaped rather than never-or-always.

Startup, measured — emitted 62,753 B -> 9,196 B; actually INJECTED ~23 KB truncated ->
9,196 B complete. The second number is the one that matters: a session now receives all
of what it is given instead of a fragment of a claim to have been given everything.

**Rationale moved, not lost.** New `workflow/git_sop.md` holds the git reasons and
recipes — why the worktree is external, why each checkout needs its own `.venv`, the
five-step prune and why `-D` not `-d`. Safety-critical, was costing every session ~4 KB;
now read at prune time.

**Two drifts fixed in passing**, both in text being rewritten anyway:
1. § Testing said "write and run tests as you go along" two lines above "run validators
   ONLY when everything is complete" — self-contradictory and against E009. Now: write as
   you build, run at the gate.
2. `tools\corpusuild_canonical.cmd` — corrupted path (missing `\b`), stated once corrupted
   and once correctly in the same section. Now stated once, correctly.

The truncation defect was briefly filed as #0273 and is **deleted** per the ruling — a
finding against a hook that no longer exists is queue noise. `validate.py` green (265
findings valid). No pipeline run and no Bob/Chaz checkpoint: this change produces no music.
