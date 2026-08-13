> **ARCHIVED 2026-08-13** — Exploratory, non-normative sectional-baseline notes. The sectional/toccata direction is stalled. Kept for history; not current direction.

# Toccata — Design Notes

*Exploratory notes for the sectional template family. Not normative.
Written to identify where the toccata breaks the imitative assumptions
and what new machinery it requires.*

---

## 1. What a Baroque Toccata Is

A toccata alternates between free passages (quasi-improvisatory,
virtuosic, rhetorically dramatic) and strict passages (imitative,
contrapuntally disciplined). The contrast is the point. The free
sections display the performer; the strict sections display the
composer. Neither makes sense without the other.

The name comes from "toccare" — to touch. The free passages
originated as a way to test the instrument's tuning and the player's
hands. By Bach's time, the toccata had formalised into a sectional
form with clear rhetorical architecture, but the improvisatory
character of the free panels was retained.

Typical panel count: 3 to 7 panels. A short toccata might be
free-strict-free (3 panels). Bach's BWV 910-916 range from 5 to 9
panels. The strict panels are usually fugal but may also be canonic
or sequential. The free panels may be recitative-like (one voice
declaiming over sustained harmony), virtuosic (rapid scales and
arpeggios), or chordal (dramatic homophonic gestures).

---

## 2. Panel Structure

### 2.1 Panel Types

| Type | Texture | Counterpoint | Subject | Duration model |
|------|---------|-------------|---------|----------------|
| `free` | Solo + pedal, or homophonic | None — voice-leading only | None | Phrase-breath, not bar-grid |
| `strict` | Polyphonic | Full contrapuntal rules | Own subject per panel | Bar-grid, as imitative |

A free panel is NOT an episode. An episode develops motivic material
sequentially within a contrapuntal framework. A free panel abandons
counterpoint entirely. The voices do not respond to each other in the
Principle 2 sense — one voice dominates, the other sustains or
shadows. This is a fundamental departure.

### 2.2 Panel Sequencing Grammar

```
toccata := free strict (free strict)* free
```

Rules:
- Must begin and end with a free panel.
- Free panels may not be adjacent (no two free panels in sequence).
- Strict panels may not be adjacent (no two strict panels in sequence).
- Minimum: free-strict-free (3 panels).
- Maximum: genre YAML declares `max_panels`.

### 2.3 Panel Proportions

Free panels are shorter than strict panels. Typical:

| Panel position | Proportion of total |
|----------------|-------------------|
| Opening free | 10-20% |
| Interior strict | 25-35% each |
| Interior free (transition) | 5-15% each |
| Closing free | 10-20% |

The opening and closing free panels are the longest free panels.
Interior free panels may be as short as 4 bars — just enough to
break the contrapuntal texture and reset the listener's ear.

---

## 3. Where the Imitative Architecture Breaks

### 3.1 Multiple Subjects (BREAK: single GeneratedSubjectPair)

Each strict panel has its own subject. The subjects may be
related (sharing a head motif or rhythmic profile) or unrelated.
The current system generates one SubjectPair at the start and
threads it through the entire plan. A toccata needs N subjects,
one per strict panel.

**Required change.** The planner must call the subject generator
once per strict panel. Each strict panel receives its own
GeneratedSubjectPair. The FormalRegion for a strict panel
carries a reference to its own pair, not to a global pair.

**Constraint.** Subjects across panels should not be identical.
The brief resolver could enforce this by varying the seed per
panel, or by requiring that successive strict panels use
different archetypes (e.g., first strict = scalar, second
strict = triadic).

### 3.2 Free Panel Generator (BREAK: no non-contrapuntal generator)

The current rendering pipeline assumes every section is either
an entry (subject-derived), an episode (cell-derived), or a
cadence (formula-derived). All three operate within contrapuntal
rules. A free panel needs:

- **Figuration patterns.** Scales, arpeggios, broken chords,
  tremolo, pedal points with running figuration above. These
  are closer to the diminution table than to the cell tables.
  The existing `data/figuration/diminutions/` directory already
  contains interval-based figuration patterns — this is the
  vocabulary.

- **Phrase-breath timing.** Free panels do not follow a regular
  bar-grid rhythm. A run of semiquavers may span 3.5 beats,
  pause on a fermata, then resume. The renderer needs a
  different timing model: phrase-driven rather than bar-driven.
  Notes still have onsets and durations in whole-note units,
  but the grouping is rhetorical, not metrical.

- **Voice reduction.** During a free panel, one voice may drop
  out entirely, or both voices may move in parallel (forbidden
  in strict writing). The free panel generator must be exempt
  from parallel-motion and voice-independence rules.

- **Harmonic spine.** Even though there are no contrapuntal
  rules, free panels are not random. They follow a harmonic
  progression — typically a dramatic move from the preceding
  strict panel's key to the next strict panel's key. The
  generator needs a harmonic plan (chord sequence) that the
  figuration elaborates.

### 3.3 Sectional Tension Model (BREAK: monotonic-to-climax arc)

The imitative arc builds monotonically to a single climax. A
toccata's tension is episodic:

```
free (high, dramatic) → strict (builds internally) →
free (release, transition) → strict (builds higher) →
free (culmination or resolution)
```

Each free-strict pair is a tension unit. The free panel is an
attention-getter (high rhetorical energy, low structural
complexity). The strict panel is a builder (low rhetorical
energy at start, rising to its own internal climax). The
overall shape across pairs still rises to a global climax, but
the local oscillation is the defining feature.

**Required change.** The arc model (§7) needs a third level:
panel-level oscillation nested within the global envelope and
above the regional phase. Or — simpler — each panel is treated
as a region with its own shape function, where free panels have
a "dramatic_gesture" shape (high start, brief sustain, quick
fall) and strict panels have the existing build-release shapes.

### 3.4 Panel Key Journey (BREAK: single key journey)

Each strict panel operates in its own key area. The free panels
modulate between them. The key journey is per-panel:

```
panel 1 (free):   I → V (modulating flourish)
panel 2 (strict): V (fugal exposition in dominant)
panel 3 (free):   V → vi (dark turn)
panel 4 (strict): vi (fugal exposition in relative minor)
panel 5 (free):   vi → I (triumphant return)
```

The free panels own the modulation. The strict panels are
harmonically stable within their key. This is the reverse of
the imitative model, where episodes modulate and entries are
stable — but the underlying principle is the same: one section
type is harmonically mobile, the other is harmonically anchored.

### 3.5 No Exordium Recipe

The opening of a toccata is a free panel, not a subject
statement. There is no exordium in the imitative sense. The
`exordium` field is null. The opening generator is replaced by
the free panel generator.

---

## 4. What Does NOT Break

| Component | Status |
|-----------|--------|
| FormalPlan / FormalRegion / SectionSpec hierarchy | Works. Panels are regions. |
| Rendering loop (iterate regions → sections) | Works unchanged. |
| Cadence planner and templates | Works. Cadences close strict panels. |
| Entry planner (within strict panels) | Works. Called per strict panel with that panel's pair. |
| Episode planner (within strict panels) | Works. Strict panels are internally imitative. |
| Affect system | Works. Shapes each strict panel's subject and each free panel's figuration character. |
| Instrument profiles | Works unchanged. |
| Seam pitch threading | Works. Applied at panel boundaries too. |
| Laws and constraints | Apply within strict panels. Suspended in free panels (except range, duration validity, L025 octave explicitness). |

---

## 5. New Machinery Required

| Component | Description | Effort |
|-----------|-------------|--------|
| **Sectional template** (`templates/sectional.md`) | Panel grammar, sequencing rules, proportion constraints. | Design document. |
| **Free panel generator** | Harmonic spine → figuration → voice assignment. No counterpoint. Uses diminution table patterns. | Major new code. |
| **Per-panel subject generation** | Subject generator called N times with per-panel constraints. FormalRegion carries its own pair reference. | Moderate refactor of planner-pair interface. |
| **Panel-level tension model** | Free panels: dramatic_gesture shape. Strict panels: build-release shape. Nested within global envelope. | Extension of arc_planner. |
| **Panel key journey** | One key per strict panel; free panels bridge. Replaces single development_journey. | Extension of key_planner. |
| **Rule suspension for free panels** | Counterpoint rules not applied. Voice-leading rules (no augmented 2nds, range limits) still apply. | Guard scope extension. |

---

## 6. Genre YAML Sketch

```yaml
name:                toccata
composition_model:   sectional
default_affect:      Majestaet
metre:               [4, 4]
voice_count:         2
scope:               extended
opening_degree:      1
harmonic_rhythm:     beat
codetta:             none
opening_octave:      4
answer_interval:     5
exordium:            null

panel_sequence:      [free, strict, free, strict, free]
panel_proportions:   [0.15, 0.30, 0.10, 0.30, 0.15]
max_panels:          9

strict_panel:
  subject_length_bars: [2, 4]
  inversion_distances: [7]
  stretto:             optional
  archetype_bias:      [scalar, triadic, compound]

free_panel:
  texture:             virtuosic_solo
  figuration:          [scales, arpeggios, pedal_flourish]
  harmonic_rhythm:     beat
  cadential_weight:    heavy

panel_keys_major:    [I, V, I, IV, I]
panel_keys_minor:    [i, III, i, v, i]

# instrument_profile retired (2026-07-10): a genre authors no instrument
# profile; physical leap + breath come from the instrument YAML.
```

---

## 7. Fantasia Comparison

The fantasia is also sectional, but differs from the toccata in
ways that matter for the template design. See separate notes
(fantasia_notes.md) for full treatment. Key distinctions:

- **Toccata:** free panels are display pieces (virtuosity,
  drama). Strict panels are fugal. The contrast is
  performer vs composer.

- **Fantasia:** free panels are exploratory (harmonic
  searching, recitative, unpredictable). Strict panels may
  be fugal, canonic, or sequential. The contrast is
  uncertainty vs resolution. The fantasia's free passages
  are stranger, more harmonically adventurous, and may
  include remote modulations that a toccata would not.

Both use the sectional template, but with different panel
vocabularies, different figuration sets, and different tension
models.

---

*End of toccata design notes.*
