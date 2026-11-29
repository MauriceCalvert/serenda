# analysis / grammar_audit

The **grammar audit**: given a movement of the canonical corpus and a stamped set of proposed plans, it
decides which notes the plans account for, exactly and with no tolerance, and reports what they do not. It
reads the score, fits each part with a finite vocabulary of constructions, and returns exclusive verdicts.
The entry point is `tools/analysis/audit_grammar.py`; everything here is pure and importable.

## Reading and types

- `audit_types.py` — exact time (`Fraction`), stream identity, claims and window boundaries shared by every module.
- `audit_corpus.py` — reads one movement's attacks and metre changes, movement-relative, through the canonical
  foreign keys (`tNote -> tActuator -> tMovement`).
- `audit_manifest.py` — reads a stamped manifest of proposed plans and optional whole-movement sections.
- `audit_time_scaling.py` — exact transposed contours heard at two different attack rates.

## Witnesses and pitch operations

- `audit_witness.py` — verifies one small, falsifiable claim against the score.
- `audit_cadence_witness.py` — checks a chord observation or an independently constructed cadence.
- `audit_pitch_rules.py` — the pure pitch operations; each preserves the source attack onsets.
- `audit_cadence.py` — voices one chord across the scored parts and carries its declared pedal.

## Cells and fitting

- `audit_cells.py` — generates small independent cells from a finite, named pitch vocabulary.
- `audit_cell_fit.py` — fits that cell vocabulary without reference to unrelated score notes.
- `audit_part_fit.py` — finds an exact non-overlapping partition of a part as far as the vocabulary permits.
- `audit_recurrent_figures.py` — bounded recurring material under exact pitch and onset transforms.
- `audit_derivation.py` — binds named source material and admits supported copies in dependency order.
- `audit_requirements.py` — inventories the observable requirements without trusting an inferred formal reading.

## Analysis operations (each proposes constructions, none judges)

- `analysis_plan.py` — proposes a fitted movement and separately attests its clock and attack partition.
- `analysis_metre.py` — the metre of each attested span on the movement's unchanged time axis.
- `analysis_melodic_paths.py`, `analysis_variable_runs.py`, `analysis_periodic_figures.py`,
  `analysis_transformed_reuse.py`, `analysis_ornament_shapes.py`, `analysis_open_fifths.py`,
  `analysis_arpeggio_resolutions.py` — single-line figures: conjunct lines and broken chords, scalar contours that change
  rate once, periodic figures, diatonic/contrary/rescaled reuse, neighbour returns, root-and-fifth figures,
  arpeggio resolutions.
- `analysis_verticals.py`, `analysis_grips.py`, `analysis_chord_rolls.py`, `analysis_chord_strands.py`,
  `analysis_voice_doubling.py`, `analysis_register_echoes.py` — simultaneities: chord tones and grips, staggered
  chords, strand entries, unison and octave doublings, register transfers.
- `analysis_articulations.py`, `analysis_connectors.py`, `analysis_inner_connections.py`,
  `analysis_harmonic_anchors.py`, `analysis_shared_anchors.py` — rearticulated pitches, one-note bridges, short
  unassigned connections, missing connecting tones, onsets shared by two verified shapes.
- `analysis_examples.py` — keeps one concrete selected construction for each reported operation.

## Verdicts and report

- `audit_verdicts.py` — exclusive movement verdicts, and evidence for missing metrical context.
- `audit_movement.py` — completes a bounded movement attempt, retaining independent relationship checks.
- `audit_report.py` — machine-readable results and a concise movement summary.
