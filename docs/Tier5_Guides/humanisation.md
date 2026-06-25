# Humanisation Engine: Architectural Plan

## Implementation status (2026-06-17)

A deterministic implementation lives in `src/humanisation/` and is the
**default renderer**: `driver.compose` shapes every rendered `.mid`
through it (`humanise_profile` defaults to `HUMANISATION_DEFAULT_PROFILE`
= `harpsichord/baroque`; pass `None`, or `tools/compose_cli.py
--mechanical`, to opt out). It runs as a **performance pass after
composition**: the checker, scorer, returned notes and the `.note` file
all keep the mechanical timing; only the rendered `.mid` is shaped.

Scope of the port versus this plan:

- **Implemented** — the analysis layer (metric, melodic, harmonic, plus
  phrase and voice derived from the FormalPlan rather than the andante
  `lyric` field), the timing models (rubato, agogic, melodic lead,
  motor, notes inégales), the dynamics models (phrase envelope, metric
  weight, harmonic tension, contour, balance), and articulation
  (duration). Profiles load from `data/humanisation/`.
- **Not yet built (now permitted)** — §2.5 Stochastic Drift and §3.5 Touch
  Variation. The port omitted them, originally on the reading that their RNG
  would break A005. The 2026-06-22 operator ruling corrects that: A005 bounds
  the engraved music (composition / `.note` / score must be byte-
  reproducible), not the humanisation performance pass, which is the
  sanctioned exception to performance-being-OOS and sits past the engraving
  boundary. So humanisation may use a true render-time RNG. They may return
  as a live RNG draw — fresh seed per render (so a second render differs, as
  a human performance would), logged so any take can be replayed, with
  pinning opt-in. Whether to add them is gated on the §"Validation Strategy"
  corpus comparison (plan items C2/C3).
- **Not yet built** — §4.2 Attack Shaping (no sample-envelope control in
  the MIDI path) and the §"Validation Strategy" corpus comparison.

A single `intensity` dial in [0, 1] scales every timing shift, dynamic
deviation and articulation gate toward the mechanical original;
`intensity=0` is bit-for-bit mechanical, `1.0` is the raw model output
(which reads as blatant). **The intensity is owned by the genre**
(`humanisation_intensity` in `data/genres/*.genre.yaml`, brief-
overridable, validated to [0, 1] at resolve time): performance shaping
is otherwise out of scope, and this one knob is the deliberate
exception — the operator twiddles it per genre until happy. It flows
genre → `ResolvedBrief.humanisation_intensity` → `driver.compose` →
`humanise(intensity=...)`. `HUMANISATION_DEFAULT_INTENSITY` (0.35) is the
fallback when a genre omits it; `tools/humanise_midi.py --intensity`
overrides it for standalone files.

To tune by ear, compose persists a self-contained replay record beside
each run (`<run>.humanise.json`: the mechanical notes plus the
plan-derived phrase/thematic structure, and the per-voice GM programs so
the re-render keeps each voice's scored timbre rather than defaulting to
the harpsichord, #0104). The lab's intensity slider hits
`GET /api/run/<id>/wav?intensity=X`, which replays that record through the
*same* humanisation pass at the new value and re-renders — **no
recompose** (`driver.build_humanise_sidecar` /
`humanise_events_from_sidecar`, `lab_core.rehumanise_wav`). The slider is
listen-only; once a value sounds right, set it as the genre's
`humanisation_intensity`. The melodic-lead model advances only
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
        # Higher notes slightly louder (natural voice/finger tendency)
        # Map typical range (C4-C6) to -5 to +5
        midi = note.midi
        normalized = (midi - 60) / 24  # 0 at C4, 1 at C6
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
# data/humanisation/instruments/harpsichord.yaml  (excerpt)
timing:
    melodic_lead_ms: 18.0          # melody leads the bass; prominent
    agogic_downbeat_ms: 12.0       # downbeat lean
    agogic_peak_ms: 20.0           # phrase-peak lean
    agogic_syncopation_ms: -15.0   # syncope anticipates
    rubato_max_decel: 0.95         # restrained cadential ritardando
    rubato_cadence_start: 0.85     # where the ritardando begins (phrase pos)
    motor_interval_coef: 6.0       # ms per semitone beyond an octave
    stochastic_sigma: 0.006        # loaded; drift model not yet built (C3)
    stochastic_theta: 0.3          # loaded; drift model not yet built (C3)
dynamics:
    velocity_min: 70               # compressed window (minimal dynamics)
    velocity_max: 90
    phrase_envelope_strength: 0.3
    phrase_peak_position: 0.4
    metric_weight_range: 4
    harmonic_tension_boost: 6
    contour_range: 5
    voice_balance_melody: 5
    voice_balance_thematic: 3
    touch_variation: 2             # loaded; touch model not yet built (C3)
articulation:
    default_gate: 0.88             # crisp
    legato_gate: 1.02
    staccato_gate: 0.55
    phrase_end_gate: 0.82
    fast_passage_gate: 0.85
    # notes inégales come from the baroque style file:
    # notes_inegales_ratio: 1.5    notes_inegales_threshold: 0.125
enabled_models: [timing, dynamics, articulation]
```

The `piano` and `clavichord` instrument files follow the same schema with
wider velocity windows (40–110, 50–95) and more rubato; see the files
under `data/humanisation/instruments/`. The frozen pre-port copies remain
in `docs/Tier6_Reference/andante/data/humanisation/` for provenance.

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

## Implementation Plan

### Phase 1: Foundation (Week 1)
```
humanisation/
├── __init__.py
├── analysis/
│   ├── __init__.py
│   ├── phrase.py          # Phrase detection and context
│   ├── metric.py          # Metric hierarchy analysis
│   ├── harmonic.py        # Tension/resolution detection
│   ├── melodic.py         # Contour analysis
│   └── voice.py           # Voice role identification
├── context.py             # Combined AnalysisContext dataclass
└── tests/
    └── test_analysis.py
```

**Deliverable**: Given a .note file, produce AnalysisContext for every note.

### Phase 2: Timing Engine (Week 2)
```
humanisation/
├── timing/
│   ├── __init__.py
│   ├── rubato.py          # Phrase-level tempo curve
│   ├── agogic.py          # Micro-delays for accent
│   ├── melodic_lead.py    # Voice separation
│   ├── motor.py           # Physical constraints
│   ├── stochastic.py      # O-U drift process
│   └── engine.py          # Combined timing computation
└── tests/
    └── test_timing.py
```

**Deliverable**: Transform .note onsets to humanised onsets.

### Phase 3: Dynamics Engine (Week 3)
```
humanisation/
├── dynamics/
│   ├── __init__.py
│   ├── phrase_envelope.py
│   ├── metric.py
│   ├── harmonic.py
│   ├── contour.py
│   ├── touch.py
│   ├── balance.py
│   └── engine.py          # Combined velocity computation
└── tests/
    └── test_dynamics.py
```

**Deliverable**: Compute expressive velocity for every note.

### Phase 4: Articulation (Week 4)
```
humanisation/
├── articulation/
│   ├── __init__.py
│   ├── duration.py
│   ├── attack.py
│   └── engine.py
└── tests/
    └── test_articulation.py
```

**Deliverable**: Modify durations for expressive articulation.

### Phase 5: Profiles & Integration (Week 5)
```
humanisation/
├── profiles/
│   ├── __init__.py
│   ├── instruments.yaml
│   ├── styles.yaml
│   └── loader.py
├── engine.py              # Master HumanisationEngine
├── io/
│   ├── note_reader.py
│   ├── note_writer.py
│   └── midi_writer.py
└── cli.py                 # Command-line interface
```

**Deliverable**: `humanise input.note --style baroque --instrument harpsichord -o output.mid`

### Phase 6: Refinement (Week 6)
- A/B testing against real performances
- Parameter tuning
- Edge case handling
- Documentation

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
crisper, more suited to harpsichord than piano). Legato overlap = 20–30 ms. These align
with our harpsichord profile (0.88) better than our piano profile (0.92).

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
ensemble — winds and bowed strings — changes what the performance pass must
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
   note must not sit at a flat level; it wants shape (the messa di voce —
   grow, peak, taper). A flat sustained note is the single clearest tell that
   no human played it. Because the analysis layer already knows phrase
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
`data/humanisation/targets/` (or equivalent), never in code.

### The render stack these notes assume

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

Host for multi-voice ensemble rendering: **Reaper** ($60 personal licence,
perpetual, scriptable in Python/Lua, batch + command-line render). Chosen
deliberately over a notation host (Dorico/Sibelius): a notation program
applies its *own* performance interpretation on playback, which would fight
the shaping this engine produces. We want a host that plays our humanised MIDI
literally and adds nothing. Reaper doubles as the scriptable headless renderer
for the pipeline — one project template per ensemble, each voice routed to its
Pianoteq/SINE instance with the target's CC/keyswitch map, triggered offline.
Not needed until ensemble work begins; solo keyboard goes straight through
Pianoteq.

### Honest assessment (extends A.10)

The harpsichord is the easy win and the engine already clears it. Winds and
strings raise the bar sharply: the continuous-curve work above is necessary
but not obviously sufficient, because evolving bowed/blown tone is precisely
where samples betray themselves to a specialist. Getting them past expert ears
depends far more on the expression data we feed than on the library — a static
MIDI file with no continuous shaping will sound like samples to an early-music
specialist no matter how good Miroire is. Treat convincing solo keyboard as
achieved; convincing ensemble is the open problem.
