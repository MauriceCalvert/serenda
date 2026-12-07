# Spec: the breath report -- how long the motion runs unbroken, in time, report mode

**Status:** built at stage BR's BR.1 (the N-voice parts lane, 2026-10-01), wave R. A pure measurement in mode
`report`: never a fault tier, never gating, never counted by E010. The driver traces it beside the final gate; the
census tool runs it over a Q1 root. The line reaches every `.trace`, flat or a device walk's tree (S7).

**Design of record:** `output/nvoice_parts/br/design.md` S7.3 (the BR design, revision 3), which adopts the ceiling
census's verdict `output/nvoice_parts/br/ceiling/verdict.md` S3.2; the interruption definitions are the ceiling
census's any8 (`ceiling/ours.md`, "What was measured"). His rule (2026-10-01): *"after 30 seconds of continuous
motion, start looking for a place to place a breath"*; his 16-25 bars, said in seconds, is the report-only 65 s
ceiling. (The `output/` tree is a local, untracked artefact area: these design and census files lived in the build
session's checkout and are not in the repository. The tracked record is `docs/Tier3_Design/nvoice_parts.md`'s BR row
and items 205-221.)

**Responsibility:** measure, on the finished surface, every stretch of unbroken motion in seconds at the brief's
tempo; list every stretch past `BREATH_AFTER_SECONDS` (30) with its excess and flag one past `BREATH_CEILING_SECONDS`
(65); name every planned phrase breath that no interruption marks (`missed`). It refuses nothing a piece does: a piece
that never breathes is reported, never refused (a breath count would be the metric target BR refused, and his rule is
a strong default, not a law). It refuses only inputs that break its contract, naming the fix.

**Modules:** `src/checker/breath_report.py` (the API, the stretches, the line; 41 statements),
`src/checker/breath_report_stops.py` (the runner rest, the general hold, the merge; 32),
`src/checker/breath_report_arrival.py` (the articulated arrival; 40), `src/driver_breath.py` (the driver's two
stages, `runner_by_bar` and `trace_breath_report`, called from `src/driver_pipeline.py`),
`tools/research/breath_census.py` (the census; an analysis tool, M008 opt-out). Tests: `tests/breath_report_test.py`,
`tools/research/breath_census_test.py`.

**Depends on:** `theory.tempo_seconds.seconds_of` (the one declared L028 crossing: the report converts durations to
seconds only there), `theory.tempo_notation.felt_beat_length` (the felt beat), `theory.metre` (`bar_length`,
`bar_and_beat`, `is_strong_beat_onset`), `common.constants_breath` (`BREATH_AFTER_SECONDS`, `BREATH_CEILING_SECONDS`),
`checker.note_stream_reader.read_voices` (the census's exact `.note` read), `planner.phrase_breath_trace.BREATH_TAG`
(the census's breath-line anchor).

---

## 1 · The measurement

**The surface.** Each voice's notes as `(onset, duration, MIDI pitch)` in whole notes, exact Fractions, in (onset,
pitch) order: `surface_of(notes)` from the composed `Note`s, or the `.note`'s exact columns.

**The interruptions** (each an interval `[start, end)`; their union is merged):

1. **A runner rest of a quaver or more.** A gap in the sounding of one voice (its notes' merged coverage) of at least
   a quaver, where that voice RUNS the bar the gap starts in: the plan's runner per bar where the plan seats one,
   else the voice attacking most in that bar (the lowest on a tie). The interval is `[its release, its next attack)`.
   A shorter drop is articulation, not a breath; a rest in a voice that does not run is no interruption.
2. **A general hold.** No voice attacks for at least one FELT beat (`felt_beat_length`: a dotted crotchet in a
   compound /8 metre, 3/8 included; a minim alla breve; else a crotchet), and the motion STOPPED: the gap is at least
   twice the lower median composite inter-onset interval of the gaps starting within the felt beat before it (else
   of the gap just before). A passage merely moving in the beat value (crotchets in 4/4) holds nowhere; the opening
   gap is never a hold. The interval is `[the last attack, the next)`. Equality counts at both thresholds.
3. **An articulated arrival.** A key-free surface clausula: on a strong beat (`is_strong_beat_onset`) the bass (the
   voice of lowest median pitch) attacks a pitch class a fifth below its previous attack (5 -> 1) and the top (the
   highest median) sounds that root or its third, reached by step (its last attack at or before the arrival, a
   semitone or a tone from the one before). Bar 1 and the last two bars are not searched. It interrupts when the
   surface ARTICULATES it: the top or the bass lands (attacks within half a running value of the arrival; the running
   value is the surface's modal duration) on a note at least twice its own context median (its notes in the two bars
   before the approach window, the window half a bar where a bar lasts a dotted minim or more, else the bar) and two
   running values long, and either such a landing lasts a felt beat (the motion THINS) or both land long. The
   interval is `[the arrival, the arrival + a felt beat)`. A one-voice surface has no arrival.

**A stretch** is the time between two interruptions, from the piece's start to its LAST ATTACK (the final chord's
onset: the final hold ends the piece, it is not a breath), in whole notes and in seconds at the brief's `tempo_bpm`.

**A planned breath** `(bar, landing, barline)` is MISSED when no interruption overlaps `[landing, barline)`. A BR
breath counts by construction (its attack stream stops at least a felt beat, a general hold; its release of a quaver
or more is also a runner rest), so a missed breath is a build defect or a breath the surface did not realise.

**What it is not.** Not a `check_piece` kind (`check_piece` holds no tempo); not E010; not a target. No genre is
labelled "one arc": that declaration is his (the BR design S12 Q3, undecided), so every genre is reported alike.
The clock is the brief's `tempo_bpm`: the playback `--tempo` and the humanised rubato move no stretch.

## 2 · Where it runs, and its inputs

- **The driver** (`driver_pipeline._gate_and_score`), after the gate's faults are traced, calls
  `driver_breath.trace_breath_report(tracer, notes=all_notes, brief, plan, runners)`, which traces
  `measure_breath(surface=surface_of(all_notes), metre=brief.metre, tempo_bpm=brief.tempo_bpm,
  runner_by_bar=runners, planned=<the plan's phrase breaths>)`; `runners` is `driver_breath.runner_by_bar(plan, brief)`,
  taken before the gate runs. The runner per bar is the same the
  repetition warning reads (None for a genre with no texture preset), the planned breaths `FormalPlan.breath_plan`'s
  `(bar, landing, barline)` (none where the plan has no breath plan). One `.trace` line (S3).
- **The census** (`tools/research/breath_census.py`, S4) reads the same three facts from a composed piece's files: the
  `.note`, the `.brief`'s metre and `tempo_bpm`, and the `.trace`'s texture turns (`turn bA-B  runner vN`) and
  `L2br Breath b<bar>: ... span <S> (...)` lines (each landing a span before its barline).

**Refused inputs** (asserts naming the fix): an empty surface, a voice with no notes, a float onset or duration, a
duration of zero or less; a planned breath outside `[0, last attack]` or landing at or after its barline; a runner
that is not a voice of the surface; a tempo of zero or less (`seconds_of`).

## 3 · The `.trace` line

```
Breath report (report, never gating): q=59; 1 stretches; longest 69.2 s = 17.0 bars = 68.0 crotchets, b1.1-b18.1;
past 30 s: b1.1-b18.1 69.2 s (+39.2 s, OVER 65 s); planned breaths 0, missed none
```

One line (wrapped here): the brief's tempo, the stretch count, the longest stretch in seconds, bars and crotchets and
where it falls (`b<bar>.<beat>`, 1-based, the metre's own beat unit), every stretch past 30 s with its excess
(` | `-separated, `OVER 65 s` past the ceiling, `none` if none), the planned breaths and the bars of those missed.

## 4 · The census

```
.venv\Scripts\python.exe tools\research\breath_census.py D:\q1\<root> [--pieces] [--json <rows.json>]
```

A Q1 root (`<root>/<set>/<stem>.note`) or one compose's folder (`<root>/<stem>.note`, as D/23's). It prints a table
per genre over distinct pieces (by the `.note`'s md5): pieces, the longest stretch's median and maximum in seconds
(the piece), the pieces with a stretch past 30 s and past 65 s, the planned breaths and the missed. `--pieces` adds
every piece's report line; `--json` writes one row per composed piece (set, stem, genre, metre, tempo, md5, the
longest stretch, every stretch, the excesses past 30 s, over the ceiling, planned, missed). It replaces the ceiling
census's scratch measurement (`ceiling/scratch/ceiling_ours.py`). Exit 0 always.

**The BEFORE census** (`D:\q1\br_before`, 230 composes, 171 distinct; no breath built yet):

| genre | pieces | longest s, median / max | past 30 s | over 65 s |
|---|---|---|---|---|
| prelude_arch | 25 | 97.6 / 150.0 (Eb_1006) | 25 | 20 |
| prelude | 22 | 68.6 / 145.4 (Bb_8) | 20 | 13 |
| praeludium | 8 | 46.2 / 71.0 (G_1) | 7 | 3 |
| cello_prelude | 3 | 74.8 / 74.8 | 3 | 3 |
| violin_prelude | 5 | 51.3 / 62.4 (D_5) | 5 | 0 |
| duetto | 28 | 21.1 / 65.2 (Am_1002) | 8 | 1 |
| invention | 60 | 27.1 / 40.0 (G_1009) | 18 | 0 |
| sinfonia | 13 | 17.4 / 50.6 (C_1001) | 3 | 0 |
| canons (seven genres, one piece each) | 7 | 13.7 - 46.3 | 4 | 0 |

D/23 (organ, `D:\q1\br_before_d23`): one stretch of 56.1 s, b1.1-b30.1.

## 5 · Fidelity (measured 2026-10-01, `output/nvoice_parts/br/build1/scratch/`)

1. **It is the ceiling census's any8.** Over the same notes (`D:\q1\m2` and `D:\q1\br_before` share every `.note`
   by md5) the report's longest stretch equals `ceiling/pieces.json`'s `any8_s` on 230 of 230 composes (within
   0.06 s, the census's rounding). The census drew its arrivals from the plan's interior PACs as well as the
   surface; the report reads the surface alone (the verdict's inputs: notes, metre, tempo, the runner per bar), and
   no stretch differs for it.
2. **It is not the BR prediction's BEFORE column, by design.** `prediction.json`'s `longest_before_s` is the plan
   mirror's measure: joint silences (every part silent) inside the spun accompanied spans, over the BODY. Of the 56
   spun composes (55 of Q1 and D/23): 18 equal; 27 longer, each by the close (the report runs to the last attack,
   +0.5 to +6.5 s: the close's length, less where the close itself holds before its final chord, `prelude_drawn_16`
   and `_8`); 11 shorter, each by an interruption in a spun bar the joint-silence measure cannot see -- an
   articulated arrival (`B_006` b20, arch 1001 b24, 1011 b2,
   1016 b32, `prelude_drawn_4` b9, `prelude_drawn_5` b8) or a general hold with the parts sustaining
   (`praeludium_drawn_4` b3, b7, b13, b17, D/23 b30, `prelude_drawn_23` b30, `prelude_drawn_24` b22,
   `prelude_drawn_3` b19). A gate comparing the report's AFTER with the prediction's AFTER meets the same two
   differences.
3. **It sees the plan's breaths.** Over `D:\q1\br0_after` (BR.0: every breath planned and traced, no note moved) it
   reports all 79 distinct planned breaths, and D/23's, MISSED.

## 6 · Tests and must-rejects

`tests/breath_report_test.py` (synthetic surfaces, written by hand; E008):

- must report: a runner with no rest for 17 bars at crotchet = 59 (69.2 s) OVER 65 s with its excess; every stretch
  past 30 s with its excess and none under it; a planned breath whose attack-free span is shorter than a felt beat
  and whose release is shorter than a quaver MISSED (the verdict's comma); one whose general hold is exactly one felt
  beat counted; the same short breath with a quaver release counted (the runner rest);
- each interruption at its threshold and not under it: a runner rest of exactly a quaver interrupts, a semiquaver
  does not, a quaver rest in a voice that does not run does not unless the plan seats it as the runner; a general
  hold of exactly a felt beat (a crotchet in 4/4, a dotted crotchet in 6/8) interrupts, under it does not; a gap of
  exactly twice the motion before it is a hold, under twice is not; motion in the beat value holds nowhere; the
  opening gap is no hold; an arrival whose bass lands long interrupts, one not articulated does not; a one-voice
  surface reports;
- must reject: an empty surface, a voice with no notes, a float onset, a zero duration; a planned breath at its
  barline, past the last attack, before the piece; a runner that is no voice; a tempo of zero.

Each threshold and rule was mutated in process (the runner rest's quaver, the hold's stop factor and its removal,
the long landing's factor, the clausula's fifth and its root-or-third, the 30 s listing, the ceiling flag, the felt
beat): the tests kill all ten mutants (`build1/scratch/r_mutants.py`).

`tools/research/breath_census_test.py`: the runner per bar and the planned breaths read off a tree trace and a flat one; a
trace naming no turn has no runner; a breath line the census cannot read is refused, naming `_BREATH`.

## 7 · Where the line lands in the `.trace`

The driver traces the line with `trace_report` (`tracer_pipeline.PipelineTracer`), a persistent buffer emitted in
BOTH trace modes, as the register table's footer is: after the flat lines of a flat `.trace` (the arch, the
imitative, canon and solo-line genres), after the FAULTS / SCORES footer of a device walk's tree (prelude,
praeludium), and before the REGISTER block in either. `trace_decision` lines, by contrast, are dropped in tree mode.
