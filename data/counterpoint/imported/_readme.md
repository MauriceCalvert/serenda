# Imported subjects — subjects read from a `.mid`, not swept

This tree holds subjects the OPERATOR wrote, imported from a monophonic `.mid`
(`tools\dcp_subject_import.py`) and given a certified countersubject, answer and — on request —
CS2 by the same machinery the sweep uses. It is the sibling of `..\subjects\`, the swept DCP
library, and has that tree's layout exactly: one folder per frame
(`<metre>_<bars>bar_<harmonic_rhythm>_<N>v`), one `subject_prizes.yaml` in it, the demo family
beside it. Only two things differ, and both are the point (operator ruling 2026-09-19).

**It is PIN-ONLY.** No blind seed draw reads it. A compose reaches an imported subject by naming
both the library and the row:

```
.venv\Scripts\python.exe tools\compose.py --genre invention --subject-library imported --subject import_<name>_00
```

`DcpSubjectSource` resolves the tree from the brief's `subject_library` — a NAME
(`common.constants.SUBJECT_LIBRARIES`), looked up in `subject_dcp_frame.library_root`, never a
path built from text. `committed` is the default, so every existing brief draws exactly the
library it always did.

**It ACCUMULATES.** A sweep owns its frame folder and clears it before writing; an import must
not, or a second imported subject would erase the first. So an import MERGES: the rows already in
the frame are rebuilt from the manifest (`subject_dcp_render.result_from_survivor` — a row is a
lossless render source), every row of the import NAME being written is dropped -- exactly its stems
`import_<name>_NN`, never a name that merely extends it (`scarborough` vs `scarborough_p1`) -- so a
re-import replaces itself and nothing else, and the union is rewritten. **Every row keeps the stem it was
written with**, because `--subject` pins by stem and a stem must not move when a later import is
added beside it.

## What one import writes

One `.mid` gives ONE subject and a RANKED SHORTLIST OF COUNTERSUBJECTS for it — `import_<name>_00`
best-first, `_01`, `_02`, … Each row is a full certified pair: the subject frozen, a solved
countersubject, the derived tonal/real answer, the measured invertibility at the octave/tenth/
twelfth and the viable stretto offsets. `--demos` renders the top few to `.mid`/`.note`/`.pdf` so
the choice is made by ear, which is the only way it should be made.

`--voices 3` then layers CS2 over the top `--layer-rows` of those rows (default 12) into the `_3v`
frame beside it, through the sinfonia sweep's own per-survivor task. Uncapped it layers every row:
87 rows of one probe import took eight minutes and produced 306 triples, far past what anyone
auditions.

## Both frame kinds, because a genre picks one

An import writes the INVERTIBLE frame and its LINE frame (`..._2v` and `..._2v_line`) by default.
The genre chooses which it draws -- the INVENTION draws the line frame, whose countersubject is
CONSTRUCTED from Bach's countersubject figures; every other shipped genre draws the invertible
frame, whose countersubject is SOLVED per invertibility mode. A subject written into one alone
would be out of reach from half the roster. `--invertible true|false` narrows it to one; CS2
(`--voices 3`) layers onto the invertible frame only, since a triple needs every pair
octave-invertible.

**A frame is a frame.** The folder is keyed by metre, bars and harmonic rhythm, so a compose
reaches an imported subject only when its own brief resolves that same frame. The invention DRAWS
its subject length per seed (1 or 2 bars, `subject_length_source: inventions`), so a 1-bar import
is unreachable from a seed that drew 2 bars -- pick another seed, or import a 2-bar subject too.

The rows are ranked by the sweep's own capability order, kept per COUNTERSUBJECT
(`subject_dcp_result_rank.rank_countersubjects`): the sweep's dedup is by SUBJECT, which is right
for a sweep and would collapse an import to one row, since every row here is the one subject.
Since 2026-09-29 a sweep frame lists its subjects SUBJECT QUALITY FIRST, and capability only
chooses each subject's countersubject there (`data/counterpoint/subjects/_readme.md`); this tree
is not a sweep and keeps the capability order, newest import first. Its manifest header says so
in its own order comment and carries none of the sweep's quality stamps, but each row still
stores its `faults` (the listener-fault ledger's ids for the subject line). R1's countersubject
re-strike cap does not apply here: an imported subject's countersubjects are exempt.

## Expect `ordinary`, not a prize

A GRAIL (invertible at the tenth AND twelfth, strettable against both a delayed copy of itself and
its melodic inversion) turned up in 33 of 75,896 swept pairs — 0.04%. An imported subject will
usually list as `ordinary`, and that is not a failure: a certified countersubject and a clean
answer are what a piece needs to play it. Whether the subject strettos is a property of the line
the operator wrote, and the import measures it rather than chasing it.

## What the import refuses, and what it only reports

STRUCTURAL rules refuse, because the machinery cannot survive them:

| refusal | why |
|---|---|
| more than one sounding note, or notes on two channels | the subject is one unaccompanied line |
| an anacrusis, an off-grid onset, a line past its frame | the solver reads a budget-exact attack pattern on the 1/16 grid |
| an opening degree other than 1 or 5 | the seat arithmetic (`degrees_to_midi_or_none`) and every library row reader rebuild only those two — and Bach opens on degree 3 in 2 of 54 measured expositions |
| a close on no chord tone of ANY skeleton's final slot | a subject arrives on its closing harmony (`gesture_legal.arrives`) |
| a note no skeleton can SPELL | the solver binds each attacked note to its slot's warranted spelling (`cell_pos_midi_table`); an alteration the table cannot offer makes every solve infeasible |
| an ambitus beyond a twelfth | the register-neutral solve domain is built from that ceiling (`counterpoint.solve_register`) |

Every OTHER check in `counterpoint.gesture_legal` — the six-note floor, two note values before the
close, no augmented second, no four-note oscillation or palindrome — is the COMPOSER's own
accept/reject. Those gate what the machine may write; an imported subject is the operator's. They
are REPORTED by name and not enforced.

## The subject chooses its own harmony

The skeleton is not handed to the subject; the subject picks it. Every skeleton the frame can walk
is enumerated, and one is kept only if the subject's last note is a chord tone of its FINAL slot and
its slots can spell every note. The final slot is **drawn** rather than pinned to V
(`subject_dcp_harmony`, operator ruling 2026-09-19): a sweep composes a subject to fit its harmony,
so pinning costs it nothing, but an import must fit harmony to a GIVEN line, and a given line may
cadence onto its own tonic. The engine already accepted exactly that on a 1-bar frame, whose single
slot IS the tonic -- so the pin was never a principle, only what a multi-slot walk happened to do.

Concretely: the full 4-bar Scarborough Fair phrase closes on its tonic. Under the pin no skeleton
admitted it at all. Drawn, 17 do -- among them `i iv V i` and `i III V i`, the authentic cadence
inside the subject -- and it yields 129 certified countersubjects.

The sweep keeps the pin, so no committed frame changes.

**Two refusals, two different fixes.** An empty skeleton set means either the close fits no final
slot (re-end the line) or some note is unspellable (respell it, or import in a key whose scale
contains it). The message says which; they are never reported as "no clean countersubject", which
is a third thing entirely -- skeletons were solved and none certified.

## A frame is more than its bars

The line frame is built over the CROTCHET beat, so every x/4 metre is reachable. The countersubject
figure mine records every crotchet beat in the corpus -- 4/4, 3/4 and 2/4 alike -- and keys its three
per-beat tables by the BEAT, not the metre (#0493, measured 2026-09-21); the 3/4 line frame is swept
and prized in `3-4_4bar_bar_2v_line/`, and an imitative piece in 3/4 composes. Pin the imported stem
from a BRIEF carrying `metre`, `subject_length_bars`, `subject_stem` and `subject_library: imported`
-- `--subject` alone resolves in the genre's own frame and will not find it. What still refuses is a
denominator other than 4: 6/8's beat is a dotted crotchet, six sixteenths, and the mine is not a
distribution of that beat. The refusal names the table.

## Two things the import derives, and how to overrule them

**The bar count** is the last note's release rounded up to the next bar. `--bars` overrides it.

**The head's note count** decides the Kopf/Fortspinnung/Kadenz split (one number; `subject_zones`
does the rest) and it is *not* bookkeeping: `counterpoint.answer.derive_answer_type` reads the head
to decide whether the answer comes out TONAL or REAL. The derivation is that a head arrives on its
first note longer than everything before it (`1/8 1/8 1/8 1/4` is a four-note head), bounded by
`HEAD_MAX_NOTES`; when the rhythm gives no such signal, `subject_zones`' own proportional split
stands in rather than a new invention. `--head-notes` overrides both, and the override is the last
word.

## What is NOT read from the `.mid`

**Gate times.** A duration is the inter-onset interval; a MIDI release is a gate time, never
notation (CLAUDE.md, *Musical Analysis*). The release is read for one thing — where the line ends,
which fixes the bar count. No attempt is made to tell a short gate from a rest, because MIDI cannot
distinguish them. The consequence, stated rather than hidden: **a rest written in the source reads
as a longer preceding note.** A manifest row carries no per-note sounding length anyway
(`subject_dcp_provenance.emit_gesture` refuses one), so a resting subject could not be committed
even if it were detected.

**The key.** `--key` names the key the `.mid` was written in, so its pitches read as degrees; the
stored subject is keyless and is spelled in the accidental-free key of its MODE (C or Am), exactly
as a swept row is. A chromatic pitch takes its sharp reading (ruling 2026-07-08).

## Trap

`tools\dcp_finalize_manifest.py` names a frame's rows by RANK and refuses a named row that
disagrees with its rank. Imported rows are named after the import, not the rank, so **do not run
the finalizer on this tree** — it is for a killed sweep of the committed library.

## One frame here was SWEPT, not imported: `4-4_1bar_half_bar_2v` (2026-09-20, #0503)

Every other folder holds rows built from an operator `.mid`. This one is a `dcp_subject_search`
sweep, parked here rather than in `..\subjects\` **because this tree is pin-only**: promoting a
frame into the committed library changes what every imitative genre draws, and that is the
operator's ruling (campaign W7, *ruling first*). Here it is reachable only by
`--subject-library imported --subject <stem>`, so no blind seed draw in any genre can land on it
and no committed piece moves.

It exists to settle **#0503**'s fork -- whether a ONE-bar subject at HALF-BAR harmonic rhythm, which
carries two chords where every committed frame carries one, makes a stretto the ear can follow. It
is the only frame in either tree whose `harmonic_skeleton` is `['I', 'V']` inside a single bar. The
sweep: 96 units, 0 failed, 22,228 pairs, 1,106 invertible subjects, 46 rows with a certified stretto,
109 with a mirror stretto, **16 prizes**.

```
.venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 1 --harmonic-rhythm half_bar ^
    --mode both --voices 2 --seeds 24 --demos 0 --out <dir> --workers 4
```

Reaching it needs a BRIEF, not flags: `harmonic_rhythm` is a brief key with no CLI switch, and the
frame folder is named from it. The experiment's three briefs are recorded in #0503; the shape is

```yaml
genre:            duetto
home_key:         C
seed:             1000
harmonic_rhythm:  half_bar
subject_library:  imported
subject_stem:     prize_C_17_00
```

**It is a record, not a promotion**, and it is not a template for putting sweeps here. Read #0503
for what the pieces sounded like before drawing from it.

## `_sources/` -- the files an import was made FROM

The operator's own subject sources live here, flat rather than one-folder-per-frame, because a
single source imports into BOTH frame kinds at once (invertible and line) and would otherwise have
to be duplicated. Each file is named for the `--name` it was imported under, not for its tune.

```
_sources/scarborough4.{mid,note}    -> 3-4_8bar_bar_2v_line   (3/4, 8 bars, D dorian, 16 notes: phrases 1-2;
                                       the 3-4_4bar_* rows came from its earlier 4-bar version)
_sources/korobeiniki.{mid,note}     -> 4-4_8bar_bar_2v_line   (4/4, 8 bars, A minor, 37 notes: the Tetris theme; the partite)
_sources/yesterday.{mid,note}       -> NOT IMPORTED
_sources/nonpiu.{mid,note}          -> NOT IMPORTED: a TUNE, read at compose time by a brief's `tune: nonpiu`
                                       (4/4, 8 bars + a 1-beat pick-up padded into its bar 1, C major, 52 notes:
                                       Mozart's "Non più andrai"; docs/Tier3_Design/partite_genre.md S13)
```

They were moved here on 2026-09-21 from `subjects/custom/`, which was the wrong side of a line the
operator drew on 2026-09-19: `subjects/` is the SWEPT library and its own readme says "nothing here
is hand-authored", while `imported/` is where operator-written subjects belong. `custom/` was
neither a frame folder nor swept output.

**`yesterday` is an orphan source.** 4/4, 12 notes, C major, and it appears in no frame under
`data/counterpoint/`. It was never imported. The file is kept because its `.note` header carries
real provenance (an engraved lead sheet); importing it is the operator's call, not a repair.

### The `scarborough` rows cannot be reproduced, and that is why this folder exists

Four frames -- `4-4_1bar_bar_2v`, `4-4_1bar_bar_2v_line`, `4-4_2bar_bar_2v`, `4-4_2bar_bar_2v_line`
-- record `source: scarborough`, a 4/4 import. **No 4/4 source survives anywhere in the tree**; the
only Scarborough source here is the 3/4 one, which cannot have produced them. Their manifests now
say so with `source_path: null, source_sha256: null` rather than implying a file that exists.

The cause is that an imported manifest recorded a NAME and nothing else -- no path, no hash, and,
unlike every swept frame, no `provenance.json` at all. So nothing in git said which file made a
row, and the moment a source moved the import became unrepeatable. Since 2026-09-21
`write_import` stamps `source_path` and `source_sha256` beside the name, and refuses a source
outside the repository, so this cannot recur for a new import.

### What the four `scarborough` frames record, and what they cannot

`4-4_1bar_bar_2v`, `4-4_1bar_bar_2v_line`, `4-4_2bar_bar_2v` and `4-4_2bar_bar_2v_line` name
`source: scarborough`, a 4/4 import. **No 4/4 source survives anywhere in the tree** -- the only
Scarborough source here is the 3/4 one, which cannot have produced them. Those four imports are
not reproducible today, and no edit to their manifests can make them so.

They are left as they are, deliberately. `subject_source` is validated as a mapping of PLAIN-WORD
strings (`subject_dcp_provenance._validated`), which refuses a hand-edited or foreign manifest --
a path and a hex digest are neither, so widening that guard to carry provenance would weaken the
check that keeps a foreign manifest out. Provenance therefore lives where the swept frames already
keep it, in `provenance.json` beside the manifest; the four frames simply have none, and their
absence is the honest record that their source is gone.
