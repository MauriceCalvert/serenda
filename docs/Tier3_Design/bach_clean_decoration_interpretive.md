# `bach_clean.db` Decoration — Tier 2: Interpretive (calibrated + verified)

*Design spec, 2026-07-22. Companion to [bach_clean_spec.md](bach_clean_spec.md) (the
cleaning spec) and [bach_clean_decoration_deterministic.md](bach_clean_decoration_deterministic.md)
(Tier 1, the pure-Python substrate). This tier is the **tonal + form + classification**
layer, where a pure algorithm gives a first pass with confidence but the ambiguous
cases need an eye. It is a **best-effort, dated snapshot** — faithfulness is verified
against the catalogue; musical value remains the operator's ear.*

---

## 0. Principle

- **Python proposes, the eye adjudicates.** A calibrated heuristic gives a first pass
  **with a confidence score**; the eye is spent on **calibration** (once), the
  **low-confidence tail**, and **agent verification** — never on every row.
- **Faithfulness, not value.** Tier 2 checks that it **read the notes right** (against
  the catalogue keys you already have), not that the reading is good music — the
  operator's ear is the only value oracle.
- **Authored, not extracted.** The corpus can *falsify* a labelling and *supply
  distributions*; it cannot *generate* the abstraction (memory
  `corpus-learning-postmortem`). So the harmony/function/form labels are **authored
  heuristics validated against the corpus**, not extracted truth.
- **Dated snapshot.** Every Tier-2 row carries **`method` + `confidence` + `run_date`**.
  Re-running may move the labels — that is correct (E008, judged fresh); Tier 2 is the
  deliberate **opposite of Tier 1's byte-determinism**.
- **Never mutate `tNote`.** Parallel tables keyed to `tNote.ID` / `tPiece.ID`.

---

## 1. Layers (dependency order — each is the next one's precondition)

| Layer | Table | Notes |
|---|---|---|
| **Key-area map** | `tKeyArea(piece, bar_lo, bar_hi, key, mode, method, confidence)` | windowed key-finding (pitch-class profile / HMM) first pass; the eye adjudicates **passing tonicisation vs modulation**. Home anchored to the catalogue key. |
| **Harmonic grid** | `tHarmony(piece, onset, span, local_key, root_pc, quality, inversion, bass_pc, function, method, confidence)` | chord segmentation over `vSlice`; local key from `tKeyArea`. **Function = tonic / predominant / dominant + tonicisations, never roman numerals** (L008/L009). NCT-vs-chord-tone circularity resolved by the calibrated heuristic. |
| **Non-chord-tone role** | per note: `role∈{chord,passing,neighbour,suspension,appoggiatura,anticipation,pedal,escape}` + `confidence` | needs `tHarmony`; makes R015 dissonance-treatment analysis a filter. |
| **Local-key degree** | enriches Tier-1 `tNoteDeco.degree` with the local key | the local-key reading of every note's scale degree. |
| **Cadence list** | `tCadence(piece, bar, type∈{PAC,IAC,HC,Phrygian,deceptive,…}, strength, key, confidence)` | candidates algorithmic (a functional cadence at a phrase end); type/strength adjudicated. The **final** cadence is flagged (D017). |
| **Phrase / section / phase** | `tSection(piece, phase∈{exordium,body,conclusion}, bar_lo, bar_hi, kind, confidence)` | segmentation — subjective; low-confidence rows go to verification. |
| **Thematic / imitation** | `tTheme(piece, voice, span, role∈{subject,answer,countersubject,head,episode,ritornello}, ref_span, confidence)` | subject identification, fugal entries, ritornello frames; persists `form_digest` markers corpus-wide. |
| **Vocabulary / cells** | `tCell` + `tCellOccurrence(cell_id, piece, voice, span)` + `distinctiveness` | mined cells with a **TF-IDF distinctiveness label** (genre-general vs distinctive-to-one-witness — the guard against a grammar quoting one piece). The statistic is pure; the fingerprint-vs-cliché reading and subject/motif identification are the eye. |
| **Piece classification** | `tPieceClass(piece, form_type, idiom, texture, confidence)` | the classifying triple beyond **occasion** (occasion is set at clean time, from `name`): **form-type** (fugue / binary / ritornello / ground …), **idiom** (surface manner), **texture** (imitative / homophonic / fortspinnung). |

---

## 2. Method — calibrate-then-run, then verify the tail

1. **Calibrate** (the eye, once): design each heuristic, validate it against a
   hand-labelled sample. This is where my eye is spent — not on the corpus.
2. **Run**: the calibrated heuristic labels the **whole corpus** deterministically,
   emitting a **confidence** per row.
3. **Verify the tail**: low-confidence rows go to an **agent panel** (banalyser-style —
   classify, then adversarially verify) or to the operator. High-confidence rows pass.
4. **Faithfulness gate**: spot-audit against catalogue keys, cadence-at-final (D017),
   and function-consistent-with-chord.

The eye here is **my eye at scale via workflows** plus the operator on a sample — not
hand-labelling ~900 pieces.

---

## 3. Falsifiable validators (faithfulness, E007 — each ships a reject fixture)

- `tKeyArea`'s tonic at bar 1 **equals the catalogue home key** for the piece.
- **Reject fixture:** a chromatic passing tone must **not** open a `tKeyArea`
  modulation (the passing-vs-modulation guard).
- Every piece has a **final cadence at the last bar** (D017); a piece with none is
  flagged.
- A labelled dominant **contains the leading tone** of its local key (function ↔ chord
  consistency).
- **NCT reject fixture:** a leapt-to-and-from dissonance is flagged (R015); a stepwise
  passing tone is labelled `passing`, not `chord`.
- **Distinctiveness reject fixture:** a cell present in one witness scores
  `distinctive`; a cadential cliché scores `genre-general`.

---

## 4. Build (calibrated + verified — needs the eye)

Each Tier-2 row carries `method` + `confidence` + `run_date`; the layer is a dated
snapshot, not byte-compared to past (E008).

| Phase | Does | Gate |
|---|---|---|
| **T0 · Scaffold** | consume Tier 1; parallel-table schema with `method`/`confidence`/`run_date` | schema round-trips |
| **T1 · Key areas** | windowed key-finding; calibrate + verify vs catalogue | tonic@bar1 = catalogue key; passing-vs-modulation reject fixture |
| **T2 · Harmonic grid + function** | chord segmentation over slices; root/quality/inversion; function | dominant contains its leading tone |
| **T3 · NCT + local degree** | non-chord-tone roles; local-key degree | R015 reject fixture |
| **T4 · Cadences + form** | cadence list; phrase/section/phase map | final cadence present (D017) |
| **T5 · Theme + vocabulary** | thematic/imitation; mined cells + distinctiveness | distinctiveness reject fixture |
| **T6 · Classification** | form-type / idiom / texture | agent-verified sample |
| **T7 · Certify** | faithfulness certification + snapshot report (counts, confidence distribution) | faithfulness gate green |

---

## 5. Dependency

Tier 2 **requires Tier 1** (slices, verticals, home-key degree) and the clean DB's
catalogue keys. Tier 1 is the exact substrate; Tier 2 is the interpretation layered on
top, and it inherits the confidence of its own tonal spine — which is why the
**key-area + harmonic grid is built and validated first and hardest**, since every
downstream form/cadence/NCT layer depends on it.
