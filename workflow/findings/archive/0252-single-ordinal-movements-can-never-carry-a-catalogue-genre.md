---
id: 0252
slug: single-ordinal-movements-can-never-carry-a-catalogue-genre
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/file_plan.py, docs/Tier6_Reference/bach_catalogue.yaml
rules: [L017, L021]
blocked_by: []
---

# 230 movements can never carry a catalogue genre, title or key — `file_plan` refuses to join a `single` ordinal, and that is the entire invention/sinfonia/fugue/prelude tier

## Repro

Measured 2026-08-02 against `corpus/canonical.db` (1,322 preferred movements):

```sql
SELECT ordinal_authority, COUNT(*) n, SUM(genre <> '') with_genre
FROM vMovement GROUP BY 1 ORDER BY 2 DESC;
-- filename     928   186
-- single       230     0      <- not one, and not one is reachable
-- midi_marker  164     6
```

> **Every `single`-ordinal movement in the corpus carries an empty genre, and no edit to
> `bach_catalogue.yaml` can change that.** `file_plan.plan_file` line 155 reads
>
> ```python
> record = catalogue_movements.get(ordinal) if authority != _UNATTESTED else None
> ```
>
> so a movement whose ordinal came from `single` never sees a catalogue record at all —
> not its genre, not its title, not its key.

227 works are single-movement-with-`single`-authority. Grouped by their work genre, the
blocked movements are exactly the families a genre slice most wants:

    55 chorale   26 prelude   25 fugue   15 sinfonia   15 invention   10 menuet
     7 fantasia   6 canon      6 aria     4 trio        4 toccata      4 polonaise
     4 motet      4 duet       4 allemande   3 song   … and 21 with no work genre

That is **17.4% of the corpus**, and it includes all fifteen Inventions (BWV 772–786), all
fifteen Sinfonias (BWV 787–801), the twenty-five standalone Fugues (BWV 574–581, 945–962,
1000) and the twenty-six standalone Preludes (BWV 567–569, 921–943, 999).

## Why the rule exists, and why it is right as far as it goes

`file_plan`'s own comment states it:

> A `single` ordinal MAY NOT reach the catalogue: joining on it would title a whole English
> Suite "Prelude" because the guess happened to land on 1.

`single` does not mean "movement 1". It means *this file yielded one window and no source
said where it sits* — equally true of a one-movement work and of a whole-work file the
markers could not split. Finding [#0239](0239-select-prefers-fused-prelude-fugue-encodings.md)
traced the same distrust into SELECTION and was right to. Nothing here argues for removing
the refusal.

## What it costs, and why that cost is now visible

It was invisible while the catalogue enumerated 162 works. The 2026-08-02 movement-genre
pass raised that to 287 works and 718 records, and the ceiling appeared: of the 900 corpus
movements with no genre and a reachable ordinal, **828 are BWV/BWV Anh and can be
authored; the other 230 cannot be reached at all.** Authoring records for them is not
merely wasted — it is misleading, because the file would assert a genre the build silently
drops, and `--list-genres` would keep reporting the smaller number with no explanation.

The corpus already computes the missing fact under another name. `interpret_occasion.occasion`
takes the movement's form from its title and, failing that, **from the work's genre where
that genre is not a multi-movement container** — precisely "a single-movement work's genre
is its movement's genre". So the ruling exists at the interpret layer and is absent at
`tMovement.genre`, which is the addressable one.

## OPERATOR RULING 2026-08-02 — rule 2, work-genre inheritance

**Rule 2 is adopted.** A file planning exactly one movement, where the catalogue divides
the work into no movements, takes the work's genre unless that genre is a container. No
new catalogue records.

The reasoning that decided it, recorded so it is not re-litigated:

* **Rule 1's extra reach is illusory.** Rule 2 misses 41 movements — but 20 are containers,
  which rule 1 must refuse too, and 21 have no work genre, so rule 1 reaches them only by
  hand-authoring a genre that does not exist yet. Authoring the WORK genre instead lets
  rule 2 carry it: one edit rather than two. Rule 1 buys no reach that rule 2 lacks.
* **L017 decides the tie.** Rule 1's 227 records "assert nothing the work genre does not
  already say" — duplicating a fact, against single-source-of-truth. Rule 2 propagates it.
* **The rule already exists one layer up.** `interpret_occasion.occasion` falls back to the
  work's genre where that genre is not a container. Rule 2 moves an already-ruled behaviour
  to the addressable column; rule 1 would build a parallel mechanism beside it.

**The accepted risk, stated plainly:** rule 2's safety is a DENYLIST (`_CONTAINERS`), where
rule 1's would have been an allowlist. A container genre missing from that list means a
multi-movement work in one unsplit file silently inherits a wrong genre. This is why the
ordering constraint is real rather than bureaucratic:
**[#0261](0261-interpret-occasion-splits-compound-work-genres.md) must land BEFORE this**,
or its 88 silent interpretation mislabels become a `--genre prelude` slice containing
fugues. The three reject fixtures below are the other half of that guard.

## Fix direction (RULED: rule 2 — above; needs #0261 first, then the single rebuild)

The discriminator the refusal needs is already in `plan_file`'s hands: it receives
`catalogue_movements` and already computes `divided=bool(catalogue_movements)` for the key
rule. Two candidate rules, in increasing order of nerve:

1. **Complete-list join.** A `single` ordinal may join the catalogue where the catalogue's
   record set for that work is COMPLETE (ordinals 1..n with no gap) *and* n == 1. Then "the
   file is the work" and "the record is the work's only movement" agree, and ordinal 1 is
   not a guess between several movements — there is only one. A whole-English-Suite file
   still does not join, because BWV 806 enumerates ten. Cost: it needs the catalogue to
   enumerate a one-movement record for each of the 227 works, which is 227 records that
   assert nothing the work genre does not already say.
2. **Work-genre inheritance.** Where a file plans exactly ONE movement and the catalogue
   divides the work into no movements, the movement takes the work's genre unless that
   genre is a container (`interpret_occasion._CONTAINERS`). No new records at all; it is
   the interpret-layer rule moved to where the addressable column is. This is not
   "guessing from the section" — the header's prohibition — because a single-movement
   work's genre and its movement's genre are the same fact, not an inference.

`_CONTAINERS` would need one addition either way: `prelude-and-fugue`, `fantasia-and-fugue`,
`toccata-and-fugue` and their fughetta variants are containers too, and BWV 551 and 898 are
exactly the case — one unsegmented file holding both halves, which is neither a prelude nor
a fugue.

## Reject fixture (E007)

Whichever rule is chosen ships with fixtures it must refuse:

* a `single` movement of a work the catalogue enumerates with more than one movement must
  NOT take the ordinal-1 record's genre (the whole-English-Suite case, and the BWV 551
  prelude-and-fugue case);
* a `single` movement of a work whose genre is a container must NOT take the work genre;
* a `single` movement of a one-movement work whose genre is a form MUST take it — the
  no-op direction, so a rule that never fires cannot pass.

## Measured consequence if fixed

At the 2026-08-02 catalogue state, rule 2 alone would carry a genre to **189 of the 230** —
the other 41 being the 21 whose work states no genre either, plus the 20 whose work genre is
a container. That takes movement-genre coverage from the projected 513/1,322 to
**702/1,322 (53%)** with no further authoring, which is more than the whole 2026-08-02
authoring pass delivered (321).

```sql
SELECT COUNT(*) FROM vMovement
WHERE ordinal_authority = 'single' AND genre = '' AND COALESCE(work_genre, '') <> ''
  AND work_genre NOT IN ('suite','partita','sonata','cantata','mass','passion','oratorio',
                         'magnificat','motet','trio','song','concerto','variation',
                         'prelude-and-fugue','fantasia-and-fugue','toccata-and-fugue',
                         'prelude-and-fughetta','fantasia-and-fughetta',
                         'prelude-and-partita','allemande-and-courante');
-- 189
```

## Resolution

**Rule 2 implemented** (@abe3df7a). `file_plan._catalogue_genre` gives a movement its WORK's
genre where the file plans exactly one sounding window, the catalogue divides the work into
no movements, no source ATTESTED the window's position, and the work genre is not a
container.

**The ordering constraint was satisfied, not skipped.** The ruling requires #0261 to land
before rule 2, because rule 2 moves the container set onto `tMovement.genre` -- the
addressable column -- and 88 silent interpretation mislabels would have become a
`--genre prelude` slice containing fugues. Both landed in `abe3df7a`, one commit, so the
window never opened.

**The container predicate is STRUCTURAL, not a denylist, and that changes the risk profile of
the ruling.** The ruling states its accepted risk plainly: *"rule 2's safety is a DENYLIST
(`_CONTAINERS`), where rule 1's would have been an allowlist. A container genre missing from
that list means a multi-movement work in one unsplit file silently inherits a wrong genre."*
Both this finding and #0261 proposed ENUMERATING the compound genres, and the enumeration is
what carried that risk.

`canonical_constants.is_work_container` matches the `-and-` CONNECTIVE instead: a genre naming
two forms names the WORK, whatever the two are, so a tenth pair needs no edit. The enumeration
would already have been short -- `tWork.genre` holds NINE compound genres and #0261 listed
seven, because `trio-and-fugue` and `ciacona-and-fugue` carry no PREFERRED movement and a
`vMovement` query does not see them. Matching the connective rather than the punctuation also
keeps `chorale-prelude` propagating, which names ONE form.

What remains a denylist is the single-word set (`suite`, `partita`, `sonata`, `cantata`, …,
plus `concerto` and `variation` added at #0261) -- small, closed, and about container WORDS
rather than a combinatorial family. The staleness the operator weighed and accepted applied to
the compound half, and the compound half no longer has a list that can go stale.

The `attested` gate is the one the finding did not name, and it is measured rather than
reasoned: without it the rule fires on 73 further movements and every one is wrong -- the
French Overture's Courante, Gavotte, Passepied, Bourrée and Gigue all become `overture`, and
BWV 910-916's toccata sections all become `toccata`, the family the catalogue header
deliberately left empty. A `filename` ordinal SAYS "I am movement N of something", which
contradicts "the work is one movement".

The container predicate is `canonical_constants.is_work_container`, shared with the interpret
layer -- a second copy would be a second source of truth, and this is the copy that writes the
addressable column.

**Measured, on the rebuilt corpus:** movement genre 523 → **715 of 1,313 (54.5%)**, the
vocabulary 35 → 39 strings. The families the finding named as unreachable are reachable:
`invention` 0 → 15, `sinfonia` 0 → 17, `prelude` 100 → 126, `fugue` 101 → 126.

**A consequence the finding did not anticipate, recorded because a banalyser user must know
it:** rule 2 widened `--genre chorale` from 25 movements to 83 by admitting 58 organ chorale
SETTINGS (the Leipzig chorales, the Orgelbüchlein, the Schübler). Those are legitimately long
-- 21 span 204 to 1,003 quarters -- so #0254's 30-200-quarter falsifier no longer isolates a
defect over the whole family and is scoped to record-derived genres. `--genre chorale` now
means "a chorale setting OR a four-part chorale verse", which are two different musical
objects under one word.
