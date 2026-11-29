# Meter-agnostic subject search

Stage 1 composes unmetered lines; Stage 2 assigns each line to every time signature it fits and
certifies its counterpoint there.

**Stage 1 (2026-11-27).** The LIBRARY composer (`counterpoint.subject_library_compose`: Bach's
voice-faithful heads, a drawn operation chain and a close drawn from Bach's endings) is run by
`subject_dcp_compose_pool.compose_pool` on the existing 3/4, 4/4 and 6/8 source frames, which cover
3, 4, 6 and 8 quarter notes. Stage 2 can map those lines onto other metres without changing Stage 1
checkpoints. Each line travels on unmetered, with its head and spin
zones, in C major or A minor. The shortest value is a sixteenth note. A line is dropped only when it does not
sit on that grid or its spelling disagrees with the composer's degrees.
Variants are also checked by the subject legality gate. Subject i of a unit draws on the stream (key, opening degree, seed, i), so a batch is
deterministic in its unit. `--min-notes` and `--tonal` select among the composed lines.

The sweep once enumerated lines by note count and length instead. That pool was narrow (224 distinct lines in
538 receipts, one closing-hold shape) and every later gate only filtered it, so the enumerator is deleted.
A run saved before 2026-11-27 resumes with its checkpoints, which hold those enumerated lines.

Each sweep head has at least five notes. When needed, the head includes the
start of the composed continuation. The sweep derives versions with the
remaining continuation, the cadence, or both omitted. Each countersubject
must have at least four notes. Start a fresh run to use these source rules.

Stage 2 shares the same batch across frames. The two stages share the worker
limit. Stage 2 can start before Stage 1 finishes. Within each key
and opening degree, units claim their subjects in sweep order. Independent
groups proceed as soon as their inputs are ready. A failed Stage 1 unit is
retried before a later unit in the same group can claim a duplicate. A resume
reuses the Stage 1 checkpoints and skips subjects with completed receipts. It accepts 3/4, 4/4, 6/8 and 12/8
(no metre with a 2 for its denominator) and admits one or two whole bars, with every intermediate barline between notes.
Start a new sweep to include added metres. Resuming uses the saved frame list. A subject has at least four notes, with no upper limit, and every bar of it needs at least two. The closing note can land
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
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --min-notes 7 --cs
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --resume output\subjectgen\<run>
.venv\Scripts\python.exe tools\dcp\dcp_pack_subjects.py output\subjectgen\<run>
```

`--min-notes` sets the lower bound for fresh subjects, from 4 through 10.
`--tonal` limits the subject pool before the frame quota and before any
counterpoint solve. A fresh run without contrapuntal requirements writes solo
subjects. `--cs` requires a countersubject and `--cs2` layers a second one onto
the newly generated pair. Each countersubject uses at least three pitch classes. A fresh two-voice run
requires varied note values before the closing hold and motion both ways.
Each CS leap of a fourth or larger is followed by a contrary step.
`--cs` asks the solver for counterpoint that follows one consonance rule. A dissonance may sound only on a
weak position, and only when the next strong beat resolves it. So every strong beat is consonant, and so is
the closing sonority, which resolves whatever weak dissonance precedes it; a note passing between strong
beats is free. The solver applies the rule to the upright duet and to targeted exchanges, and the audition
applies it to every section. Strettos once had to be consonant at every attack, which none of 206 clean pairs
survived; under this rule 72 of 1,330 do. A minor line takes the melodic raises (below), so an audition section
whose realised pitches leave the key's scale, the natural minor plus its raised sixth and seventh, is dropped.
Resuming a saved plan retains its original rules.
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

A receipt keeps at most three combinations of a subject, best first: the most clean
devices, then the fewest bare strong-beat fifths and the most preferred intervals
(`COMBINATIONS_KEPT`). The log reads `Accepted <subject> (3 of 7 combinations kept)`. The
audition then ranks those few again with its own rules.

`--devices N` keeps a pair only when its clean audition certifies at least N distinct
devices (every invertible distance, the direct and mirror strettos, and each transform
device count once); it implies `--cs`, and the other options stay hard requirements on top.
Before any countersubject is solved, `--tonal`, `--stretto` and `--mirror` screen the
subjects on their bare statements (`subject_dcp_stretto_screen`): a subject that cannot
stretto against its answer or its inversion at any delay is dropped. A sweep composes every
Stage 1 unit once before the first frame certifies, and each subject is certified under the
one metre it fits; the log names no frames.

## Auditioning arrivals

The generator starts a watcher for each frame it sweeps, including on resume.
The watcher renders auditions as receipts arrive, scans once more after the
frame ends, and writes its log to `watch.log` in the frame folder. The sweep
option `--watch-device` selects the audition device. To re-audition a saved
run separately, pass its run directory to the standalone watcher.

```powershell
.venv\Scripts\python.exe tools\dcp\dcp_watch_samples.py 'output\subjectgen\<run>' --device stretto --once
```

The watcher writes one MIDI per eligible subject into the run's single
first-level `auditions` folder, whatever frame the subject came from. Choose
`stretto`, `mirror-stretto`, or a two-voice exchange at the `octave`, `tenth`, or
`twelfth`; a device-specific file ends `_<device>` (a dash in the device name becomes an underscore). A file is named
`MQRSTUDV`, no separators, each field one base-36 digit except V: M the mode (C major, A
minor); Q, R and S the note counts of the subject, countersubject and second
countersubject (0 when absent); T the certified strettos, direct plus mirror; U
the certified invertible distances; D the distinct clean devices; V a sequence
number that tells equal names apart (for example `AB8023L1`). A rerender
of a receipt keeps its file while the fields still match. Within eligible takes it prefers less
semitone-class and tritone overlap in the upright duet, a varied pulse and
contour in each countersubject, and a recurring melodic and rhythmic cell.

Among equally developed countersubjects, the stretto comparison orders the best
certified overlap by quality and then length. For an exchange it compares strong-beat intervals in the weaker
of the upright and exchanged positions. It breaks comparable takes by rhythmic
interlock and duration variety, measured relative to the lines' note counts.
The audition uses the sections of Composer's Subject-tab demo. Counterlines
must vary their note values before the closing hold, change melodic direction,
and recover every leap of a fourth or larger with a contrary step. The spelled answer and the actual pitches of every included section are
checked for forbidden melodic intervals. A swept minor subject follows the melodic rule everywhere: the
seventh not left by a descending step is the raised leading tone, and a sixth stepping up into it is raised too, in
the subject, the solver's countersubjects (the leading-tone law) and the demo. The earlier natural-minor ruling
(2026-11-28) is withdrawn (operator, same day): a minor piece must sound plaintive, and its dominant needs its leading tone.
Every sounding voice in an audition section needs at least two notes in each
bar where it sounds; in a stretto the bar where a voice enters and the bar where it finishes are exempt. Completely silent bars are allowed. Every included
polyphonic section must follow the consonance rule above and sound only the key's scale, with the melodic raises in minor.
Fourths between upper voices are allowed over a consonant bass. An audition must include both the home statement and a
playable polyphonic device. A device filter requires a clean section with
that device. A swept subject's stretto is the OVERLAP alone (`counterpoint.stretto_truncate`): the
leader is the bare statement and the follower is truncated where it ends, its last note cut at the bar
line, so both voices end together and nothing falls into the next bar; the certifier judges that same
truncated window. Its closing sonority follows the
consonance rule above. The demo also sounds the transform DEVICES (`midi.subject_demo_devices`):
the subject and countersubject as themselves, inverted, augmented or diminished, every pair of
distinct items from one downbeat. The shorter line repeats until the longer finishes, and a
device with a note shorter than a sixteenth is skipped. MIDI markers identify the
sections. The watcher picks up existing receipts and new
arrivals. Use `--once` to process the current files and exit, or Ctrl+C to stop.

## Reading the sweep log

Stage 2 logs one line per accepted subject after writing its MIDI and receipt.
Per-pair rejection reasons are saved in the receipt. The frame summary and campaign
totals for frames with matching filters report how many pairs pass each check on its own,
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
`tools\dcp\dcp_promote_subjects.py --src <run>\library` when ready to install the
prepared export in the committed subject library.

## One flat subjects file

A subject is a LINE and has no metre of its own (operator 2026-11-29). It is **valid for every metre whose bar
length its length fills and whose certification it passes**: `subject_dcp_mapping.valid_frames(durations)` names the
frames it fits, and the sweep certifies it under each of them. A frame is therefore an OUTPUT of the sweep (a
certification context and the Composer's join key), never an input a subject is generated for.

The sweep takes the frames of a campaign together (`subject_dcp_campaign._peers`: the 2-voice frames of one mode,
chord rhythm and invertibility), and `subject_dcp_mapping.shared_subjects` gives each frame its own picks and every
line a peer picked that this frame also fits and screens, so a line is certified in every frame it is valid in
whichever frame happened to pick it. A sweep of one frame (`--metre`) takes only its own picks, as before.

`tools\dcp\dcp_collect_subjects.py <run> [more runs] [--min-devices N] [--out <file>]` reads the receipts of one or
more runs, with the `.audition` claims the watcher leaves beside them, and writes ONE `subjects.yaml` (default
`data\counterpoint\subjects.yaml`, atomically, whole). A certification without a clean audition is left out. Each
LINE is one entry (version 2): `id` (the mode letter and seven base-36 digits of the line's own hash, so an id never
changes when other subjects come and go and names the subject in every metre), `stem`, `key`, `opening_degree`,
`line` (the subject's degrees, durations, pitch levels, alteration when any, head and spin note counts) and
`frames`, one record per metre the line is valid in: its `frame` (metre, bars, harmonic rhythm, voice count), its
`audition` (the file name, whose seven fixed digits are THIS metre's counts: subject, countersubject and second
countersubject notes, strettos, invertible distances, devices), its `devices` and its `combinations` (best first, the
subject fields lifted into `line`). A line certified in the same frame by two runs is kept once, the later run
winning; the same line in two frames is two records under one id. Version 1 entered one metre per subject and
silently kept the last frame a line was found in (82 of 3138 lines in the 2026-11 sweep were valid in two metres).

`subject_generator.subject_dcp_flat_library` reads it as the Composer's rows: one per (subject, frame), sharing the
id, with `metres` naming every metre the id is valid in. A pin names the frame (the Brief's metre): a subject in
several metres asks which, and a metre it is not valid in is refused with the valid ones named. The Composer's
subject list shows the subjects valid in the Brief's metre and mode. The per-frame library under
`data\counterpoint\subjects` is untouched and still feeds the blind seed draw.
