## 2026-08-03 (14:14) — tGenre: the genre vocabulary gets one home and a gate

The vocabulary lived in three places nothing kept in agreement: `interpret_occasion._FORMS`
(spellings), `canonical_constants.WORK_CONTAINERS` (containers), and the de-facto set of
strings in `tMovement.genre`, enforced by nothing -- `certify_fields` declared the column
with NO domain, so any string passed and certify stayed green.

They were not in agreement. `_FORMS` normalised `duet` -> `duetto`, a spelling the corpus
stores nowhere (`duet`: 7 movements, 4 works), so Tier 2 and the addressable column named
the same movement two different things. `interpret_class._IMIT2` held `duetto` and could
only ever fire on the Tier-2 side of that disagreement -- the #0223 shape again.

WHAT LANDED

  genre_vocabulary.yaml   the ONE home: 42 forms, 13 containers, 11 alternate spellings
  genre_vocabulary.py     loader + `is_work_container` + `form_term`, assert-heavy
  tGenre(genre, container) reference table, seeded by `create_schema` before any write
  certify_genre.py        invariant 16: seed-vs-YAML, movement column, work column

`container = 1` names an ordered ASSEMBLY -- sonata, suite, cantata, concerto, variation --
and is legal on tWork.genre ONLY. vocabulary.md 3 makes a genre a correlated signature
across the axes; a sonata's movements run slow-fast-slow-fast and span the space rather
than occupying a point in it. That is why `sonata` sits on 38 works and 0 movements, and
why the operator's proposed `id=1758 -> sonata` would have claimed a movement's form is
'sonata'. `variation` is a container for the same reason (operator, 2026-08-03): Goldberg 5
and Goldberg 25 share no signature.

No FK on either column: `''` is the withheld marker (318 movements of the BWV slice) and
tWork.genre legally holds `-and-` compounds, gated part by part. Neither is expressible as
an FK, so certify gates them -- as the schema docstring says every cross-table rule here is.

THE CLEANUP the gate forced, all in bach_catalogue.yaml, exactly 12 records:

  BWV 989/2-11   genre: variation  -> removed (container on a movement)
  BWV 1004/5     genre: chaconne   -> ciacona (alternate spelling; _GROUND matches ciacona,
                                      so that movement was invisible to it)
  BWV 817/5      genre: polonaise-and-menuet -> removed (a compound names the WORK)

Verified against the live DB: those are the only three, and zero work-genre violations.

TESTS: 785 passed, 42 skipped over tests/corpus + tests/analysis. The new checks are
reject-first -- four loader rejects (genre declared twice, spelling targeting nothing,
spelling shadowing a genre, compound in a list) and nine gate rejects, with the
must-not-reject half (containers legal on works, '' legal everywhere) beside them.
`check_no_classifier_set_holds_an_unreachable_member` is the one that caught `_IMIT2`.

NOT DONE, and each has a finding rather than a silent gap:

  #0273  BWV 817/5 fuses a Polonaise and a Menuet into ONE movement window. Blanking the
         genre is right on its own terms; the segmentation is the real defect.
  #0274  BWV 988 and BWV 1080 name forms in their titles the catalogue never recorded --
         13 Goldberg movements (9 canons, fughetta, overture, quodlibet, aria) and the
         Contrapunctus/Canon rows of the Art of Fugue. Enumerating BWV 988 is BLOCKED:
         `is_complete`'s own docstring measures that a partial enumeration makes
         `plan_marker_windows` refuse the Goldberg's whole-work file and collapse it. The
         cause is that ordinals 34-47 of BWV 988 are titled `Canon 1`..`Canon 14` and are
         BWV 1087, misfiled. That must be fixed first.

NO PIPELINE RUN: this change produces no music. Its evaluation is certify, and certify
cannot be green until `tools\corpus\build_canonical.cmd` re-runs from the MAIN checkout --
`corpus/` is gitignored and main-checkout only. Against the installed DB the gate correctly
reports "no tGenre table -- rebuild"; against the live columns it predicts exactly the 12
rows fixed above and nothing else.
