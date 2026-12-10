# Spec: cadence_renderer.py

**Responsibility:** Render a `CadenceSpec` into absolute-time `Note`s
from the formulaic stamps in `data/cadences/templates.yaml`. All
cadences — intermediate (HC, IAC) and the final PAC — are template
stamps; v1 has no separate closing generator. (An earlier revision of
this spec deferred to `formal_section_generators.md`, which was never
written; that supersession is void.)

**Exception — the RETRIEVED running final (operator ruling 2026-08-21,
`cadence_redesign.md` §11).** When `spec.retrieved` is set (a running genre's
final), `render_cadence` branches to `cadence_gesture_render.render_retrieved`
before any template machinery: the close is a real Bach gesture transposed and
octave-seated, not a degree-spelled stamp. `spec.template`/`octaves`/`weight`
are unused on that path.

**File:** `src/cadence/cadence_renderer.py` (the facade and the one public
entry, `render_cadence`, which dispatches a retrieved final to
`cadence_gesture_render` and every other cadence to
`cadence_render_pipeline.render_cadence`; the template model and loader live
in `cadence_template.py`, the positional and pitch internals in
`cadence_voice_geometry.py`, split under M008)
**Data:** `data/cadences/templates.yaml`
**Tests:** `tests/cadence_renderer_test.py`

---

## Template format

Keyed by `(template_name, "N/D" metre string)`. Each entry: `bars`
plus a `soprano` and `bass` line of `degrees` (1-7, local key) and
`durations` (whole-note-unit fraction strings; each line sums to
`bars * bar_length`). Every duration is in `VALID_DURATIONS` (L006),
with 3/4 (dotted minim) additionally permitted in cadential
broadening.

Type-to-template mapping (`CADENCE_TEMPLATE_FOR_TYPE`,
common/constants.py):

| cadence_type | template          | adjustment |
|---|---|---|
| PAC | `cadenza_composta` | none |
| IAC | `cadenza_composta` | soprano final degree -> 3 (mediant) |
| DC  | `cadenza_composta` | bass final degree -> 6, in the preceding (dominant) note's octave — 5 -> 6 is a step, not a leap to the planned tonic octave |
| HC  | `half_cadence`     | none |
| PHRYGIAN | `phrygian_cadence` | none (the minor iv6 -> V half close, #0071; bass (b)6 -> 5 semitone, ends open on V — no degree substitution, no tonic raise) |

The default template per type is `CADENCE_TEMPLATE_FOR_TYPE`; the canonical
policy (`cadence_policy.realise`) overrides it per cadence via
`CadenceSpec.template`, so a PAC may stamp `cadenza_doppia`/`cadenza_trillata`
instead of the composta default (finding #0071). The renderer is unchanged by
this: it stamps whatever `spec.template` names.

**`cadenza_finale` / `cadenza_piana` / `cadenza_grande` (catalogue build,
`docs/archive/` cadence notes (the file no longer exists) P1.2/P2.1/P3).** Three PAC templates the policy selects only at
the final (all gated `requires_final: true, min_strength: 5`; piana and grande
additionally `requires_major: true`). The seeded variant picks among them so the
final varies across seeds: `cadenza_finale` is the do-ti-do trill-turn (2-7-1
cantizans, 2 bars, both modes), `cadenza_piana` the mi-re-do plain scalar descent
(4-3-2-1, 2 bars), `cadenza_grande` the grand 6-5-4-3-2-1 descent (3 bars). The
descents are major only -- they voice no raised leading tone, so minor keeps the
turn (#0045). Unlike the interior PAC stamps, **all three** land the tonic on the
**downbeat of the resolution bar** for a **full bar** -- so the close lands
stronger than any interior joint. All open on the pre-dominant (bass degree 4) and
are therefore listed in `CADENCE_TEMPLATES_SELF_PREPARED` (#0053). The renderer
stamps them like any other template; the downbeat-landing is a property of the
template's durations, falsified by the final-landing checker
(`tests/cadence_renderer_test.py`, which covers all three). The final bass is
grounded low by the planner's `_octaves_for` `is_final` branch
(`cadence_planner.md`), not the renderer; the grande additionally seats its
soprano low there so its long descent does not fold up an octave.

`template.bars` must equal `spec.bars` (asserted: a mismatch is a
planner/template disagreement, not a runtime condition).

## Function: `render_cadence`

```python
def render_cadence(
    spec: CadenceSpec,
    metre: tuple[int, int],
    templates_path: Path,
    harmonic_grid: HarmonicGrid | None = None,
    scoring: Scoring | None = None,
    homes: PartHomes = NO_HOMES,
) -> list[Note]:
```

- `homes` are the piece's drawn part homes
  (`planner.part_home_draw.draw_part_homes`; empty on a formation that
  draws none), where a retrieved final's per-line close seats each part.
  Only the retrieved path reads them, and `render_retrieved` refuses a
  scoring whose formation draws homes when none are passed. The template
  path (`cadence_render_pipeline.render_cadence`) takes the other five
  parameters.

- `harmonic_grid` is the grid the stamp is spelled against (the driver
  path); `None` takes the pre-grid rules (Minor mode, below).
- `scoring` supplies the bass instrument's compass for the deceptive-6
  fit, and seats a retrieved final's register (a retrieved final
  requires it). Since #0481 it supplies BOTH compasses the seat reads:
  the per-hand `sounding_low`/`sounding_high` chooses the musical
  register, and `voice_compass()` (the per-BODY range the checker gates
  a `range` fault on) is the legal seat the chosen shift is clamped
  into. The gesture moves by whole octaves, so those can disagree, and
  when they did the piece carried `range` errors; the DRAW now filters
  for a seatable final (`cadence.final_seat`), so one always exists.

- The cadence occupies bars `[spec.bar - spec.bars + 1 .. spec.bar]`
  (1-based; resolution bar last); offsets
  `[(spec.bar - spec.bars) * bar_length, spec.bar * bar_length)`.
  R016 is asserted on every emitted note before returning.
- Voices: soprano = the FIRST key of `spec.octaves`, bass = the SECOND,
  in insertion order. v1 renders exactly two voices. The planner
  (`cadence_planner_octaves._octaves_for`) writes the formation's first
  part, then its FOUNDATION (the parts core's K6), and the renderer reads
  that order as `entry_renderer` reads `EntrySpec.octaves` -- never
  re-ranked by index; it cannot read the formation (the imitative seam
  gate renders with `scoring=None`). (`nvoice_parts.md` S10.6 item 155,
  since K12; item 63's min/max read was a rank read by another name.)
- **Octaves are explicit (L025).** `spec.octaves[voice][i]` is the
  octave of the i-th template note for that voice;
  `midi = diatonic_pos_to_midi(octave * 7 + degree - 1, root, scale)`
  with root/scale from `spec.local_key`. Nothing is inferred from
  register or proximity.
- `Note.degree` carries the local-key template degree.

## Suspension insertion and tie

When `spec.suspension` is not None (`4-3` / `7-6` / `9-8`): the
soprano note sounding over the LAST dominant (degree-5) bass note is
split into two equal halves — preparation then resolution. The
preparation pitch is the resolution + one diatonic step
(`pos + 1` in the same explicit octave frame; degree 7 carries into
the next octave arithmetically). Half-durations must remain in
`VALID_DURATIONS` (asserted).

**The tie (#0361).** After spelling, and before the R016 check, the
soprano line is passed through the shared suspension tie
(`theory.harmony.tie_suspensions` — the one every suspension producer
uses: entry, episode, exordium, the statement realiser). Where the
soprano note before the split already sounds the preparation pitch and
the preparation falls on a strong beat (`theory.metre.is_strong_beat_onset`),
the two are ONE held note: the consonance is carried into the dissonance,
and the checker credits it as a suspension (sustained in, resolving down
by step). Otherwise the preparation stays struck — a preparation on a NEW
pitch (`cadenza_composta`, `cadenza_trillata`, the 4/4 `cadenza_finale`)
is an accented appoggiatura, and a lean on a beat the metre model does not
accent (beat 2 of 3/4, the half-bar of 3/2 and 2/2, 3/8, 2/4) is not tied.
Among the final clausulae the tie therefore holds `final_ninth` and a
suspended `final_neighbour` in 4/4, 6/4, 6/8 and 9/8, and a suspended
`cadenza_finale` in 6/4 and 6/8. Only the soprano is tied, and only when a
suspension was drawn: the template basses re-strike their dominant on
strong beats by design (composta 5-5, doppia's doubled dominant, trillata
5-5-5). Whether the held or the re-struck preparation is right on a
harpsichord is ear-gated (#0361 A/B); `realizer/spun_suspension.py`
deliberately keeps its own downbeat suspension re-struck.

The suspension TYPE is metadata. The trace prints it (`susp=`), and a
clausula written for one figure declares it (`final_family.yaml`
`figure`: `final_ninth`'s 9-8). No render code branches on it: the
template's own voice-leading fixes the vertical interval, so all three
types insert the same +1-step preparation. The harmonic grid spells the
preparation's pitch like any other note of the stamp; it does not
choose the interval either.

## Minor mode

**One raise authority per render path (L017, #0387).**

With a `harmonic_grid` (the driver path, v1.2), chromatic spelling
comes from the grid ALONE via `spell_lines` (amended L007/L010,
OD-1/B2): degree-7 pitches over the cadence's D slots are raised
unless the line falls away from them by step, and an ascending
natural 6th into the raised 7th is raised too.

**The grid states the stamp's harmonic rhythm (L017, #0393).** The
harmonic planner starts each cadence slot where the template's bass
moves to a new degree (`harmonic_grid.md`), so a D slot begins exactly
where the stamp's dominant does: `final_neighbour`'s beat-2 leading tone
in a triple metre is spelled raised, as Bach sounds it. Before spelling,
the renderer asserts the contract (`_assert_grid_states_rhythm`): inside
the cadence window a slot may start only on a bass onset of the template
or on a barline. A grid split anywhere else -- the fixed half-bar split
that left that leading tone natural in the IV slot -- throws rather than
being spelled. A minor **Picardy**
close (`third_quality: major`, the tenth close, cadence_redesign.md
§7.4) sounds its raised third the same way: the harmonic planner
builds its resolution bar as a MAJOR tonic slot (`picardy_third`),
so the soprano's degree 3 is spelled raised. The renderer adds no
raise of its own on this path — a second, post-spelling raise once
sounded the Picardy third a semitone too high, a fourth above the
bass (#0387).

Without a grid (the entry-seam gate's context render, isolated stamps
in tests/tools), the pre-grid cadential rules (`_cadential_raise`)
stand in for the grid: a degree-7 note resolving directly to degree 1
within the same voice is raised one semitone (degree 7 moving anywhere
else stays natural), and a minor close whose spec drew
`third_quality: major` raises its final degree-3 note one semitone.

On both paths the renderer then asserts the drawn third was sounded
(`_assert_drawn_third`): a close carrying a `third_quality` lands its
soprano on degree 3, four semitones above the tonic for `major`,
three for `minor`. A missing or doubled raise throws.

## Errors

Malformed templates, octave-count mismatches, unknown cadence or
suspension types, and R016 breaches are assertion failures (caller or
data bugs), not musical faults: there is nothing to log-and-continue
at this layer.
