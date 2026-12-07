# Humanisation Engine: Architectural Plan

## Implementation status (2026-06-17; revised 2026-07-01)

A deterministic implementation lives in `src/humanisation/` and is the
**default renderer**: `driver.compose` shapes every rendered `.mid`
through it (`humanise_profile` defaults to the STYLE
`HUMANISATION_DEFAULT_STYLE` = `baroque`; pass `None`, or `tools/compose.py
--mechanical`, to opt out). The INSTRUMENT a part is humanised as is its
binding row's `profile:` -- a consort's, or, for a genre with no consort, the
default binding's (`data/formations/_defaults.yaml`, `harpsichord` on both
rows) -- so a bare style takes its instrument from the rows; an explicit
`instrument/style` has its instrument half ignored under a consort and is taken
verbatim with none. The tools' `--humanise` default is built from those rows
(`common.formation_binding.default_humanise_profile()` = `harpsichord/baroque`).
(The parts core's K9b, `nvoice_parts.md` §9.3; before it the default was the
one constant `HUMANISATION_DEFAULT_PROFILE` = `harpsichord/baroque`.) It runs as a **performance pass after
composition**: the checker, scorer, returned notes and the `.note` file
all keep the mechanical timing; only the rendered `.mid` is shaped.

Scope of the port versus this plan:

- **Implemented — keyboard shaping (Modules 1–5).** The analysis layer
  (metric, melodic, harmonic, plus phrase and voice derived from the
  FormalPlan rather than the andante `lyric` field); the timing models
  (rubato tempo arch, agogic accent, melodic lead — melody only, see below —,
  motor, notes inégales); the dynamics models (phrase envelope, metric weight,
  harmonic tension, contour, voice balance); and articulation (duration gates,
  extended past §4.1 with metric-weighted articulation, a melody-legato warmth
  boost, leap detachment and peak/resolution sustain). Profiles load from
  `data/humanisation/` and merge instrument ⊕ style (§5.1).
- **Implemented — the playability guard** (`src/humanisation/performable.py`,
  2026-08-15). Two clauses, because the shaping can produce a note no instrument
  can sound. `assert_performable` refuses ANY same-voice overlap, a sub-audible
  duration, a negative onset, or two notes of one voice on one tick; the
  humanisation pass runs it on its own input (the LINES are monophonic — the
  model relies on it; a chord member, a scarlatti grip tone or a legacy
  producer's unmarked member, performs as its line note: the replay seam
  `driver_sidecar` humanises each voice's line only, by the line rule of
  `theory.voice_line`, and `humanisation/grip_perform.py` gives every member its
  line note's performed onset, duration and velocity at its own pitch, struck
  together and released together — G3d 2026-10-09, `scarlatti_grips/design.md`
  S7.4) and on its output.
  `assert_no_stolen_note` refuses only the universal case — a voice re-attacking
  a pitch it is still sounding — and the `.mid` writer runs it on the FINAL event
  list, after the consort played-length pass and then the chord roll, which are the
  last things to move a note. That order is forced (2026-09-29): the played length reads
  each note's record by its humanised onset, which the roll moves, so it runs first, and
  the roll keeps each note's END (a rolled member starts later and releases with its
  chord). Nothing is repaired: a violation names the model to fix
  (L021). The guard is what caught the reported "clipped note", a click the ear
  could not place: a `fill > 1` overlapped a repeated pitch, so the writer emitted
  that key's `note_on` before the previous `note_off` and the sampler's release
  silenced the new note (`render_mix.md` §5.1).
- **Changed — the articulation gate multiplies the AVAILABLE time**, not the
  written duration (2026-08-15). §4.1 below computes `base * factor` from the
  note's own length; but the timing models have already displaced every onset
  independently by then, so the written duration is no longer the gap to the
  successor and a gate of 0.98 could still overrun the next attack (measured: up
  to 16 ticks at the shipped intensity). `articulation._available_time` supplies
  the realised gap to the next attack in the voice, and the gate multiplies
  `min(written duration, that gap)` — so a rest after the note is still never
  filled, and the result satisfies `assert_performable` by construction.
- **Implemented — per-voice profiles** (2026-09-15, `docs/Tier3_Design/consort_hand_binding.md`
  §3; `src/humanisation/voice_profiles.py`). The pass takes one profile or a voice -> profile
  map: a consort of different instruments humanises each voice through its own `profile` (the
  flute phrased as a flute, the harpsichord as a harpsichord), under the caller's one style. The
  analysis contexts stay ensemble-wide; timing and articulation run over the whole ensemble per
  profile group and each note keeps its own group's result; the velocity window is fitted per
  group (the window is the instrument's). The rubato arch and the final ritardando are TEMPO
  terms, so the profiles must agree on every `rubato_*` field and on whether timing is enabled —
  one ensemble plays one tempo — or the pass throws naming them. One profile for every voice runs
  exactly the historic stages.
- **Implemented — the melody part is data** (the parts core's K9b, `nvoice_parts.md` §8.1). The
  part the analysis treats as the tune (`VoiceContext.is_melody`: the melodic lead, the melody
  legato, the voice-balance lift, the phrase peak's preferred line) is the STYLE's required
  `melody:` key, an owner selector (`first_in_order` | `foundation`) that both shipped styles set to
  `first_in_order`, the part it has always been (voice 0). It is resolved on the piece's formation by
  the caller (`Formation.select`) and passed to `humanise` as a part index; the layer itself reads no
  formation. The sidecar replay resolves it on the piece's formation, the chromatic panels on their
  scoring's, and `tools/humanise_midi.py` (a standalone `.mid` has none) on its REQUIRED `--consort`'s
  (2026-09-29; until then on the default binding's).
  `load_profile` refuses a style without it, a value outside the selectors, and an instrument file
  that states it (one part sings for the whole ensemble, so a per-voice map must agree on it).
- **Implemented — sustained-instrument continuous control** (the 2026-06-21
  Addendum's "open problem", built since this status was first written).
  `src/humanisation/curve.py` emits a per-voice continuous **dynamic curve**:
  a phrase-contour line carrying a within-note **settle** on sustained notes —
  the note holds its attack level then tapers, never swelling above the onset
  (a bowed/blown note loses energy; operator ear 2026-07-12, reversing the
  former +15 % messa-di-voce bloom, which crescendoed every long note into the
  "wah-wah" failure mode). This *is* the §4.2 Attack Shaping work, generalised
  from attack-only to a full per-note envelope. Abstract **articulation
  labels** (`legato` / `tenuto` / `staccato` / `non_legato`) are derived per
  note and, for a voice whose patch switches, emitted as keyswitches. Since 2026-09-29 each
  note travels to the render as a record (`humanisation.target.NoteArticulation`: the label,
  the gate's context-only SHAPING and whether a WRITTEN rest follows), which every consort
  render reads: its played length is `min(1, fill x shaping)` for a detached fill, so the
  metric lift, the phrase-end breath and a leap's detachment survive the instrument's fill,
  and a rest is read from the score, never from the performed gap (`render_mix.md` §5.1). For the whole
  velocity / CC1 / keyswitch / detachment story on a sampled bowed string — and
  the acoustic and industry evidence behind it — see
  [`bowed_string_dynamics.md`](bowed_string_dynamics.md). The dynamic mode and the
  articulation mode are per-PATCH **config**: a render-engine dialect in
  `data/humanisation/targets/` (`src/humanisation/target.py`, `RenderTarget`), keyed by
  `dynamic.mode` (`velocity` | `cc`) and `articulation.mode` (`duration` | `keyswitch`),
  NAMED by each instrument mix (`data/humanisation/mix/<stem>.yaml` `target:`), which also
  carries the patch's own switch keys (`keyswitch:`) -- never hard-coded and never passed on a
  command line (`--target` was retired 2026-09-29). The live dialects: `vpo_ks` (the VPO `-KS`
  strings and winds) and `philharmonia` (the cello) ride CC1 and switch by key; `vcsl` (the
  keyboards, harp and recorders) is velocity/no-CC. `pianoteq_harpsichord`, `gm_soundfont` (a
  CC11-only swell), `sine_baroque` and `berlin_free_orchestra` (CC1 + CC11 trim) are the
  emitter's test fixtures. The writer (`exordium_dialect.py`) gates curve and switch emission on
  each VOICE's dialect, so a mixed consort speaks one per voice.
- **Not yet built — RNG expression models (permitted, gated).** §2.5
  Stochastic Drift and §3.5 Touch Variation. The port omitted them, originally
  on the reading that their RNG would break A005. The 2026-06-22 operator
  ruling corrects that: A005 bounds the engraved music (composition / `.note`
  / score must be byte-reproducible), not the humanisation performance pass,
  which is the sanctioned exception to performance-being-OOS and sits past the
  engraving boundary. So humanisation may use a true render-time RNG. Their
  profile parameters (`stochastic_sigma`, `stochastic_theta`,
  `touch_variation`) round-trip through the YAML and the profile dataclasses
  but are **inert — no code reads them** (`timing.py` / `dynamics.py` never
  consume them). They may return as a live RNG draw — fresh seed per render
  (so a second render differs, as a human performance would), logged so any
  take can be replayed, with pinning opt-in. Whether to add them is gated on
  the §"Validation Strategy" corpus comparison (plan items C2/C3), itself
  unbuilt.
- **Not yet built — vibrato** (Addendum requirement 3). The *infrastructure*
  exists — `VoiceCurves.vibrato` and a per-target `vibrato.cc` (only
  `sine_baroque` declares one, CC21) — but no rule populates the curve, so it
  is always `None`. Deriving vibrato intent (long notes, cadential arrivals)
  remains to do.
- **Not yet built — the §"Validation Strategy"** (onset-deviation vs
  recordings, blind A/B listening tests, spectral-regularity detector, and the
  corpus comparison that gates the RNG models). None of it exists;
  `tools/bach_ruler.py` compares generated notes to the Bach idiom, not
  humanised timing to recordings.

Known analysis-layer drift from the design sections below (real, not yet
reconciled): the §1.3 `HarmonicContext` fields `is_appoggiatura` and
`resolution_quality`, and the §1.4 `MelodicContext.needs_emphasis` flag, do
**not** exist — no appoggiatura detection ships, and "needs emphasis" is
realised through other flags; the §2.4 motor model omits the hand-cross
penalty (it runs per voice, so voices never cross); and `rubato_cadence_start`
is loaded but unread (the ritardando is driven by `rubato_max_decel` alone).
See the §"Remaining Work" list, item R3.

A single `intensity` dial in [0, 1] scales every timing shift, dynamic
deviation and articulation gate toward the mechanical original;
`intensity=0` is bit-for-bit mechanical, `1.0` is the raw model output
(which reads as blatant). **The intensity is owned by the genre**
(`humanisation_intensity` in `data/genres/*.yaml`, brief-
overridable, validated to [0, 1] at resolve time): performance shaping
is otherwise out of scope, and this one knob is the deliberate
exception — the operator twiddles it per genre until happy. It flows
genre → `ResolvedBrief.humanisation_intensity` → `driver.compose` →
`humanise(intensity=...)`. Since 2026-07-03 (operator ruling) compose writes
TWO renders: `X.mid` is the SCORE render — mechanical timing, the engraved
surface with its composed ornament signs sounded (deterministic trill
realisation, `output/ornament_realise.py`), no shaping — and `X.human.mid`
is the PERFORMANCE render this guide describes (humanised timing/velocity,
target dialect, consort mix). Auditions and the lab play `X.human.mid`. `HUMANISATION_DEFAULT_INTENSITY` (0.4) is the
fallback when a genre omits it; `tools/humanise_midi.py --intensity`
overrides it for standalone files.

To tune by ear, the lab has compose persist a self-contained replay record
beside each run (`<run>.humanise.json`, written only when `write_sidecar`
is set -- off by default, operator 2026-07-09, `src/driver_outputs.py`;
compose always builds it in memory to drive the render: the mechanical notes plus the
plan-derived phrase/thematic structure, and the per-voice GM programs so
the re-render keeps each voice's scored timbre rather than defaulting to
the harpsichord, #0104). Set the genre's `humanisation_intensity` to tune the effect. The melodic-lead model advances only
the melody (the andante version also delayed the accompaniment, doubling
the separation into an audible flam on every simultaneity).

The sections below are the original design rationale. Where a parameter
name differs from the shipped schema, §5.1 (corrected) is authoritative.

## Philosophy

Real musical timing isn't random noise on a grid. It's the physical trace of a mind navigating musical structure—anticipating, breathing, emphasising, relaxing. We model the *causes*, not the *effects*.

---

## Architecture Overview

```
.note file
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                   ANALYSIS LAYER                        │
├─────────────────────────────────────────────────────────┤
│  Phrase detection │ Metric hierarchy │ Harmonic tension │
│  Melodic contour  │ Cadence location │ Voice roles      │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                   TIMING MODELS                         │
├─────────────────────────────────────────────────────────┤
│  Rubato    │ Agogic  │ Melodic │ Motor  │ Stochastic   │
│  Engine    │ Accent  │ Lead    │ Model  │ Drift        │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                   DYNAMICS MODELS                       │
├─────────────────────────────────────────────────────────┤
│  Phrase    │ Metric  │ Contour │ Harmonic │ Touch      │
│  Envelope  │ Weight  │ Shaping │ Tension  │ Variation  │
└─────────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────────┐
│                 ARTICULATION MODEL                      │
├─────────────────────────────────────────────────────────┤
│  Legato/Staccato │ Overlap │ Release │ Attack Shape    │
└─────────────────────────────────────────────────────────┘
    │
    ▼
humanised .note file (or direct MIDI)
```

---

## Module 1: Analysis Layer

### 1.1 Phrase Detection

**Input**: .note with phrase and cadence annotations (already present in .note output)

**Enhancements**:
- Detect phrase boundaries from melodic contour (rests, long notes, direction changes)
- Identify phrase peaks (highest pitch, maximum tension)
- Mark phrase position: `attack | rise | peak | fall | cadence`

**Output**: Each note tagged with:
```python
@dataclass
class PhraseContext:
    phrase_id: int
    position_in_phrase: float      # 0.0 = start, 1.0 = end
    distance_to_peak: float        # signed, negative = before peak
    is_phrase_boundary: bool
    boundary_type: str             # 'breath' | 'cadence' | 'elision'
```

### 1.2 Metric Hierarchy

**Model**: Lerdahl & Jackendoff metric well-formedness

**Compute**: Weight for each metric position
```
4/4 example:
beat 1.0   = 1.0   (primary)
beat 3.0   = 0.7   (secondary)
beat 2.0   = 0.4   (weak)
beat 4.0   = 0.4   (weak)
beat 1.5   = 0.2   (off-beat)
beat 1.25  = 0.1   (sub-division)
```

**Output**:
```python
@dataclass
class MetricContext:
    metric_weight: float           # 0.0 to 1.0
    is_downbeat: bool
    is_syncopation: bool           # strong note on weak beat
    beat_subdivision: int          # 1, 2, 4, 8...
```

### 1.3 Harmonic Tension

**Input**: Both voices, infer vertical intervals

**Compute**:
- Consonance score (unison/octave/fifth = low tension, second/seventh = high)
- Dissonance preparation (was it prepared? suspension?)
- Resolution direction (resolving down = expected, up = unusual)

**Output**:
```python
@dataclass
class HarmonicContext:
    tension: float                 # 0.0 = consonant, 1.0 = harsh dissonance
    is_resolution: bool
    resolution_quality: float      # how satisfying: 0.0 to 1.0
    is_prepared_dissonance: bool
    is_appoggiatura: bool
```

### 1.4 Melodic Contour

**Compute** per voice:
- Interval to previous note (size and direction)
- Local direction (ascending/descending/static)
- Contour position (peak, trough, passing)
- Leap recovery (was previous interval a leap needing stepwise recovery?)

**Output**:
```python
@dataclass
class MelodicContext:
    interval_from_previous: int    # semitones, signed
    is_leap: bool                  # abs(interval) > 2
    is_peak: bool                  # local maximum
    is_trough: bool                # local minimum
    contour_direction: int         # -1, 0, +1
    needs_emphasis: bool           # arrival after leap, peak, etc.
```

### 1.5 Voice Role

**Determine**:
- Is this the melody or accompaniment?
- Is this voice currently stating thematic material?
- Voice density (how many notes per beat in this voice vs other)

**Output**:
```python
@dataclass 
class VoiceContext:
    is_melody: bool
    is_thematic: bool              # stating subject/countersubject
    activity_ratio: float          # notes_per_beat relative to other voice
    voice_id: int
```

---

## Module 2: Timing Models

Each model outputs a timing offset in seconds. These sum.

### 2.1 Rubato Engine

**Purpose**: Phrase-level tempo flexibility

**Model**: Tempo as a continuous curve, not note-by-note

```python
class RubatoEngine:
    def compute_tempo_curve(
        self,
        phrase: Phrase,
        base_tempo: float
    ) -> Callable[[float], float]:
        """
        Returns tempo multiplier as function of phrase position.
        
        Typical shape:
        - Slight acceleration 0.0 -> 0.4 (building energy)
        - Peak tempo at ~0.4 (before melodic peak)
        - Gradual deceleration 0.4 -> 0.9 (relaxing)
        - Ritardando 0.9 -> 1.0 (cadential)
        
        Magnitude depends on:
        - Phrase length (longer = more rubato permitted)
        - Style (baroque = subtle, romantic = dramatic)
        - Cadence strength (PAC = more rit than HC)
        """
```

**Parameters**:
```yaml
rubato:
    max_acceleration: 1.08        # up to 8% faster at peak
    max_deceleration: 0.85        # up to 15% slower at cadence
    acceleration_peak: 0.4        # phrase position of max speed
    cadence_ritardando_start: 0.85
    cadence_ritardando_strength: 0.12  # final 12% slower
    phrase_length_threshold: 4.0  # beats; shorter phrases = less rubato
```

**Implementation**: Compute tempo curve, then integrate to get onset times.

### 2.2 Agogic Accent

**Purpose**: Microdelays on important beats

**Model**: Important notes arrive slightly late (10-40ms), creating emphasis through anticipation.

```python
class AgogicAccent:
    def compute_delay(self, note: Note, ctx: AnalysisContext) -> float:
        delay = 0.0
        
        # Metric weight
        if ctx.metric.is_downbeat:
            delay += 0.015  # 15ms
        
        # Phrase peak gets extra weight
        if ctx.phrase.distance_to_peak == 0:
            delay += 0.025  # 25ms
        
        # Syncopation: early, not late (anticipation)
        if ctx.metric.is_syncopation:
            delay -= 0.020  # 20ms early
        
        # Appoggiatura: lean into it
        if ctx.harmonic.is_appoggiatura:
            delay += 0.012  # 12ms
        
        return delay
```

### 2.3 Melodic Lead

**Purpose**: Melody arrives before accompaniment

**Historical basis**: Measured in 18th-century performance practice studies. Pianists naturally do this; harpsichordists taught it explicitly.

```python
class MelodicLead:
    def compute_offset(self, note: Note, ctx: AnalysisContext) -> float:
        if not ctx.voice.is_melody:
            return 0.0
        
        # Base lead: 15-25ms
        lead = 0.020
        
        # More lead at phrase starts (announcing)
        if ctx.phrase.position_in_phrase < 0.1:
            lead += 0.010
        
        # Less lead in fast passages (would sound sloppy)
        if note.duration < 0.125:  # sixteenth or faster
            lead *= 0.5
        
        return -lead  # negative = earlier
```

### 2.4 Motor Model

**Purpose**: Physical constraints of human performance

**Model**: Based on Fitts's Law and piano biomechanics research.

```python
class MotorModel:
    def compute_offset(self, note: Note, prev_note: Note, ctx: AnalysisContext) -> float:
        offset = 0.0
        
        # Large intervals take longer to execute
        interval = abs(note.midi - prev_note.midi)
        if interval > 12:  # octave+
            offset += 0.008 * (interval - 12)  # ~8ms per semitone beyond octave
        
        # Hand crossing (voice crossing in our case) adds time
        if self.is_hand_cross(note, prev_note):
            offset += 0.025
        
        # Fast repeated notes: slight acceleration (drummer's rush)
        if interval == 0 and note.duration < 0.125:
            offset -= 0.005  # 5ms early
        
        # Fatigue: gradual drift late over long passages
        # (model as 1ms per 10 notes of continuous sixteenths)
        
        return offset
```

### 2.5 Stochastic Drift

**Purpose**: Human imprecision, but correlated, not white noise

**Model**: Brownian motion with mean reversion (Ornstein-Uhlenbeck process)

```python
class StochasticDrift:
    def __init__(self):
        self.theta = 0.3      # mean reversion rate
        self.sigma = 0.008    # volatility (8ms std dev)
        self.current = 0.0
    
    def step(self, dt: float) -> float:
        """Ornstein-Uhlenbeck step"""
        noise = random.gauss(0, 1)
        self.current += self.theta * (0 - self.current) * dt + self.sigma * noise * sqrt(dt)
        
        # Clamp to reasonable range
        self.current = max(-0.030, min(0.030, self.current))
        
        return self.current
```

**Why O-U, not white noise**: Human timing errors are autocorrelated. If you're 10ms late, you're probably still ~8ms late on the next note. White noise sounds jittery; O-U sounds human.

### 2.6 Timing Combination

```python
class TimingEngine:
    def compute_onset(self, note: Note, ctx: AnalysisContext) -> float:
        base_onset = note.offset
        
        # Rubato (multiplicative, affects all subsequent notes)
        rubato_onset = self.rubato.transform_onset(base_onset, ctx.phrase)
        
        # Additive offsets
        agogic = self.agogic.compute_delay(note, ctx)
        melodic_lead = self.melodic_lead.compute_offset(note, ctx)
        motor = self.motor.compute_offset(note, self.prev_note, ctx)
        drift = self.drift.step(note.duration)
        
        final_onset = rubato_onset + agogic + melodic_lead + motor + drift
        
        return final_onset
```

---

## Module 3: Dynamics Models

### 3.1 Phrase Envelope

```python
class PhraseEnvelope:
    def compute_velocity_multiplier(self, ctx: AnalysisContext) -> float:
        pos = ctx.phrase.position_in_phrase
        
        # Bell curve peaking at 0.4 (slightly before middle)
        # mf at start, f at peak, p at end
        peak_pos = 0.4
        
        if pos < peak_pos:
            # Rising: 0.85 -> 1.15
            return 0.85 + 0.30 * (pos / peak_pos)
        else:
            # Falling: 1.15 -> 0.75
            return 1.15 - 0.40 * ((pos - peak_pos) / (1 - peak_pos))
```

### 3.2 Metric Weight

```python
class MetricDynamics:
    def compute_velocity_offset(self, ctx: AnalysisContext) -> int:
        # Map metric weight 0-1 to velocity offset -8 to +8
        weight = ctx.metric.metric_weight
        return int((weight - 0.5) * 16)
```

### 3.3 Harmonic Tension

```python
class HarmonicDynamics:
    def compute_velocity_offset(self, ctx: AnalysisContext) -> int:
        offset = 0
        
        # Dissonances louder (lean in)
        if ctx.harmonic.tension > 0.5:
            offset += int(ctx.harmonic.tension * 12)
        
        # Resolutions softer (release)
        if ctx.harmonic.is_resolution:
            offset -= 8
        
        # Appoggiaturas: louder than their resolution
        if ctx.harmonic.is_appoggiatura:
            offset += 10
        
        return offset
```

### 3.4 Contour Following

```python
class ContourDynamics:
    def compute_velocity_offset(self, note: Note, ctx: AnalysisContext) -> int:
        # A note above its OWN line's centre slightly louder (the line's median
        # pitch; operator 2026-10-03: against an absolute C4 the higher
        # instrument of an ensemble was simply the louder one)
        normalized = (note.midi - line_median_pitch[note.voice]) / 24
        return int(normalized * 10)
```

### 3.5 Touch Variation

```python
class TouchVariation:
    def compute_velocity_offset(self) -> int:
        # Pure randomness, but small
        return random.randint(-4, 4)
```

### 3.6 Voice Balance

```python
class VoiceBalance:
    def compute_velocity_offset(self, ctx: AnalysisContext) -> int:
        if ctx.voice.is_melody:
            return +8  # melody prominence
        if ctx.voice.is_thematic:
            return +5  # thematic material audible
        return 0
```

---

## Module 4: Articulation Model

### 4.1 Duration Modification

```python
class ArticulationEngine:
    def compute_duration(
        self, 
        note: Note, 
        ctx: AnalysisContext,
        next_note: Optional[Note]
    ) -> float:
        base = note.duration
        
        # Default: slight shortening (notes don't perfectly connect)
        factor = 0.92
        
        # Legato phrases: overlap
        if self.is_legato_context(ctx):
            factor = 1.05
        
        # Staccato markings or detached style
        if self.is_detached_context(ctx):
            factor = 0.60
        
        # Phrase endings: slight separation (breath)
        if ctx.phrase.is_phrase_boundary:
            factor *= 0.85
        
        # Long notes in slow movements: fuller duration
        if note.duration > 0.5 and ctx.tempo < 80:
            factor = max(factor, 0.98)
        
        # Fast passages: crisper articulation
        if note.duration < 0.125:
            factor = min(factor, 0.88)
        
        return base * factor
```

### 4.2 Attack Shaping

For sample-based playback, control attack velocity curve:

```python
class AttackShape:
    def compute_attack_time(self, ctx: AnalysisContext) -> float:
        """
        Returns attack time in ms for sample envelope.
        Shorter = percussive, longer = gentle.
        """
        base = 5.0  # ms
        
        # Soft dynamics: gentler attack
        if ctx.target_velocity < 60:
            base += 3.0
        
        # Phrase starts: slightly harder attack
        if ctx.phrase.position_in_phrase < 0.05:
            base -= 2.0
        
        # Appoggiaturas: lean in gently
        if ctx.harmonic.is_appoggiatura:
            base += 2.0
        
        return max(2.0, base)
```

---

## Module 5: Instrument-Specific Profiles

### 5.1 Profile Structure

This is the **shipped schema** — the keys the loader
(`src/humanisation/profile.py`) actually reads. One file per instrument
under `data/humanisation/instruments/`, merged under a style file from
`data/humanisation/styles/` (style overrides instrument). All timing
values are milliseconds; gates are duration multipliers; velocities are
MIDI 0–127. (The earlier draft of this section used a different,
never-shipped vocabulary — `agogic_strength`, `rubato_range`,
`velocity_range`, `default_duration_factor`; those names do not exist in
the code.)

```yaml
# data/humanisation/instruments/harpsichord.yaml  (values as committed 2026-12; comments abridged)
timing:
    melodic_lead_ms: 28.0          # melody leads the bass; prominent
    agogic_downbeat_ms: 12.0       # downbeat lean
    agogic_peak_ms: 46.0           # phrase-peak lean (a chief warmth source)
    agogic_syncopation_ms: -15.0   # syncope anticipates
    rubato_max_accel: 1.05         # push into the phrase peak
    rubato_max_decel: 0.95         # restrained cadential ritardando
    rubato_peak_position: 0.4      # phrase position of peak tempo
    rubato_cadence_start: 0.85     # loaded but UNREAD (see status block, R3)
    motor_interval_coef: 6.0       # ms per semitone beyond an octave
    stochastic_sigma: 0.006        # loaded; drift model not yet built (C3)
    stochastic_theta: 0.3          # loaded; drift model not yet built (C3)
dynamics:
    velocity_min: 62               # TIGHT mid-anchored window: a harpsichord's expression
    velocity_max: 74               #   is time, not velocity (the wide 38-102 read as "elbows")
    phrase_envelope_strength: 0.75
    phrase_peak_position: 0.4
    metric_weight_range: 12
    harmonic_tension_boost: 12
    contour_range: 10
    voice_balance_melody: 11    # the melody part's lead -- only in a piece that marks no thematic material (2026-10-03)
    voice_balance_thematic: 6
    touch_variation: 2             # loaded; touch model not yet built (C3)
articulation:
    default_gate: 0.98             # runs bind, near-seamless (baroque style overrides to 0.68)
    legato_gate: 1.02
    staccato_gate: 0.55
    phrase_end_gate: 0.90
    fast_passage_gate: 0.98
enabled_models: [timing, dynamics, articulation]
```

The shipped **default** profile is `harpsichord/baroque` (the default
binding's rows' `profile:` under the default style `baroque`, K9b): this instrument
file merged under `data/humanisation/styles/baroque.yaml`, which overrides it
with a stronger tempo arch (`rubato_max_decel: 0.74`), a crisper detached
default (`default_gate: 0.68`) offset by a singing melody
(`melody_legato: 1.32`), weak-beat lift (`metric_articulation: 0.4`) and the
notes-inégales swing (`notes_inegales_ratio: 1.5`,
`notes_inegales_threshold: 0.125`). The last three are keys the instrument
file omits entirely — `metric_articulation` and `melody_legato` are
articulation-profile fields (defaulting to 0.0 and 1.0), so the audible
default gate, singing line and dance lift all come from the *style* layer.
The style also carries the one key with no default, which an instrument file
may not state: `melody: first_in_order`, the part that sings (status block
above; `data/humanisation/styles/_readme.md`).

The `piano` and `clavichord` instrument files follow the same schema. Piano
has a wide dynamic window (66–110: its floor is the VCSL Steinway B's mf
layer since 2026-11-16, because a note is shaped about its nominal velocity
clamped into the window, and the former floor of 40 left the mechanical 58
standing, so the first piano render struck the pp layer throughout and
sounded like a harp) and the most rubato; the clavichord's
window is narrow (50–95; the harpsichord's 62–74 is narrower still) but its rubato and phrase envelope are the
strongest (intimate, very expressive). See the files under
`data/humanisation/instruments/`. The pre-port andante copies are not kept
in the tree; git history holds the provenance.

---

## Module 6: Style Profiles

### 6.1 Baroque

```yaml
baroque:
    rubato:
        phrase_flexibility: 0.5      # restrained
        cadence_ritardando: 0.08     # subtle
    metric:
        hierarchy_strength: 1.2      # clear metric feel
        notes_inégales: true         # optional swing on paired eighths
    articulation:
        default: detached
        slurred_groups: legato
    ornamentation:
        appoggiatura_weight: 1.3     # emphasised
        trill_acceleration: true
```

### 6.2 Notes Inégales (Optional Enhancement)

For French baroque style:

```python
class NotesInegales:
    def apply(self, notes: List[Note], ctx: AnalysisContext) -> List[Note]:
        """
        Paired eighth notes become unequal (long-short).
        Ratio typically 3:2 or 2:1 depending on tempo.
        Only on stepwise motion.
        """
        ratio = self.compute_ratio(ctx.tempo)  # e.g., 1.4:0.6
        
        for i in range(0, len(notes) - 1, 2):
            if self.is_eligible_pair(notes[i], notes[i+1]):
                total = notes[i].duration + notes[i+1].duration
                notes[i].duration = total * ratio[0]
                notes[i+1].duration = total * ratio[1]
                notes[i+1].offset = notes[i].offset + notes[i].duration
        
        return notes
```

---

## Remaining Work

The original plan below was a six-week greenfield build (Modules 1–5). That
build is **done and shipping** — the whole keyboard pipeline plus the
sustained-instrument continuous-control stack the 2026-06-21 Addendum called
the open problem (see the status block at the top). A convincing solo
harpsichord render is achieved. What is left is the list below: each item is
gated, optional, or a documentation-vs-code reconciliation — none is on the
critical path to keyboard quality.

### R1. RNG expression models — §2.5 Stochastic Drift, §3.5 Touch Variation
Permitted since the 2026-06-22 ruling. Profile parameters
(`stochastic_sigma`, `stochastic_theta`, `touch_variation`) already load but
are inert (no code reads them). To build: an Ornstein-Uhlenbeck timing drift
(§2.5) and a small per-note velocity jitter (§3.5), both as **render-time**
RNG draws — fresh seed per render, logged for replay, pinning opt-in. Because
they sit past the engraving boundary, A005 is untouched (a second render
*should* differ, as a human performance would). **Gated on R4**: the corpus
comparison decides whether they earn their place before either is wired.

### R2. Vibrato curve population — Addendum requirement 3
Infrastructure only: `VoiceCurves.vibrato` and a per-target `vibrato.cc`
(declared solely by `sine_baroque`, CC21) exist, but the curve is never built
and is always `None`. To build: a rule that derives vibrato *intent* from the
analysis layer already computed (long notes, cadential arrivals) and emits a
controller curve on targets that expose one, selecting no/low-vibrato patches
otherwise. Deterministic (a function of phrase/harmonic context), so within
A005 — no gate.

### R3. Analysis-layer reconciliation — design ↔ code drift
The design sections above over-state the analysis layer. Each item is either
built or the prose is amended; until then the gap is flagged in the status
block. Missing versus the prose:
- `HarmonicContext.is_appoggiatura` and `resolution_quality` (§1.3), and any
  appoggiatura detection at all — the agogic (§2.2) and dynamics (§3.3)
  responses that lean on appoggiaturas in the pseudocode have nothing to fire
  on. This is the highest-value item: appoggiatura emphasis is real baroque
  expression the engine currently cannot produce.
- `MelodicContext.needs_emphasis` (§1.4) — realised today via other flags
  (`is_peak`, `is_leap`); either add the field or drop it from the design.
- Motor-model hand-cross penalty (§2.4) — omitted; the model runs per voice,
  so voices never cross. Decide whether cross-voice hand modelling is wanted.
- `rubato_cadence_start` — loaded but unread; the ritardando is driven by
  `rubato_max_decel` alone. Wire it into `_tempo_multiplier`, or delete it.

### R4. Validation Strategy — the whole section below
None of it is built, and it is the gate on R1. To build:
- **Onset-deviation analysis** vs transcribed professional recordings
  (mean/σ deviation, phrase-rubato correlation, melodic-lead consistency).
- **Blind A/B listening tests** — quantised vs humanised vs professional.
- **Spectral-regularity / mechanical-timing detector** the output must fool.
- A **corpus comparison** (plan items C2/C3) whose verdict decides R1.
  `tools/bach_ruler.py` measures *generated notes* against the Bach idiom — a
  different instrument entirely; it is not this and does not substitute for it.

> §4.2 Attack Shaping, the one Module-4 item the original plan listed as
> unbuilt, is **done** — it shipped as the per-note within-note **settle** in
> `src/humanisation/curve.py` (originally a messa-di-voce bloom, reversed to a
> decay 2026-07-12; see [`bowed_string_dynamics.md`](bowed_string_dynamics.md)
> §7), so it is not remaining work despite the design text below still reading
> as aspirational.

---

## Validation Strategy

### 1. Onset Deviation Analysis

Compare humanised output against recordings of professionals playing the same pieces.

```python
def compare_to_recording(humanised: List[Note], transcribed: List[Note]) -> Report:
    """
    Compute:
    - Mean onset deviation
    - Standard deviation of deviations
    - Correlation of phrase-level rubato
    - Melodic lead consistency
    """
```

### 2. Listening Tests

Blind A/B tests:
- Quantised vs humanised
- Different parameter settings
- Compare to professional recordings

### 3. Spectral Regularity

Machine detectors for mechanical timing. Our humanised output should fail to be detected as machine-generated.

---

## Parameter Tuning Interface

For iterative refinement:

```yaml
# humanisation_config.yaml
timing:
    rubato:
        enabled: true
        strength: 1.0              # multiplier on all rubato params
    agogic:
        enabled: true
        downbeat_delay: 0.015
        peak_delay: 0.025
    melodic_lead:
        enabled: true
        base_lead: 0.020
    motor:
        enabled: true
        interval_coefficient: 0.008
    stochastic:
        enabled: true
        sigma: 0.008
        theta: 0.3

dynamics:
    phrase_envelope:
        enabled: true
        peak_boost: 0.30
        end_reduction: 0.40
    # ... etc

# Allow per-piece overrides
overrides:
    freude_invention:
        timing.rubato.strength: 0.8   # more restrained for this piece
```

---

## File Format Extension

Add humanisation hints to .note:

```csv
offset,midinote,duration,track,bar,beat,notename,degree,harmony,phrase,cadence,h_onset,h_velocity,h_duration
0,72,0.25,0,1,1.0,C5,1,I,A,,-0.002,78,0.23
...
```

Or separate humanisation layer:

```csv
# freude_invention.human
original_offset,humanised_offset,humanised_velocity,humanised_duration
0,−0.002,78,0.23
0.25,0.247,72,0.24
...
```

---

## Appendix A: KTH Rule System — Calibrated Constants

The KTH model (Kungliga Tekniska Högskolan, Stockholm) was developed by Anders Friberg,
Johan Sundberg et al. from the late 1980s through 2006. It provides empirically calibrated
default values for many of the rules implemented above. Where our engine overlaps with KTH,
these values serve as validated starting points.

### Key References

- Friberg, A., Bresin, R., Sundberg, J. (2006). "Overview of the KTH rule system for
  musical performance." Advances in Cognitive Psychology 2(2–3), 145–161.
  **Start here — this is the comprehensive summary paper.**
- Friberg, A. (1991). "Generative rules for music performance." Computer Music Journal 15(2).
- Todd, N. (1985). "A model of expressive timing in tonal music." Music Perception 3(1).
  (Foundational work on hierarchical tempo/dynamics curves.)

### A.1 Final Ritardando (maps to §2.1 Rubato Engine)

KTH models the cadential slowdown as an inverse-square profile. If the last N beats of a
phrase are indexed k=1..N from the end:

    slowdown_factor(k) ≈ 1 + depth × (k / N)²

where `depth` is typically 0.30–0.40 (i.e. the final note is 30–40% longer than nominal).
The curve is steeper than linear — most of the deceleration is concentrated in the last
2–3 beats. This maps directly to the `cadence_ritardando_strength` parameter.

### A.2 Phrase Arc (maps to §2.1 Rubato Engine)

KTH uses a parabolic tempo curve within each phrase:

    tempo_multiplier(pos) ≈ 1 + arc_depth × (1 - 4 × (pos - 0.5)²)

where `pos` is 0.0–1.0 within the phrase and `arc_depth` is ±0.03–0.05. The peak tempo
occurs at phrase midpoint. This is more conservative than our model's peak at 0.4, but
Friberg's data was averaged across styles; baroque phrase peaks do tend earlier.

### A.3 Metrical Weight (maps to §1.2 Metric Hierarchy)

KTH computes a duration multiplier from metrical level:

    multiplier = 1 + k × (L_max - L) / L_max

where:
- L = metrical level of this beat (0 = bar level, 1 = half-bar, etc.)
- L_max = deepest subdivision level present
- k = tuning constant, calibrated at 0.03–0.05

The same weights drive velocity with a separate gain constant. Our §1.2 metric weights
(1.0, 0.7, 0.4, 0.2, 0.1) are compatible — they encode the same hierarchy, just
normalised differently.

### A.4 Articulation Defaults (maps to §4.1 Duration Modification)

KTH default note duration = 85% of inter-onset interval (we use 92% — KTH's value is
crisper, more suited to harpsichord than piano). Legato overlap = 20–30 ms. The
piano profile's gate is 0.92; the harpsichord instrument file binds runs at 0.98, and the
baroque style's 0.68 default gate is crisper than KTH's.

### A.5 Leap Articulation (maps to §1.4 Melodic Contour)

After a melodic leap (interval > a third), KTH shortens the preceding note by ~10–15%
of its duration, creating a micro-gap. This is independent of the motor model delay
and stacks with it.

### A.6 Duration Contrast

Short notes are shortened proportionally, long notes lengthened. KTH applies a power-law
transform:

    performed_duration = nominal_duration ^ exponent

where `exponent` ≈ 1.1–1.2. This exaggerates rhythmic contrast without changing the
beat grid.

### A.7 Pitch-Based Velocity (maps to §3.4 Contour Following)

KTH adds a small velocity increment proportional to pitch height. Calibrated at roughly
+0.5 velocity units per semitone above middle C. Our contour model uses a similar linear
mapping but over a wider range.

### A.8 Harmonic Charge (maps to §3.3 Harmonic Tension)

KTH uses a simple tension measure: notes on dissonant intervals are louder (+3–5 velocity
units) and held fractionally longer (+2–3%). Our model is more detailed (appoggiatura
detection, resolution quality), but KTH's baseline values are useful calibration anchors.

### A.9 Tuning Summary

The 6 most influential KTH parameters mapped to our config:

| KTH Parameter | Calibrated Value | Our Config Key |
|---|---|---|
| Ritardando depth | 0.30–0.40 | `rubato.cadence_ritardando_strength` |
| Ritardando extent | last 15–20% of phrase | `rubato.cadence_ritardando_start` |
| Phrase arc magnitude | ±0.03–0.05 | `rubato.max_acceleration/deceleration` |
| Metrical weight k | 0.03–0.05 | `metric.hierarchy_strength` (rescale) |
| Articulation ratio | 0.85 | `articulation.default_gate` |
| Velocity range | ±8–12 units | `dynamics.phrase_envelope_strength` |

### A.10 Honest Assessment

In Friberg's own listening tests, KTH-processed performances were rated significantly
more musical than mechanical playback, but significantly less musical than real human
performances. The result sits roughly halfway between the two. Our engine goes beyond
KTH (motor model, O-U drift, voice balance, harmonic awareness), so we should do better
— but "the professional musician will wonder who played it" remains aspirational rather
than assured. Baroque repertoire narrows the gap because the conventions are more rigid
and the expressive vocabulary narrower.

---

## Summary

**Total new modules**: ~20 Python files
**Estimated lines**: 2,000-2,500
**External dependencies**: None required (numpy optional for O-U process)
**Integration**: Slots between .note generation and MIDI rendering

This isn't a hack. It's a proper model of musical expression—layered, parameterised, and grounded in musicological research. The professional musician won't just fail to wince; they'll wonder who played it.


---

## Addendum (2026-06-21): Sustained Instruments and the Render Target

The engine above was built and tuned for plucked/struck keyboards
(harpsichord, piano, clavichord). Extending Serenda renders to the baroque
consort — winds and bowed strings — changes what the performance pass must
emit, because the physics differ.

### The plucked/struck vs sustained split

A plucked or struck note is fixed at the instant it sounds: once the jack
releases the string or the hammer leaves it, nothing about that note can
change. So for keyboards the whole expressive surface is *onset timing*,
*velocity*, and *articulation (duration/overlap)* — exactly what Modules 2–4
already produce. This is the easy case, and it is why a good harpsichord
render is convincing with the data we already generate.

A bowed or blown note keeps living after its attack. The player shapes
loudness and timbre continuously across its whole length — bow pressure and
speed, breath. None of that is expressible as onset + velocity + duration. It
requires a *continuous control stream per note*, which the current MIDI path
does not emit. That is the gap to close before wind/string renders will
satisfy an expert ear.

### What sustained instruments additionally require

Per note, on top of the existing timing/velocity/articulation output, with
each voice on its own track/channel:

1. **Continuous intensity curve.** A controller stream that moves throughout
   the note — commonly CC1 for the dynamic-layer crossfade (which controls
   both loudness and brightness), with CC11 as a volume trim on top. A held
   note must not sit at a flat level; it wants shape. A flat sustained note is
   the single clearest tell that no human played it. (The *shipped* shape is a
   **settle** — hold then taper, never rising above the onset — not the classic
   messa-di-voce grow-peak-taper: on a bowed VPO string the ear rejected any
   within-note crescendo. An articulation-aware curve that restores a legato
   swell is deferred; see [`bowed_string_dynamics.md`](bowed_string_dynamics.md)
   §7.) Because the analysis layer already knows phrase
   position (§1.1) and harmonic tension (§1.3), the curve is derivable from
   data we already compute: rise into the phrase peak, relax at cadences,
   shape each long note. This is the natural home for the work §4.2 Attack
   Shaping gestured at but never built — generalised from attack-only to a
   full per-note envelope.

2. **Articulation selection as keyswitches.** Legato / sustain / staccato /
   trill chosen per note or phrase and emitted as the target library's
   keyswitches (notes outside the playing range that flip articulation),
   rather than expressed only through duration as in §4.1. Baroque set:
   slurred legato, detached non-legato, staccato, trills/ornaments as real
   notes. The slur/phrase data already in the analysis layer drives the
   selection.

3. **Vibrato as ornament, not constant.** Where the library exposes a vibrato
   controller, baroque style uses it sparingly and expressively, not as a
   permanent wash. If a vibrato-intent flag can be derived (long notes,
   cadential arrivals), drive that controller; otherwise select the
   no/low-vibrato patches.

4. **Legato via deliberate overlap.** Overlapping note ends trigger true
   legato transition samples in the target libraries; clean separation
   triggers fresh attacks. §4.1's duration/overlap logic is the right lever —
   it now carries sample-engine consequences, so slur intent must be explicit,
   not incidental.

Determinism: all of the above is a deterministic function of phrase/metric/
harmonic context, not an RNG draw, so it stays within A005 like every other
shipped model.

### Mapping is per-target configuration, not hard-coded

The exact CC numbers and keyswitch layout differ between targets — Pianoteq
(keyboards) and the SINE player (Orchestral Tools winds/strings) do not agree,
and a third target would differ again. The emitter must treat the
CC/keyswitch map as a config table keyed by target, the same way §5.1 keeps
instrument parameters in data files: one mechanical intermediate
representation, per-target translation at emit time. The precise SINE and
Pianoteq mappings come from their manuals and belong under
`data/humanisation/targets/` (or equivalent), never in code. (As built, 2026-09-29: the CC
numbers are per target, but the switch KEYS turned out to be per PATCH -- each places its own to
clear its compass -- so they live in each instrument mix, and the mix names its target.)

### The render stack these notes assume

> **As built (2026-12).** The stack below is the 2026-06-21 plan. The
> shipped render is REAPER hosting the Sforzando sampler, one saved
> fx_source `.rpp` per instrument (`reaper.yaml` `fx_sources`): VCSL SFZ
> patches for the keyboards, harp, organ and recorders; Virtual Playing
> Orchestra `-KS` patches for the strings and winds; the generated
> Philharmonia patch for the cello ([`bowed_string_dynamics.md`](bowed_string_dynamics.md)).
> Temperament is written into each patch (Werckmeister III at A4 = 415),
> and the room is the shared convolution bus of
> [`reverb_setup.md`](reverb_setup.md). Pianoteq, Miroire / SINE and
> Hauptwerk are not used.

Split by physics, unavoidable:

- **Harpsichord / fortepiano / piano** → Pianoteq (Pro), physically modelled.
  Renders MIDI → WAV standalone and from its command line, so solo keyboard
  needs no host. Temperament and concert pitch are set in Pianoteq, not in our
  data: a well-temperament (Werckmeister / Kirnberger / Vallotti / meantone),
  never equal temperament, for baroque; pitch A = 415 Hz if period pitch is
  wanted. The Ruckers harpsichord pack (two 8' + one 4' registers) is the
  reference instrument — coupled 8' registration avoids the thin
  single-register "tinny" sound.
- **Winds, bowed strings, choir** → Orchestral Tools Miroire (the Baroque
  Bundle: gut-string violins/violas with period bows; baroque flute, oboe,
  oboe d'amore, oboe da caccia; basso continuo of double bass + 2 celli +
  bassoon; valveless brass; early-music choir; recorded at A = 415 mapped down
  a semitone). Runs in the free SINE player.
- **Organ** → Hauptwerk (sampled real historic pipe organs), separate host.
  Pianoteq has no organ.

Host for multi-voice consort rendering: **Reaper** ($60 personal licence,
perpetual, scriptable in Python/Lua, batch + command-line render). Chosen
deliberately over a notation host (Dorico/Sibelius): a notation program
applies its *own* performance interpretation on playback, which would fight
the shaping this engine produces. We want a host that plays our humanised MIDI
literally and adds nothing. Reaper doubles as the scriptable headless renderer
for the pipeline — one project template per consort, each voice routed to its
Pianoteq/SINE instance with the target's CC/keyswitch map, triggered offline.
Not needed until consort work begins; solo keyboard goes straight through
Pianoteq.

### Honest assessment (extends A.10)

The harpsichord is the easy win and the engine already clears it. Winds and
strings raise the bar sharply: the continuous-curve work above is necessary
but not obviously sufficient, because evolving bowed/blown tone is precisely
where samples betray themselves to a specialist. Getting them past expert ears
depends far more on the expression data we feed than on the library — a static
MIDI file with no continuous shaping will sound like samples to an early-music
specialist no matter how good Miroire is. Treat convincing solo keyboard as
achieved; convincing consort is the open problem.
