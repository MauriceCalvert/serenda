---
id: 0145
slug: ritornello-rhythmic-monoculture
severity: medium
disposition: implemented
scope: ritornello
rules: [E003]
blocked_by: []
---

# Ritornello verbs: no tied suspensions -- motion without ache

Repro: any `--genre bwv1054` piece; inventory the duration values (five plain
values, no dotted notes crossing beats except the Y sighs, no syncopation).

Bob (2026-07-08, ranked problem 3): "the music spins admirably and aches
never" -- with no held-over notes there are no true suspensions anywhere in
146 bars; every dissonance is passing or struck. One tied dissonance per
paragraph would transform it.

Partial fix landed in the same session: the Y sigh chain now carries two
dotted-8th (3/16) sighs held across beats (`render_epilog._Y_CELLS`). The
remaining work is a real vocabulary extension, not a tweak: held preparations
across barlines in the B2 axis engine's upper strand (the witness's
inner-string suspension chains -- the dossier flagged their 2-voice loss as
untested, bwv1054_genre.md S10 risk 3) and suspension-bearing variants of the
P/K cells. VALID_DURATIONS already admits 3/8 and 3/16; the grid needs no
change -- this is renderer vocabulary.

## Resolution

Renderer-vocabulary extension (no grid change). New shared device
`src/grammar/verbs/ritornello/suspension.py`: `plan_suspension` derives, from
the harmony alone, a chord-tone whose held pitch is dissonant against the accent
bass and resolves DOWN a diatonic step onto a chord tone -- a guaranteed 4-3 /
7-6 prepared suspension, never a re-struck clash; `emit_suspension` lays the
held dotted-8th preparation + resolution. Timing is data
(`cells.yaml suspension_timing [6,3,1]`, `cadence_suspension [6,3,3]`), pitches
are computed (A005 deterministic).

Grafted onto three upper-strand cells where the half-bar harmony changes at
beat 3:
- **B2 axis engine** (`verbs_episode.axis_bar`, `suspend` arg wired
  `true` in `bar_programs.yaml b2_*`) -- the inner-string suspension chain the
  dossier flagged untested (bwv1054_genre.md S10 risk 3); a single-harmony leg
  self-gates to none.
- **Epilog P cell** (`render_epilog.p_bar`) -- held over the IV->V7 change.
- **Epilog K+Z close** (`render_epilog.close_bar`) -- the cadential 4-3 into
  the tonic, its resolution sustained to beat 4.

Result on `--genre bwv1054 --home-key G --seed 42`: 24 prepared-suspension bars
(was ~2 Y sighs) spread across B2 (bars 52,54-57), every A-part Epilog close
(11,31,47) and P (10), replaying through the da capo (96-110) and the B7
far-key cadence. Byte-deterministic; hard-fault count fell 39->36 (held notes
broke three `literal_repeat` loops); NO new `unprepared_dissonance`. Tests:
`tests/ritornello_suspensions_test.py` (falsifiable: the held-vs-re-struck
predicate + loader/emit hold>=2 guards). Docs updated: bwv1054_genre.md S5/S10,
bwv1054_grammar.md.
