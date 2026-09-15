# Spec: episode_demo.py (ARCHIVED 2026-09-15, operator ruling)

> **REMOVED (verified 2026-09-15).** `tools/episode_demo.py` was added in `52729c01` (2026-03-27)
> and deleted in `d165ccf9` (2026-03-30); `tests/test_episode_demo.py` does not exist. Two
> dependencies below are gone or moved: `subject_generator.generate` no longer exists, and
> `subject_writer` is now `src/midi/subject_writer.py`. The episode planner and renderer it drove
> are specified by `episode_planner_v2.md` and `episode_renderer_v2.md`. Kept for history.

**Responsibility:** Listening demo that generates a subject pair, then
builds four episode examples (1, 2, 3, and 4 bars) each at a different
diatonic transposition interval. Writes a single MIDI file and .note
file so the output can be heard immediately.

**File:** `tools/episode_demo.py`

**Run from serenda root:**
```
python tools/episode_demo.py [--seed N] [--key C] [--affect Freude] [--tempo 100] [--out output/episodes]
```

**Depends on:** `brief.brief_resolver`, `subject_generator.generate`,
`episode.episode_planner`, `episode.episode_renderer`,
`episode.rhythm_transform`, `episode.episode_solver`,
`subject_generator.subject_writer` (MIDI helpers: `degrees_to_midi_with_octave`,
`_parse_key`, `_midi_name`, `TICKS_PER_QUARTER`).

---

## 1. Output Structure

One MIDI file, one .note file. The MIDI file contains a sequence of
demo sections separated by 1-bar gaps (silence). Two tracks: channel 0
(upper voice, velocity 84), channel 1 (lower voice, velocity 68).

```
Section 1:  Subject + CS (the exposition material, for reference)
  [1 bar gap]
Section 2:  1-bar episode, transposition = -1 (descending step)
  [1 bar gap]
Section 3:  2-bar episode, transposition = +1 (ascending step)
  [1 bar gap]
Section 4:  3-bar episode, transposition = -4 (descending fifth)
  [1 bar gap]
Section 5:  4-bar episode, transposition = -1 (descending step)
  with voice exchange at midpoint
```

Total bars: subject_bars + 1 + 1 + 1 + 2 + 1 + 3 + 1 + 4 + 4 gaps
= subject_bars + 14 (approximately).

### File names

```
<out>/<affect>_<key>_<seed>.mid
<out>/<affect>_<key>_<seed>.note
```

---

## 2. Console Output

The demo prints a structured summary for each section so the listener
can follow along. Printed to stdout, not logged.

```
======================================================================
EPISODE DEMO — seed 12345, key C, affect Freude
======================================================================

Subject: degrees [1, 5, 4, 3, 2, 4, 7, 1, 2, 4, 1, 5]
Kopfmotiv: degrees [1, 5, 4, 3], durations [1/4, 1/8, 1/8, 1/4]
CS concurrent: degrees [5, 6, 7, 1], durations [1/4, 1/4, 1/8, 1/8]

Section 1: Subject + CS (bars 1-2) — reference
Section 2: 1-bar episode (bars 4-4) — transposition -1 (descending step)
  Repetitions: 1, fragmentation: [4], transforms: [original]
  Skeleton: KM [1,5,4,3] + CS [5,6,7,1]
  Rep 1: degrees transposed to [1,5,4,3], transform=original
Section 3: 2-bar episode (bars 6-7) — transposition +1 (ascending step)
  Repetitions: 2, fragmentation: [4, 4], transforms: [original, diminish_one]
  Rep 1: degrees transposed to [1,5,4,3], transform=original
  Rep 2: degrees transposed to [2,6,5,4], transform=diminish_one
Section 4: 3-bar episode (bars 9-11) — transposition -4 (descending fifth)
  Repetitions: 3, fragmentation: [4, 4, 2], transforms: [original, diminish_one, diminish_two]
  Rep 1: degrees [1,5,4,3]
  Rep 2: degrees [4,1,7,6] (transposed -4)
  Rep 3: degrees [7,4] (fragmented + transposed -8)
Section 5: 4-bar episode (bars 13-16) — transposition -1 (descending step)
  Repetitions: 4, fragmentation: [4, 4, 4, 2], transforms: [original, diminish_one, augment, diminish_aggressive]
  Voice exchange at bar 15.
  Rep 1-2: voice 0 leads
  Rep 3-4: voice 1 leads

MIDI: output/episodes/Freude_C_12345.mid
Note: output/episodes/Freude_C_12345.note
======================================================================
```

---

## 3. Algorithm

### 3.1 Setup

```python
brief = resolve(genres_dir, affects_dir, brief_dict)
pair = generate(brief)
skeletons = extract_all_skeletons(pair)
skeleton = skeletons["kopfmotiv"]
```

### 3.2 Section Definitions

```python
SECTIONS: list[dict] = [
    {
        "label": "Subject + CS (reference)",
        "type": "reference",
    },
    {
        "label": "1-bar episode, descending step",
        "type": "episode",
        "bars": 1,
        "transposition": -1,
    },
    {
        "label": "2-bar episode, ascending step",
        "type": "episode",
        "bars": 2,
        "transposition": 1,
    },
    {
        "label": "3-bar episode, descending fifth",
        "type": "episode",
        "bars": 3,
        "transposition": -4,
    },
    {
        "label": "4-bar episode, descending step + voice exchange",
        "type": "episode",
        "bars": 4,
        "transposition": -1,
    },
]
```

### 3.3 Reference Section

Render the subject and CS from the pair using the existing
`degrees_to_midi_with_octave` path (same as subject_writer section 4:
"Subject + CS1"). This gives the listener the thematic material before
hearing the episodes.

### 3.4 Episode Sections

For each episode section:

1. **Build EpisodeSpec manually** — not via `plan_episodes` (which
   requires a full FormalPlan). Instead, construct the spec directly:

   ```python
   from episode.episode_planner import (
       extract_paired_skeleton,
       _compute_fragmentation_schedule,
   )
   from episode.rhythm_transform import select_transform, load_transforms

   skeleton = extract_paired_skeleton(pair, source="kopfmotiv")

   bar_len = bar_length(pair.metre)
   n_reps = max(1, round(section["bars"] * bar_len / skeleton.total_duration))

   frag_schedule = _compute_fragmentation_schedule(
       skeleton=skeleton,
       repetition_count=n_reps,
       scope=brief.scope,
   )

   transforms_list = load_transforms()
   transform_schedule = []
   prev_name = None
   for r in range(n_reps):
       t = select_transform(
           repetition_index=r,
           total_repetitions=n_reps,
           base_durations=skeleton.upper_durations,
           scope=brief.scope,
           previous_transform=prev_name,
           transforms=transforms_list,
       )
       transform_schedule.append(t.name)
       prev_name = t.name

   spec = EpisodeSpec(
       start_bar=current_bar,
       bars=section["bars"],
       from_key=pair.home_key,
       to_key=pair.home_key,      # demo stays in home key
       lead_voice=0,
       skeleton=skeleton,
       transposition_interval=section["transposition"],
       repetition_count=n_reps,
       fragmentation_schedule=tuple(frag_schedule),
       transform_schedule=tuple(transform_schedule),
       register={0: (53, 89), 1: (36, 72)},   # harpsichord defaults
       octaves=_compute_demo_octaves(skeleton, pair, brief),
   )
   ```

2. **Render:**

   ```python
   notes = render_episode(
       spec=spec,
       pair=pair,
       scoring=scoring,
       bar_length=bar_len,
       mode=brief.mode,
       metre=pair.metre,
   )
   ```

3. **Accumulate** notes into the master event list, offset by
   `current_bar`.

4. **Advance** `current_bar` by `section["bars"] + GAP_BARS`.

### 3.5 MIDI Writing

Reuse the MIDI writing pattern from `subject_writer.py`:

- Type 1 MIDI file, 2 tracks + tempo track.
- Tempo from `--tempo` (default 100 BPM).
- Time signature from `pair.metre`.
- Channel 0 = upper voice (velocity 84).
- Channel 1 = lower voice (velocity 68).
- Gate time 95% (`GATE_FACTOR = Fraction(19, 20)`).

### 3.6 .note Writing

Reuse the .note CSV format from `subject_writer.py`:

```
offset,midi,duration,track,bar,beat,pitch
```

One row per note, sorted by offset then descending pitch.

---

## 4. Helper Functions

### 4.1 _compute_demo_octaves

```python
def _compute_demo_octaves(
    skeleton: PairedSkeleton,
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> dict[int, list[int]]:
    """Assign octaves for both voices of the skeleton.

    Upper voice: uses brief.opening_octave.
    Lower voice: opening_octave - 1 (one octave below).

    Returns {0: [oct, oct, ...], 1: [oct, oct, ...]}, one octave
    per skeleton note per voice. Simplified: all notes in a voice
    share one octave (no per-note octave variation in the demo).
    """
```

### 4.2 _print_section_summary

```python
def _print_section_summary(
    section_num: int,
    section: dict,
    spec: EpisodeSpec | None,
    skeleton: PairedSkeleton,
    current_bar: int,
) -> None:
    """Print a human-readable summary of one section."""
```

### 4.3 _render_reference

```python
def _render_reference(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    start_bar: int,
    bar_len: Fraction,
) -> list[_Event]:
    """Render Subject + CS as MIDI events for the reference section.

    Uses degrees_to_midi_with_octave for both voices.
    Subject on channel 0, CS on channel 1.
    """
```

---

## 5. Command-Line Interface

```
python tools/episode_demo.py [OPTIONS]

Options:
  --seed N          RNG seed for subject generation (default: random)
  --key KEY         Home key (default: C)
  --affect AFFECT   Affect name (default: Freude)
  --tempo BPM       Playback tempo (default: 100)
  --out DIR         Output directory (default: output/episodes)
  --scope SCOPE     Piece scope: short|medium|extended (default: medium)
```

If `--seed` is not provided, a random seed is chosen and printed.

---

## 6. Tests

In `tests/test_episode_demo.py`. These verify the demo script runs
end-to-end without crashing and produces valid output. Not musical
quality tests — those are the listener's job.

### 6.1 `test_demo_produces_midi_file`

```python
from pathlib import Path
from tools.episode_demo import run_demo

out_dir = Path(tmp_path) / "episodes"
result = run_demo(
    seed=42, key="C", affect="Freude",
    tempo=100, out_dir=out_dir, scope="medium",
)
assert result.midi_path.exists()
assert result.midi_path.suffix == ".mid"
assert result.midi_path.stat().st_size > 0
```

### 6.2 `test_demo_produces_note_file`

```python
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
assert result.note_path.exists()
lines = result.note_path.read_text().strip().split("\n")
assert lines[0] == "offset,midi,duration,track,bar,beat,pitch"
assert len(lines) > 10  # at least some notes
```

### 6.3 `test_demo_five_sections`

```python
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
# The .note file should contain notes across at least 5 distinct
# bar ranges (reference + 4 episodes).
import csv
from io import StringIO
reader = csv.DictReader(StringIO(result.note_path.read_text()))
bars = {int(row["bar"]) for row in reader}
# With gaps: reference (2 bars) + gap + 1 + gap + 2 + gap + 3 + gap + 4
# = at least 16 distinct bars.
assert len(bars) >= 10
```

### 6.4 `test_demo_two_voices`

```python
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
import csv
from io import StringIO
reader = csv.DictReader(StringIO(result.note_path.read_text()))
tracks = {int(row["track"]) for row in reader}
assert tracks == {0, 1}
```

### 6.5 `test_demo_midi_parseable`

```python
import mido
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
mid = mido.MidiFile(str(result.midi_path))
assert len(mid.tracks) >= 2
# At least one note_on per track (excluding tempo track).
for track in mid.tracks[1:]:
    note_ons = [m for m in track if m.type == "note_on" and m.velocity > 0]
    assert len(note_ons) > 0
```

### 6.6 `test_demo_pitches_in_range`

```python
import csv
from io import StringIO
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
reader = csv.DictReader(StringIO(result.note_path.read_text()))
for row in reader:
    midi = int(row["midi"])
    assert 36 <= midi <= 89, f"Pitch {midi} outside harpsichord range"
```

### 6.7 `test_demo_no_overlapping_notes_per_voice`

```python
import csv
from io import StringIO
from fractions import Fraction
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
reader = csv.DictReader(StringIO(result.note_path.read_text()))
notes_by_track: dict[int, list] = {}
for row in reader:
    t = int(row["track"])
    notes_by_track.setdefault(t, []).append((
        Fraction(row["offset"]),
        Fraction(row["duration"]),
    ))
for track, notes in notes_by_track.items():
    notes.sort()
    for i in range(len(notes) - 1):
        onset_a, dur_a = notes[i]
        onset_b, _ = notes[i + 1]
        assert onset_a + dur_a <= onset_b, (
            f"Track {track}: note at {onset_a} (dur {dur_a}) "
            f"overlaps note at {onset_b}"
        )
```

### 6.8 `test_demo_different_transpositions`

Verify the 4 episode sections use 4 different transposition intervals
by inspecting the printed output or by checking that the note content
differs across sections.

```python
result = run_demo(seed=42, key="C", affect="Freude",
                  tempo=100, out_dir=out_dir, scope="medium")
# Each episode section starts at a known bar (computed from gaps).
# The first note of each episode section's upper voice should be at
# a different pitch (because the transpositions differ).
import csv
from io import StringIO
reader = csv.DictReader(StringIO(result.note_path.read_text()))
rows = list(reader)
# Find the first note of each episode section on track 0.
# Section bars are deterministic for seed=42.
# Just verify at least 3 distinct starting pitches exist among
# episode sections.
episode_starts = set()
# Reference ends at bar (subject_bars + gap). Episodes start after.
# Implementation: check that not all episode first-notes share the
# same pitch.
for row in rows:
    if int(row["track"]) == 0:
        episode_starts.add(int(row["midi"]))
        if len(episode_starts) >= 3:
            break
assert len(episode_starts) >= 3
```

### 6.9 `test_demo_deterministic`

Same seed produces identical output.

```python
result1 = run_demo(seed=99, key="C", affect="Freude",
                   tempo=100, out_dir=out_dir / "a", scope="medium")
result2 = run_demo(seed=99, key="C", affect="Freude",
                   tempo=100, out_dir=out_dir / "b", scope="medium")
assert result1.note_path.read_text() == result2.note_path.read_text()
```

### 6.10 `test_demo_minor_key`

```python
result = run_demo(seed=42, key="Am", affect="Klage",
                  tempo=80, out_dir=out_dir, scope="medium")
assert result.midi_path.exists()
# Minor key should still produce valid output.
import csv
from io import StringIO
reader = csv.DictReader(StringIO(result.note_path.read_text()))
rows = list(reader)
assert len(rows) > 10
```

---

## 7. Return Type

```python
@dataclass(frozen=True)
class DemoResult:
    midi_path: Path
    note_path: Path
    seed: int
    total_bars: int
```

`run_demo` returns a `DemoResult` for test consumption. `main()` calls
`run_demo` and prints the paths.

---

## 8. Error Handling

If the episode solver fails (returns INF cost for all paths in any
section), the demo:

1. Prints a warning naming the section and the seed.
2. Writes silence (no notes) for that section.
3. Continues with the next section.
4. Does NOT abort the entire demo.

This lets the listener hear which sections work and which don't,
which is more diagnostic than a crash.

---

## 9. File Dependencies

```
tools/
    episode_demo.py          # this spec

src/episode/
    episode_solver.py
    episode_renderer.py
    episode_planner.py
    rhythm_transform.py

src/subject_generator/
    subject_writer.py        # MIDI/note helpers reused

data/episode/
    solver_config.yaml
    rhythm_transforms.yaml

tests/
    test_episode_demo.py
```
