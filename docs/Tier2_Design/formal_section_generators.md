# Formal Section Generators

*Design document. Maurice + conductor, 2026-03-20.*

---

## The Gap

The planner_design.md establishes a skeleton architecture where the
piece is partitioned into SectionSlots (entry, episode, cadence) and
grouped into FormalRegions labelled by dispositio function (exordium
through peroratio). The skeleton declares the shape; the section
planners fill the slots.

But the section planners are type-based, not rhetoric-based. An
entry_planner produces an entry spec the same way whether the entry
is the opening statement of the exposition or the climactic stretto
of the confutatio. An episode_planner produces an episode the same
way whether it bridges the first modulation or prepares the final
cadence. The cadence planner stamps a 1-2 bar formula regardless of
whether it closes a passing modulation or concludes the entire piece.

The missing layer is **formal section generators**: components that
understand the rhetorical function of a passage and shape all voices
accordingly across the entire section. Three generators, one per
major rhetorical division:

1. **Opening generator** — exordium
2. **Middle generator** — narratio through confirmatio
3. **Closing generator** — peroratio

Each generator receives a contiguous group of SectionSlots from the
skeleton and produces a musically coherent passage that serves the
rhetorical function of that division. The existing section-type
planners (entry_planner, episode_planner) become utilities called
by the generators, not top-level orchestrators.

---

## Why Three Generators, Not Six

The dispositio has six stages (exordium, narratio, propositio,
confutatio, confirmatio, peroratio). But the six stages divide
naturally into three groups by generative character:

**Opening (exordium).** The exposition. Subject statements in each
voice, establishing key and material. The generative task is
specific: present the subject clearly, bring in voices one at a time,
establish the countersubject relationship. The rules are tight and
uniform across genres. One generator handles this.

**Middle (narratio through confirmatio).** Development, episodes,
modulations, climax. This is the body of the piece. The generative
task is varied: sequential episodes, entries in new keys, stretto,
inversion, fragmentation. The middle generator orchestrates a
sequence of entries and episodes, each receiving its slot from the
skeleton, but shaped by the regional arc and cell palette. The
internal structure varies by genre (invention has fewer stages
than fugue), but the generative machinery is the same: transform
and recombine cells from the catalogue.

**Closing (peroratio).** Return to tonic, intensification, final
cadence. The generative task is again specific: drive toward the
home key, build cadential momentum, resolve. But as the research
shows, this is not a stamp — it is a substantial formal section
with its own internal structure that varies by genre.

The three generators map to three distinct generative problems. The
dispositio labels within the middle (narratio, propositio, confutatio,
confirmatio) modulate the middle generator's behaviour — they do not
require separate generators because the machinery is shared.

---

## Closing Generator: Design

The closing generator is the focus of this document because it is the
least understood and the most poorly served by the current architecture.

### What the closing section contains

From the research (Bach inventions, WTC fugues, dance suites, chorales):

**Layer 1 — Tonic return.** The music arrives in the home key and
stays there. In a fugue, this is the final subject entry in the tonic.
In an invention, it is the return of the subject. In a dance, it is
the harmonic turn back to I in the B section.

**Layer 2 — Intensification.** One or more devices that signal the
approaching end:
- Stretto (overlapping subject entries)
- Tonic or dominant pedal point
- Harmonic rhythm acceleration
- Motivic compression (sequences tighten, fragments shorten)

**Layer 3 — Liquidation.** The thematic material simplifies. Wide
intervals narrow to steps. Sequences give way to scale passages.
The melodic contour funnels toward the cadential pitch. This is
the "approach" zone.

**Layer 4 — Formula.** The cadential pattern itself: V-I (PAC),
arrival on V (HC), etc. The current templates handle this. 1-2 bars.

**Layer 5 — Coda (optional).** Post-cadential material: plagal
extension (IV-I), held final chord, brief flourish. In keyboard
music, the final chord often adds a third voice.

### Proportions by genre

| Genre      | Closing as % of piece | Typical bars (20-bar piece) |
|------------|----------------------|---------------------------|
| Chorale    | 10-15%               | 2-3 bars (one phrase)     |
| Invention  | 15-25%               | 3-5 bars                  |
| Dance      | 15-20% of B section  | 3-4 bars                  |
| Fugue (2v) | 20-30%               | 4-8 bars                  |
| Fantasia   | 15-30%               | highly variable            |

These proportions are soft targets declared in the genre YAML as
`peroratio_proportion: [min, max]`.

### Internal structure by genre

**Invention closing (4-5 bars in a 22-bar piece):**
```
[tonic return: subject in soprano, 2 bars]
[liquidation + approach: motivic fragments narrow to steps, 1-2 bars]
[formula: cadenza composta or semplice, 1-2 bars]
```
No pedal point. No stretto (unless the subject supports it). The
closing is compact: one clear subject statement, a brief funnel, and
the formula. Bach Invention 1 (BWV 772): bars 19-20 are the return
(subject + augmented inverted motif), bars 21-22 are approach +
formula.

**Fugue closing (6-10 bars in a 27-bar fugue):**
```
[tonic return: final subject entry, 2-3 bars]
[stretto (optional): compressed overlapping entries, 2-4 bars]
[pedal point: tonic or dominant pedal, 2-6 bars]
[coda + formula: free cadential material, 1-3 bars]
```
WTC I C major fugue (BWV 846): the closing runs from bar 20 to 27
(30% of the piece). Bars 20-23 have stretto entries. Bars 24-27
have a tonic pedal with answer entries in stretto above it. The
formula itself is just the last half-bar.

**Dance closing (3-4 bars, end of B section):**
```
[harmonic turn: progression toward tonic via IV or ii, 1-2 bars]
[formula: cadence appropriate to dance type, 1-2 bars]
[optional tag: extra bar echoing the opening rhythm]
```
Dances are binary form. The B section itself drives back to I.
The closing is the last few bars of B where the harmony settles.
Sarabande: the cadence falls on beat 2 (genre signature).
Bourrée: strong downbeat cadence. Minuet: light cadence.

**Chorale closing (2-3 bars, final phrase):**
```
[approach: soprano descends by step toward tonic, 1-2 bars]
[formula: strongest PAC of the piece, 1 bar]
```
Simplest case. Each phrase already ends with a cadence. The final
phrase gets the strongest one. No intensification devices.

### What the closing generator receives

From the skeleton:
- A contiguous range of SectionSlots covering the peroratio
- The local key (always the home key by this point)
- The peak tension for the peroratio region
- The regional shape function (peroratio: starts moderate, broadens)
- The active cell set for this region

From the subject pair:
- The subject and countersubject (for the tonic return)
- Stretto offsets and quality scores (to decide if stretto is viable)
- The cell compatibility table

From the preceding section:
- Exit anchors (prior_pitches) for seam threading

### What the closing generator produces

A list of Notes covering the entire peroratio, for all voices. Not
a list of section specs — the closing generator bypasses the
entry_planner/episode_planner/cadence_planner pipeline and produces
notes directly, because the peroratio is a single rhetorical unit
whose internal parts must be shaped as a whole.

This is the key architectural decision. The current system would
plan the peroratio as "one entry slot + one cadence slot" and hand
each to a separate planner. But those planners have no knowledge of
each other. The entry doesn't know it needs to prepare the cadence.
The cadence doesn't know what the entry left behind. The closing
generator owns the whole span and shapes all voices coherently.

### Voice-leading in the closing section

The closing section is where Principle 2 (every voice exists in
relation to every other) matters most. The voices must converge.

**Soprano in the approach (layers 2-3):**
- Moves predominantly by step, descending toward the resolution
- Final interval before the formula is a step (2-1 for PAC, 3-2 for HC)
- Rhythmic values broaden: if the body was quavers, the approach
  shifts to crotchets or longer
- May carry a suspension (preparation from the previous beat) or
  a trill on the penultimate note

**Bass in the approach (layers 2-3):**
- Moves toward the dominant, often via IV or ii
- Characteristic PAC bass: some variant of IV-V-I or ii-V-I
- Motion is often contrary to soprano: bass rises while soprano falls
- In a pedal section, the bass holds while the soprano moves

**The interval between them:**
- Narrows from a 10th or 6th toward an octave or unison
- At the penultimate moment (dominant), soprano is a 5th or 4th
  above the bass
- At resolution, they arrive at an octave (PAC) or 5th (HC)
- Contrary motion into the cadence is the norm

These requirements cannot be satisfied by independent planners. The
soprano's descent must be coordinated with the bass's ascent. The
rhythmic broadening must happen in both voices but at different rates
(soprano broadens first, bass may accelerate). The interval
convergence requires planning both voices simultaneously.

---

## Opening Generator: Design (sketch)

The opening is better understood and more formulaic. For completeness:

**Invention/Fugue opening:**
```
[voice 1: subject statement, subject_length bars]
[voice 2: answer/imitation, entering at the delay offset]
[optional codetta: bridging material to confirm the key]
```

The opening generator receives the exposition slots from the skeleton,
the subject pair, and produces the entry specs. It coordinates the
voice entries (which voice enters when, what the free voice plays
while the other states the subject). This is close to what
entry_planner already does for exposition entries, but with the
added responsibility of coordinating the entries as a group rather
than planning each independently.

**Dance opening:**
The A section. Typically 4-8 bars establishing the key and rhythm.
Binary form: the opening is one half of the piece. Not currently
in scope (dances are planned status).

**Chorale opening:**
The first phrase. Simplest case.

---

## Middle Generator: Design (sketch)

The middle generator orchestrates the development. It receives the
development slots (narratio through confirmatio) and the cell palette,
and produces entries and episodes that develop the material through
the key journey.

The middle generator is the most complex because it manages:
- Cell selection per episode (from the compatibility table)
- Treatment application per entry (from the skeleton)
- Motivic continuity across region boundaries
- Tension build toward the climax
- Key transitions via episodes

This is substantially what the current entry_planner + episode_planner
do, but with the crucial addition of cross-section awareness: the
middle generator knows what material the previous episode used and
what the next entry needs, so it can shape transitions rather than
leaving them to chance.

---

## Interaction with the Existing Architecture

### The skeleton still exists

The skeleton builder partitions the piece into slots and assigns
dispositio labels, keys, treatments, and regions. This does not change.
What changes is who consumes the slots.

Currently: Planner iterates slots, calling entry_planner or
episode_planner or cadence_planner for each slot independently.

Proposed: Planner groups slots by dispositio region and hands each
group to the appropriate formal section generator:
- Exordium slots → opening generator
- Narratio through confirmatio slots → middle generator
- Peroratio slots → closing generator

### Section-type planners become utilities

entry_planner, episode_planner, and cadence_planner are not deleted.
They become internal tools called by the generators. The closing
generator may call cadence_planner for the formula layer and
entry_planner for the tonic return layer. But the generator owns the
coordination — it decides what to ask each utility for and how to
splice the results.

### Cadence templates expand

The current templates.yaml contains only the formula (layer 4). It
should expand to include approach patterns (layer 3) as optional
data. The closing generator loads approach patterns when available
and uses them to shape layers 2-3. When no approach pattern exists
for a cadence type, the generator falls back to rule-based
voice-leading (stepwise descent in soprano, contrary motion in bass).

New template structure:

```yaml
cadenza_composta:
  "4/4":
    bars: 2
    soprano:
      degrees: [4, 3, 2, 1]
      durations: ["1/2", "1/2", "1/2", "1/2"]
    bass:
      degrees: [4, 2, 5, 5, 1]
      durations: ["1/4", "1/4", "1/2", "1/2", "1/2"]
    approach:                    # NEW: optional approach patterns
      bars: [1, 3]              # min/max approach bars
      soprano_contour: descending_step
      bass_contour: ascending_to_dominant
      harmonic_rhythm: accelerating
      interval_target: octave   # soprano-bass interval at resolution
```

The approach section is declarative hints, not a second template.
The closing generator uses these hints to shape the approach zone;
it does not stamp them in mechanically.

### Genre YAML additions

Each genre gains a `peroratio` section:

```yaml
peroratio:
  proportion: [0.15, 0.25]     # fraction of total bars
  layers:
    - tonic_return              # always present
    - stretto                   # if subject supports it
    - pedal_point               # fugue/fantasia only
    - liquidation               # always present
    - formula                   # always present
    - coda                      # optional
  pedal_type: tonic             # or dominant, or null
  final_chord_voices: 3         # keyboard convention: add a voice
  cadence_weight: heavy         # heavy = composta; light = semplice
```

For dances, the peroratio is the end of the B section:

```yaml
peroratio:
  proportion: [0.15, 0.20]     # of B section, not whole piece
  layers:
    - harmonic_turn
    - formula
    - tag                       # optional repeated-rhythm tag
  cadence_on_beat: 2            # sarabande signature
  cadence_weight: moderate
```

---

## Cadence Types Revisited

The research shows cadence weight is a compound property, not just
which formula is stamped. The current CadenceSpec carries
cadence_type ("PAC", "HC", "IAC", "DC") and suspension. That is
the formula layer only.

A full cadence specification needs:

| Property            | Current | Needed |
|---------------------|---------|--------|
| Formula type        | yes     | yes    |
| Suspension          | yes     | yes    |
| Approach length     | no      | bars   |
| Soprano contour     | no      | enum   |
| Bass pattern        | no      | enum   |
| Harmonic rhythm     | no      | enum   |
| Trill               | no      | bool   |
| Post-cadence        | no      | enum   |
| Weight              | no      | enum   |

The closing generator needs all of these to produce a coherent
closing section. The formula-only CadenceSpec is retained for
intermediate cadences (mid-piece HCs and IACs), which genuinely
are just formula stamps. The closing generator uses a richer
specification internally.

---

## The Deceptive Cadence Problem

A deceptive cadence (V → vi instead of V → I) is not just a formula
variant — it is a rhetorical device that extends the closing section.
The approach builds toward a PAC, the bass resolves to vi instead of
I, and then the music must find its way back to try again. This means
the closing section effectively restarts.

The closing generator must handle this: if the genre/affect brief
specifies a deceptive cadence, the generator plans a first approach
that resolves deceptively, then a second approach that resolves
authentically. The total bar count of the peroratio increases. This
is a planned extension, not a surprise — the skeleton builder accounts
for it when sizing the peroratio region.

---

## Picardy Third

In minor keys, the final chord may be major (raised third). This is
the tierce de Picardie. It is a property of the closing generator,
not the formula template, because it affects only the very last chord
and is a genre/affect decision. The closing generator reads
`picardy: true|false` from the genre YAML or the affect YAML and
adjusts the final soprano note accordingly.

---

## Implementation Sequence

The three generators are independent and can be built in any order.
The recommended sequence is:

1. **Closing generator first.** It is the most architecturally novel
   (the current system has nothing like it). Building it first tests
   the interaction between the generator and the skeleton/section-planner
   utilities. It also produces the most audible improvement: a proper
   closing section instead of a stamped formula.

2. **Opening generator second.** The exposition is already well-handled
   by entry_planner. The opening generator wraps it with inter-voice
   coordination and the codetta logic. Lower risk, moderate improvement.

3. **Middle generator third.** The most complex. Depends on the cell
   catalogue being fully operational (see todo.md: cell catalogue
   fitness validation). Deferred until the catalogue is ready.

### Closing generator implementation phases

**Phase 1: Genre-parameterised layer sequence.**
The generator reads the genre YAML peroratio section and produces a
layer sequence (e.g. [tonic_return, liquidation, formula] for
invention). Each layer is a span of bars. The generator allocates
bars to layers based on the skeleton's peroratio slot range and the
genre proportions.

**Phase 2: Tonic return layer.**
Uses entry_planner to produce a subject statement in the home key.
The generator constrains the entry to the allocated bars and threads
exit anchors to the next layer.

**Phase 3: Approach/liquidation layer.**
Rule-based voice generation: soprano descends by step toward the
resolution pitch, bass moves toward the dominant. Interval between
voices narrows. Rhythmic values broaden. This is new code — there
is no existing mechanism for goal-directed voice-leading.

**Phase 4: Formula layer.**
Uses cadence_planner to select the formula and cadence_renderer to
stamp it. The generator provides the approach exit as the entry
point for the formula.

**Phase 5: Optional layers.**
Stretto, pedal point, coda, deceptive cadence. Each is a
genre-conditional extension that adds bars and material to the
peroratio. Implemented per genre as needed.

---

## Resolved Questions

**Q1 — Bar ownership at the peroratio boundary.**
The middle generator owns everything up to the peroratio boundary.
When the middle generator finishes, it hands its exit state (exit
anchors, current key, bar position, last material used) to the
closing generator. The closing generator owns the entire peroratio
from the tonic return onward. The skeleton builder assigns the
tonic return entry to the peroratio region (G7 already requires
this). The middle generator does not produce the tonic return — it
stops before it.

**Q2 — Intermediate cadences.**
HC and IAC cadences at mid-piece key arrivals remain formulaic
stamps. They are simple punctuation, not rhetorical sections. The
cadence_planner selects type and suspension; the closing generator
renders the formula from templates. No approach layer for
intermediate cadences. This can be revisited if intermediate PACs
sound too abrupt, but the default is: only the final cadence gets
the full peroratio treatment.

**Q3 — Approach pattern data.**
Approach tendencies are data (A003), expressed in YAML per genre.
The representation is weighted directional constraints:
```yaml
approach_tendencies:
  soprano: {direction: descending, interval: step, weight: 0.8}
  bass: {direction: ascending, interval: mixed, weight: 0.7}
  motion: contrary
  harmonic_rhythm: accelerating
  rhythmic_broadening: true
```
The exact field set will be refined during implementation, but the
principle is settled: YAML, not hard-coded rules.

**Q4 — Relationship to existing cadence specs.**
The cadence system is designed from scratch. The closing generator
owns the entire peroratio including the formula. The existing
cadence_renderer.md spec is superseded by this document; any useful
material (template format, suspension insertion logic, duration
conversion rules) is absorbed here. cadence_renderer.md is deleted.
cadence_planner.md is retained for intermediate cadences only (HC/IAC
stamps at key arrivals), with its scope narrowed accordingly.

---

## Relationship to planner_design.md

This document extends planner_design.md, it does not replace it.
The skeleton builder, section slots, formal regions, nested tension
arcs, and dispositio mapping are all retained. The formal section
generators are a new layer between the skeleton and the section-type
planners:

```
Skeleton builder (planner_design.md)
    ↓ groups slots by dispositio
Formal section generators (this document)
    ↓ calls as needed
Section-type planners (entry_planner, episode_planner, cadence_planner)
    ↓ produce specs
Renderers (entry_renderer, episode_renderer, cadence_renderer)
    ↓ produce notes
```

The generators are the compositional intelligence. The skeleton is
the structural intelligence. The section-type planners are utilities.
The renderers are executors.

---

*End of design document.*
