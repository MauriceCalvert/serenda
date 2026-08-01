---
id: 0239
slug: select-prefers-fused-prelude-fugue-encodings
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/canonical_select.py, src/corpus/tools/canonical/selection_rules.yaml, src/corpus/tools/canonical/selection_engine.py
rules: [D003, A007]
blocked_by: []
---

# `canonical_select` prefers a FUSED prelude+fugue file as ordinal 1, so a prelude slice reads the fugue too — and the fugue is counted twice

## Repro

On the 2026-08-01 rebuild (`certify: GREEN`, tNote 3,532,494), over the
`prelude-and-fugue` work genre at ordinal 1 — 77 works, 182 readings, 64 of them with more
than one reading:

```sql
select w.catalog_number, m.ordinal, m.title, m.preferred,
       (select count(*) from tActuator a join tNote n on n.actuator=a.ID where a.movement=m.ID)
from tWork w join tFile f on f.work=w.ID join tMovement m on m.file=f.ID
where w.genre like '%relude%ugue%' and m.ordinal=1
```

> **For 10 of the 77 works the preferred ordinal-1 movement is a file titled
> `Prelude and Fugue No.N in K, BWVxxx` — one file, one movement, holding BOTH pieces —
> while prelude-only readings of the same work sit beside it and are rejected.**

BWV **850, 853, 854, 855, 856, 857, 864, 865, 866, 885**. The worst is BWV 885:

| reading | title | notes | preferred |
|---|---|---|---|
| fused | `Prelude and Fugue No.16 in G, BWV885` | **4,381** | **yes** |
| prelude-only | `1.Prelude` | 518 | no |
| prelude-only | *(untitled)* `bwv0885_01.mid` | 528 | no |

An 8.46x inflation. A consumer asking for "the prelude of BWV 885" gets 4,381 notes of
prelude **and** fugue instead of ~520 notes of prelude.

## The fugue is double-counted, which is a second corruption

Every one of the 10 works ALSO carries a preferred **ordinal 2** `2.Fugue`. So the work's
preferred set is:

    ordinal 1 = fused(prelude + fugue)        ordinal 2 = fugue

The prelude appears once; **the fugue appears twice**. A fugue slice over these works
double-counts, and a whole-work read concatenates the fugue onto itself. This is independent
of the prelude corruption and is not fixed by simply re-ranking ordinal 1.

## Why HIGH

Same shape as [#0232](0232-detect-guesses-the-home-key-instead-of-reading-the-anchored-one.md):
it is silent. The fused movement is internally consistent — correct notes, correct bars,
plausible length — so nothing downstream can notice that a "prelude" is a prelude followed by
a fugue. It biases every prelude statistic (length, cadence position, key-area count, final
cadence) on 13% of the slice, and the prelude slice is exactly what
[#0201](0201-mined-artefacts-derived-from-unrepaired-bach-db.md) /
[#0204](0204-device-schedule-grammars-stale-metre.md) will regenerate the device grammars from.
Regenerating grammar off this corpus bakes the defect into the mined artefacts.

## Root cause direction (NOT yet traced)

`select: 1322 preferred (0 pinned), 0 would change` — selection ran and was stable, so this is
a RANKING defect, not a failure to run. The ranking evidently rewards the fused file. Note the
organ prelude-and-fugue set (BWV 531-560) selects **correctly** — there the shorter
prelude-only reading wins every time — so the rule is not uniformly "prefer longest"; the fault
is specific to how these WTC anthology-derived files score. The likely lever is
`selection_rules.yaml` (A003: the rule is data), and the fix must make "this file holds two
movements of the work" a rejection, not a tie-break.

A movement whose file spans two catalogue movements is arguably an **E4 violation of the same
family the loader already refuses at import** (`multi_work` refusals name exactly this shape at
the work level: *"a file holds movements of exactly one work"*). The loader refuses a file
spanning two WORKS but admits one spanning two MOVEMENTS, and selection then prefers it.

## NOT this finding

BWV **869, 884, 887, 889** also show a preferred ordinal 1 about 2x the shortest reading, but
they are a different question: their preferred reading really is titled `1.Prelude`, and BWV
869 in fact selects *correctly* (it rejects the fused 3,300-note `Prelude and Fugue No.24`).
The 2x there is between two prelude-only editions — probably repeats written out. Recorded so a
naive "preferred is longer than the shortest" heuristic is not mistaken for this defect: that
heuristic reports 14 works, of which only these 10 are fused.

## Reject fixture (E007)

A work offering both a fused `prelude+fugue` reading and a prelude-only reading must select the
prelude-only one, and no work may end up with the same movement content preferred at two
ordinals. Both are checkable as certify invariants over the built DB, which is where they
belong — the current certify is GREEN with this defect present, so it is also a gap in the
gate.

## Renumbered on integration

Filed as 0234; renumbered to 0239 when merging to master, because `s/ornament-collapse` had already landed a different finding on that id (CLAUDE.md: ids may collide across parallel branches and the integrator renumbers). Commit messages on this branch predate the renumber and still name the old id.

## Provenance

Reported unfiled from a previous session (as "12 of 77", naming 8 of the 10 works); re-measured
2026-08-01 against the fresh rebuild, which confirmed the defect, corrected the count to 10,
added BWV 850 and 857, and found the ordinal-2 double-count.

## Resolution

Rebuilt corpus, `certify: GREEN`. **All ten works now prefer a prelude-only reading** (518 to
1,207 notes, against the 1,507 to 4,381 of the fused files), and the fugue is no longer
counted twice.

### Root cause, traced -- it is an ATTESTATION defect, not a ranking-weight one

`tMovement.ordinal_authority` already recorded the answer. Every one of the ten fused readings
carries `single`; every prelude-only sibling carries `filename`. And `single` does not mean
"movement 1" -- it means *this file yielded one window and no source said where it sits*,
which is equally true of a one-movement work and of a whole-work file the markers could not
split.

`file_plan` already knew that, in as many words: it refuses to join a `single` ordinal to the
catalogue for exactly this reason ("joining on it would title a whole English Suite Prelude
because the guess happened to land on 1"). Selection did not, so the distrust stopped at the
catalogue and never reached the choice of reading.

### The rule

A new `stated_ordinal` rule ranks a stated ordinal above an assumed one, ABOVE
`quantise_quality`: a beautifully typeset encoding of the WRONG MUSIC is not a better reading.
Establish what a candidate is, then rank how well it is written. The two stated authorities
(`filename`, `midi_marker`) rank EQUAL -- both make a checkable claim and nothing measured
says one is better -- so it is a boolean, not an order over the roster.

The rule is data (`selection_rules.yaml`), not code, and the constant it derives from moved to
`canonical_constants.UNATTESTED_ORDINAL` now that two phases read it.

### Blast radius, measured BEFORE writing it

Of 505 competition sets with more than one candidate: **102 are all-assumed** (every candidate
equal, so the rule passes the pool straight through -- vacuous, as it must be) and **25 change
hands**. All ten of this finding's works are among the 25. The other 15 are the same disease
in other clothes, and each is visibly right:

* whole **Brandenburg** files (BWV 1047, 1048) preferred over `1.(Allegro moderato)`;
* whole **French Suite** files (BWV 815, 816, 817) preferred over `Allemande`;
* the whole **Magnificat** (BWV 243) over `1.Coro Magnificat anima mea`;
* whole concerto files (BWV 909, 979, 1058, 1061, 1065) over their own first movements;
* **BWV 1080** preferring `Canon 3` as the Art of Fugue's ordinal 1, against two readings of
  Contrapunctus 1 -- which now compete with each other on quality, as they should.

### The double-count closes as a consequence, and is stated as such

The fused reading is no longer preferred at ANY ordinal, so the fugue is no longer preferred
both fused into ordinal 1 and alone at ordinal 2. That is a CONSEQUENCE, not a separate
invariant: content-equality across movements is not cheaply checkable and no such check was
written. What is gated is the cause.

### Reject fixture (E007)

certify's `tMovement.preferred` rule now refuses a preferred movement carrying an assumed
ordinal where a sibling states one. Verified to reject exactly the **25** on the un-fixed
corpus and **0** on the rebuilt one -- and the old corpus passed certify GREEN with all 25
present, which is the gap in the gate this finding names.

`tests/corpus/stated_ordinal_test.py`, 9 checks: the fused-versus-prelude case; both candidate
orderings, so a rule that failed to fire could not pass on the lowest-file-id fallback; the
assumed candidate given the BETTER quantise quality and still losing; both no-op directions;
an operator pin still winning; and the two wiring checks that stop a ranked key naming a
column the selector does not project.

### NOT this finding, and still true

BWV 869/884/887/889 are unaffected, as recorded. Their preferred readings are genuinely titled
`1.Prelude`, and the 2x there is between two prelude-only editions.
