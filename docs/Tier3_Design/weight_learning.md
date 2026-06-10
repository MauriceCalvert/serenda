# Weight Learning via Corpus Evaluation

## Status

Design | Future work — depends on episode_solver.py being implemented
and tested.

---

## The Idea

The episode solver's cost function has ~40 float weights. Hand-tuning
them produces serviceable results; learning them from Bach produces
Bach-style results. The solver already does exactly what we need for
evaluation: given structural knots and a rhythm grid, fill in free
positions against an existing voice. We test it against Bach's actual
choices.

---

## The Swindle

Full Schenkerian analysis — identifying which notes in a finished
piece are structural — is an open research problem. We sidestep it.

**Observation:** strong-beat chord tones are structural 70-80% of the
time. That's not Schenkerian orthodoxy (it misses suspensions, catches
some passing tones), but it's correlated with the truth. CMA-ES
doesn't need perfect labels. It needs labels that point in the right
direction.

**Method:**

1. Take a Bach two-voice piece from `bach.db`.

2. Convert both voices from MIDI to diatonic degrees + pitch levels.
   Given the key (from the piece metadata), the scale, and the MIDI
   pitch, this is arithmetic — the reverse of `degrees_to_midi_with_octave`
   in `subject_writer.py`.

3. Classify each note position:
   - `is_strong_beat_onset(onset, metre)` AND `degree in chord_tones` → **knot**
   - everything else → **free**
   
   `chord_tones` from `chordify` (datalayer). Beat strength from
   `metre.is_strong_beat_onset`. Both exist.

4. Build the rhythm grid from Bach's actual onsets and durations. Build
   the `ExistingVoiceGrid` from the other voice's actual notes.

5. Pin the knots. Run `solve_episode_voice` with candidate weight
   vector W.

6. At every free position, compare the solver's chosen degree to
   Bach's actual degree. Measure divergence.

7. Sum divergence across all free positions, across all excerpts.
   That's the fitness.

The solver is doing exactly what it was designed to do — filling free
positions between structural knots, against an existing voice. We're
just asking: with these weights, do you make the same choices Bach
made?

---

## Divergence Metric

Two options, use both:

**Hard match:** percentage of free positions where the solver's degree
equals Bach's degree. Simple, interpretable. "With these weights, the
solver agrees with Bach on 72% of free-position choices."

**Soft distance:** sum of `abs(solver_pl - bach_pl)` across free
positions. Rewards being close even when not exact. A solver that
picks degree 3 when Bach wrote degree 2 (one step off) scores better
than one that picks degree 6 (four steps off).

CMA-ES minimises the soft distance. The hard match is the human-
readable report card.

---

## Corpus Selection

From `bach.db`, filter to:

- Two-voice keyboard works (inventions, sinfonias tracks with 2
  active voices, two-voice passages from suites).
- Clear key signature (no ambiguous modulations in the first pass).
- Minimum 8 bars (short pieces give too few free positions per
  excerpt).

The 15 two-part inventions (BWV 772-786) are the primary corpus.
They're exactly the genre Serenda targets. ~330 bars total, ~3000 notes,
probably ~1500 free positions after knot classification.

Secondary corpus: two-voice passages from the French and English
suites, partitas, and WTC preludes. Larger but noisier (more
modulation, more chromaticism).

---

## Infrastructure Required

### midi_to_diatonic (new, ~30 lines)

```python
def midi_to_diatonic(
    midi_pitch: int,
    root_pc: int,
    mode: str,
    reference_degree: int,
    reference_octave: int,
    reference_midi: int,
) -> tuple[int, int]:
    """Convert MIDI pitch to (degree, pitch_level).
    
    Returns (degree 1-7, pitch_level relative to reference).
    """
```

The inverse of `_diatonic_pos_to_midi` in `harmony.py`. Given the
scale (root_pc + mode), find which diatonic position produces this
MIDI pitch. The pitch level is the position offset from the reference.

### knot_classifier (new, ~20 lines)

```python
def classify_knots(
    degrees: tuple[int, ...],
    onsets: tuple[Fraction, ...],
    chord_tones_at: list[frozenset[int]],
    metre: tuple[int, int],
) -> tuple[bool, ...]:
    """Return True for knot positions, False for free."""
```

### corpus_loader (new, ~60 lines)

```python
def load_corpus_excerpts(
    db_path: Path,
    bwv_range: tuple[int, int] = (772, 786),
) -> list[CorpusExcerpt]:
    """Load two-voice Bach pieces, convert to diatonic representation."""
```

Uses `datalayer.Piece`, `datalayer.Note`, `chordify`. Returns a list
of frozen dataclasses with degrees, pitch_levels, onsets, durations,
chord_tones, metre, key for both voices.

### evaluate (new, ~40 lines)

```python
def evaluate(
    weights: list[float],
    corpus: list[CorpusExcerpt],
) -> float:
    """Run the solver on every excerpt with these weights.
    
    Returns total soft divergence (lower = more Bach-like).
    """
```

Constructs a `SolverConfig` from the weight vector, runs
`solve_episode_voice` for each excerpt's each voice (using the other
voice as `ExistingVoiceGrid`), sums `abs(solver_pl - bach_pl)` at
every free position.

### optimise (new, ~20 lines)

```python
def optimise(
    corpus: list[CorpusExcerpt],
    initial_weights: list[float] | None = None,
    sigma: float = 0.5,
    max_generations: int = 300,
    population_size: int = 20,
) -> SolverConfig:
    """Find weights that minimise divergence on the corpus."""
```

Wraps `cma.CMAEvolutionStrategy`. Each candidate evaluation is
independent → parallelise across 24 cores via `multiprocessing.Pool`.

---

## Computational Budget

- 15 inventions × 2 voices × ~100 free positions per voice = ~3000
  solver calls per candidate evaluation.
- Each solver call: 4-12 grid positions, beam=500, ~1ms.
- Per candidate: ~3 seconds.
- Per generation: 20 candidates × 3s = 60s (single-threaded) or
  ~3s (24-core parallel).
- 300 generations × 3s = ~15 minutes total on the Threadripper.

Well within patience limits.

---

## What You Get

A YAML file:

```yaml
# data/episode/solver_config_bach_invention.yaml
# Learned from BWV 772-786 via CMA-ES
# Divergence: 0.83 pl-steps/free-position (soft)
# Match rate: 68% (hard)
step_costs: [14.2, 0.0, 1.8, 5.3, ...]
contrary_bonus: -5.1
suspension_reward: -22.3
...
```

Different corpora produce different configs:

```
data/episode/
    solver_config.yaml                  # hand-tuned default
    solver_config_bach_invention.yaml   # learned from BWV 772-786
    solver_config_bach_fugue.yaml       # learned from WTC fugues
    solver_config_handel_suite.yaml     # learned from Handel suites
```

The episode planner picks the config from `brief.genre`. Same solver,
different numbers, different musical character.

---

## Validation

### Schenker41 (Kirlin 2014)

41 excerpts with expert Schenkerian analyses. Zenodo DOI
10.5281/zenodo.1417833. Use to check whether the crude knot
classifier (strong-beat chord tone) agrees with expert structural
annotations. Expected agreement: 70-80%. If lower, the knot
classifier needs refinement before weight learning is trustworthy.

### Ni-Hahn et al. 2024 (ISMIR)

140+ excerpts in JSON, mostly Bach/Pachelbel fugue subjects.
Graph-based Schenkerian representation. Contact:
stephen.hahn@duke.edu. Useful for validating the learned weights on
held-out data: do Bach-trained weights generalise to Pachelbel?

### Listening test

The real validation. Generate episodes with hand-tuned weights and
learned weights. Listen. If the learned weights sound more Bach-like,
the method works. If they sound worse, either the knot classifier
is too noisy or the cost function is missing terms Bach cares about.

---

## Risks

1. **Knot classifier noise.** If 30% of knots are wrong, the solver
   is being asked to reproduce Bach's choices under false premises.
   CMA-ES will find weights that cope with the noise, but they may
   not be musically meaningful. Mitigation: validate against
   Schenker41 first; refine classifier if agreement is below 65%.

2. **Overfitting to 15 pieces.** The inventions are stylistically
   narrow. Learned weights may not generalise to fugues or suites.
   Mitigation: hold out 3 inventions for validation; test on
   secondary corpus.

3. **Cost function missing terms.** If Bach's choices depend on
   features the cost function doesn't model (e.g. motivic identity,
   sequence position within a larger formal arc), no weight vector
   will reproduce them. Mitigation: the match rate tells you. If it
   plateaus at 50%, the cost function is incomplete. If it reaches
   75%+, the function captures most of what matters.

4. **Chromaticism.** Bach's inventions use chromatic passing tones
   (raised leading tones, secondary dominants). The solver operates
   in pure diatonic degrees. Chromatic notes will appear as "wrong"
   free positions that no weight vector can fix. Mitigation: filter
   chromatic notes out of the divergence metric (treat them as knots
   or skip them). This is a known limitation of the diatonic domain.

---

## Dependency Chain

```
episode_solver.py (implemented + tested)
    → midi_to_diatonic.py (new)
    → knot_classifier.py (new)
    → corpus_loader.py (new)
    → evaluate.py (new)
    → optimise.py (new, uses cma library)
```

Total new code: ~170 lines across 5 small modules.

External dependency: `pip install cma` (Nikolaus Hansen's reference
implementation, BSD licence, pure Python, no GPU needed).

---

## Document History

| Date | Change |
|---|---|
| 2026-03-27 | Initial design. |
