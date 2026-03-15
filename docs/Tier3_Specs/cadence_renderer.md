# Spec: cadence_renderer.py

**Responsibility:** Render a CadenceSpec to Notes. No musical decisions
beyond the lookup tables in `data/cadences/templates.yaml`.

**File:** `cadence_renderer.py`
**Data:** `data/cadences/templates.yaml`

---

## Cascade status (L025)

`degrees_to_midi` is removed; all pitch computation uses
`degree_and_octave_to_midi` via `spec.octaves`. The `prior_notes`
parameter is removed from `render_cadence`; its former purpose
(proximity-based octave continuity) is forbidden under L025. Octave
continuity is now guaranteed by the planner, which reads the arc register
target and the preceding entry's ending register when assigning
`CadenceSpec.octaves`. Cross-section checks (S03, S05) are performed
in `renderer.py` from the rendered note lists; `cadence_renderer` is not
involved.

---

## Template format

`templates.yaml` uses 1-based degrees and duration fractions:

```yaml
cadenza_semplice:
  "4/4":
    bars: 1
    soprano:
      degrees: [2, 1]
      durations: ["1/2", "1/2"]
    bass:
      degrees: [5, 1]
      durations: ["1/2", "1/2"]
```

Brava maps cadence types to template names:

| cadence_type | template name       |
|---|---|
| PAC          | cadenza_composta    |
| HC           | cadenza_semplice    |
| IAC          | cadenza_semplice    |
| DC           | cadenza_semplice    |

For IAC: after applying the template, the soprano resolution pitch is
left at the mediant (degree 3) rather than the tonic.
For DC: the bass resolution pitch is the submediant (degree 6).
These adjustments are applied after rendering the template.

---

## Class: CadenceRenderer

### `CadenceRenderer.__init__(self, templates_path: Path)`

Loads `templates.yaml` from `templates_path`. Raises `FileNotFoundError`
if the file does not exist.

### `CadenceRenderer.render_cadence(self, spec: CadenceSpec, scoring: Scoring, onset: Fraction, bar_length: Fraction) -> list[Note]`

Returns all notes for the cadence starting at `onset`.

Steps:
1. Select template name from the cadence type map.
2. Look up the template for `spec.cadence_type` and the metre string
   `"{numerator}/{denominator}"` derived from `bar_length`.
3. For each voice in the template (soprano = voice 0, bass = last voice),
   retrieve `spec.octaves[voice]` — the list of octave integers, one per
   note in this voice's template sequence. These were assigned by
   `cadence_planner` from `arc_planner.register_target` at the cadence bar.
   Template duration strings in `templates.yaml` are fraction-of-bar (e.g.
   `"1/2"` = half a bar, not a minim). Convert to whole-note units before
   constructing Notes: `duration_wn = Fraction(template_duration_string) * bar_length`.
   For 4/4 (`bar_length = Fraction(1)`) this is numerically a no-op, but the
   multiplication is mandatory so the renderer is correct when `bar_length` ≠ 1.
4. For each degree `d` at index `i` in the template's degree sequence for
   this voice, compute
   `raise_lt = (parse_key(spec.local_key)[1] == "minor")`
   `pitch = degree_and_octave_to_midi(d, spec.octaves[voice][i], spec.local_key, raise_lt)`
   and construct the Note. No proximity lookup; no prior_notes.
5. Apply IAC or DC pitch adjustment if needed.
6. If `spec.suspension` is not None, call `insert_suspension`.
7. Return assembled notes.

---

## Functions

### `insert_suspension(notes: list[Note], suspension_type: str, onset: Fraction, bar_length: Fraction) -> list[Note]`

Modifies the soprano line in the resolution bar (the final bar of the
cadence, starting at `onset + (spec.bars - 1) * bar_length`).

The soprano's onset-0 note in the resolution bar is replaced by two
notes:
1. Preparation: the soprano pitch from the pre-dominant bar, from
   resolution-bar onset to resolution-bar onset + `bar_length / 2`.
2. Resolution: the correct soprano pitch from the template, from
   `bar_length / 2` to `bar_length`.

Preparation pitch offsets from the resolution pitch (diatonic steps):

| suspension_type | preparation is resolution + diatonic steps |
|---|---|
| "4-3"           | +1 |
| "7-6"           | +1 |
| "9-8"           | +2 |

The preparation pitch is computed using `music_math.degree_to_pitch_class`
(with `sharpen_leading_tone=True` for minor keys) in the cadence's local
key.

Raises `ValueError` if `suspension_type` not in {"4-3", "7-6", "9-8"}.

---

## Tests

### `test_render_cadence_pac_note_count`
Assert 2-bar PAC with no suspension produces 4 notes (2 voices × 2 bars,
one note per voice per bar).

### `test_render_cadence_pac_suspension_note_count`
Assert PAC with suspension produces 5 notes.

### `test_render_cadence_hc_note_count`
Assert 1-bar HC produces 2 notes.

### `test_render_cadence_soprano_descends`
For a PAC in C: assert soprano pitch in bar 1 (pre-dominant) is higher
than soprano pitch in bar 2 (resolution).

### `test_render_cadence_bass_tonic_at_pac`
For a PAC in C: assert bass note in resolution bar is pitch class 0 (C).

### `test_render_cadence_metre_4_4`
Assert template for "4/4" is selected when `bar_length == Fraction(1)`.

### `test_render_cadence_explicit_octaves_used`
For a PAC in C with `spec.octaves[0] = [4, 4]` (soprano) and
`spec.octaves[1] = [3, 3]` (bass): assert the rendered soprano
notes have pitches derived from octave 4 (i.e. MIDI 60-range) and
bass notes from octave 3. (Verifies that `spec.octaves` is used,
not proximity inference.)

### `test_insert_suspension_4_3_timing`
Assert preparation note ends at `bar_length / 2` and resolution note
starts at `bar_length / 2`.

### `test_insert_suspension_bad_type`
Assert `insert_suspension(..., "5-4", ...)` raises `ValueError`.

### `test_render_cadence_iac_soprano`
For an IAC in C: assert soprano resolution pitch is pitch class 4 (E),
not 0 (C).
