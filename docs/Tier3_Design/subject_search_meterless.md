# Meter-agnostic subject search

Stage 1 samples frozen monophonic lines in C major and A minor. Counts run from
4 to 10. Durations total 2, 3, 4, 6 or 8 quarter notes. The duration partition
draws from the measured note-value mix in `data/counterpoint/subject_geometry.yaml`.
The shortest value is a sixteenth note. The search skips any note count that
cannot fit into the requested total duration on that grid.

Each line opens on tonic or dominant and closes on tonic, mediant or dominant.
It spans at most an octave and uses at least three pitch classes. The tonic and
dominant each need an adjacent pair of distinct chord tones that includes the
chord's third. In minor the dominant witness uses the raised leading tone.
A leap of a fourth or greater requires an immediate contrary step. The
subject excludes augmented intervals and major sevenths. A diminished fourth
or seventh needs a contrary semitone. In minor, raised degree 6 must ascend
into raised 7, and raised 7 must rise by semitone to tonic or belong to a
locally implied dominant.

Stage 2 shares the same batch across frames. The two stages share the worker
limit. Stage 2 can start before the unmetered search finishes. Within each key
and opening degree, units claim their subjects in sweep order. Independent
groups proceed as soon as their inputs are ready. A failed Stage 1 unit is
retried before a later unit in the same group can claim a duplicate. A resume
reuses the unmetered checkpoints and skips subjects with completed receipts. It accepts 2/2, 3/4, 4/4 and 6/8
and admits one or two whole bars, with every intermediate barline between notes.
A two-quarter subject stays in the unmetered batch because it cannot fill a
whole bar in any of these metres.
Start a new sweep to apply these restrictions to plans created before the change. Every bar of the subject needs at least two notes. The closing note can land
on a strong beat or on a later beat of the final bar. In one bar of 4/4 this gives a minim on beat 3
or a crotchet on beat 4. Limited batches alternate closing values within each
note count. Both voices strike the closing sonority together.
The counterpoint grid also covers the metric subdivisions of the frame when
the frozen subject uses longer note values.
Each exact frozen line is tried once per eligible frame, and the existing
countersubject and stretto certification gates use that frame's accents.
The counterpoint preference counts bare fifths and favours thirds, sixths and
octaves on strong beats. It can price any realised stack. The current solver
fills CS1 and can layer CS2 over a frozen pair. In quarter-note beat frames,
a countersubject can bring back an early multi-attack cell where the mined
patterns permit it and the other voices leave room for it. The solver favours
a return of its melodic intervals. Frames with another beat width or attacks finer than the mined grid use the
pooled rhythm draw.

The first non-zero motion selects the starting register. The tonic references
are C4 and A3 for rising subjects, C5 and A4 for falling subjects. Dominant
openings sound scale degree 5 relative to that tonic. The solo MIDI is
monophonic. Each accepted YAML lists its certified combinations and their
measured capabilities.

## Running and resuming

```powershell
.venv\Scripts\python.exe tools\dcp_subject_search.py --min-notes 7 --cs
.venv\Scripts\python.exe tools\dcp_subject_search.py --resume output\subjectgen\<run>
.venv\Scripts\python.exe tools\dcp_pack_subjects.py output\subjectgen\<run>
```

`--min-notes` sets the lower bound for fresh subjects, from 4 through 10.
`--tonal` limits the subject pool before the frame quota and before any
counterpoint solve. A fresh run without contrapuntal requirements writes solo
subjects. `--cs` requires a countersubject and `--cs2` layers a second one onto
the newly generated pair. Each countersubject uses at least three pitch classes. A fresh two-voice run
requires varied note values before the closing hold and motion both ways.
Each CS leap of a fourth or larger is followed by a contrary step.
The solver enforces simultaneous consonance in the upright duet and targeted
exchanges. The sweep retains only certified polyphonic devices that sound consonant in the
demo. Resuming a saved plan retains its original rules.
`--stretto N` and `--mirror N` require at least N certified delays in that
combination. `--octave`, `--tenth` and `--twelfth` require those exchanges.
`--nooctave` excludes octave invertibility. `--double` requires a certified
exchange between the subject and CS1. `--triple` implies `--cs2` and requires
at least one common certified interval across all three pairs. `--twelth` is
accepted as an alias for `--twelfth`. In three voices an interval counts
when all three pairs certify it. Device requirements implicitly request a
countersubject so the system can certify its accompaniment and tails.

The search allocates a unique run directory beneath `output\subjectgen` and
saves its plan, including that bound. A frame has its own subdirectory. The candidate stem hashes
the frozen pitches, spelling and rhythm, with the frozen CS1 included for
CS2 layering. The same candidate keeps its name across worker counts and
retries. Two candidates in different metric frames have separate files.

Each worker writes the MIDI and publishes the YAML receipt before trying its
next subject. A completed subject with no certified combination leaves a
`.done` receipt. Failed subjects remain eligible for retry. Independent
subjects and frames continue after an error, and the run log records failures.
Resume reuses saved unmetered batches and candidate receipts to skip completed
searches and counterpoint solves. The worker count can change when resuming.
Runs started under the original closing and countersubject rules resume under
those rules.

## Auditioning arrivals

The generator starts a watcher for each frame it sweeps, including on resume.
The watcher renders auditions as receipts arrive, scans once more after the
frame ends, and writes its log to `watch.log` in the frame folder. The sweep
option `--watch-device` selects the audition device. To re-audition a saved
run separately, pass its run directory to the standalone watcher.

```powershell
.venv\Scripts\python.exe tools\dcp_watch_samples.py 'output\subjectgen\<run>' --device stretto --once
```

The watcher writes one MIDI per eligible subject in the frame's
`auditions\clean\<device>` folder. Choose `stretto`, `mirror-stretto`, or a two-voice
exchange at the `octave`, `tenth`, or `twelfth`. Without a device filter the
watcher writes to `auditions\clean\general`. Within eligible takes it prefers less
semitone-class and tritone overlap in the upright duet, a varied pulse and
contour in each countersubject, and a recurring melodic and rhythmic cell.

Among equally developed countersubjects, the stretto comparison orders the best
certified overlap by quality and then length. For an exchange it compares strong-beat intervals in the weaker
of the upright and exchanged positions. It breaks comparable takes by rhythmic
interlock and duration variety, measured relative to the lines' note counts.
The audition uses the sections of Composer's Subject-tab demo. Counterlines
must vary their note values before the closing hold, change melodic direction,
and recover every leap of a fourth or larger with a contrary step. The spelled answer and the actual pitches of every included section are
checked for forbidden melodic intervals and functional minor inflections.
In a section, a sounding dominant partner can also warrant the raised 7th.
Every sounding voice in an audition section needs at least two notes in each
bar where it sounds. Completely silent bars are allowed. Every included
polyphonic section must be consonant at every
attack and release. Fourths between upper voices are allowed over a
consonant bass. An audition must include both the home statement and a
playable polyphonic device. A device filter requires a clean section with
that device. Stretto voices must release together. A stretto may extend into a partial final bar when there are
at least two distinct attack times in that bar. MIDI markers identify the
sections. The watcher picks up existing receipts and new
arrivals. Use `--once` to process the current files and exit, or Ctrl+C to stop.

## Reading the sweep log

Stage 2 logs each rejected pair by subject receipt ID and its 1-based pair
number. The frame summary and campaign totals for frames with matching filters report how many pairs pass each check on its own,
among the pairs that could be evaluated for that check. The cumulative column
shows how many pass that check and every preceding check in the printed order.
Early certification failures leave later checks unevaluated.

These counts cover the pairs the solver produced for the configured sweep.
Tonal answer selection, countersubject construction, CS1 pitch variety, and
the prechecks for CS2 happen upstream. For example, a solver run configured to
construct clean tenths and twelfths cannot measure how common those exchanges
would be in an unrestricted draw. Resumed sweeps include diagnostics saved in
completed receipts. Receipts from older versions are reported separately.

## Preparing the library

Packing reads the receipts into a flat `subjects.yaml` for each frame under
the run's `library` subdirectory. Combinations retain their inversion distances,
direct and mirror stretto offsets, and strong-beat interval counts. Use
`tools\dcp_promote_subjects.py --src <run>\library` when ready to install the
prepared export in the committed subject library.
