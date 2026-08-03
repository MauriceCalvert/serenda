---
id: 274
slug: goldberg-and-art-of-fugue-movement-genres-unenumerated
severity: low
disposition: implemented
scope: docs/Tier6_Reference/bach_catalogue.yaml
rules: []
blocked_by: []
---

# BWV 988 and BWV 1080 state movement forms in their titles that the catalogue does not record

## Repro

```bash
.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:corpus/canonical.db?mode=ro',uri=True); print(*c.execute(\"select catalog_number,ordinal,genre,movement_title from vMovement where catalog_number in ('988','1080') and genre='' order by catalog_number,ordinal\"),sep='\n')"
```

Both works carry `movements: 0` in `bach_catalogue.yaml` (BWV 988 has a single record, its
Aria), so `_catalogue_genre` withholds and every remaining movement reads `genre = ''`. Their
titles name real forms the vocabulary already declares:

**BWV 988** — the DB ordinal is the variation number **plus one**, uniformly (ord 4 =
`Variatio 3 ... Canone all'Unisono`, ord 13 = `Var.12`, ord 22 = `Variatio 21 Canone alla
Settima`, ord 31 = `Var.30`, ord 32 = `Aria da Capo`). Thirteen movements name a form:

| ordinal(s) | n | genre |
|---|---|---|
| 4, 7, 10, 13, 16, 19, 22, 25, 28 (vars 3, 6, 9, 12, 15, 18, 21, 24, 27) | 9 | `canon` |
| 11 (var 10, Fughetta) | 1 | `fughetta` |
| 17 (var 16, Ouverture) | 1 | `overture` |
| 31 (var 30, Quodlibet) | 1 | `quodlibet` |
| 32 (Aria da Capo) | 1 | `aria` |

The other 18 variations state no form and must stay `''`: `variation` is a container
(operator ruling 2026-08-03), and var 22's `Alla breve` is a metre mark.

**BWV 1080** — ordinals 1–16 are `Contrapunctus n` (`fugue`; the vocabulary already spells
`contrapunctus` as an alternate), 21–24 are `CANON in Hypodiapason alla Ottava` and siblings
(`canon`). Ordinals 18–20 are `Soggetto 1..3` — bare subjects, not fugues, and they stay `''`.

## Why this is not a patch

Adding movement records changes what `catalogue_agreement.is_complete` sees, and for BWV 988
that is actively dangerous — the predicate's own docstring measures it:

> `file_plan._expected_movements` would have derived `expected = 1` for BWV 988 and
> `plan_marker_windows` would then have REFUSED the Goldberg's own whole-work file — 47 marker
> windows against an attested 1 — collapsing the entire work to a single unsegmented movement.

Enumerating BWV 988 as 32 movements re-creates exactly that shape, because the corpus holds
**47** ordinals under BWV 988 and ordinals 34–47 are titled `Canon 1`..`Canon 14`. Those are
**BWV 1087** — the *Vierzehn Kanons über die ersten acht Fundamentalnoten der Aria*, which the
catalogue lists as its own work (`number: '1087'`, `movements: 0`). They are misfiled, and any
enumeration of BWV 988 collides with them.

So this finding is really two:

1. **BWV 1087's canons are filed under BWV 988.** That must be fixed first, or enumerating
   BWV 988 trips certify invariant 15d (`_over_enumerated`).
2. **Then** the movement records above can be added, for both works, and verified by a
   rebuild — which must run from the main checkout, since `corpus/` is not in a worktree.

## Not blocked on

The vocabulary itself. `canon`, `fughetta`, `overture`, `quodlibet`, `aria` and `fugue` are
all declared in `genre_vocabulary.yaml` with `container = 0`, so every value this finding
needs is already legal. Only the catalogue records and the BWV 1087 misfiling are outstanding.

## Resolution

The BWV 1087 misfiling is **#0275**, fixed in the load pass and landed in this same commit
(the two share one rebuild). `blocked_by` named 273, which was wrong — #0273 is BWV 817's
fused dance window and touches neither work. The real blocker was always the misfiling this
finding's own body describes.

Records authored in `bach_catalogue.yaml`. The two works took OPPOSITE decisions on
enumeration, and the difference is the point:

**BWV 988 — enumerated COMPLETELY, 1..32.** With #0275's terminator fix the Goldberg's
whole-work file plans exactly 32 marker windows, so a complete enumeration is not merely
safe but turns the count oracle ON for the work: `_expected_movements` now attests 32 and
any future mis-segmentation is refused instead of admitted. That is the shape this finding
warned about, and #0275 is what made it correct rather than catastrophic. Genres exactly as
tabled — 9 `canon`, 1 `fughetta`, 1 `overture`, 1 `quodlibet`, `aria` at 32 — with the
other 18 variations formless. Verified independently: the file's own marker texts name the
canons at windows 4, 7, 10, 13, 16, 19, 22, 25, 28, matching the table row for row.

**BWV 1080 — enumerated SPARSELY, and deliberately so.** Ordinals 1..16 `fugue`, 21..24
`canon`, 17..20 no record. The ordinal-17 gap this finding said to investigate is a
**heading holding no notes**: window 17 is `CONTRAPUNCTUS 14 Unvollendete Fuge a 3 Soggetti`,
whose music is the three `Soggetto` windows that follow it, and window 25 is likewise
`ANHANG: CONTRAPUNCTUS 13 Rectus = Alio modo Fuga a 2 Clav.` with 0 notes. Both are dropped
by E10, which is why the corpus holds 1..16 and 18..24. So the whole-work file plans **25**
markers, not 24 — enumerating 1..24 would attest 24 against 25 and REFUSE the file outright,
and enumerating 1..25 would write a publisher's page layout into the reference catalogue as
though the Art of Fugue had 25 movements. Neither is true. The record therefore states only
the forms it knows, and states no titles at all: the work's two numbering schemes disagree
(#0253), a catalogue title ranks above both sources (E15), and writing one would pick a
winner on no evidence.

Also authored in the same pass, the two works the operator named and the fantasia:

* **BWV 838** — ordinals 1 `allemande`, 2 `courante`, titles from the movements' own track
  names.
* **BWV 563** — ordinal 1 `fantasia`, ordinal 2 titled `Imitatio` with **no genre**. Which
  movement is which was verified against the texture rather than read off the work title,
  since both corpus movements carry an empty title and position attests nothing: movement 2
  opens with a four-voice fugal exposition (entries at offsets 0.25 / 1.75 / 3.25 / 8.50 on
  pitches 71, 66, 59, 54, alternating subject `[+2,+1,-1,-2,+7]` with tonal answer
  `[+2,+2,-2,-2,+5]`), while movement 1's four voices all begin together at offset 0.
  `tMovementClass` does not separate them — both read `binary` / `homophonic` at identical
  confidences — so the theme entries are the whole of the evidence, and they are decisive.

**BWV 1087 — 14 records, all `canon`, enumerated 1..14.** Not in this finding's original
scope because the work held no movements to describe; #0275 gave it fourteen, and they
arrived formless. Authored rather than left, because the genre does not depend on settling
which canon is which: the source titles its windows `1`..`14`, there are exactly fourteen,
and the work is *14 Canons on the first eight notes of the Goldberg ground* — so movement N
is a canon whatever the mapping. The file's own text events describe all fourteen besides.
No titles, for the same reason BWV 1080 gets none: the descriptions sit in a block of text
events all at tick 0, so nothing attests which belongs to which window.

**`imitatio` is put to the operator, not decided.** It is not in `genre_vocabulary.yaml`;
adding a term is a deliberate decision. `fugue` would claim more than the source does — an
Imitatio is a short imitative piece, not a worked fugue — so BWV 563/2 is titled and left
formless until ruled on.
