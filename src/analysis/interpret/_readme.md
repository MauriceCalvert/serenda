# analysis / interpret

**Tier-2 interpretation** — where measurement becomes a reading. Every module here consumes
the Tier-1 decoration and writes a *dated snapshot* carrying its method and confidence, so a
later run can disagree with an earlier one without destroying it.

**Spine**

- `interpret_build.py` — the Tier-2 driver: detect key areas and write the spine.
- `keyarea.py`, `keyprofiles.py`, `keyarea_schema.py` — windowed key-area detection by
  Krumhansl-Schmuckler pitch-class-profile correlation.

**Harmony**

- `harmony.py`, `harmony_build.py`, `harmony_schema.py` — the chord-span and function grid
  over Tier-1 slices.
- `chords.py` — chord identification by pitch-class template matching.
- `nct.py`, `nct_build.py`, `nct_context.py`, `nct_suspension.py`, `nct_schema.py` —
  non-chord-tone role classification, including suspension detection from real sounding
  dissonance.

**Rhetoric and vocabulary**

- `cadence.py`, `cadence_scan.py`, `cadence_build.py`, `cadence_schema.py` — cadence
  classification from bass + soprano degree at a metric arrival, with a flicker-immune scan.
- `section.py` — the coarse rhetorical phase map: exordium / body / conclusion.
- `theme.py`, `theme_build.py`, `theme_schema.py` — thematic and imitation detection.
- `cells.py`, `cells_build.py`, `cells_schema.py` — mined interval cells with TF-IDF
  distinctiveness.

**Classification and the gate**

- `piececlass*.py` — form-type / idiom / texture classification from the Tier-1..T5 record.
- `certify.py`, `certify_build.py` — the HARD faithfulness gate over the whole T1..T6 stack.
  A reading that fails certify is not a reading.

## Outputs

Dated-snapshot parallel tables in the corpus DB — `tKeyArea`, `tHarmony`, `tNCT`, `tCadence`,
`tSection`, `tTheme`, `tCell`, `tPieceClass` — each row stamped with `method`, `confidence`
and `run_date`, plus the certify gate's pass/fail report.
