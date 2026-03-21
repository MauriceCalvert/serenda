# Result: Exordium Implementation -- answer_interval + exordium demo writer

## Code Changes

### Step 1: Genre YAML files
- `data/genres/invention.genre.yaml`: Added `answer_interval: 8`. Renamed `key_journey_major/minor` to `development_journey_major/minor`, removed leading I and trailing I.
- `data/genres/fugue_2.genre.yaml`: Added `answer_interval: 5`. Same rename. Development journeys: `[V, vi, ii, IV]` / `[III, VII, v, iv]`.

### Step 2: domain.py
- `ResolvedBrief`: Added `answer_interval: int` field after `subject_modulates`.
- `GeneratedSubjectPair.answer_type` comment updated to `"tonal" | "real" | "octave"`.

### Step 3: brief_resolver.py
- Added `VALID_ANSWER_INTERVALS: frozenset = frozenset({5, 8})`.
- Reads `answer_interval` from merged dict, validates, defaults to 5.
- Renamed field reads from `key_journey_major/minor` to `development_journey_major/minor`.
- Constructs full journey: `exposition_labels + dev_journey + ["I"]`, where exposition is `[I, V]` for interval=5, `[I, I]` for interval=8.
- Passes `answer_interval` to `ResolvedBrief` constructor.

### Step 4: answer_generator.py
- Added `"octave"` to `VALID_ANSWER_TYPES`.
- Early return for `answer_type == "octave"`: returns unaltered degrees and durations.

### Step 5: subject_generator/generate.py
- When `brief.answer_interval == 8`, sets `answer_type = "octave"` directly, bypassing `_detect_answer_type`.

### Step 6: tools/exordium_writer.py
- New standalone tool. Generates one subject pair once (using invention parameters), then reuses the same subject, CS, and zones for both genres.
- Only the answer differs: octave for invention, tonal for fugue.
- Shared overrides (affect, subject_length_bars, scope, stretto, harmonic_rhythm, codetta, opening_degree, opening_octave) ensure identical subject generation.
- Imports helpers from subject_writer.py (no duplication).
- Section 1: subject solo. Section 2: answer entry + CS simultaneously.
- For invention (interval=8): answer one octave below, same key.
- For fugue (interval=5): answer in dominant key (G when home=C).

### Step 7: Execution
- `python tools/exordium_writer.py --key C --tempo 100`
- Seed: 184164347
- 4 files in `output/exordium/`.
- Both genres share the same subject `[1,4,3,4,6,1,7,2,4,1,7,5]`.

## Bob's Assessment

**Both demos share the same subject** `[1,4,3,4,6,1,7,2,4,1,7,5]` and the same CS. Bars 1-2 are byte-identical across the two .note files.

**Invention:** Bar 3 bass enters with the identical degree sequence one octave below (C4, F4, E4... all naturals). Both voices stay in C major. The theme is immediately recognisable in the lower register.

**Fugue:** Bar 3 bass enters with a tonal answer in G major (D4, G3, F#3...). The F# is the first accidental -- the listener hears a harmonic shift. The intervals are mutated at the tonic-dominant boundary.

**Comparison:** Same subject, two different answers. The invention answer is a carbon copy in a lower register; the fugue answer introduces the dominant key. The difference is audible and comes entirely from answer_interval.

## Chaz's Diagnosis

1. `answer_interval` flows correctly: YAML -> brief_resolver (validates, resolves) -> ResolvedBrief -> generate.py (branches on value) -> answer_generator (handles "octave").
2. When interval=8: `_detect_answer_type` bypassed, `answer_type="octave"`, answer degrees identical to subject degrees. Confirmed in output.
3. Key journey: invention starts `[I, I, ...]`, fugue starts `[I, V, ...]`. Development journeys loaded from renamed YAML fields and truncated by scope.

## Acceptance Criteria

- [x] 4 files exist in `output/exordium/`.
- [x] Both genres used same seed (184164347, visible in filenames).
- [x] Invention .note shows identical degree sequences in both voices, one octave apart.
- [x] Fugue .note shows tonal answer (degrees differ from subject), answer in G major.
- [x] Both files have solo section then two-voice section.
- [x] Tool runs without errors for both genres in single invocation.
