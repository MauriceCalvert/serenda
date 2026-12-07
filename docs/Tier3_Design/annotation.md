# Annotation System — Design

**Status:** built (`src/annotation/`, wired into the engraving edge and the
publisher). This document specifies how a generated piece is made
*self-describing* — the compositional plan and an analysis of what the notes
actually do, carried inside the engraved artifact and the MIDI.

**Implementation (2026-07-08; MusicXML sink retired 2026-07-09, RESTORED as `<direction>` 2026-08-24).**
The pure package `src/annotation/` builds the annotation IR from the `FormalPlan` /
resolved `.brief` / `PieceScores` / note stream (deterministic, domain-only
imports); the LilyPond sink (`output/annotation_ly.py`) and the MusicXML sink
(`output/annotation_mx.py`) emit it. The
`compose --annotate` flag is a tri-state `BooleanOptionalAction` (default unset)
whose default depends on the mode: **ON for a plain compose** (a self-describing
score), **OFF for `--publish`** (a clean urtext publication); an explicit
`--annotate` / `--no-annotate` overrides either (operator 2026-07-21). It is
toggled at `engrave_score` (`annotate_lilypond` + `annotate_musicxml`); by default the publish
bundle ships a **clean urtext PDF and `.mxl`** (pass `--annotate` for a self-describing published
score). **A plain compose now annotates BOTH backends** (operator ruling 2026-08-24): the `.mxl`
carries the overlay as left-aligned `<words>` `<direction>`s (boundary/`Mod` marks bold, the
keys/chords bands plain) so the auditioned MuseScore import shows the modulations. It never uses a
`<rehearsal>` -- MuseScore frames and centres those, and the operator refused the boxes (2026-08-24,
boxes gone, smaller font, left-aligned above the labelled item). The 2026-07-09 retirement was of the
**`<lyric>`** sink specifically -- MuseScore choked on in-score analysis *lyrics*; a `<direction>`
sink imports cleanly, which is why the capability could return.
**Delivered:** the Tonal + Rhetorical rehearsal marks (§5 boundaries, `.ly`) and
the validator (§9, with reject fixtures). The **plan-header dashboard (§4) was
REMOVED** (2026-07-18): it duplicated the `.trace` (which already carries the key
areas, the plan counts, the provenance and the score dashboard), so a second copy
under the title was pure drift risk. The standard LilyPond title block
(title/composer/instrument, `ly_score_frame.py`) is untouched — only the
annotation dashboard is gone. The operator-facing timeline
sidecar (§8) was **REMOVED** (operator 2026-07-10: it served no purpose once the
annotations engrave into the PDF). **Deferred, as the design stages them:** the
Schematic layer (§5 step 5 — the planner exposes no schema instances yet);
rhetorical section *names* (exordium…peroratio) and the Metric `hemiola` (no
per-bar schedule in the plan). **Also delivered (2026-12-07 note):** the per-voice
Thematic + Textural span text (§5 spans) engraves under the staves in the `.ly`
(`annotation_ly.span_lyric_lines`, since 2026-07-10) and rides in the `.mxl` as
`<direction>` words at each span's start bar (`annotation_mx.measure_directions`).

All vocabulary is defined in `docs/Tier1_Normative/definitions.md`; the layered
model is `docs/Tier1_Normative/ontology.md`. This design added the `Occasion`,
`Form`, and `Idiom` sections to definitions.md (they were live in code but
undocumented) so that every token this system emits traces to the normative
vocabulary.

---

## 1. Purpose and audience

The annotation reuses the score's existing text channels to answer two
questions on the page itself: *what was this piece meant to be* (the plan) and
*what do the notes actually do* (the running analysis).

**Audience is the developer, Bob, and Chaz — not the operator.** The operator
judges by ear and does not read a staff, so under-staff lyrics serve
architectural diagnosis and provenance, not his acceptance. His acceptance stays
audition + provenance; this system makes the provenance legible *in the artifact*
and gives Bob/Chaz a labelled score to argue over. (§8 once specified an
operator-facing plain-reading timeline; that sidecar was removed 2026-07-10 —
the annotations engrave into the PDF instead.)

---

## 2. Two mechanisms, not one

> **Amended 2026-08-07 (§5a): there are now THREE shapes, not two.** The two
> mechanisms below are point **marks** and voice-anchored **spans**. Neither can
> carry the harmonic grid — a chord belongs to no single voice and may be shorter
> than a bar — nor show a key area's *extent*. The third shape is the
> piece-anchored **band**; §5a specifies it.
>
> **Amended 2026-09-14 (§5b): a FOURTH shape.** A dissonance **artefact** names one
> note in one voice, so it is voice-anchored like a span and onset-precise like a
> band, and is neither. §5b specifies it.

"Use the lyrics field" conflates two engraving devices that do different jobs.
The design keeps them separate:

1. **The plan header** (§4) — **REMOVED 2026-07-18** (it duplicated the `.trace`;
   see the status note above). It was a title/markup block under the piece title
   extending the LilyPond `\header` / `bookTitleMarkup` block. The standard title
   block (title/composer/instrument, `src/output/ly_score_frame.py`) remains; only
   the plan-dashboard extension is gone. §4 is kept below for history. A header was
   a free paragraph above the first system — **not a lyric** — which is why it
   could never merge with the running channel that follows.

2. **The running annotation** — text aligned *to the music*: per-note **lyric
   lines** (`src/output/mx_note.py`'s `_lyrics` emits `<lyric number="1">`,
   carrying the scale degree under the `extended` opt-in) and **rehearsal marks** above the barline for
   structural boundaries. This is the channel that tracks the piece over time.

The MIDI sink carries both as flat **lyric / marker meta-events** (a debugging
and DAW-event-list view); it renders nothing graphically. State the sink when
specifying an emitter: the engraved score gets header-markup + lyric-lines +
marks; MIDI gets a flat text stream. (2026-12-07 note: the built sinks are the `.ly`
and the `.mxl`, plus the `.artefacts` sheet of §5b; the MIDI sink remains a design, and
the header-markup left with §4.)

### 2.1 Output formats and optionality

- **MusicXML is emitted as compressed `.mxl`** — the standard zipped MusicXML
  container (`write_musicxml` writes `.mxl` when the output path ends `.mxl`;
  `src/output/engrave.py` names the artifact `<stem>.mxl`, and the publish bundle
  ships `<piece>.mxl`). Unzipping the `.mxl` yields a plain `.musicxml`. The
  `.mxl` carries the annotation overlay as `<direction>` marks on a plain compose
  (audition) and is **clean urtext under `--publish`** (operator 2026-08-24);
  `<direction>` imports into MuseScore cleanly, unlike the retired `<lyric>` sink.
- **Annotations engrave to BOTH backends, and are optional.** They are
  **ON by default** (2026-07-18) — the audition score is self-describing — and
  `--no-annotate` engraves the clean urtext baseline. `annotate` turns the `.ly`
  boundary marks on (the plan-header dashboard is no longer emitted; §4 removed).
  This is separate from the `extended` / `degree_lyric` opt-in (the analytical
  scale-degree lyric, a flag of the MusicXML writer, `write_musicxml(extended=...)`),
  never a global switch.

---

## 3. Single source of truth and determinism

- The annotation is **generated**, never hand-authored. Its inputs are the
  `FormalPlan`, the resolved `.brief`, the `PieceScores`
  (`src/scorer/evaluation_scorer.py`), and the realised note stream. A
  hand-maintained annotation would drift from the music — a lying score is the
  doc-drift defect applied to the artifact itself.
- It is a **pure function** of those inputs: no RNG (A005 — the annotation is
  part of the deterministic engraving), living at the output edge and importing
  domain types read-only (A009). It never feeds back into composition; a label
  can only *report* the plan, never change a note.
- Every emitted label must be **verifiable against the notes** (§9). An
  annotation the checker cannot confirm against the realised music is a defect,
  not a decoration.

---

## 4. The plan header — REMOVED 2026-07-18

**Removed (2026-07-18):** the plan-header dashboard duplicated the `.trace` — the
`.trace` already carries the key areas (`L1 KeyJourney`), the plan counts
(`L1 Plan`), the provenance (`L1 SeedForm` + the header line) and the score
dashboard (`Scores:`), and a second copy engraved under the title was drift risk
with no reader (its audience was the developer/Bob/Chaz, who read the `.trace`).
The `header_lines` / `_row` / `_DASH` renderer
(`render.py`, now `annotation_render.py`), the `header_block` emission (`annotation_ly.py`,
`lilypond_writer.py`) and the annotation-sink header test were excised. The `PlanHeader`
IR itself is still built (`annotation/build_header.py`, held as `Annotation.header`): the
§9 validator reads its key areas, and no sink engraves it. The standard LilyPond title block
(title/composer/instrument, `ly_score_frame.py`) is unaffected. The original design
is kept below for history.

One markup block, generated field-by-field from the plan/brief. Canonical forms
(the corrections this design bakes in) are in **bold** below.

```
Occasion prelude · Form device_schedule · Idiom - · Affect Freude · Key C major
Metre 4/4 · Bars 21 · Voices 2 · Tempo andante (96) · Harmonic rhythm bar · Scope medium
Force keyboard · Instrument harpsichord · Opening register C4
Key areas:  C@1  G@5  C@6  Am@7  Dm@11  G@16  D@18  C@19
Tension arc (per region):  0.2  0.4  0.9  0.6
Provenance:  seed 13 · gen 4d0219a · brief a1b2c3 · MMXXVI-07-08

Scores (diagnostic dashboard — not a gate)
  hard_fault_count   1        contrapuntal faults the checker could not excuse
  smoothness         0.2195   fraction of melodic moves ≤ a step (Huron)
  mean_interval_st   5.2285   mean absolute melodic interval, semitones
  harmonic_quality   0.6904   consonance quality weighted by metric position
  key_correlation    0.7173   Krumhansl profile correlation vs the home key
  smoothness_v0      0.1049   step-fraction, soprano (voice 0)
  smoothness_v1      0.3943   step-fraction, bass (voice 1)
```

Field rules:

| Field | Source | Canonical form / correction |
|---|---|---|
| Occasion / Form / Idiom | resolved triple | **lowercase tokens** from definitions.md §Occasion/§Form/§Idiom — `prelude`, `device_schedule`, `dialogue`, never Title Case. `walking_bass`, never "Walking bass". A Form that admits no idiom (`device_schedule`, `prelude_arch`, `assembly`) shows Idiom `-`. |
| Affect | brief | **`Affect`**, not "Affekt"; value from §Affects (`Freude`, … `Zorn`). |
| Key | plan home key | The **engraved** key uses the engraver's own spelling: **enharmonic, context-decided** — a flat key spells with flats (`E♭` major, not `D♯` major), shown with the Unicode ♯/♭ glyphs (§9, laws.md L026). The internal/stored key string is the engine's ASCII sharp-default form (`#`/`b`); the header shows the engraved spelling. |
| Force / Instrument | brief | **two fields, split.** Force ∈ {keyboard, consort} (§Forces): `consort` when a `consort` binding is present, else `keyboard`. Instrument = the actual binding (`_instrument`): the `consort` name (e.g. `recorders_viol`, formerly `florence`), else the default binding's instrument for a bare keyboard (both read only `brief.consort` since the parts core's K12, nvoice_parts.md S10.6 item 158: the per-voice `forces` join, `recorder_alto + viol_bass`, was unreachable, a brief's instrumentation being set only with its consort) (`data/formations/_defaults.yaml`'s `no_consort.instrument`, `harpsichord` today; read from data since the parts core's K10, M011). Sourced from the binding so a consort is never mislabelled a harpsichord — the retired scalar `instrument_profile.name` did exactly that. |
| Opening register | first note of the first sounding part in part order (the soprano) | explicit octave (§7), e.g. `C4`. |
| Key areas | tonal plan | one home **Key** set once (ontology Layer 2), then the visited **key areas** confirmed by cadence, as `key@bar` (1-based bars). This is the single tonal statement; the inline `Mod` marks (§5) are generated from it. A relative degree path (I→V→…) is derivable and therefore omitted as redundant. |
| Tension arc | plan tension curve | the "Arch": one sample **per region** (§17 Region level), 0.0–1.0; the peak marks climax placement (Layer 1 Rhetorical). State the region count; do not leave the sampling implicit. |
| Provenance | run metadata | **new — the operator's example omitted it.** seed, generator commit, brief hash, date. Acceptance = audition + provenance; this is provenance in the score. Date as Roman year to match the LilyPond credit style. |
| Scores | `PieceScores.as_dict()` | a **dashboard, not a gate** (`evaluation_scorer.py:1` — "Nothing fails on a score"). Label it so; keep it away from implying acceptance. `hard_fault_count` is a **count → render as an integer** (the source `as_dict()` widens it to float for a uniform trace dict; the annotation must not print `1.0000`). Each line carries the one-line gloss above, taken verbatim from the `PieceScores` field docstrings. |

---

## 5. The running annotation — one line per ontology layer

**The core design decision.** `ontology.md` is explicit that the six layers are
*simultaneous and overlapping*, not a containment hierarchy ("a schema may start
mid-phrase, a cadence may span a phrase boundary"). A single lyric slot holds one
syllable per note onset, so a single merged stream **cannot** carry two
co-incident labels (at bar 6 of the example the key changes *and* a section
begins). Therefore: **one channel per layer**, not one merged alphabet.
MusicXML supports this natively (`<lyric number="2">`, `"3"`, …); LilyPond
supports stacked lyric contexts.

| Ontology layer | Carries | Device | Change granularity |
|---|---|---|---|
| **Rhetorical** (Layer 1) | Occasion/Form/Idiom changes; rhetorical section (`exordium`…`peroratio`); Section letter (`A`–`Z`) | rehearsal mark above barline | point (boundary) |
| **Tonal** (Layer 2) | modulation `Mod D♯m` (glyph rendered; stored ASCII `D#m`), with the confirming seam pivot in parentheses where one resolves there — `Mod G (approach V/II->V/V)`: the W3 seam grade and the numeral chain of its stamp, or the bare `Mod G (V/V)` for a pivot no grade touched (`tonal.seam_pivots`); cadence `HC` / `PAC` / `IAC` / `DC` | rehearsal mark above barline | point (boundary) |
| **Schematic** (Layer 3) | schema instance (`fonte`, `monte`, `prinner`, …) | lyric line / analysis bracket | span |
| **Metric** (Layer 4) | `hemiola`, phrase boundary | text spanner / mark | span / point |
| **Thematic** (Layer 5) | passage function (`subject`, `answer`, `episode`, `development`, `cadential`, `return`, `coda`); material (`counter_subject`) | lyric line under the owning voice | span |
| **Textural** (Layer 6) | treatment (`inversion`, `stretto`, `augmentation`, `fragmentation`, …) | lyric line under the owning voice | span |

Two devices, by shape: **boundaries** (Section, Mod, Cadence, rhetorical
divisions) are point events above the barline → **rehearsal marks**, which is
their engraving idiom (LilyPond left-aligns them so the text reads from the
barline rightward, never centred/right-hung — operator 2026-07-08);
**roles and spans** (passage function, treatment, schema)
→ **lyric lines** or text spanners. Boundaries do not belong in a lyric slot
because a boundary can land on a rest or a sustained note where the chosen voice
has no onset to hang on (lyrics emit only on non-rest notes,
`mx_note._lyrics`).

**Voice-specific labels** sit on the lyric line **under that voice's staff**, so
the voice is identified by position and no `Bass`/`Sopr` prefix is needed. At the
2-voice count: soprano = voice 0 (upper staff), bass = voice 1 (lower staff). The
voice count is the genre-fixed `voice_count` scalar over {1, 2, 3, 4}; labels follow
from position and staff assignment at whatever count the genre sets, never a fixed
`Tenr`/`Alto` register tag.

### 5.1 The design's "Phrase function" is split

The operator's draft `Phrase function: Subject, Answer, CS, Inverted, Stretto`
collapses three vocabularies that definitions.md §"Voice Generation Concepts"
was written to keep apart. It is split into two channels:

- **Thematic / passage function** (Layer 5): `subject`, `answer`, `episode`,
  `development`, `cadential`, `return`, `coda`; `counter_subject` is the
  *material* (`CS`), annotated here as the counter-subject passage.
- **Textural / treatment** (Layer 6): `inversion` (was "Inverted"), `stretto`,
  and the rest of the Voice-Expansion set.

---

## 5a. The bands — the journey and the grid (added 2026-08-07)

**The gap this closes.** The engraved score carried the *modulation* (a `Mod G`
mark at each change point) and the per-voice roles, and carried **nothing at all**
of the `HarmonicGrid`. The grid reached the annotation builder on the
`FormalPlan` and was read by no emitter. So the piece's harmony — the layer
findings #0290/#0291 are entirely about — was invisible on the page, and the
journey was visible only as isolated points with no extent.

**The shape.** A `Band` (`annotation/model.py`) is a **piece-anchored labelled
range**: `start` / `end` in whole-note units, and a text. It is neither a `Mark`
(a point at a barline) nor a `Span` (voice-anchored). It carries the grid's own
coordinates rather than a bar index, so nothing is re-derived from bars.

| Line | Carries | Grain | Placement |
|---|---|---|---|
| **keys** | the tonal journey, key in words (`G major`) | one band per run of slots sharing a `local_key` | above the treble staff |
| **chords** | the planned chord, absolute name (`C`, `G7`, `F#m7b5`) | **one band per grid slot**, never merged | below the bass staff |

**Both are folded from the GRID, not from the key-area timeline.**
`harmonic_planner` deliberately harmonises a straddling entry in the entry's own
key rather than the journey's key, so a band read off the timeline would claim a
key the harmony does not hold there.

**Chord names, never Roman numerals** (CLAUDE.md *Musical Notation*). The band is
checked against what is sounding; only an absolute name can be checked by ear. The
quality is **recovered** from `HarmonicSlot.chord_pcs` via
`theory.chord_spelling.identify_quality` — the same read the S18 quality checkers
make — and spelt by `annotation/vocab.chord_name`. A chord matching no template
prints its root and `?` rather than a wrong name; the cadence and dominant-prep
paths build such chords legitimately.

**Adjacent identical chords are not merged.** A repeated chord is a real thing to
see: #0290 measured our doubled-run rate at the top of Bach's range, and merging
would hide precisely that.

**The chord line reports the PLAN.** Where the renderer does not realise a planned
quality — #0291: the broken-chord figure rebuilds a triad from scale position and
never reads `slot.chord_pcs` — the band and the notes disagree, and the band is
the honest witness to it. This is deliberate and must not be "fixed" by having the
annotator read the notes instead: an annotation that re-derives its claim from the
surface can never report a planning defect.

---

## 5b. The artefacts — what the dissonances actually are (added 2026-09-14)

**The gap this closes.** Marks, spans and bands all report the PLAN. Nothing on the
page said what the realised notes do against the harmony: which foreign tones are
suspensions, passing notes, pedals. This channel carries those names to the score.

**The shape.** An `Artefact` (`annotation/model.py`) is the fourth shape. It is
**voice-anchored** like a `Span` and **onset-precise** like a `Band`: a `voice`, a
`start` / `end` in whole-note units (the labelled note's own onset and end, the
coordinates `HarmonicSlot` uses), and an ASCII-canonical `text`. The text is one of the
closed `theory.artefact_vocabulary.ARTEFACT_KINDS`: `suspension`, `retardation`,
`passing`, `neighbour`, `appoggiatura`, `escape`, `anticipation`, `pedal`, `free`. It is
deliberately not a `Span` with a narrow bar range: a bar can carry three artefacts, and
each label names one note. `Annotation.artefacts` holds them ascending by
`(start, voice)`. An empty tuple is legal (a surface of chord tones only, or a fixture)
and prints nothing.

**Observed, not planned.** `annotation_build._artefact_labels` adapts
`theory.artefact_detect.detect(notes, grid)` onto the IR. Chord membership is read from
the slot (`HarmonicSlot.chord_pcs`) and nowhere else: a trace line or an engraved label
is prose about the slot and is never parsed back. The detector alters no note. It lives
in `theory`, not `analysis`, because this sink reads it and A009 forbids annotation
importing analysis, and because its vocabulary is shared with corpus measurement. Where
§5a's chord line reports what was planned, this line reports what sounded; when they
disagree, each is an honest witness.

**One label per note of a voice's LINE (#0378).** The detector reads each voice through
`theory.voice_line.voice_lines`, the same reading the piece checker's vertical checks use
(L017). A voice is monophonic apart from an equal-duration double-stop, such as the
duetto's pseudo-third voice. Its **lowest** member is the head, the real line, as in the
engraver's chord head; the upper members are chord members and get no label. Any other
same-voice overlap (co-onset notes of unequal duration, or a note running past the next
onset) is refused as a renderer defect (D008). So within a voice no two labels overlap.
Before #0378 each chord member was read as a note of the line: its partner became its
neighbour, the approach/departure geometry fell silent, the tone was misnamed `pedal`,
and two labels landed at one instant in one voice, which no engraving can print.

**The three sinks.**

| Sink | Grain | Placement | Built by |
|---|---|---|---|
| LilyPond (`.ly` → PDF) | onset-precise: one syllable per labelled note | one `\new Lyrics` per voice, nearest its home staff: above staff 1, below staff 2 | `output/annotation_ly.artefact_lyric_lines`, stacked by `lilypond_writer` |
| MusicXML (`.mxl`) | per bar: a staff's labels in one bar joined into one direction (`passing neighbour`) | plain left-aligned `<words>`, above staff 1 / below staff 2 | `output/annotation_mx._artefacts_by_bar` |
| `<stem>.artefacts` sheet | per labelled note, grouped by kind, rarest kind first | a text file beside the score | `output/engrave._write_artefact_sheet` |

- **LilyPond, onset-precise.** Each label is a syllable lasting the labelled note's own
  duration, with a `\skip` over the gap to the next one. The line is the innermost of the
  analysis channels, so a system reads top-down: journey, role, notes, artefacts, chords.
  The sink asserts that no label starts inside the previous one in its voice. Two
  syllables cannot share an instant, and a silent clamp would print a label under the
  wrong note.
- **MusicXML, per bar.** A `<direction>` anchors to a measure, not to a note, so one bar's
  labels on one staff join into one direction rather than a stack the importer would
  overprint. This is the coarser MuseScore audition view of the same data, and the
  difference is deliberate: the `<lyric>` sink is the one that broke the import (§2.1).
- **The `.artefacts` sheet.** The operator does not read a staff, so a label under a note
  helps only if he can find it; the sheet is the index into the PDF. Each entry reads
  `bar N beat B voice V` (1-based bar and beat, from `BarGeometry`, anacrusis honoured).
  The rarest kind comes first because the common kinds (passing, neighbour) run to dozens
  per piece, and the point of the sheet is the handful worth hunting for. A piece with no
  artefacts writes no sheet.

All three exist only on an annotated engraving (§2.1): the sheet is written beside the
annotation build, so a `--publish` urtext, a `--no-annotate` compose and a re-barred
(`engrave_metre`) score carry none of them. The falsifiable half lives in the detector's
fixtures (`tests/artefact_detect_test.py`) and the LilyPond sink's overlap assert; the
§9 annotation validator does not re-derive the labels, for the tautology reason §9 gives
for the bands.

---

## 6. Vocabulary and surface forms

All tokens are the canonical keys from definitions.md. The annotator stores the
**ASCII-safe canonical form** and lets the engraver upgrade to pretty glyphs, so
the same annotation round-trips through MIDI (often Latin-1 lyric events),
MusicXML (UTF-8), and LilyPond (UTF-8) without mangling.

| Concept | Stored (canonical) | Engraved (pretty) |
|---|---|---|
| accidental | ASCII `#` / `b` (internal; sharp default) | ♯ / ♭ / ♮ (U+266F / U+266D / U+266E), enharmonic per context |
| dynamic surprise | `subito_forte` / `subito_piano` | Subito ↑ (forte) / Subito ↓ (piano) |
| cadence | `HC` `PAC` `IAC` `DC` | as stored |

**Surprises** use the canonical keys (definitions.md §Surprises), not truncated
forms: `deceptive_cadence`, `evaded_cadence`, `hemiola`, `registral_displacement`,
`sequence_break`, `subito_forte`, `subito_piano`. Two disambiguations, now settled
in definitions.md:

- `subito_forte`/`subito_piano` are **dynamic** surprises (suddenly loud/soft),
  realised at the performance/humanisation layer — the arrow renders ↑ = forte,
  ↓ = piano. They sit on the intensity axis, distinct from
  `registral_displacement` (the pitch/register surprise), so the two no longer
  overlap.
- `deceptive_cadence` is the same event as the `DC` cadence. Annotate it on the
  **Tonal cadence channel as `DC`** *or* on the **surprise channel as
  `deceptive_cadence`**, decided once per emitter — never both.

---

## 7. Anchoring, baseline, and collisions

- **Emit on change.** Like a key signature, a layer's channel emits only when its
  value changes. Economical, but it makes state implicit — so:
- **Baseline.** The initial value of every layer (not just Occasion/Form/Idiom/Key
  — also the initial Section, passage function, and per-voice treatment) must be
  recoverable, else the first change is unreadable and the reader cannot
  reconstruct the state at bar 1. This baseline was the plan header's job; with the
  header removed (§4), the bar-1 state is read from the `.trace` (`L1`/`L2` lines),
  which is the self-describing record the running marks annotate against.
- **Anchoring.** Each category anchors to a defined note: a cadence → its
  resolution note; a section/passage → its first note; a modulation → the first
  note in the new key. Where that note is a rest or a tie continuation (no fresh
  onset), anchor to the **nearest following onset in the owning voice**, or use a
  rehearsal mark (which is barline-anchored, not note-anchored).
- **Collision.** Per-layer channels remove most collisions by construction. Where
  a single channel still carries two coincident point events (e.g. a section
  boundary that is also a cadence), the precedence order is Cadence → Section →
  everything else, joined by a fixed separator.
- **Anacrusis.** A form that begins on an upbeat (e.g. `gavotte`, on the
  half-bar) has no bar 0 (§4.2). The baseline and every `@bar` reference use the
  established onset→bar convention (§4.1) with the pickup counted into bar 1.

---

## 8. Operator-facing companion (plain-reading timeline) — REMOVED 2026-07-10

**Removed (operator 2026-07-10):** the `.timeline.txt` sidecar "served no purpose"
once the annotations engrave into the PDF (§4–§5). The `build_timeline` builder,
the `Annotation.timeline` view and the `timeline_text` renderer were excised, and
neither the publisher nor the compose path writes the sidecar. The original design
is kept below for history.

Because the operator cannot read a staff, the same annotation data is also
rendered as a **bar-by-bar text/HTML timeline** in reading order — one row per
change, all layers merged chronologically:

```
bar  1   Occasion prelude · Form device_schedule · Idiom - · Key C major · Subject (sopr)
bar  5   Mod G major · HC
bar  7   Mod A minor · Subito ↓ (bass)
bar 11   Mod D minor · fragmentation (sopr)
bar 19   Mod C major · PAC (final)
```

This view — not the under-staff lyrics — is what the operator actually reads,
and it is the more valuable output for him. It is generated from the same source
(§3), so the two views cannot disagree.

---

## 9. Falsifiable validator

Per project law a validator ships with fixtures it must reject. The annotation's
own checker asserts **the label matches the music**:

- a `Mod G@5` must coincide with a real tonal event (a cadence or a sustained
  key area confirmed) at bar 5;
- a `Mod G@5 (...)` pivot label must be EXACTLY the grid's own seam pivot at bar 5
  (`tonal.seam_pivots`, the one derivation the mark builder also reads). The grade
  word and the numeral chain are compared whole, so `light V/V`, `approach V/V` and a
  grade-less `V/II->V/V` are each rejected where the grid realises
  `approach V/II->V/V` (fingerprints W3, 2026-09-23). A pivot label with no pivot
  under it is rejected too;
- a `PAC` label must sit on a realised authentic cadence;
- a `registral_displacement` must sit on an actual leap to an unexpected
  register (a note-stream check); a dynamic surprise (`subito_forte`) is instead
  verified against the performance layer's planned intensity, since dynamics are
  not in the note stream.

Ship fixtures where a *mislabelled* annotation (a `PAC` on a half cadence, a
`Mod` with no supporting harmony) is **rejected**. An annotator whose checker has
never failed proves nothing.

**The band lines (§5a) are checked for TILING, not for truth.** They are folded
from the grid, so a check that they agree with the grid would be a tautology, and
a checker that cannot fail proves nothing (E007). The falsifiable property is that
each line starts at 0, ends at the piece end, and has no gap or overlap between
neighbours — plus one band per grid slot on the chord line. A dropped or
mis-merged slot is otherwise **invisible**: the labels simply slide, and every
chord after the fault prints under the wrong bar while the page still looks right.
Reject fixtures: a gapped line, an overlapping line, a line short of the piece
end, and a merged chord line.

---

## 10. Pipeline placement and build order

The annotator is output-side (A006/A009): it reads the plan and the realised
notes and writes lyric-lines + marks into the score sinks (the header-markup and the
publish-bundle timeline were removed, §4 and §8). It is downstream of engraving and never
upstream of a note.

Suggested build order (as originally staged; steps 1 and 2 were later removed):

1. ~~Header block from `FormalPlan` + `.brief` + `PieceScores` (§4)~~ — REMOVED
   2026-07-18 (duplicated the `.trace`, §4).
2. ~~The plain-reading timeline (§8)~~ — REMOVED 2026-07-10 (§8).
3. Tonal + Rhetorical rehearsal marks (§5 boundaries) — modulations, cadences,
   sections.
4. Per-voice Thematic + Textural lyric lines (§5 spans), coexisting with or
   replacing the existing degree lyric (`mx_note._lyrics`). Built: `annotation_ly.span_lyric_lines`.
5. Schematic layer, once schema instances are exposed by the planner.
6. The validator (§9) alongside each emitter, not after.
