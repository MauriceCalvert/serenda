> **ARCHIVED 2026-08-13** — Method note, folded into the analysis harness / banalyser pipeline (analysis_harness.md). Kept for history; not current direction.

# The Device Analyser — figures, devices, rules (method + naming scheme)

Operator 2026-07-13. The composer must SCHEDULE devices, so first the analyser must
DISCOVER them from real Bach. Two parts: (1) `analysis/device_probe.py` DECORATES a
piece into machine-readable labelled notes (objective values only — degree, interval,
note value, beat strength, inferred harmony + chord-tone/NCT, cross-voice interval +
consonance + suspension; N-voice, metre-safe, auto key+mode). (2) The model
PATTERN-MATCHES that output to DISCOVER the vocabulary. The method names nothing up
front; the proof it works is that it surfaces recurring structures that don't map to a
known name (validated on BWV 784 + 780).

## The three categories

- **FIGURE** — a *short gesture*: one voice, ≲ a bar, a figuration atom (a shape + a
  rhythm). Examples discovered: subject-statement, arpeggio, scale-run, trill, turn,
  neighbour, held tune-note, suspension.
- **DEVICE** — a *sequencer*: arranges figures / harmony across several bars. Examples:
  imitation (paired statement), descending/ascending sequence, voice-trade, voice-solo,
  modulation, extended cadence, close, pedal.
- **RULE** — a *generative substrate constraint*: pervasive, not localised; governs how
  figures are built or combined. Examples: metric-consonance (chord tone on the strong
  sub-beat, passing tone on the weak); subject+tail gluing; held-over-run role braiding;
  no parallel perfects; no sustained voice-crossing.

Discriminator: **span** (figure ≈ intra-bar, device ≈ multi-bar) × **role** (figure = the
material, device = the arrangement, rule = the constraint on both).

## Naming scheme (feature-derived, deterministic)

`<CAT>.<name>[.<qualifier>]`, `CAT ∈ {V, D, R}`. Same pattern → same name across pieces
(so discoveries merge, not fork).

- **Known** patterns take a canonical slug: `F.trill`, `F.arpeggio`, `F.scale`,
  `V.turn`, `V.neighbour`, `F.hold`, `F.suspension`, `F.subject`; `D.imitate`,
  `D.sequence.down` / `.up`, `D.trade`, `D.solo`, `D.modulate`, `D.cadence.extended`,
  `D.close`, `D.pedal`; `R.metricConsonance`, `R.subjectTail`, `R.roleBraid`.
- **New** patterns (no standard name — the proof-of-discovery case) take
  `<CAT>.x.<feature-slug>`, where the slug is built from the pattern's DEFINING measured
  features so it is reproducible, e.g. `V.x.osc2-adj-32` (oscillate two adjacent pitches,
  32nds), `D.x.transpose-down3rd-3bars`, `R.x.strongLeap-weakStep`. Ship a one-line
  operational definition (what to measure) with every `.x` name; promote it to a
  canonical slug once understood.
- **Qualifiers**: `.up/.down` (direction), interval (`.3rd/.5th`), currency (`.16/.32`).
- **Mode tag**: every discovered INSTANCE carries the piece's mode; the catalogue records
  each item's major/minor incidence so mode-separability is a measured output, not assumed.

## Output of a corpus run

A catalogue: for each discovered V/D/R — its name, operational definition, incidence
count, the pieces + bars it fires in, and its **major vs minor** split. Plus the
`.x` (unnamed) list — the discovery frontier. Deterministic Part 1 + reproducible naming
make the catalogue a re-runnable artefact, not a one-off read.

## Per-TYPE mining (operator 2026-07-14)

The schedule (Part 3 relations) is mined **per prelude TYPE**, not over a pooled "prelude"
work-set — a pool averages incompatible forms (its length spread alone is 18..673 bars). The
54-piece pool splits, by core device-set, into ≥5 types: **imitative** (always `D.imitate`),
**solo / moto-perpetuo** (always `D.solo`), **fortspinnung** (always `D.trade`+`D.sequence.down`),
**cadential-miniature** (~1–2 devices), **figural** (the residue). Each type is a **work-set**
(`analysis/worksets/<type>.yaml`) → one `analysis/device_relations` run → one
`grammar.yaml`. **Mode is orthogonal** (each type is ~evenly maj/min) — it stays a weighting
inside the type, not a split. The 5 are a starting cut, to be refined (form + idiom + a tighter
length band) later.

**Degenerate single-piece grammar.** Mining ONE BWV yields a schedule where every transition is
seen once → probability 1 → a deterministic path (that piece's FORM). The composer interpolates
between a piece's degenerate table and the type-aggregate via **λ** (see
`grammar_yaml_schema.md` §schedule): λ=0 = "in the mold of BWV X" (form only — subject/harmony
stay generated), λ=1 = full type variety. Length is then governed by **R** (the repeatability
knob), not a mined band.
