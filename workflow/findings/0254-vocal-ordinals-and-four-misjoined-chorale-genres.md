---
id: 0254
slug: vocal-ordinals-and-four-misjoined-chorale-genres
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/segment_plan.py, src/corpus/tools/canonical/plan_titles.py, src/corpus/tools/canonical/selection_rules.yaml
rules: [E007, L021]
blocked_by: []
---

# 4 of the 25 shipped `chorale` genres are on the wrong music, and BWV 248's ordinals are part-local — the vocal families cannot be authored until this is fixed

## The falsifier, and it is arithmetic

A four-part chorale verse is 40–130 quarters long. Measured over every movement the
catalogue currently labels `chorale`:

```sql
SELECT catalog_number, ordinal, notes, ordinal_authority,
       ROUND((SELECT MAX(n.rawOffset) - MIN(n.rawOffset)
              FROM tNote n JOIN tActuator a ON a.ID = n.actuator
              WHERE a.movement = v.ID) * 4, 1) AS span_quarters
FROM vMovement v WHERE v.genre = 'chorale' ORDER BY span_quarters;
```

| BWV/ord | notes | span (quarters) | authority |
|---|---|---|---|
| **248/9** | 55 | **11.5** | `midi_marker` |
| 137/5 | 145 | 38.0 | filename |
| … 22 rows between 41 and 131 … | | | |
| **227/1** | 8303 | **1892.0** | filename |

> The other 23 span 38 to 131 quarters. **BWV 248/9 is 11.5 and BWV 227/1 is 1,892.**
> An eleven-quarter chorale verse does not exist, and neither does a 473-bar one.

BWV 227/1 is a whole-motet (or multi-movement) file wearing the ordinal-1 chorale label;
printed BWV 227/1 is a four-part chorale of about 24 bars. BWV 248/9 is a Part-V fragment.

## BWV 248 — the ordinals are PART-LOCAL, and the chorale index was joined to them anyway

The corpus holds three BWV 248 files: Part I (one movement), Part IV (three) and Part V
(fifteen marker windows). The catalogue uses the continuous 1–64 numbering. The marker
windows are numbered **1–15 within Part V**, which is continuous 43–53 — and 15 windows for
11 movements means the encoder split movements into SECTIONS as well (window 3, `Coro`, is
392 notes over 23 quarters; window 9 is 55 notes over 11).

Four ordinals collide, each pairing two entirely different movements, arbitrated by
`preference_reason = 'quantise_quality'` — encoding tidiness, which cannot see identity:

* ordinal 1 — Part IV's opening chorus (continuous 36) beat Part V's (continuous 43);
* ordinal 4 — a 7-quarter Part-V recitative beat the 338-quarter aria *Bereite dich, Zion*;
* ordinal 6 — a 38-quarter recitative beat the 460-quarter aria *Ich will nur dir zu Ehren leben*;
* ordinal 7 — a 45-quarter chorale beat *Jesus richte mein Beginnen*.

**Three genuine movements are therefore invisible in `vMovement`.** That is data loss, not
mislabelling. And because the chorale index is keyed on the continuous numbering, corpus
rows 248/5, /9 and /12 now carry the title, genre, key, scoring and date of Part I and
Part II chorales that are not the music in those rows.

## The other ordinal breaks, each corroborated by metre or span

| work | break | corroboration |
|---|---|---|
| BWV 150 | off by one throughout (corpus 2–8 = printed 1–7) | corpus 2 is 4/4 and the printed Sinfonia is common; corpus 8 is 3/2 and the printed Ciacona is 3/2 |
| BWV 202 | 11 markers for 9 movements; 1–3 are one aria's da-capo sections, 4–11 shift by +2 | corpus 5 is 12/8 = printed 3; corpus 9 is 3/8 = printed 7 |
| BWV 152 | the only file is printed movement 6 (a duet) sitting at ordinal 1 labelled `Chorus` | BWV 152 contains no chorus at all |
| BWV 201/9 | the file is **BWV 207a/9**, a different work | BWV 201 has 15 movements, none a chorale, and no such text |
| BWV 230 | preferred ordinal 1 is the whole three-movement motet (982 quarters); ordinal 3 duplicates its tail | same shape at BWV 151/1 |
| BWV 225 | corpus ordinal 4 is printed movement 3 of a three-movement motet | |
| BWV 11 | the final chorale sits at ordinal 9; the catalogue numbering is 11 | metre 6/4 matches, so the music is right and the number is wrong |

`ordinal_authority` predicts the failure rate: `filename` ≈ 6% wrong over 154 vocal
movements, **`midi_marker` 32 of 67 wrong (48%)**, and `single` is a default rather than
evidence (right by luck for BWV 118/228/229, wrong for 151/152/207/230).

**The two Passions are clean** — BWV 244's 18 preferred movements and BWV 245's 30 are all
correct in the NBA 1–68 / 1–40 numbering, corroborated per movement by metre.

## The title is not evidence of the type, and the rate is measurable

Exhaustive audit of all 43 genre-less movements whose corpus title contains
Chorus/Coro/Chorale/Choral: **9 outright type errors (21%)**, in both directions —
BWV 6/1 titled `Chorale` is a chorus, BWV 22/5 titled `Chorus` is a chorale, BWV 140/4
titled `Chorus` is a chorale, BWV 211/10 titled `Chorale` is a trio. German *Chor* and
*Choral* are one letter apart and the tagger conflated them both ways. Outside the choral
family the rate is ~2% over ~60 checked (BWV 28/2, titled `Aria`, is a chorale-motet).

That 21% is why the vocal families are **left empty** rather than authored: it is far above
anything that can be written blind, and it is exactly the sin
`analysis/io/selection.py` refuses at read time.

**OPERATOR RULING 2026-08-02: leave the vocal families empty.** The vocal type words are out
of `genre` entirely — not deferred, decided. If the type is ever wanted it goes in a new
movement field beside `scoring: SATB`. This finding therefore stands on its remaining half:
the ordinal breaks and the four mis-joined `chorale` rows are still defects to fix, and fixing
them does not reopen the vocabulary question.

## Related: an unparseable movement number defaults to ordinal 1

Files whose names carry a compound or lettered movement number — BWV 245
`16abcde`, `21abcdef`, `30.Aria…; 31.Recitative…`, BWV 244 `48.Recitative…; 49.Aria…` —
land at ordinal 1, making ordinal 1 a dumping ground that collides with the real movement 1.
Same mechanism as `ordinal_authority = 'single'`. The loader already refuses a filename
stating a SUB-movement letter (`FILE_UNPOSITIONED`, POP D3); it should refuse these too
rather than invent an ordinal.

## What was done about it, and what was deliberately NOT

**Not retracted.** The four suspect `chorale` records are TRUE about their works — BWV 248
movement 5 is the chorale *Wie soll ich dich empfangen*, BWV 227 movement 1 is a four-part
setting of *Jesu, meine Freude*. The defect is that the corpus's ordinal 5 is not movement 5
and its ordinal-1 file is not movement 1. Deleting a true catalogue record to compensate for
a corpus mis-join fixes a symptom in the wrong layer, and it would lose the fact. The fix
belongs in segmentation and selection.

**Authored anyway**, because they add no vocabulary and their ordinals verify: BWV 227/6
`fugue` (Wikipedia's movement table calls it a fugue; span 141 quarters) and BWV 156/1
`sinfonia` (printed heading; ordinal 1 correct).

**Excluded from any vocal authoring until re-ordinalled**: BWV 248 (all 15), 150 (all 7),
202 (all 11), 152, 201, 207/1, 225, 227/1, 230, 151, and the ordinal-1 dumping-ground rows
in 244 and 245.

## Reject fixtures (E007)

1. **a movement carrying `genre = 'chorale'` may not span outside 30–200 quarters.** Rejects
   BWV 248/9 (11.5) and BWV 227/1 (1,892) and nothing else in the corpus today — verified
   against all 25 rows.
2. **`quantise_quality` may not arbitrate between candidates whose spans differ by an order
   of magnitude.** Rejects the four BWV 248 collisions and BWV 230's. It is the same
   principle finding [#0239](0239-select-prefers-fused-prelude-fugue-encodings.md) settled
   for ordinals and [#0253](0253-corpus-ordinals-do-not-index-the-work.md) restates for note
   counts: establish what a candidate IS before ranking how well it is written.
3. **a file whose name states a compound or lettered movement number is refused**, not
   defaulted to ordinal 1. Rejects the five named above.

## Provenance

Measured 2026-08-02 against `corpus/canonical.db` by the movement-genre authoring pass; the
choral-family audit is exhaustive over the 43 rows, the aria/recitative sample is ~60, and
the two span outliers were re-measured directly before filing.

## Resolution

The ordinal half is implemented (@c1cdcbe8); the vocabulary half was already ruled (leave the
vocal families empty) and is untouched.

**Fixture 2 -- `quantise_quality` may not arbitrate between candidates an order of magnitude
apart** -- is the `substantial` selection rule (see #0253's Resolution). It moves BWV 248/4 and
/6 off the recitative that beat a 338- and a 460-quarter aria, and BWV 1079/2 and BWV 596/2 off
their fragments.

**Fixture 3 -- a compound or lettered filename is REFUSED, not defaulted to ordinal 1.** The
combined-movement guard already existed in `descriptive_ordinal` and was SILENT: it withheld an
ordinal, correctly, and the file then fell through to `single` at ordinal 1, making ordinal 1 a
dumping ground colliding with the work's real first movement. Nine files; measured, all nine
are non-preferred today, so refusing them loses no music any consumer reads. `_SUB_POSITION`
also learns the lettered-run form (BWV 245's `16abcde`, `21abcdef`), anchored to the segment's
END because the loose `\d+[a-z]+\b` also matches `1er Menuet` and would refuse real music.

**Fixture 1 -- the chorale span -- ships as a certify REPORT, not a violation, and the reason
is a measurement this finding could not have made.** #0252's rule 2 widened `--genre chorale`
from the 25 movements audited here to 83, by admitting 58 organ chorale SETTINGS whose length
carries no such expectation: 21 of them span 204 to 1,003 quarters. Applied to the whole
family the check would name 21 pieces of correct data and teach an operator to ignore it, so it
is scoped to record-derived genres (`ordinal_authority <> 'single'`, which is rule 2's own
precondition) -- where it names BWV 248/9 (11.5 quarters) and BWV 227/1 (1,892) and nothing
else, exactly as measured here.

It is a REPORT because neither can be fixed from here and this finding rules out the fix that
would silence it: deleting a true catalogue record to compensate for a corpus mis-join puts the
repair in the wrong layer and loses the fact. Failing the build on it would leave the MANDATORY
gate permanently red on a defect with no available fix, which trains an operator to force past
it. It is said out loud on every certify run and goes away by itself when BWV 248 is
re-ordinalled.
