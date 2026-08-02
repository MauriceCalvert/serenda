## 2026-07-28 (22:45) — Canonical corpus docs: one owner per topic; the superseded design archived

The spec and the population design overlapped in six places. Executed the six agreed
moves -- then re-executed them, because master moved under the branch mid-session.

**The surprise.** The branch was cut at @98a7e6f. By the time it was ready, master
carried four more commits: the canonical corpus BUILT (@fe16311), the D1-D11 rulings
executed on it (@3f2e7b2), and a findings renumber. That landed a SECOND population
doc -- `canonical_corpus_population.md`, the one the built code follows -- beside the
merged `canonical_population_design.md`, both opening "Companion to
canonical_corpus_spec.md". Master had also edited the spec in five of the six places
this branch rewrote. Rebase gave 6 conflict hunks, and three edits were factually
wrong against the built tree (phase-4 module name, the 217,713 gloss, which doc closes
the final-note rule). Stopped before the ff, reported, asked.

**Operator ruling: `canonical_population_design.md` is superseded -- mark and archive.**

Redone against the live pair (SPEC = canonical_corpus_spec.md, POP =
canonical_corpus_population.md):

1. Ownership block at the head of both, naming the single owner of every contested
   topic, plus the rule that a topic with two homes is doc drift.
2. Selection: SPEC section 6 stops restating POP. Its column table (including the
   gate_constant regime master had just written there), reason roster and staleness UX
   are gone; four spec-owned constraints remain, each named to its gate. POP section 6's
   yaml is now the only reason roster and inv 3 reads it.
3. One ruling register: D1-D11 in POP section 7a. The five rulings that existed only in
   the archived doc (D3, D4, D7, D8, D9) are migrated there, each restated as what it
   binds in the BUILT pipeline rather than in the machinery it was ruled against.
4. One measurement register: POP section 0. SPEC keeps only retired-artefact figures and
   says so; the catalogue census now cites POP.
5. SPEC section 15: final-note rule closed (POP 4b). Voice separation restated as the
   real open problem -- phase 3 deferred and unbuilt, tVoice empty. POP section 8a's pin
   -vs-junk tension promoted to a second open item, since settling it is a spec change.
6. One citation style: Sn retired for SPEC/POP-prefixed sections and `inv n`.

Plus the operator's addition: SPEC section 8 now states the execution order -- a
reads-column on the phase table, 0-1-2-4-5-6-7 with 3 free-floating after 2, why it
floats, 7 mandatory after any partial re-run, the re-run invalidation rule, and the
runner that executes the chain. Verified against canonical_build.py, not inferred.

Archive: `docs/archive/canonical_population_design.md` (new directory, mirroring
workflow/archive/) with a SUPERSEDED banner pointing at the live doc and at section 7a
for the rulings. Stale referrers updated: workflow/todo.md's "TWO DESIGNS COLLIDED --
operator must reconcile" section (the collision is resolved; replaced with the outcome),
findings 0205 and 0206.

Not done, filed instead as #0208: 107 `Sn` citations in the canonical build code and
tests. They are not mechanically substitutable -- some name spec sections, some the
population design's, many are bare -- so a blind sweep would point a third of them at
the wrong document. The filename-qualified form (`canonical_corpus_spec.md Sn`, 17
sites) WAS swept, since it is unambiguous.

Checks: validate.py OK (201 findings), lawcheck exit 0, 48 tests across
canonical_certify / canonical_select / corpus_writer_guard pass. No behaviour changed.
