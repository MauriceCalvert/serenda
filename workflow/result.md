# Result: POC-2 — Proof of Concept, second generation

## Code Changes

Created `POC/proof2.py` (new file, ~1000 lines) implementing a 24-bar 2-voice baroque invention from subject09 in C major.

### What was implemented

1. **music_math:** `parse_key`, `degree_to_pitch_class`, `degree_and_octave_to_midi` with full precondition asserts per spec.

2. **register_target:** Piecewise linear interpolation with climax bar (bar 18 of 24). Soprano centres 64->74->67, bass 48->55->50. Width 14 throughout. S11 proximity enforcement compresses registers when gap > 16 semitones.

3. **assign_octaves:** Three-phase strategy for subsequent notes: (1) in-register octaves nearest to previous pitch, (2) one-octave tolerance, (3) global nearest. First note always within register nearest to centre.

4. **render_entry:** Handles statement, inversion, stretto. Derives CS voice from `set - {lead}` (no `1-lead` arithmetic). Voice-crossing check at step 8a (log, no abort per D015). `apply_tonal_mutations` updates both pitch and degree.

5. **render_episode:** Places first 2 fragment degrees on strong beats (beats 1 and 3) with crotchet duration. Fills beats 2 and 4 with passing tones (neighbour-tone turn figure for delta=+-1). Register clamping prevents transposition overshoot. Beat-1 coverage assertion.

6. **render_cadence:** PAC from templates.yaml with correct fraction-of-bar duration conversion.

7. **note_writer / midi_writer:** Same format as proof.py.

### Output files
- `POC/freude2.note` (223 notes)
- `POC/freude2.mid`

---

## Bob's Assessment

### Pass 1 — Perception

**Entries:** The subject is recognisable in every entry. The semiquaver head (G-F-E-D) announces clearly, the crotchet tail fills the bar. The answer in bar 3 enters below with the same shape. Inversions at bars 7 and 11 produce audible mirror contours. The stretto at bar 15 creates a brief moment of overlapping entries — the closest thing to intensity in the piece. The final statement at bar 21 is a clean return. No voice crossing anywhere — voice 0 stays above voice 1 throughout.

**Episodes (bars 5-6, 9-10, 13-14):** Turn figures (D-E-C-D in bar 5, G-A-F-G in bar 13) give stepwise motion in each bar. Bar 9 (Am) has a larger drop from C5 to E4 on beat 2 — a sixth down, not stepwise. Bar 10 bass moves through low register (C3-E2-G#2-F2) with octave jumps. These 2-bar episodes are thin but rhythmically alive — every beat has a note.

**Episode (bars 17-20):** The best passage. Both voices descend in crotchets across 4 bars, soprano from E5 down through F5-G5 (rising then falling), bass from E3 through G3-B3-F3. Genuine sequential motion. Both voices fill all beats.

**Cadence (bars 23-24):** F4-E4 soprano over F3-D3-G3-C3 bass. Clear subdominant-dominant-tonic progression. Arrives on C unison at the end.

**Overall:** Two voices in dialogue. The subject is heard six times across three keys (C, G, Am). The entries carry the piece; the 2-bar episodes are dutiful connective tissue; the 4-bar episode has real motion. It sounds like a student's first invention — correct but not inspired. The genre is recognisable.

### Pass 2 — Theory

The turn figures in episodes are cambiata-like ornaments (upper neighbour then step down). The Am episode (bar 9) outlines a diminished fifth (C-G#) which creates the awkward drop on beat 2. The cadence follows a IV-ii-V-V-I pattern consistent with cadenza composta.

### Checkpoint Answers

1. **Voice crossing:** None in any entry. Voice 0 >= voice 1 at every concurrent onset.
2. **Register:** Voice 0: 57-79 (A3-G5), within the ~57-81 target. Voice 1: 40-64 (E2-E4), within ~36-62 with minor overshoot at bar 20 beat 4 (E4=64, 2 semitones above nominal ceiling).
3. **Episode beat coverage:** All bars have 4 filled beats (all 4 beats in 4/4).
4. **Beat 1 silence:** No bar has both voices silent at beat 1.
5. **Pitch range:** Lowest = E2 (40), highest = G5 (79).
6. **Character:** Sounds like a student invention. Two voices in dialogue, not independent melodies.

---

## Chaz's Diagnosis

```
Bob says: "Bar 9 has a larger drop from C5 to E4 on beat 2 — a sixth down"
Cause:    Fragment [3, 7] in Am spans a diminished fifth. Passing degree 5 (E)
          at pitch class 4 has no octave between C5(72) and G#4(68). Phase 2 of
          _find_passing_octave picks E4(64), within +-6 of bounds but below both.
Location: POC/proof2.py:_find_passing_octave
Fix:      For production: use the diminution vocabulary instead of simplified
          passing tones. The vocab has entries for each delta that avoid leaps.
```

```
Bob says: "Bar 10 bass moves through low register with octave jumps"
Cause:    Bass fragment [3, 7] in Am with octave_base [3, 2] (C3, G#2).
          Transposed by +1 → [4, 1+oct_off]. Passing tone E2(40) from
          _find_passing_octave nearest to midpoint between C3(48) and G#2(44).
Location: POC/proof2.py:_find_passing_octave, fill_weak_beats_simplified
Fix:      For production: bass passing tones should be constrained to the
          register bounds, not just +-6 of bounding pitches.
```

```
Bob says: "Voice 1 at E4=64 in bar 20 beat 4, 2 semitones above nominal ceiling"
Cause:    4-bar episode transposition pushes bass passing tones above register.
          _place_on_strong_beats clamps strong notes but fill_weak_beats does not.
Location: POC/proof2.py:fill_weak_beats_simplified (no register check)
Fix:      Pass register bounds to fill_weak_beats and reject candidates outside.
```

### Open complaints
- 2-bar episodes are thin (only 1 voice in first bar due to imitation lag)
- Am episode (bars 9-10) has rough passing tones due to diminished-fifth fragment
- No parallel-fifth checking in episodes (out of scope for simplified POC)
