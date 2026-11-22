# Standalone tree composer

From the Sérenda checkout in PowerShell:

```powershell
$env:PYTHONPATH = 'src'
.venv\Scripts\python.exe -B -m tree_model --genre prelude --variant figuration --seed 27 --key C --consort harpsichord --out src\tree_model\.trial\prelude-27
```

Use a new output directory. A successful compose writes `plan.json`, `check.json`, `notes.note`, and `notes.mid`. Use `--plan-only` to inspect the plan before execution. Omit `--variant` for a seeded choice between `figuration` and `chordal`. The CLI accepts exact metre, tempo, bar bounds, and second bounds. The library entry point is `tree_model.tree_composer.compose_tree`.

The opening in the figuration production generates a motif over a held bass. Its body projects the motif onto a changing harmony. At 105 BPM, the chordal production opens over a held bass and alternates shared strikes with offset attacks in the body. Its bass can take a chord third, and the authentic close occupies one bar. The shipped grammar supports major and minor keys for the two-part keyboard formation.

The grammar and resource files are under `genres\`. Resource hashes cover the raw file bytes. The planner binds exact fractions and proves a chain of viable onset choices before the deterministic executor takes its first step. The existing formation, checker, note and MIDI code provide the external adapters.

Version 1 represents one metre per piece. The planner solves placement equations over exact fractions after expanding each candidate tree. Timing ports can refer forward, and coupled equations can bind each other. Contradictory or underdetermined placements are rejected. A chordal strike can give one part an upper line pitch and additional chord members. Each member has an attack ID under the same device and is included in the hand-reach check. The standard checker is the final release gate. A rejected realization keeps its diagnostic plan and check report.

## Listening protocol

The trial interleaves two seeds per production, held-out Bach preludes, neighboring forms, and an existing Sérenda prelude. The same sampled harpsichord, release envelope, and RMS target apply to each track. The listener gives one genre label and a brief reason per anonymous track. The generated cohort passes at 75% exact-label agreement overall, with abstentions in the denominator. Per-variant and control counts are reported separately. A familiar source is recorded as such. The trial measures one listener's recognition.

The `audition.prepare` utility takes a JSON cohort, an installed sampled harpsichord preview bank, and an output directory. It writes the randomized WAVs to a separate listening folder and retains the answer key outside it.


## First blinded trial, invalidated by the operator

On 2026-11-22 the operator judged seven of nine tracks correctly. Tracks
5 and 8 were the two he mistook for inventions. He ruled the test unfair
because the response menu omitted both labels used to identify the four
tree-composer pieces: Chordal and Figuration. The recording retains the
answers and production details for reproduction. The trial carries no
acceptance verdict.

| Track | Source | Intended genre | Listener label |
| --- | --- | --- | --- |
| 1 | Bach BWV 924a | Prelude | Prelude |
| 2 | Bach BWV 939 | Prelude | Prelude |
| 3 | Chordal, G, seed 1002 | Prelude | Other |
| 4 | Bach BWV 773 | Invention | Invention |
| 5 | Sérenda 016 | Prelude | Invention |
| 6 | Bach BWV 815/6 | Minuet | Minuet |
| 7 | Figuration, C, seed 1000 | Prelude | Other |
| 8 | Figuration, Am, seed 1001 | Prelude | Invention |
| 9 | Chordal, Dm, seed 1003 | Prelude | Other |


## Operator listening verdict

Track 3 (chordal, G, seed 1002) was judged poor. Tracks 7 and 8
(figuration, C seed 1000 and Am seed 1001) were judged quite reasonable
and acceptable as figuration, and would probably be preludium. This
judgment covers those two figuration pieces and one chordal piece.


Track 9 (chordal, Dm, seed 1003) felt painfully slow at 84 BPM. The
operator heard some light dissonances and found nothing wrong. A
tempo-only audition at 105 BPM was acceptable, albeit a little naive.


## Chordal revision

A read-only slice of the canonical Bach corpus screened preferred
two-to-four-actuator prelude movements by the share of onset moments with
three or more distinct attacked pitches. This was a texture screen. BWV
867 had 138 such moments out of 266, BWV 896 had 19 out of 141, and BWV 941
had 14 out of 134. The opening bars of BWV 867 combine shared attacks and
single-note motion around a repeated low pitch, then thin out. BWV 896
regularly alternates shared strikes with single attacks, and BWV 941
changes attack width within its eighth-note motion. Corpus harmony
annotations mark 33 of 63, 19 of 34, and 21 of 35 slots respectively as
inverted. These are three selected witnesses, with inferred harmony
annotations.

The chordal production now separates the strike schedule from the chord
schedule. It opens over a held tonic, varies the placement and carrier of
the moving attacks, admits root and third in the bass of the body, and
contracts the closing cadence to one bar. The authoring data contains
rhythmic and harmonic rules. The composer generates pitches from those
rules and the request.

At 105 BPM, seed 1002 in G produced 33 attacks, zero errors, zero warnings,
and bass inversions at 3 of 8 body chord entries. Seed 1003 in D minor
produced 51 attacks, zero errors, three warnings, and bass inversions at
6 of 14 entries. The operator judged the revision much better and asked to continue.

The operator accepted both fuller chordal auditions and placed their musical level around that of the existing composer six months earlier.


## Arch prelude audition

The separately selectable `prelude_arch` grammar authors a major-key
tonal arch. Seed 1004 in C runs 24 bars at 92 BPM (about 63 seconds).
C dominant is reinterpreted as G tonic in bar 8. The G-major area has
its own predominant, dominant seventh and arrival. Bar 14 turns the
same G harmony back into C dominant, with a deceptive move before the
reprise. Bar 17 returns the opening cell inverted and at twice the
duration. Bar 22 supplies the declared subdominant preparation for a
ii-V-I close. The first draft repeated a literal cell across bars
11-14. The turn home now has a separate strike rule. The delivered
render has 152 attacks, zero checker errors and seven warnings.

The operator approved the directed 24-bar revision. It uses rule-driven step and leap projections in the upper line and directed trajectory profiles in the bass and central sections. The approved seed 1004 has 200 attacks, zero checker errors and eight warnings.

The operator approved the voiced close. The YAML approach profiles keep both lines moving through ii and V. The upper line approaches and resolves the leading tone by step, and the bass descends to the dominant before rising to the tonic. Seed 1004 passed with 214 attacks, zero errors and eight warnings.
