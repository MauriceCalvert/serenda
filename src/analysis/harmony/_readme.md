# analysis / harmony

**Measurement over the Tier-2 harmonic grid** (`tHarmony`) — what a named chord's tones do
in the notes underneath it, as opposed to what the chord is called.

- `harmony_rungs.py` — per (chord span, chord tone): is the tone present, is it sounding at
  the span's first instant, does it ever sound against another tone of the same chord, how
  much of the span it holds, and how the line reaches it.
- `harmony_rung_report.py` — the rates a population of those readings yields, and the block
  that prints them. Apart from the reading because a reading and a measurement over readings
  are different subjects, and because the two DENOMINATORS have to be stated in one place:
  presence and verticality divide by every span, the shapes only by the decided ones.

**Vocabulary mining** (the pure core and its hand-rolled YAML report, kept apart because a
mining and its rendering are different subjects — never `yaml.dump`, S10.2):

- `cadence_mine.py` / `cadence_mine_report.py` — the INTERIOR-CADENCE vocabulary of a slice.
- `journey_mine.py` / `journey_mine_report.py` — the HARMONIC-JOURNEY vocabulary of a prelude.

## Why this is not read off `tNoteRole`

`interpret_nct.classify` returns `chord` for any note belonging to the identified chord, so
asking the role layer whether a chord's seventh is a chord tone asks the identifier to
confirm its own reading. Everything here is read off the NOTES, on the same duration axis
(`interpret_windows.window_profiles`) the identifier weighed when it named the chord, and
off the Tier-1 melodic decoration (`leap_or_step`, `contour`, `mel_doubt`) rather than a
re-derived interval.

## Who asks

Finding #0291 question 3 — whether the renderer should voice a planned seventh literally —
via `tools/mine_seventh_realisation.py`.
