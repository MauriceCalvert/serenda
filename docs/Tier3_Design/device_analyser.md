# The Device Analyser — verbs, devices, rules (method + naming scheme)

Operator 2026-07-13. The composer must SCHEDULE devices, so first the analyser must
DISCOVER them from real Bach. Two parts: (1) `analysis/device_probe.py` DECORATES a
piece into machine-readable labelled notes (objective values only — degree, interval,
note value, beat strength, inferred harmony + chord-tone/NCT, cross-voice interval +
consonance + suspension; N-voice, metre-safe, auto key+mode). (2) The model
PATTERN-MATCHES that output to DISCOVER the vocabulary. The method names nothing up
front; the proof it works is that it surfaces recurring structures that don't map to a
known name (validated on BWV 784 + 780).

## The three categories

- **VERB** — a *short gesture*: one voice, ≲ a bar, a figuration atom (a shape + a
  rhythm). Examples discovered: subject-statement, arpeggio, scale-run, trill, turn,
  neighbour, held tune-note, suspension.
- **DEVICE** — a *sequencer*: arranges verbs / harmony across several bars. Examples:
  imitation (paired statement), descending/ascending sequence, voice-trade, voice-solo,
  modulation, extended cadence, close, pedal.
- **RULE** — a *generative substrate constraint*: pervasive, not localised; governs how
  verbs are built or combined. Examples: metric-consonance (chord tone on the strong
  sub-beat, passing tone on the weak); subject+tail gluing; held-over-run role braiding;
  no parallel perfects; no sustained voice-crossing.

Discriminator: **span** (verb ≈ intra-bar, device ≈ multi-bar) × **role** (verb = the
material, device = the arrangement, rule = the constraint on both).

## Naming scheme (feature-derived, deterministic)

`<CAT>.<name>[.<qualifier>]`, `CAT ∈ {V, D, R}`. Same pattern → same name across pieces
(so discoveries merge, not fork).

- **Known** patterns take a canonical slug: `V.trill`, `V.arpeggio`, `V.scale`,
  `V.turn`, `V.neighbour`, `V.hold`, `V.suspension`, `V.subject`; `D.imitate`,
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
