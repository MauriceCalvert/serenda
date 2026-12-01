# Meter-agnostic subject search

A subject starts as a line of pitches and durations. The sweep writes the line once, then tries it in the metres that can carry it. The ears get the MIDI. The library gets the evidence for each combination.

## What the two stages do

**Stage 1** composes unmetered lines in C major and A minor. The library composer draws a head, a chain of development operations and a close from authored rules and Bach-derived material. The head has at least five notes. It can take in the start of the continuation, and variants can omit the remaining continuation, the cadence or both. Each unit draws on its key, opening degree and seed. The checkpoint under `unmetered/` holds those lines for reuse.

**Stage 2** checks the frozen lines in eligible one- or two-bar frames of 3/4, 4/4, 6/8 or 12/8. The subject fills whole bars, has at least two notes per bar and meets the closing-onset rule. An intermediate barline falls between notes. Stage 2 can certify the same line in several frames. Within a group, units claim candidates in sweep order. Related frames share eligible picks so a line can appear wherever it passes certification.

The counterpoint solver fills CS1 or layers CS2 over an existing pair. Each countersubject has at least four notes. The hard set governs the sounded lines and the certified exchanges and overlaps. The objective favours useful rhythmic and melodic shape, and thirds, sixths and octaves on strong beats. The [solver design](counterpoint_solver_legal_set.md) gives the hard rules, preferences and evidence.

## Running and resuming

Run these with the checkout's Python. The sweep prints its run folder.

```powershell
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --cs --seeds 24
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --resume 'output\subjectgen\<run>' --workers 8
```

`--metre` and `--length-bars` restrict Stage 2. `--mode` selects major, minor or both. `--min-notes` sets the lower bound for fresh lines. Use `--tonal` to require a tonal answer. A plain sweep can write solo candidates. `--cs` asks for a countersubject and `--cs2` adds a second countersubject to a fresh pair. `--voices 3 --metre <n/d> --length-bars <n>` layers CS2 over an explicit committed two-voice frame. The frame list in `tools/dcp/dcp_frames_3v.yaml` drives the batch wrapper `tools\dcp\dcp_layer_all.cmd`.

`--stretto N` and `--mirror N` require a number of certified delays. `--octave`, `--tenth` and `--twelfth` require specific exchanges. `--nooctave` excludes the octave. `--double` requires a certified exchange of subject and CS1. `--triple` requires a distance common to all three pairs and implies CS2. `--devices N` requires the audition to demonstrate that many distinct devices. The tonal-answer and bare-statement stretto screens run before the counterpoint solve.

The worker limit is shared between the stages. A ready group can enter Stage 2 while other groups are still composing lines. A lost or timed-out worker gets up to two retries. The sweep reports an exhausted unit and continues with independent work. Resuming reuses the saved frame list, filters, unmetered checkpoints and completed receipts. The worker count can change. Start a new run for changed frames or filters.

Each accepted candidate has a solo MIDI and a YAML receipt. The receipt carries up to three certified combinations, ranked by devices and the counterpoint preference. Candidate names are stable across retries and worker counts. A completed subject with zero accepted combinations leaves a `.done` receipt. Each frame writes its own receipts and shares the run's `auditions/` directory.

## Auditioning arrivals

The sweep starts a watcher for each frame. The watcher renders as receipts arrive, scans once more when the frame closes and writes `watch.log` beside the frame. Use `--watch-device` to ask the sweep for a particular device, or run the watcher separately against saved receipts:

```powershell
.venv\Scripts\python.exe tools\dcp\dcp_watch_samples.py 'output\subjectgen\<run>' --device stretto --once
```

A general audition includes the home statement and at least one clean polyphonic device. When asked for a device, it needs a clean example of that device. The watcher judges the sounded lines. It checks consonance, allowed pitches, rhythmic variety and leap recovery. In minor the seventh is raised unless it leaves by descending step, and an ascending sixth into that leading tone is raised too. A stretto audition plays the certified overlap, with both voices ending together. Transforms can pair the original lines with inversion, augmentation or diminution where the note values fit.

The name begins with the mode letter and six base-36 count digits. They give the subject, CS1 and CS2 note counts, total strettos, certified distances and distinct clean devices. A sequence number makes the name unique. Device-specific samples append the device name.

## Reading the sweep log

Stage 2 logs accepted subjects after their MIDI and receipt are written. Receipts retain per-pair rejection reasons. Frame and campaign totals distinguish the number passing each check from the number passing all checks up to that point. Earlier failures leave later checks unevaluated. The rates describe the configured search; a sweep that targets tenths and twelfths tells us about that search.

## Earlier sweep evidence

The original enumerator gave 224 distinct lines in 538 receipts, with one closing-hold shape. Stage 1 now composes from the library rules. A pre-2026-11-27 run can still resume from those saved lines. A trial of all-attack consonance admitted zero strettos across 206 clean pairs. Under the strong-beat resolution rule, 72 of 1,330 passed. These are results from different sweeps with their own gates.

## Preparing the library

Packing and collecting take the same receipts to two different destinations.

- **Pack** writes one `subjects.yaml` per frame under the run's `library/` folder. Promote a reviewed export with `--src`. The promoter checks the frames and the library's pins before changing the committed library.
- **Collect** writes one catalogue of subjects with clean auditions. Use `--out` for a scratch comparison. For overlapping frame records, a later run on the command line wins.

```powershell
.venv\Scripts\python.exe tools\dcp\dcp_pack_subjects.py 'output\subjectgen\<run>'
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src 'output\subjectgen\<run>\library'
.venv\Scripts\python.exe tools\dcp\dcp_collect_subjects.py 'output\subjectgen\<run>' --out output\subjects.yaml
```

See the [committed library guide](../../data/counterpoint/subjects/_readme.md) for the promoted frames, pinned rows and the three-voice build.

## One flat subjects file

`data/counterpoint/subjects.yaml` is the flat Composer catalogue. A version 2 entry gives the line one stable ID and stores a record for each certified frame. The frame records carry the metre, length, harmonic rhythm, voice count, audition name, device count and combinations. A line with several metres has one ID and several frame records. A pin selects a compatible frame.

Committed three-voice manifests also feed the catalogue. `tools/dcp/dcp_catalogue_from_manifests.py` replaces the three-voice records from those manifests. The best clean audition determines the device count; rows without one are still listed with zero devices. The adjacent JSON cache is derived from the YAML and rebuilt when it changes.

Composer uses the brief to find compatible catalogue rows. With an automatic metre, the Subject tab offers the metres available to the form. A fixed metre narrows the list. Grail is the capability query for the richest devices. The per-frame library still serves manifest consumers and published pins.
