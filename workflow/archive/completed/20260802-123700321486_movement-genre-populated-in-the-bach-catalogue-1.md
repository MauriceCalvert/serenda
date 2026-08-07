## 2026-08-02 (12:37) — Movement genre populated in the Bach catalogue -- 192 -> 523 projected, and the three ceilings that stop it going further

The task: `tMovement.genre` was empty for 1,130 of the corpus's 1,322 movements, so
`--genre prelude` returned 16 movements and not one was a Well-Tempered Clavier prelude.
The genre is never inferred (`analysis/io/selection.py`: 883 of 1,322 titles come from a
filename or a MIDI track name, one is an email address), so the fix belongs in
`docs/Tier6_Reference/bach_catalogue.yaml`, at source. This is that pass.

## Measured, before and after

The corpus was NOT rebuilt (1.4 GB, shared, operator-gated). The join is a lookup with one
precondition, so it is projected exactly instead, by a new tool:

    tools\corpus\catalogue_agreement_cli.py

| | before | after |
|---|---|---|
| catalogue works enumerating movements | 162 | **290** |
| movement records / with a genre | 356 / 353 | **730 / 686** |
| corpus movements carrying a genre | 192 of 1,322 | **523 of 1,322 (39.6%)** |
| movement-genre vocabulary | 26 strings | **35** |
| `--genre prelude` | 16, none of them WTC | **100, incl. ALL 48 WTC preludes** |
| `--genre fugue` | 2 | **101** |

`fantasia` 1 -> 12, `sarabande` 24 -> 37, `courante` 22 -> 36, `allemande` 23 -> 35, plus
nine new words: fughetta, variation, siciliano, loure, chaconne, forlane, badinerie,
rejouissance, polonaise.

## The rule, stated once and applied everywhere

A movement record carries a genre where the source names a FORM and none where it names a
TEMPO. That is the 2026-07-30 ruling read forwards as well as backwards: "Adagio" is not a
genre, and "Siciliano", "Giga" and "Fuga" are, wherever they appear -- including inside a
concerto. A tempo-named movement keeps its `title` and states no `genre` (the shape BWV 526
already used). Second rule: **a fused span is neither of the forms it fuses** -- BWV 561,
565/1, 582, 551 and 898 hold prelude AND fugue as one movement and get no genre at all.

## Corroboration

prelude-and-fugue (74 works) rests on three independent legs, not on the filename ordinal:
the BWV sub-numbering (534/1 Prelude, 534/2 Fugue); the corpus's own sibling READINGS,
where an untitled preferred movement usually has a non-preferred sibling at the same ordinal
titled '1.Prelude' or '2.Fugue', and where no reading anywhere in the family puts a fugue at
ordinal 1; and the notes themselves -- the solo lead-in before the first two-note overlap is
longer at ordinal 2 in **84 of 93 works**, median 2.5 whole notes against **0.000** at
ordinal 1. That is a fugal subject entry and nothing else; the nine exceptions are all free
preludes that open with a single-line flourish (BWV 543, 903, 907, 908, 944).

Suites, partitas and the orchestral ouvertures were sourced per work from Wikipedia and
IMSLP and each ordinal checked against the corpus's metre, span and note count.

## Refused, and why

* CONCERTO (121 mv) and TRIO SONATA (21 mv) -- movement names are tempo marks.
* The KEYBOARD TOCCATAS BWV 910-916 -- continuous pieces the corpus split into sections
  that do not match the printed ones; BWV 912 is TRUNCATED (46% of the work absent,
  including the only section with a form name) and BWV 915's ordinal 1 contains its
  ordinal 2.
* BWV 988, 1080, 1079, 990 -- the corpus's ordinals do not index the work (finding 0253).
* The VOCAL type words (recitative, chorus, arioso, duetto, terzetto, vocal `aria`) --
  199 of 203 movements left empty. They are scoring-and-function labels, not forms; the
  corpus title is 21% wrong in the choral family over an exhaustive 43-row audit, in both
  directions; and writing 'chorus' would spend the one slot the column has on the word that
  hides the real form (chorale fantasia, permutation fugue, da capo aria). If the vocal type
  is wanted it belongs in a NEW field beside `scoring: SATB`. **Operator decision.**
  Two vocal movements ARE authored because they name a form and add no vocabulary:
  BWV 227/6 `fugue`, BWV 156/1 `sinfonia`.

## Built

* `src/corpus/tools/canonical/catalogue_agreement.py` -- pure: every ordinal the corpus
  encodes for a COMPLETELY enumerated work (records 1..n, no gap) must be named. A SPARSE
  set claims only what it names, which is what keeps every cantata's chorale-only
  enumeration out of the report.
* `src/corpus/tools/canonical/catalogue_coverage.py` -- pure: the coverage projection.
* `tools/corpus/catalogue_agreement_cli.py` -- the shell for both.
* `tests/corpus/catalogue_agreement_test.py` -- 9 checks, each building the fault it names
  (repeated ordinal and unknown field were already covered by
  `canonical_catalogue_reject_test`). It exits 1 today, and that non-zero IS the deliverable:
  the 50 unnamed ordinals over BWV 988, 995, 1033, 537 and 901 are finding 0253's list.

## Filed

* **#0252 HIGH** -- 230 movements (17.4%) carry `ordinal_authority = 'single'` and
  `file_plan` refuses to join those to the catalogue at all. Not one carries a genre and no
  edit to the YAML can give one. That is the WHOLE invention / sinfonia / standalone-fugue /
  little-prelude tier. Two candidate fixes costed; work-genre inheritance alone would take
  coverage 523 -> 702 (53%) with no further authoring.
* **#0253 HIGH** -- eight works whose ordinals do not index the work. The sharpest: a file
  encoding BWV 1087 (the Fourteen Canons) is admitted under BWV 988 and overwrites the
  Goldberg's movements 1-14, so the catalogue's `aria` record labels 32 notes of a canon;
  and BWV 995's preferred "Prelude" is a **5-note** marker window that beat a 1,690-note
  sibling on `quantise_quality`.
* **#0254 HIGH** -- the vocal ordinals, and 4 of the 25 shipped `chorale` genres sitting on
  the wrong music (BWV 248/5, /9, /12, BWV 227/1). Falsified arithmetically: every sound
  chorale row spans 38-131 quarters, BWV 248/9 spans 11.5 and BWV 227/1 spans 1,892.
  NOT retracted -- the records are true about their works and the defect is the corpus's
  mis-join; deleting them would fix a symptom in the wrong layer.

## Doc drift closed

`analysis_harness.md` section 15, `.claude/skills/banalyser/SKILL.md` and
`analysis/io/selection.py` all quoted 189/886/356 and listed #0227 and #0228 as open when
both are implemented. All three corrected, and each now points at the per-family ruling now
written into the catalogue's own header.

## Not done

The corpus is NOT rebuilt -- that is the operator's gate. Until it runs, every number above
is a projection of the join, and `--list-genres` still reports 192.
