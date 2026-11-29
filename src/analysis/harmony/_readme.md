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
via `tools/research/mine_seventh_realisation.py`.

- `beat_verticals.py` — how often two voices sound a perfect octave ON THE BEAT, and by what
  motion they reach a second one a beat later (`held` / `oblique` / `similar` / `contrary`).
  W4's ceiling: the checker's parallel rule is note-to-note and contrary-exempt, so a
  beat-to-beat octave is invisible to it at every seat, and this is the rate Bach commits
  them at — the ceiling of the checker's `beat_octaves` warning, whose motion rule
  (`checker.piece_checker_beat_octaves.motion_name`) this census reads. An OPEN beat —
  either voice silent — is counted apart and never folded into a denominator; a share with
  no denominator is `None`, never `0.0`.
- `final_sonority.py` — a movement's LAST chord, read from EVERY pitch sounding across its
  latest onset (held notes included, deduplicated, lowest as the bass) rather than from
  per-voice lines. #0399's calibration of its proposed `final_sonority` checker rule refused
  159 of 285 barrable movements as double-stopped, and a final chord is exactly where a hand
  plays two notes at once — so the exclusion was correlated with the thing measured. Reading
  the pitches needs no voice model and restores them. `tools/research/mine_final_sonority.py`.
- `strong_beat_dissonance.py` — what two voices sound on a STRONG beat, and how Bach TREATS a
  dissonance there: suspension, appoggiatura, accented passing, or unjustified — the three
  shapes `checker.piece_checker_dissonance._justified_index` names, asked of Bach instead of
  of our output, and taken from the better-justified of the two voices. For #0511: the stretto
  certifier REJECTS an offset outright for any strong-beat dissonance, and a suspension is one
  by definition. An OPEN beat is counted apart; a share with no denominator is `None`.
  `tools/research/mine_strong_beat_dissonance.py`.
- `held_dissonance.py` — a dissonance HELD into a strong beat (one voice attacked before it):
  is it still sounding at the NEXT strong beat, and what does a suspension's falling step land
  on, and when? For W7: the checker's suspension branch and the solver law that mirrors it had
  no bound on either. Bach, two-voice inventions and duetti: 0 of 111 held dissonances reach the
  next accent, all 53 suspensions resolve before it, 6 of 53 onto another dissonance.
  `tools/research/mine_held_dissonance.py`.
- `weak_beat_leaps.py` — a WEAK-beat attack of one voice against a note the other HOLDS,
  dissonant: a step shape (passing, neighbour, appoggiatura, escape) or leapt into AND out of?
  For W7: the stretto certifier costs all of them as passing. Bach leaps in and out of 4.6% of
  the inventions' readable cases and 13.3% of the duetti's, so it is not a rule.
  `tools/research/mine_weak_beat_leaps.py`.
- `cadence_hygiene.py` — the four artefacts of the `degree-arrival` detector, removed
  SEPARATELY and COUNTED: duplicate rows, rows a bar apart (BWV 846 states one at every half
  bar), a row sitting on a detected entry, and a row inside a detected sequence. The cleaned
  series is reported beside the raw one, never instead of it, so a reader who disagrees with
  a pass can add its count back.
- `stretto_alignment.py` — the stretto certifier's FOLLOWER-ONSET gate restated over bare
  `(onset, end)` spans, so Bach's own lines and a swept subject are judged by one rule and a
  probe can count WHICH clause refuses. The three refusals are named and distinct — `straddle`
  (a follower note still sounding at the leader's next attack, i.e. syncopation), the half-span
  bound, and the relaxed `tail` clause (W7, operator ruling 2026-09-21) — because collapsing
  them to one bit is what hid that the tail refused 97% of the two-bar frame's delays.
  `tools/research/mine_stretto_alignment.py`, `tools/research/probe_stretto_gate.py`.
- `journey_approach.py` — how Bach APPROACHES a key-area arrival (harmonic_journey_spine.md
  S6.4, S9): whether the chord just before the new area's first chord is the incoming key's
  dominant root, and whether it is an APPLIED dominant (a pitch class foreign to the outgoing
  key's natural scale). Pure: a tool reads the rows, this counts them.
