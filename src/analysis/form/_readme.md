# analysis / form

The **whole-piece form digest**. The baroque corpus DBs hold complete pieces, so form and
development are already present in the data — this package measures them rather than
reconstructing them.

- `form_digest.py` — the digest driver over a slice.
- `form_windows.py` — the per-window helpers the digest is built from. Two markers were
  DELETED here (#0257, #0259): a cadence/arrest flag that was an absolute half-note
  threshold knowing nothing of the bar (55.56% of windows, a 25.4x spread driven by the
  metre alone) and a `~bX` return marker that reported a da capo in 21 of 77 preludes. What
  survives is measurement, not judgement.
- `break_windows.py`, `break_events.py`, `break_contract.py`, `break_grammar_report.py` — the
  prelude BREAK-GRAMMAR mine's pure core (`docs/Tier3_Design/prelude_break_plan.md` §5.2; the
  IO shell is `tools/research/mine_prelude_break.py`): the 4-bar window NUMBERS the digest only renders,
  the five form-event classifiers (swell, migration, loosening, seam, staircase) with their crest
  window, the two-voice contract bin, the per-bar busy share with its overdispersion test, and the
  hand-rolled YAML of `data/mined/<slice>/break_grammar.yaml`. A window's currency class is
  `common.currency`'s definition, shared with the Bach-finals vocabulary.
- `tier2_report.py` — what the CORPUS states about a movement's tonal and formal
  architecture: the key-area path, the cadence list, the section spans, the theme roles and
  the movement class, with `method` and `confidence` on EVERY value (#0258). It is where the
  two deleted markers' questions are now answered, and the reason deleting them left an
  answer rather than a silence.

## The algorithmic-fingerprints measurements (Step 0)

The campaign's Step 0 (`docs/Tier3_Design/algorithmic_fingerprints.md` S3) asks seven
questions of the corpus and these are its form half. Every one is a PURE core with the
tool's IO outside it, and every population and caveat is stated in the artefact it feeds.

- `journey_stations.py` — WHERE on its key journey a bar sits: `exposition` before the
  first departure, `far_point` in the area farthest round the circle of fifths (ties to the
  later, as `climax_placement` ties), `return` in the LAST home area, `middle` for the rest.
  Turns "the piles are at bar 18" into something a form engine can place an entry by. The
  home is the FIRST `tKeyArea` row's key, and the rows are stated at BAR granularity, so a
  one-bar opening area gives a one-bar exposition — the detector's resolution showing
  through, reported rather than smoothed.
- `beat_grid.py` — the shared floor under the censuses: the metre's own beat onsets
  (`theory.metre_beats`), the note a voice sounds at a time, how many notes it sounds there
  (an actuator can double-stop), and `as_fraction`, which REFUSES an offset that is not on
  the corpus's fine grid rather than snapping it (D008: a repair downstream of the fact is
  illegal).
- `sample_spread.py` — the `statistics.median_low` discipline as a function: a nearest-rank
  quantile and the p10/p50/p90 a per-piece distribution is reported at. On fifteen
  inventions a mean is a fiction and an interpolated quantile invents a value no piece has.
- `subject_span.py` — how long a subject is, by two instruments: the ONSET method (voice B's
  entry after voice A, read off the notes, with the four skip tests that keep an accompanied
  opening out of the population) and the ANSWER method (the corpus's own head-to-answer
  distance). They agree exactly on all six inventions the first can measure, which is why
  the second is trusted where it is silent.
- `subject_length_read.py` — how the mines READ that measurement back from
  `subject_length.yaml`: the onset series first, the answer series where it is silent, nothing
  where the stated answer overlaps the head. One statement for the three mines that need it
  (entry spacing, episode material, the entry floor; #0414 replaced two hand copies).
- `entry_population.py` — WHICH `tTheme` rows are entries. The `exact` flag is DERIVED from
  (role, confidence), not thresholded: `head`, `answer` and `ritornello` are exact by the
  corpus's own construction, and only `subject` discriminates at 0.85 against 0.5. Two rows
  at one offset in two actuators are ONE entry.
- `entry_spacing.py` — the gaps and their shape: `pile` / `link` / `stretch` relative to the
  movement's OWN subject (the only definition that survives a metre change), a fixed bin
  grid for reporting, and the maximal pile runs.
- `entry_spacing_report.py` — the hand-rolled YAML of that mine, with both confidence
  populations and the per-work envelope W1's five-seed test was held to until W1's layout settle
  retired it for the equal-gap ruler (`planner.development_ruler`), which reads the same file's
  ruled `gaps_bars` over each work's own subject.
- `episode_material.py` — what an episode is made of: which of head / tail / countersubject
  / free each voice quotes at an exact directed-interval match, whether the two voices
  mirror rhythmically, and whether one HOLDS while the other attacks (the release texture,
  with the bass's own step out of each held beat).
- `entry_seam_read.py` — how Bach's voices cross an ENTRY SEAM, the join where a corpus episode
  row ends and an entry row begins: each voice's move from its last note into the entry, classed
  by the entry-seam law's own classifier (`counterpoint.entry_seam_law.join_move`), and the pairs
  attacking together at the join judged for parallel perfects (the IO shell is
  `tools/research/mine_entry_seam.py`; fingerprints W1 S4.7c).
- `panel_layout.py` — where Bach puts a development's sequences against its HELD key areas
  (fingerprints W1's layout settle, LS1 facts 1-3; the IO shell is
  `tools/research/mine_panel_layout.py`). A held arrival is the onset of a `MODULATE_MIN_BARS`+ area
  in a new key, so a one-bar `tKeyArea` row is never one; the held areas partition the
  movement, and the interior ones are all but the first and the last. A floor-3 run starting
  in the opening home area is a TRANSITION (it ends on the bar before the first arrival or
  later), else UNDER_EXPOSITION (it starts before the last voice's first exact statement
  ends), else HOME_ONLY — and one no subject length can class is REFUSED, never guessed.

## Outputs

One digest text file and one Tier-2 report per movement, written into the run directory.
