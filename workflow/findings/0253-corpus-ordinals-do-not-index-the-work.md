---
id: 0253
slug: corpus-ordinals-do-not-index-the-work
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/segment_plan.py, src/corpus/tools/canonical/work_identify.py, src/corpus/tools/canonical/selection_rules.yaml
rules: [E007, D010]
blocked_by: []
---

# `tMovement.ordinal` does not index the work for eight works — a foreign work admitted under BWV 988, two numbering schemes fused in BWV 1080, and a 5-note "Prelude" preferred over a 1,690-note one in BWV 995

## How it was found, and the check that finds it again

Written while authoring movement genres into `bach_catalogue.yaml`. The catalogue joins on
`(catalog, number, ordinal)` with no bridging rule (E16), so an ordinal that is not the
movement's position in the work sends a genre to the wrong music. The new checker is

```bash
tools\corpus\catalogue_agreement.cmd
```

Run from the MAIN CHECKOUT; from a worktree set `SERENDA_CORPUS` first. The `.cmd` picks the
checkout's own interpreter -- a bare `python` has no editable install and cannot import
`analysis` or `corpus`.

`src/corpus/tools/canonical/catalogue_agreement.py` + `tests/corpus/catalogue_agreement_test.py`
(9 checks, each building the fault it names). Its rule: **every ordinal the corpus encodes
for a COMPLETELY enumerated work (records 1..n, no gap) must be named by the catalogue.** It
reports 49 unnamed ordinals over 4 works against the 2026-08-02 catalogue. Three more works
are named below that the checker cannot see, because their catalogue records do not exist —
they do not exist *because of* the defect.

## 1. BWV 988 — a different work is admitted under the Goldberg's number

```sql
SELECT ordinal, movement_title, notes, sourceFile FROM vMovement
WHERE catalog_number = '988' AND ordinal IN (1, 2, 15, 32, 34, 35, 47);
```

| ord | title | notes | source file |
|---|---|---|---|
| 1 | *Aria of the Goldberg Variations* (catalogue) | **32** | `… BWV988 … - 14 Canons on the Goldberg Ground.mid` |
| 2 | `2` | 32 | `… - 14 Canons on the Goldberg Ground.mid` |
| 15 | `Variatio 14 a 2 Clav.` | 1390 | `Goldberg Variations_BWV988 (Clavier-Übung IV).mid` |
| 32 | `Aria da Capo` | 1020 | `Goldberg Variations_BWV988 (Clavier-Übung IV).mid` |
| 34 | `Canon 1` | 32 | `Goldberg Variations_BWV988 (Clavier-Übung IV).mid` |
| 47 | `Canon 14` | 336 | `Goldberg Variations_BWV988 (Clavier-Übung IV).mid` |

> **The file named `… - 14 Canons on the Goldberg Ground.mid` is BWV 1087, a different
> work.** Its fourteen marker windows were numbered 1–14 and admitted as BWV 988's movements
> 1–14, where they BEAT the correct whole-work file's own windows 1–14.

The whole-work file's ordinals are **right**: Aria = 1, Variatio 1 = 2, … Variatio 14 = 15,
Aria da Capo = 32. So the Goldberg Variations are encoded correctly and then have their first
fourteen movements — the Aria and Variations 1–13 — overwritten by fourteen canons of another
work. The same fourteen canons then appear a second time at ordinals 34–47, from the markers
at the tail of the whole-work file.

Consequence today: **the catalogue's `BWV 988 ordinal 1, genre: aria` record labels 32 notes
of a canon as the Goldberg Aria.** That record is not wrong about the work; it is defeated by
a foreign file. Note counts are the tell — the Aria is 2,108 notes in the sibling reading.

E4 says a file holds movements of exactly one WORK, and the loader enforces it for files whose
*name* spans two works. Here the filename states one number and encodes another work, which is
the same violation with no textual signal — but the note counts and the marker text
(`Canon 1` … `Canon 14`) both say so.

## 2. BWV 1080 — two numbering schemes, both preferred, Contrapunctus 11 counted twice

| ord | title | notes | source |
|---|---|---|---|
| 11 | `Contrapunctus 11 (triple fugue)` | **6068** | per-movement file (`filename`) |
| 12 | `CONTRAPUNCTUS 11 a 4` | **3034** | whole-work file (`midi_marker`) |

Ordinals 2–11 come from per-movement files, ordinals 1 and 12–24 from the whole-work marker
file, and the two schemes are offset by one from Contrapunctus 11 onward. Because they land on
*different* ordinals, `tMovement.preferred` never puts them in competition and both survive —
the exact shape [#0239](0239-select-prefers-fused-prelude-fugue-encodings.md) closed at ordinal
1 and did not close across ordinals. Ordinals 18–20 (`Soggetto 1/2/3`) and 21–24 (four canons)
belong to no position in the printed Art of Fugue at all.

**No catalogue movement record can be written for BWV 1080** — that is why the family
`--genre fugue` slice cannot include the Art of Fugue, and why 23 of its movements stay empty.

## 3. BWV 995 — a 5-note marker window preferred over a 1,690-note prelude

```sql
SELECT ordinal, preferred, ordinal_authority, notes, path … WHERE catalog_number = '995'
```

| ord | preferred | authority | notes | file |
|---|---|---|---|---|
| 1 | **yes** | `midi_marker` | **5** | `Suite for Lute in G_BWV995 … .mid` |
| 1 | no | `filename` | 1690 | `… - 1.Prelude.mid` |
| 1 | no | `filename` | 1633 | `bwv0995_01.mid` |
| 2 | **yes** | `midi_marker` | **4** | `Suite for Lute in G_BWV995 … .mid` |
| 2 | no | `filename` | 444 | `bwv0995_02.mid` |

The whole-suite marker file splits into EIGHT windows for a six-movement suite; windows 1 and 2
capture 5 and 4 notes and the music slides into later windows, which is why ordinals 7 and 8
exist at all (`Gavotte` 696n, `Gavotte en Rondeau` 1468n — the pair already encoded as ordinal
5's `Gavotte I and II`).

`stated_ordinal` (the #0239 fix) ranks `filename` and `midi_marker` EQUAL — "both make a
checkable claim and nothing measured says one is better" — so the tiebreak fell to
`quantise_quality`, and a 5-note window quantises perfectly. **That is #0239's own diagnosis in
a new place: establish what a candidate IS before ranking how well it is written.** A candidate
holding 0.3% of a sibling's notes at the same ordinal is not a better reading of that movement.

These are the two smallest preferred movements in the corpus (`vMovement` holds exactly two
under 10 notes, and they are these). The catalogue's `prelude` and `allemande` records for
BWV 995 are kept: they are right about the WORK, and ordinals 3–6 join correctly.

## 4. BWV 1033 ordinal 5 — the whole sonata preferred a second time, as `VarFX`

The printed sonata has FOUR movements and the corpus encodes five. Ordinal 5 is titled
`VarFX` — a MIDI track name, not a movement heading — holds 5,015 notes against the
5,672 of the four real movements summed, takes its ordinal from a `midi_marker` (unique in
this work; the other four are `filename`), and carries an internal metre plan
4/4 → 3/4 → 4/4 → 3/4 that reproduces movements 1–4 in order. **It is the un-split
whole-work file admitted a second time, preferred, alongside its own parts**, so every
downstream statistic counts BWV 1033 twice.

## 5. BWV 537 ordinal 5, BWV 619 and BWV 626 ordinal 3 — an email address as a movement

`BWV 537/5` is titled `email - hotjuggle@hotmail.com` (3,471 notes, `midi_marker`) and is the
whole Fantasia and Fugue in one window; ordinals 1 and 2 hold the two movements properly
(1,464 + 2,238 = 3,702). `BWV 619/3` and `BWV 626/3` are both titled
`dalmojr@magiclink.com.br` (22 and 48 notes). A MIDI text event carrying a transcriber's email
is being read as a movement label and then as a movement.

## 6. BWV 901 ordinal 3 — the fughetta encoded twice under two metres

Ordinals 2 (568n, 2/2) and 3 (569n, 4/4) are the same fughetta of a two-movement work, and a
non-preferred reading titled `Praeludium` sits at ordinal 2 duplicating ordinal 1.

## 7. BWV 1079 and BWV 990 — ordinals that index nothing

BWV 1079 (Musical Offering) holds ordinals 1, 2, 3, 4, 5, 9 mixing trio-sonata tempo movements
with canons; the trio sonata is movements 8–11 of the work, so ordinals 1/3/4 cannot be its
Largo/Andante/Allegro *and* be positions in the work. BWV 990 (Sarabande con Partite) holds 16
movements where ordinal 8 is titled `Partita 8` and ordinal 15 `Partita 15`, so either the
Sarabande theme is not encoded or the numbering is off by one; neither can be settled from the
corpus.

## Why HIGH

Silent, like #0239 and #0232. Every one of these movements is internally consistent — plausible
notes, plausible bars — so nothing downstream can notice that "the Goldberg Aria" is 32 notes of
a canon or that "the BWV 995 Prelude" is five notes. And the blast radius is now larger than it
was: the 2026-08-02 pass makes movement genre an addressable slice, so a wrong ordinal is no
longer a wrong title, it is a movement in the wrong `--genre` family.

## What this finding is NOT

It is not [#0252](0252-single-ordinal-movements-can-never-carry-a-catalogue-genre.md), which is
about movements the catalogue may not reach at all. These are movements it reaches and should
not.

## Reject fixtures (E007)

Each is checkable as a certify invariant over the built DB, which is where they belong — the
current certify is GREEN with all of this present, so it is also a gap in the gate:

1. **no two preferred movements of one work may hold the same music** — cheapest sound
   approximation: identical note count AND identical first/last `onset_tick` span. Catches
   BWV 1080/11 vs /12 only if the encodings match, so pair it with (2).
2. **a preferred movement may not hold under 1% of the notes of a rejected sibling at the same
   ordinal.** Rejects BWV 995/1 and /2 and nothing else in the corpus today (verified: the two
   are the only preferred movements under 10 notes).
3. **a movement title may not be an email address** (`\S+@\S+\.\S+`). Rejects BWV 537/5,
   619/3, 626/3.
4. **a marker window count may not exceed the catalogue's movement count for a completely
   enumerated work.** Rejects the BWV 995 eight-window split against six records.

`tools\corpus\catalogue_agreement.cmd` already gates (4)'s consequence from the catalogue
side and is the falsifiable check shipped with this finding.

## Resolution

Four source fixes and the gate that would have caught all of them (@c1cdcbe8), then one
rebuild.

**`is_complete` requires n > 1** -- one predicate, two consumers, and the root cause of two
opposite failures on the same work. A lone `ordinal: 1` record names a POSITION, not a count
(#0252's argument on the catalogue side). Read as a complete list, the agreement gate reported
BWV 988's encoded ordinals 2..47 as 46 `unnamed` errors, and the count oracle would have
derived `expected = 1` and REFUSED the Goldberg's own 47-window whole-work file, collapsing the
work to one unsegmented movement. Measured: of 160 completely enumerated works exactly two
enumerate with one record.

**The count oracle is wired.** `plan_marker_windows`' `expected` parameter had one production
caller passing `None`, so `movement_rules.yaml` documented a count check that did not exist.
Measured over every marker file under a completely enumerated work: it rejects exactly BWV 537
(5 markers vs 2), BWV 901 (4 vs 2), BWV 995 (8 vs 6) and BWV 1033 (5 vs 4) -- the four faults
this finding names -- and leaves BWV 526 (3/3) and BWV 1007 (7/7) alone.

**A `substantial` selection rule**, ranked below `stated_ordinal` and above `quantise_quality`.
`quantise_quality` cannot see identity and its failure mode is perverse: a five-note marker
window quantises PERFECTLY, so the smaller the fragment the better it scores. One order of
magnitude (#0254's criterion), measured: 11 of 505 multi-candidate sets change hands and every
one is a defect named here or in #0254. The rule order is load-bearing -- BWV 815's 416-note
Allemande legitimately beats a 9,065-note whole-suite file, which is #0239's fix, and a
substance rule above `stated_ordinal` would undo it.

**A transcriber's email is not a movement label** -- one more `marker_junk` pattern.

**Certify invariant 15** gates all four over the built DB and takes the catalogue as a second
input. **Proven to reject** on the pre-fix corpus: BWV 995/1 and /2 as fragments, 7 email
titles, 1 over-split file. Section 15a is EXACT over the `(onset_tick, midiNote)` stream rather
than the count-and-span approximation sketched above, which false-positives: BWV 142's arias
*Jesu, dir sei Dank* and *Jesu, dir sei Preis* both hold 1,876 notes over ticks 0..15,168 and
are different music.

**After the rebuild, certify is GREEN and invariant 15 reports 0 violations.**

### Not fixed, and named rather than glossed

* **BWV 988's foreign file.** `… - 14 Canons on the Goldberg Ground.mid` is BWV 1087 and still
  loads under BWV 988's number; the count oracle cannot see it (a one-record catalogue attests
  no count) and no textual signal distinguishes it. What IS fixed is its consequence: its
  32-note windows no longer beat the Aria's 2,108, because the `substantial` rule refuses a
  fragment. The spurious ordinals remain.
* **BWV 1080's two numbering schemes**, **BWV 1079** and **BWV 990** -- the finding already
  says neither can be settled from the corpus.
