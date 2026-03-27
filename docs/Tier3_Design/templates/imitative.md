# Imitative Formal Template

*Genre-specific skeleton assembly for invention, fugue_2, ricercar,
canzona. Last updated: 2026-03-25.*

*Architecture: see `Tier2_Architecture/planner_architecture.md`.*

---

## 1. Scope

This template governs all imitative genres: those where a subject
is stated, answered, developed through episodes and entries, and
returned in a closing section. The skeleton follows the classical
rhetorical arc: exposition → development → peroration.

Genres using this template: `invention`, `fugue_2`. Planned:
`ricercar`, `canzona`, `fantasia` (imitative sections).


---

## 2. Section Types

| Type | Description |
|---|---|
| `entry` | Statement of the subject or a treatment of it |
| `episode` | Sequential passage connecting entries, bridging keys |
| `cadence` | Structural arrival confirming a key |


---

## 3. Dispositio Stages

Not every imitative genre uses all six stages. Templates are data
(A003) in `data/rhetoric/dispositio/`.

**Invention** (short, 2-voice):
```
exordium → narratio → confutatio → peroratio
```
Propositio and confirmatio are collapsed.

**Fugue** (extended, 3+ voice):
```
exordium → narratio → propositio → confutatio → confirmatio → peroratio
```

Each template specifies, per stage: the default regional shape
function, the permitted treatments, and the expected proportion of
total bars (soft target).


---

## 4. Skeleton Assembly

### 4.1 Exposition

One entry per voice, each occupying the subject length rounded up
to the nearest bar. Treatment: `"statement"` for all. Key: home key
throughout (when `answer_interval == 8`) or home key then dominant
(when `answer_interval == 5`).

For a 2-voice invention with a 2-bar subject and answer_interval 8:

```
Section 1: entry, bars 1-2, key=I, treatment=statement, voice=0
Section 2: entry, bars 3-4, key=I, treatment=statement, voice=1
```

For answer_interval 5, the second entry's key is the dominant.

### 4.2 Development

The development runs from the bar after the exposition to the start
of the peroration. It is divided into alternating entries and episodes.

The skeleton builder:

1. Reads the key journey to determine how many development entries
   are needed: one per key area after the home key, at minimum.

2. Assigns a treatment to each development entry following the
   normative rhetorical arc (see §5).

3. Places the climax flag on the highest-intensity development entry.
   The climax bar is a consequence of this choice.

4. Sizes episodes from the key distance they must bridge: the bar
   count is derived from the transposition steps required, not from
   leftover bars.

5. Checks that consecutive sections have related keys (G6). If the
   key journey produces an unrelated seam, the builder inserts a
   pivot episode.

### 4.3 Peroration

The closing section. A first-class formal division with its own
internal structure, not a cadence stamp.

The peroration contains up to five layers, genre-dependent:

1. **Tonic return** — subject entry in the home key.
2. **Intensification** — stretto, pedal point, harmonic acceleration.
3. **Liquidation** — motivic simplification, stepwise convergence.
4. **Formula** — the cadential V-I pattern from `templates.yaml`.
5. **Coda** (optional) — plagal extension, held chord, flourish.

Proportions are declared in genre YAML as `peroratio.proportion`:
10-15% for chorale, 15-25% for invention, 20-30% for fugue. The
skeleton builder allocates the peroration's bar count from the genre
proportion applied to the computed total.

The peroration begins at the first section with
`rhetorical_function == "peroratio"`. Key: home key throughout.
The final pre-cadence section is always an entry (G7).


---

## 5. Treatment Sequence

The treatment each development entry receives is a global decision.
It depends on the entry's position in the rhetorical arc, the voice
count, whether the pair supports stretto, and the surrounding keys.

### 5.1 Normative Progression

**Exposition.** All entries are `statement`. No variation.

**Development entries.** Treatments vary by position:

- Remote key entries: `fragmentation` or `inversion` (distance and
  instability).
- Entries moving toward home key: `head_sequence` (sequential
  forward motion).
- Entries approaching the climax: `stretto` or `diminution`
  (compression, urgency). Stretto requires the pair to have
  `stretto_offsets` with quality >= 0.6.

**Peroration.** Final entry: `statement` in the home key. Preceding
peroration entries may use `stretto` if the pair supports it.

A development section where every entry is a plain statement is a
skeleton-build failure.

### 5.2 Treatment Selection Table

| Section | Tension | Condition | Treatment |
|---|---|---|---|
| exposition | any | any | `statement` |
| development | >= 0.7 | stretto viable | `stretto` |
| development | >= 0.7 | stretto not viable | `inversion` |
| development | 0.5 to 0.7 | any | `inversion` |
| development | 0.3 to 0.5 | any | `fragmentation` |
| development | < 0.3 | any | `statement` |
| peroration | >= 0.6 | stretto viable | `stretto` |
| peroration | < 0.6 | any | `statement` |


---

## 6. Formal Section Generators

Three generators, one per major rhetorical division.

### 6.1 Opening Generator (Exordium)

Receives the exposition sections from the skeleton, the pair, and the
exordium recipe. Produces entry specs for the exposition.

The opening generator coordinates voice entries as a group. It
resolves symbolic onsets from the recipe and assigns material from the
pair per the recipe's event list. The recipe is data (A003).

### 6.2 Middle Generator (Narratio through Confirmatio)

Receives the development sections and the cell palette. Orchestrates
entries and episodes through the key journey. Manages:

- Cell selection per episode from the cell tables.
- Treatment application per entry from the skeleton.
- Motivic continuity across region boundaries.
- Tension build toward the climax.
- Key transitions via episodes.

The existing `entry_planner` and `episode_planner` become utilities
called by this generator.

### 6.3 Closing Generator (Peroratio)

Receives the peroratio sections, the pair, and the exit state from
the middle generator. Produces a musically coherent closing section.

The closing generator bypasses the entry/episode/cadence pipeline
and produces notes directly for the entire peroratio, because the
closing section is a single rhetorical unit whose internal parts
must be shaped as a whole.

**Internal layers for invention closing (4-5 bars):**
```
tonic return: subject in soprano, 2 bars
liquidation + approach: fragments narrow to steps, 1-2 bars
formula: cadenza composta or semplice, 1-2 bars
```

**Internal layers for fugue closing (6-10 bars):**
```
tonic return: final subject entry, 2-3 bars
stretto (optional): compressed overlapping entries, 2-4 bars
pedal point: tonic or dominant pedal, 2-6 bars
coda + formula: free cadential material, 1-3 bars
```

**Voice-leading in the approach.** The voices must converge. The
soprano moves predominantly by step, descending toward the resolution
pitch. The bass moves toward the dominant, often contrary to the
soprano. The interval between them narrows. Rhythmic values broaden.
The closing generator plans both voices simultaneously.


---

## 7. Episode Planning and Cell Tables

### 7.1 Cell-Based Episodes

Episodes are built from cells — contiguous subsequences of 2+ notes
extracted from the subject, CS, answer, and their inversions.

**Vertical table.** For every unordered cell pair (i, j), at every
transposition (-5 to +5 diatonic steps), at every beat-increment
offset (0 to bar_length): are they clean when sounding simultaneously?

**Horizontal table.** For every ordered cell pair (i, j): what is the
boundary smoothness from cell i's last degree to cell j's first?

### 7.2 Episode Planning Constraints

| ID | Rule |
|---|---|
| EP-001 | No identical-interval pairs (produces parallel motion) |
| EP-002 | No fragment tails shorter than a crotchet; extend previous note |
| EP-003 | Offset 0 valid when cells have different interval and rhythm patterns |
| EP-004 | >= 70% non-coincident attacks across full episode span |
| EP-005 | No semiquaver endings |
| EP-006 | 70% complementarity threshold for vertical compatibility |
| EP-007 | Offset must not exceed half the shorter cell's duration |
| EP-008 | Check consonance during chaining, not after |
| EP-009 | No greedy fallbacks; only response to "no successor" is backtracking |

### 7.3 The Cursor-Alternation Algorithm

The episode planner fills a multi-bar gap by maintaining two time
cursors (one per voice) and alternating: whichever voice's cursor is
earlier gets the next cell.

1. The skeleton provides: episode start, bar count, from_key, to_key.
2. Key path gives the required transposition T.
3. Vertical table lookup: find cell pairs clean at transposition T.
   Filter by EP-001, EP-007.

4. Pick cell A for voice 0, cell B for voice 1 at a clean offset O.
5. Main loop: repeat until both cursors >= gap_end.
   - Pick the earlier voice.
   - Compute the residual offset against the other voice's current
     cell.
   - Find a successor from the horizontal table, verify against the
     vertical table at the residual offset.
   - If clean: commit. If not: try next candidate.
   - If no candidate passes: backtrack (EP-009).
6. Tail handling: when a cursor is within one crotchet of gap_end,
   extend the last note (EP-002).

The initial offset O is chosen once from the vertical table. After
that, the offset at each junction is determined by cell durations —
it is not a free parameter. The planner verifies what the timeline
produces.

### 7.4 Failure Propagation

If the cursor-alternation algorithm fails (backtracking exhausted),
the failure propagates upward: the skeleton adjusts the key path,
changes the transposition, or inserts a different section type.

This upward propagation is the mechanism by which cell-level
constraints influence skeleton-level decisions. The skeleton is not
immutable; it adapts to what the material can do.

### 7.5 Pair Rejection

A pair is rejected at generation time if:

- `len(episode_fit_cells) < 2` — no variety in episodes.
- For inventions: no cell pair clean at transposition +/-1.


---

## 8. Genre YAML Additions

### 8.1 Peroratio Configuration

```yaml
peroratio:
  proportion: [0.15, 0.25]     # fraction of total bars
  layers:
    - tonic_return              # always present
    - liquidation               # always present
    - formula                   # always present
    - stretto                   # if pair supports it
    - pedal_point               # fugue/fantasia only
    - coda                      # optional
  pedal_type: tonic             # tonic | dominant | null
  final_chord_voices: 2        # may add a voice for keyboard
  cadence_weight: heavy         # heavy = composta; light = semplice
```

### 8.2 Dispositio Template Reference

```yaml
dispositio: invention_4stage   # references data/rhetoric/dispositio/
```

### 8.3 Approach Tendencies

```yaml
approach_tendencies:
  soprano: {direction: descending, interval: step, weight: 0.8}
  bass: {direction: ascending, interval: mixed, weight: 0.7}
  motion: contrary
  harmonic_rhythm: accelerating
  rhythmic_broadening: true
```

These are declarative hints, not templates. The closing generator
uses them to shape the approach zone.


---

## 9. Sub-Planner Responsibilities (Imitative)

### skeleton_planner

Builds the skeleton from genre, pair, voice count, key journey, arc.
Partitions sections into formal regions, assigns dispositio labels
from genre template, computes the global envelope, selects regional
shape functions, and assigns cell sets per region from the pair's
`CellTables`.

### entry_planner

Derives register targets and octaves for the declared treatment
and key, seeding the first-note octave from `prior_pitches` where
available. Does not choose treatment; does not decide lead voice
rotation.

### episode_planner

Derives fragment, transposition interval, and imitation offset from
the declared key pair and bar count. Seeds first-note octave from
`prior_pitches`. Consults `CellTables` for cell selection and
vertical compatibility.

### cadence_planner

Scope: intermediate cadences only (HC, IAC at key arrival points).
The final cadence is owned by the closing generator. Selects cadence
type and suspension from the tension curve and inversion distance.

---

*End of imitative template.*
