# `bach_clean.db` Decoration — Tier 1: Deterministic (pure Python)

*Design spec, 2026-07-22. Companion to [bach_clean_spec.md](bach_clean_spec.md) (the
cleaning spec) and [bach_clean_decoration_interpretive.md](bach_clean_decoration_interpretive.md)
(Tier 2). This tier is the **pure-Python, deterministic, exact** decoration that runs
**unattended** over the clean corpus — geometric/arithmetic layers with no model
judgment, no confidence, reproducible byte-for-byte. It makes melodic, rhythmic,
metric, contrapuntal, and register/density analysis a filter rather than a study, with
no eye required.*

---

## 0. Principle

- **Decorate = precompute derived layers once, keyed to the pristine notes**, so any
  analytical question is a JOIN, not a re-derivation.
- **Tier 1 is exact by construction** — an interval *is* the interval, a downbeat *is*
  a downbeat. So it carries **no `method`/`confidence`** columns (those belong to Tier
  2's inference).
- **Determinism.** No RNG anywhere; a fixed algorithm per layer. Re-running the
  decorator over the same `bach_clean.db` yields **byte-identical** decoration tables.
  This is reproducibility, not comparison-with-past (E008 still governs Tier 2).
- **Never mutate `tNote`.** All decorations live in **parallel tables/views** keyed to
  `tNote.ID` / `tTrack.ID` / `tPiece.ID`; the decorator is re-runnable and the notes
  stay the oracle.
- The whole tier is **one pure-Python decorator the operator runs start-to-finish**.

---

## 1. Layers

| Layer | Grain | Store | Unlocks |
|---|---|---|---|
| **Sonority slices** `vSlice(piece, offset, pitchset, bass_pc, n_sounding)` | each offset where the sounding set changes | view (materialise if slow) | the substrate Tier 2 segments over; vertical texture, density |
| **Vertical intervals** `tVertical(piece, offset, voice_hi, voice_lo, semitones, interval_class, consonance)` | each **common offset** (D013 — where both voices sound, not at attacks) | table | interval content, consonance/dissonance profile, spacing |
| **Voice-leading motion** `(piece, offset, voice_pair, motion∈{parallel,contrary,oblique,similar}, into_perfect)` + parallel/hidden 5th-8ve flags | successive verticals | table/view | voice-leading conduct and faults; reuse `piece_checker` logic |
| **Melodic step** per note: `mel_interval` (directed semitones to next same-voice note), `leap_or_step`, `contour∈{up,down,same}` | note | `tNoteDeco` column | contour, interval, leap/step melodic analysis |
| **Metric weight** per note: `beat_strength` (from meter + beat position), `on_beat` | note | `tNoteDeco` column | metre, syncopation, agogic weight |
| **Home-key degree** per note: `degree` (1–7 + chromatic inflection) relative to the **catalogue home key**, `pitch_class` | note | `tNoteDeco` column | scale-degree / melodic analysis (local-key degree is Tier 2) |
| **Register / span** `tVoiceSpan(piece, voice, ambitus_lo, ambitus_hi, tessitura_lo, tessitura_hi, register)` | voice × piece | table | compass · ambitus · tessitura · register, kept strictly distinct (vocabulary §6) |
| **Rhythm / density** `tPieceMetric(piece, note_density, harmonic_density, …)` + per-voice durational histogram | piece / voice | table | rhythmic profile, comparative statistics |
| **Figure shape** `tFigureShape(piece, voice, off_lo, off_hi, shape∈{arpeggio,scale,walk,hold,neighbour,leap})` | fixed-window span | table | **geometric** shape candidates — NOT interpretive figure-grouping (Tier 2) |
| **Sequence candidate** `tSequenceCand(piece, voice, span, transposition, period)` | span | table | rosalia **candidates** by pattern-match — the "is it a heard sequence" call is Tier 2 |

**Note on the last two:** figure-shape and sequence-candidate are deterministic under a
**fixed** algorithm, so they belong to Tier 1 — but they are *geometric labels*, not
the interpretive claim that a listener groups them as a figure or hears a sequence.
That claim is Tier 2.

### Storage decisions

- High-cardinality per-note derivations (`mel_interval`, `beat_strength`,
  home-key `degree`, `contour`) → columns on a **`tNoteDeco`** table keyed **1:1 to
  `tNote.ID`** (materialise; 3.8M rows make a view slow).
- Verticals / motion → materialised `tVertical` (bounded by common-offset count).
- Per-voice / per-piece aggregates → `tVoiceSpan`, `tPieceMetric`.
- Slices → `vSlice` (view first; materialise only if profiling demands).

---

## 2. Falsifiable validators (E007 — each ships a reject fixture)

A decorator that never rejects its bad fixture is dead (E007):

- `tVertical` **flags** a synthetic parallel-fifth fixture and does **not** flag a
  contrary-motion fixture.
- `mel_interval` on a hand-built line equals the hand-computed semitones.
- `ambitus`/`tessitura` of a synthetic voice equals the constructed span.
- `beat_strength` ranks a downbeat above an off-beat in a known meter.
- slice grouping on a known chord yields the exact pitch-set.
- figure-shape labels a constructed rising triad `arpeggio` and a constructed
  step-run `scale`.

---

## 3. Build (pure-Python, unattended)

Each phase = small typed modules (M008 ≤ 80 SLOC), a decorator + validator + reject
fixture; the suite runs once at the end (E009). The operator runs it end-to-end; no eye.

| Phase | Does | Validator |
|---|---|---|
| **D0 · Scaffold** | analysis-side decorator package; parallel-table schema keyed to `tNote`/`tTrack`/`tPiece` | schema round-trips; keys enforce |
| **D1 · Counterpoint** | slices + verticals + motion + parallel/hidden flags | parallel-fifth reject fixture |
| **D2 · Per-note line** | `mel_interval`, `contour`, `beat_strength`, home-key `degree` on `tNoteDeco` | interval/degree equal hand-computed |
| **D3 · Aggregates** | register/span per voice; rhythm/density per piece | ambitus equals constructed span |
| **D4 · Figures** | figure-shape + sequence candidates (geometric) | rising-triad → `arpeggio` |
| **D5 · Views + certify** | `vVertical`/`vSlice`/`vNoteDeco` joins; full validator suite | whole suite green; determinism re-run identical |

---

## 4. Dependency seam to Tier 2

Tier 1's `degree` is relative to the **catalogue home key** (deterministic).
Tier 2's `tKeyArea` adds the **local** key, which enriches `degree` into a local-key
degree and licenses non-chord-tone and function labelling. **Tier 1 ships without Tier
2**; Tier 2 consumes Tier 1's slices, verticals, and degrees as its substrate.
