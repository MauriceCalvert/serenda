# Spec — Performance Render (target-agnostic emitter)

Status (added 2026-09-15): §6's P0–P4 are built (2026-06-25/26; commits in the design's status
line); P6's REAPER render is `tools/reaper_render.py`; P5 (vibrato/pedal) is not built.

Amended 2026-09-29 (the Philharmonia cello landing, phase B): a target is NAMED BY THE PATCH -- each
instrument mix declares the `target:` its patch speaks -- never by the operator (`--target` is
retired); a target carries NO keyswitch map (the switch keys are each patch's, in its mix); the
writer takes each VOICE's dialect from the consort's mixes (§3); and the render gate
(`publisher.render_dialect`) checks the MIDI and the patch against it.

Design: `docs/Tier3_Design/performance_render_model.md`. This spec pins the data
contracts and the emit rules. Normative where it says MUST; everything is
defensive against faulty external YAML (CLAUDE.md Coding).

## 1. `ControlCurve` (the time-within-note dimension)

A piecewise-linear control as **breakpoints**, not dense samples.

```
ControlCurve = frozen dataclass:
    points: tuple[tuple[Fraction, float], ...]   # (onset_whole, value), value in [0,1]
```

- `points` MUST be non-empty, in strictly increasing `onset_whole`, each `value`
  in `[0.0, 1.0]` (assert; the message names the offending point).
- `sample(t: Fraction) -> float`: value at `t` by linear interpolation; flat
  (held) before the first and after the last point. A single point ⇒ a constant
  curve (this is how the keyboard's "one value" is expressed in the general type).
- Emission interpolates between breakpoints at the target's event resolution
  (§3.3). The curve is abstract intensity ∈ [0,1]; the target maps it to a
  concrete MIDI range.

## 2. `RenderTarget` (loaded from `data/humanisation/targets/<name>.yaml`)

```
DynamicMode   = "velocity" | "cc"
ArticMode     = "duration" | "keyswitch"

RenderTarget = frozen dataclass:
    name:          str
    dynamic_mode:  DynamicMode
    dynamic_cc:    int | None      # required iff dynamic_mode == "cc"; 0..127
    expression_cc: int | None      # optional CC11-style trim; 0..127 or None
    artic_mode:    ArticMode
    vibrato_cc:    int | None      # 0..127 or None
    pedal_cc:      int | None      # 0..127 or None
    chord_roll_ms: float           # >= 0; 0 disables
    chord_roll_up: bool
    cc_resolution_per_whole: int   # breakpoints densified to this grid; >=1 (§3.3)
    attack_velocity: int | None    # cc mode only: every played note-on pinned to it; 2..127
```

Every field is a scalar, so a target is hashable. The switch KEYS are not a target field: they
are the patch's (`InstrumentMix.keyswitch`, render_mix.md §1), because each patch places them to
clear its own compass.

### 2.1 Validation (falsifiable — fixtures MUST exist that each rejects)

The loader MUST assert, with a message that makes the fix obvious:
- `dynamic_mode` ∈ {`velocity`,`cc`}; else throw naming the bad value.
- `dynamic_mode == "cc"` ⇒ `dynamic_cc` present and in `0..127`; a `cc` target
  with no `dynamic_cc` is an authoring error, not a silent fallback.
- `dynamic_mode == "velocity"` ⇒ `dynamic_cc`/`expression_cc` absent or null.
- every CC field (`dynamic_cc`, `expression_cc`, `vibrato_cc`, `pedal_cc`) in
  `0..127` when present.
- `artic_mode` ∈ {`duration`,`keyswitch`}.
- `articulation.map` is REFUSED (2026-09-29), naming the mix file's `keyswitch:` that owns
  the keys; the mix then refuses a map whose presence disagrees with its target's
  `artic_mode`, or that does not name every label (render_mix.md §1.1).
- `chord_roll_ms >= 0`; `cc_resolution_per_whole >= 1`.

A missing field takes the documented default (obvious-defaults; e.g.
`chord_roll_ms: 0`, `artic_mode: duration`, `cc_resolution_per_whole: 16`).
A genuinely ambiguous/contradictory descriptor throws.

### 2.2 The shipped descriptors

The live dialects, each named by the mixes whose patches speak it:

| file | dynamic | artic | named by |
|---|---|---|---|
| `vpo_ks.yaml` | `cc` (1), attack 74 | `keyswitch` | the 11 VPO `-KS` mixes |
| `philharmonia.yaml` | `cc` (1), attack 74 (inert: amp_veltrack=0) | `keyswitch` | `cello` |
| `vcsl.yaml` | `velocity` | `duration` | the 11 VCSL mixes (clavichord, harp, harpsichord, harpsichord_lute, organ, piano, five recorders) |

The emitter's per-mode test fixtures, which no mix names:

| file | dynamic | artic | notes |
|---|---|---|---|
| `pianoteq_harpsichord.yaml` | `velocity` | `duration` | chord_roll 12 ms up -- the one dialect that rolls |
| `sine_baroque.yaml` | `cc` (1, +11) | `keyswitch` | vibrato_cc 21 |
| `berlin_free_orchestra.yaml` | `cc` (1, +11) | `keyswitch` | |
| `gm_soundfont.yaml` | `cc` (11) | `duration` | the GM-soundfont/MuseScore audition: CC11=amplitude only |

(`vpo`, the no-switch twin of `vpo_ks`, was deleted with `--target`; `vcsl` was `vcsl_recorder`.)

## 3. Emit rules (`_write_mid`, extended)

The performance channel is optional; **absent ⇒ byte-identical to today**:

```
_write_mid(events, metre, home_key, path, tempo_bpm,
           programs,                                     # required, every channel (S9.3)
           curves: dict[int, VoiceCurves] | None = None,
           mix: MixPlan | None = None,                   # the PHRASING (render_mix.md §5)
           dialects: tuple[InstrumentMix, ...] | None = None,
           routing: SeatRouting | None = None)          # the duo trades' seat routing
```
(`src/exordium/exordium_buildmid.py`; `_write_mid` builds the `MidiFile` with `_build_mid`
and saves it.) `routing` (`mix.duo_trades.SeatRouting`) carries the trade route and each
line's notes' seats, read on the score's sounding events, so a humanised performance routes
every note exactly as its score note; `None` routes nothing.
`VoiceCurves` = per-voice `{dynamic: ControlCurve|None, vibrato: ControlCurve|None,
articulation: dict[note_onset_tick, NoteArticulation]}` — one record per performed note
(since 2026-09-29): `label`, `shaping` (the player's gate over its reference, exact to the tick)
and `rest_follows` (a WRITTEN rest follows it); `note_at(tick)` refuses a tick with none, and an
empty map is the explicit absence (no phrasing, no arms). `dialects` is one instrument mix per voice,
index-ordered (the consort's `mixes`): voice *v* writes the dialect of `dialects[v].target`
with the switch keys `dialects[v].keyswitch` (`exordium_dialect.voice_dialect`). A voice the
dialects do not cover is refused; a `mix` without `dialects` is refused (a consort's voices
play patches, and a patch speaks a dialect). Compose passes both; `tools/humanise_midi.py
--consort` passes dialects with no phrasing. Until 2026-09-29 this was ONE `target` for every
voice, passed by the operator, with a target-level fallback map.

### 3.1 Dynamic
- no dialects **or** the voice's `target.dynamic_mode == "velocity"` **or** no curve for
  the voice → emit exactly today: `note_on` velocity = the event's velocity, no
  CC. (Byte-identity path.)
- the voice's `target.dynamic_mode == "cc"` and a `dynamic` curve is present → before the
  voice's first `note_on`, and at each densified grid point within sounding
  notes, emit `control_change(channel, dynamic_cc, round(value*127))`; if
  `expression_cc` set, emit a fixed mid trim (or a second curve later). The
  `note_on` velocity is still written (libraries use it for attack/layer
  selection) -- pinned to `attack_velocity` when the target sets one -- but loudness
  now rides the CC.

### 3.2 Articulation keyswitch
- the voice's `artic_mode == "keyswitch"` and the note carries a label → emit its
  key from the voice's mix map, `note_on`(ks)/`note_off`(ks) one tick before/at the
  note's onset on the same channel, velocity 1. A label the map does not name is
  refused (the mix names every label). `artic_mode == "duration"` → emit nothing
  (duration already carries it).
- Velocity 1 (`KEYSWITCH_VELOCITY`, `common/constants_piece.py`) is **RESERVED** for the
  arm: it is the arm's only mark in the `.human.mid`, so no played note is ever written at
  it, nor at 0 (a release). The floor is `MIN_PLAYED_VELOCITY = 2`, enforced where the
  velocity is made or last touched: `exordium_shape.shape_for_render` refuses a played
  note below it (the last pass before the writer), `RenderTarget` refuses an
  `attack_velocity` below it (the pin is set later, in `_build_channel_track`), the
  profile refuses a `velocity_min` below it, and a duck's `velocity_trim` floors at it.
  Readers of this MIDI tell arm from note by velocity alone, through
  `midi.midi_played` (`is_switch_arm`, `is_played_note_on`) -- never `velocity > 0`.
  The contract is the writer's, not MIDI's: foreign MIDI plays real notes at velocity 1
  (601 in the Bach corpus), so readers of source MIDI keep `velocity > 0`.

### 3.3 Resolution & ordering
- Curves densify to `cc_resolution_per_whole` points per whole-note within each
  note's sounding span; consecutive identical CC values are de-duplicated (no
  redundant events).
- Within a channel, events are sorted `(tick, kind_order)` with kind_order =
  {program:-1, cc/ks:0 before note_on at the same tick, note_on:1, note_off:0}
  so a keyswitch/CC precedes the note it conditions. The existing sort is
  extended, not replaced; with no target the ordering is identical to today.

## 4. Determinism
Every value above is a pure function of the analysis context and the target
descriptor. No RNG in this layer (the sanctioned drift/touch veneer, when built,
is a separate seeded-and-logged stage — design §6). The `.note` and CP-SAT
snapshot are untouched.

## 5. Test matrix (each row ships a fixture it must reject/accept)
1. **Loader rejects**: unknown `dynamic_mode`; `cc` mode without `dynamic_cc`;
   CC 128; any `articulation.map`.
2. **Byte-identity**: a keyboard event list through `_write_mid` with no dialects
   and with a `pianoteq_harpsichord` dialect (velocity mode) emits identical bytes;
   the engraved-note guard + CP-SAT snapshot stay green.
3. **CC emission**: a 2-bar held note + a shaped `dynamic` curve + a `sine_baroque`
   dialect emits a non-constant CC1 stream within the note (assert ≥2 distinct values).
4. **No-CC modes**: same curve + a `velocity`-mode dialect emits zero CC.
5. **Keyswitch**: a note labelled `staccato` on a `sine_baroque` dialect whose mix maps
   staccato to 26 emits note 26 immediately before the note's onset; a
   `pianoteq_harpsichord` dialect emits none.
6. **gm_soundfont**: dynamic curve emits CC11 (not CC1); keyswitch labels no-op.
7. **Per voice** (2026-09-29): a vcsl voice beside a vpo_ks voice keeps its composed
   velocities and writes no CC and no arm; a voice the dialects do not cover, a `mix`
   without dialects, and an unmapped label are each refused
   (`tests/perf_render_emit_test.py`).

## 6. Phase map (mirrors design §10)
P0 = §2 loader + fixtures. P1 = §1 `ControlCurve` + §3 emitter, off by default
(the keystone; rows 1–2,4 green). P2 = curve from `dynamics.py` + row 3. P3 =
labels + keyswitches + row 5. P4 = chord roll/voicing. P5 = vibrato/pedal.
P6 = Reaper manifest. Each phase: targeted tests + full suite + byte-identity
guard before commit.
