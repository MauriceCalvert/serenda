# The full prelude — from figuration spine to a prelude Bach would own

*Design note, opened 2026-06-22. Status: PROPOSAL / staged build in
progress. Follows [prelude_probe.md](prelude_probe.md) (the figuration
model and the through-composed harmonic engine, PD-5) and
[genre_pluralism.md](genre_pluralism.md).*

---

## 1. Where we are and the verdict

The figuration model now has a real harmonic journey (the descending
circle of fifths, `progression_planner`). But the operator's ear, twice:
*"a series of arpeggios… still just runs of arpeggios, not a prelude"*,
and *"I want a full prelude that Bach would be proud of, all the bells and
whistles — and rhythm, not just semibreves and quavers."*

The harmony moves; the **realisation** does not deserve it. Grounded in
the rendered notes (seed 42):

- The figure spells each chord as a **root-position triad arpeggio**, the
  identical shape (3rd-5th-octave-5th) every bar.
- The **bass leaps with the root** (C3→F3→B2→E3): no bass *line*.
- **No melody emerges**: the figure's top note is always "the octave
  above the root", so the top leaps C5→F5→B4→E5 — it tracks the harmony
  instead of singing over it.
- **Two rhythmic values in the whole piece**: a semibreve bass under a
  quaver figure. No rhythmic life.

That is the definition of "runs of arpeggios": each chord spelled out in
turn. A prelude (BWV 846 is the type) is the *same* idea —  a figure over
a progression — but the figure projects a **voice-led, multi-voice,
rhythmically alive texture**: a singing top line, a stepwise bass, inner
voices that connect, and rhythm that breathes.

## 2. What the goal requires that figure-over-bass does not address

- **Voice-leading, not chord-spelling.** The figure must trace a *voiced*
  chord — inversions chosen so the bass steps and common tones are held —
  not re-root one fixed arpeggio. (The held-bass parallel-safety of the
  probe is bought by having no bass line at all; a real bass line must
  earn its parallel-cleanliness through voice-leading.)
- **An emergent melody.** A coherent top line (stepwise / shaped) must
  rise out of the figure across bars — the thread the ear follows.
- **Rhythm.** Mixed note values, a recurring rhythmic motif, a bass with
  its own motion (walking / pedal / broken), harmonic-rhythm variety —
  not a uniform moto-perpetuo of one value.
- **An arc, not a loop of bars.** Establish → sequence → intensify → a
  dominant pedal under quickening figuration → a cadential flourish that
  breaks the pattern → a final sonority. The prelude must *go somewhere*
  texturally, not just harmonically.
- **Harmonic colour.** Applied/secondary dominants tonicising the steps of
  the sequence (the chromatic richness of a real prelude), wider
  modulation, the occasional borrowed chord.
- **Determinism (A005)** throughout: every choice made in the planner or a
  pure function of the plan; no RNG in realisation.

## 3. Reusable machinery (search-before-writing, A007)

- **Diminution vocabulary** — `data/figuration/diminutions/*.yaml`,
  `bass_diminutions.yaml`, loaded by `episode/figure_select.py` (`Figure`:
  relative degrees + **durations**, density class, cadential/minor safety).
  The rhythmic figural vocabulary already exists.
- **Chord-tone realisation** — `subject_generator/harmony.py`
  (`least_faulty_chord_tones`, `realise_statement_voices`,
  `_consonant_with_voices`), `figure_select._snap_to_chord_tone`.
- **Voice-leading / parallel-cleanliness** — the episode solver
  (`episode_solver.solve_episode_voice`, `chord_tone_cost`,
  `voice_crossing_cost`) and the checker's D013 applicator.
- **Chromatic spelling** — `harmonic_planner.spell_lines` (leading tones,
  secondary dominants) used already.

## 4. Staged build — one audition-able step at a time (genre_phases law)

Each stage lands, renders, and goes under the operator's ear before the
next. Order set by the operator's stated priorities (rhythm + voice-leading
first).

- **S1 — the texture breathes: rhythm + an emergent melodic top.** Give the
  figure mixed note values and a recurring rhythmic motif; shape its top
  into a stepwise emergent melody (choose each bar's peak as the chord tone
  nearest the previous peak). Give the bass rhythm. Parallel-safe first cut
  (bass pitch still anchored per bar; the melody and rhythm do the work).
- **S2 — the bass becomes a line.** Inversions chosen so the bass steps
  (the alternating root/first-inversion sequence bass); inner-voice
  common-tone retention; parallel-clean by construction, verified by the
  checker.
- **S3 — the arc.** Section the piece: opening statement, sequential body,
  a **dominant pedal** under quickening figuration, a **cadenza/flourish**
  that breaks the figure before the final cadence, a final sustained chord.
  Figuration density and harmonic rhythm vary (arc-driven). Both voices'
  rhythms are COMPUTED per bar from a musical budget and realised through the
  subject generator's partition engine (the shared `rhythm_enum`, A002), NOT
  selected from a table of bar patterns: the soprano figure's note count rises
  with the arc; the bass takes the inverse band plus the bar's harmonic
  tension and is chosen as the soprano's rhythmic complement (#0073).
- **S4 — colour & polish.** Applied/secondary dominants through the
  sequence; cadential ornaments (trill/mordent); tierce de Picardie / a
  weighted final sonority.

## 5. Acceptance

By ear, per the cycle's discipline ([operator-cannot-read-music]): each
stage closes only on an operator audition verdict, not a green checker.
The checker stays clean (0 hard faults) throughout — a prelude that breaks
voice-leading rules is not the goal; a prelude that sounds composed is.
