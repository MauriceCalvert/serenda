# Global Architecture — Plan-Level Evaluation and Revision

*Consolidated from global_planner.md, global_research.md, global_techniques.md*
*Last updated: 2026-03-12*

---

## 1. Problem Statement

The pipeline commits decisions in sequence: arc, key, entries, episodes,
cadences. Each stage is locally correct by construction. The `FormalPlan` that
results is structurally valid. But structural validity is not musical coherence
-- a plan can have zero faults and still describe a piece with no climax, flat
energy, unrelated seams, and a shape that does not rise and fall.

This is the canonical failure of early algorithmic composition systems. Mozer's
CONCERT (1991), trained on Bach, produced "surprisingly pleasant" output that
lacked global structure. The problem has a 30-year history and is not fully
solved.

BigPicture.md Gaps C, D, F, and I all reduce to the same root: there is no
agent that reads the completed plan and asks whether it describes good music.

---

## 2. Architectural Decision: Evaluate-Then-Commit

Two options were considered:

**A. Evaluate-then-commit.** Generate a full `FormalPlan`, pass it to a global
evaluator, revise targeted sections if faults are found, retry bounded times.

**B. Generate-with-lookahead.** Each planner stage considers global consequences
before committing. Constraint propagation.

Option B requires every stage-planner to know about global criteria -- coupling
that is expensive to maintain and hard to test. It also conflicts with D002
(constraints propagate upward, not sideways). Option A respects the existing
module boundaries: the individual planners are untouched; the global evaluator
is a new agent above them.

**Decision: evaluate-then-commit.**

The coordinator sits above the pipeline. It calls the existing planners in order
to produce a `FormalPlan`, passes it to `global_evaluator.evaluate_plan`, and if
faults are returned, calls `plan_adjuster.revise` to produce a `PlanRevision`,
applies the revision (replanning only the affected sections), and repeats.
Maximum `MAX_GLOBAL_REVISIONS = 3` iterations. After 3 failures, the coordinator
issues an L021 warning and renders the best plan found.

Consistent with: D015 (never abort on a musical fault), A005 (RNG in planner),
L021 (warn when something impossible is requested).

---

## 3. Research Foundation

### 3.1 Hierarchical plan-then-generate

Now the dominant approach in the literature. Sub-task decomposition studies
demonstrate the viability of top-down hierarchical plan-then-generate frameworks.
The most elaborate current example is cascaded diffusion (Wang et al., 2024),
which defines a hierarchical music language where each level focuses on the
semantics and context dependency at a certain music scope.

Brava already has this separation -- `FormalPlan` above the renderers. What is
missing is evaluation of the plan before rendering commits.

### 3.2 Schenkerian analysis

Schenker provides the conceptual framework underlying hierarchical thinking about
tonal music. The three levels -- background (I-V-I skeleton), middleground (form
and harmonic regions), foreground (actual notes) -- map loosely to brava's layers.

One caution: Schenkerian theory has no ready place for the arch-form climax model.
It favours departure-and-return under a monotonically descending fundamental line.
Brava's climax-then-release arc is rhetorical/dramatic, closer to narrative arc
theory than to voice-leading hierarchy. This is not a fault -- baroque rhetoric
does use arch shapes -- but the arc cannot be validated against Schenkerian theory.

### 3.3 Tension models

**Lerdahl & Krumhansl (2007)** -- the foundational formal model. Tension computed
from: (1) hierarchical distance in tonal pitch space, (2) surface dissonance,
(3) distance from the global key centre. Tension depends on hierarchical context
of the chord within the whole piece, not just local interval or chord quality.

**Farbood (2012)** -- the empirical counterpart. Parameters: harmony, pitch
height, melodic expectation, dynamics, onset frequency, tempo, meter, rhythmic
regularity, syncopation. Critical finding: listeners perceive the *trend* over a
moving perceptual window, not the instantaneous value. Harmonic tension integrates
over ~10-12 second windows (~3 bars at 60 bpm in 4/4). Pitch height and onset
frequency operate on ~3-second windows.

Brava's `arc_planner` generates a piecewise linear tension curve that does not
model harmonic distance, onset density, or the perceptual window effect. The
curve describes intended tension, not perceived tension. The two are correlated
but not identical (Gap C in concrete form).

### 3.4 MorpheuS (Herremans & Chew, 2017)

The most directly relevant system. Fits music to a prescribed tension profile
using three measures from Chew's Spiral Array: cloud diameter, cloud momentum,
tensile strain. Optimisation via variable neighbourhood search.

**Known failure mode:** "Awkward harmonic moments when returning to the beginning
of a repeated section." This is exactly Gap F -- section seams. MorpheuS solved
within-section tension but not between-section transitions.

### 3.5 Constraint programming

Anders & Miranda (2011) and subsequent work address note-level and phrase-level
voice-leading constraints via backtracking. These systems do not address global
shape, tension arcs, or section-level proportion. Constraint programming is
appropriate for brava's renderers; it is not applicable to the global planner.

### 3.6 What the research does not offer

No published system directly addresses brava's specific problem: evaluating a
symbolic section-level plan (entries, episodes, cadences with keys and treatments)
against global criteria (tension shape, registral arc, seam coherence) before
committing to rendering.

---

## 4. Global Criteria

These concern shape, proportion, and coherence across the whole plan. Each maps
to one or more of Gaps C, D, F, I.

### G1 -- Climax treatment coherence (Gap D)

The section containing `arc.climax_bar` must use a treatment distinguishable from
the default. If any non-plain treatment exists in the plan, the climax section
must not be plain.

A climax that sounds identical to any other entry is not a climax. Farbood's
trend salience finding confirms that treatment changes (onset density, harmonic
rhythm, register) drive perceived tension; a structural climax with no surface
correlate will not be perceived as one.

Measurable from plan: yes. Severity: HARD.

### G2 -- Tension-treatment monotonicity (Gap I)

For each entry, compute `mean_tension = mean(arc.tension_curve[bar - 1] for bar
in entry's bars)`. Order entries by mean tension descending. No `plain` entry may
have higher mean tension than any stretto entry. Soft fault if one entry
violated; hard fault if two or more.

The treatment sequence is the main mechanism for realising the tension arc at
foreground level. If treatments ignore the arc, the arc is decorative.

Measurable from plan: yes (with arc). Severity: SOFT/HARD.

### G3 -- Registral apex proximity (Gaps D, I)

The planned register upper bound for voice 0 in the climax entry must be at or
above `arc.register_apex_upper`. If no entry's planned register reaches the apex,
hard fault.

Pitch height is one of Farbood's six primary tension parameters, operating on a
3-second window. Register apex is the most direct planning-level handle on this.

Note: the evaluator checks planned bounds, not rendered pitches. This is a
planning-level proxy, not a rendering guarantee.

Measurable from plan: yes (proxy). Severity: HARD.

### G4 -- Harmonic rhythm acceleration (Gap D)

At least as many cadences in the second half of the piece as in the first. If the
piece has only one cadence (the final), passes vacuously.

Lerdahl's prolongational hierarchy assigns structural weight based on where
arrivals fall. Early arrivals are subordinate; late arrivals are structural.
Front-loading cadences exhausts arrival points early and leaves the close abrupt.

Measurable from plan: yes. Severity: SOFT.

### G5 -- No cadential release at the climax (Gap D)

No cadence may land on `arc.climax_bar` or within 1 bar before it. A cadence is
a release; a release at the climax inverts the shape.

Farbood's perceptual window finding (10-12 seconds for harmonic tension)
strengthens this beyond the structural argument: a brief cadence immediately
before high-tension material may not even register as a release. But the
structural placement is wrong regardless.

Measurable from plan: yes. Severity: HARD.

### G6 -- Section seam key coherence (Gap F)

At every boundary between consecutive sections, the key at the end of section N
and the key at the start of section N+1 must be related: identical, dominant,
subdominant, or relative major/minor. An unrelated key at a seam is a hard fault.

MorpheuS's documented failure was precisely this. The evaluator must check every
seam, not only returns.

The key-relatedness function must be defined as named data (A003), not embedded
logic. It must list acceptable relationships explicitly.

Measurable from plan: yes. Severity: HARD.

### G7 -- Final rhetorical weight (Gap D)

The last section before the closing cadence must be an entry, not an episode. An
episode immediately before the final cadence omits the culminating statement.

Baroque rhetoric requires a final subject statement to confirm the home key and
complete the argument. This is domain-specific convention, not addressed in the
general algorithmic composition literature.

Measurable from plan: yes. Severity: HARD.

### G8 -- Proportional close (Gap D)

The closing cadence span must be at most 20% of `total_bars`. A cadence section
occupying more than a fifth of the piece dominates the close unnaturally.

The 20% threshold is a proxy derived from period practice (typically 2-4 bars in
a 20-bar invention). Bob's ear is the real test.

Measurable from plan: yes. Severity: SOFT.

### Summary table

| ID | Criterion | Measurable | Severity | Gap |
|----|-----------|-----------|----------|-----|
| G1 | Climax treatment | Yes | HARD | D |
| G2 | Tension-treatment monotonicity | Yes (with arc) | SOFT/HARD | I |
| G3 | Registral apex proximity | Yes (proxy) | HARD | D, I |
| G4 | Harmonic rhythm acceleration | Yes | SOFT | D |
| G5 | No cadence at climax | Yes | HARD | D |
| G6 | Seam key coherence | Yes | HARD | F |
| G7 | Final rhetorical weight | Yes | HARD | D |
| G8 | Proportional close | Yes | SOFT | D |

---

## 5. Domain Addition

```
GlobalFault (frozen dataclass)
  criterion: str           # G1-G8
  severity: str            # "HARD" | "SOFT"
  bars: tuple[int, int]    # (start_bar, end_bar) implicated, inclusive
  message: str             # human-readable description
  suggestion: str          # what to change (for the adjuster)
```

---

## 6. Module Design

**`src/global_evaluator.py`**
Single public function:
`evaluate_plan(plan: FormalPlan, arc: DramaturgicArc) -> list[GlobalFault]`
Implements G1-G8. Returns empty list if globally coherent. Does not modify
the plan.

**`src/plan_adjuster.py`**
Single public function:
`revise(plan: FormalPlan, faults: list[GlobalFault]) -> PlanRevision`
Returns a `PlanRevision` specifying which sections to replan and what parameters
to change.

`PlanRevision` (frozen dataclass):
```
sections_to_replan: tuple[str, ...]    # e.g. ("entries", "cadences")
parameter_overrides: dict[str, Any]    # e.g. {"climax_bar": 14}
```

**`src/formal_planner.py`** (coordinator, replaces any ad-hoc pipeline call)
Runs the generate-evaluate-adjust loop. Calls the existing planners in order.
After each full plan is generated, calls `global_evaluator.evaluate_plan`. If
HARD faults remain after `MAX_GLOBAL_REVISIONS` retries, issues L021 warning and
returns the last plan.

---

## 7. Revision Strategies per Fault

| Fault | What the adjuster changes |
|-------|--------------------------|
| G1 -- climax treatment plain | Change `EntrySpec.treatment` for the climax entry to the highest-ranked available treatment |
| G2 -- monotonicity violated | Swap treatments between the offending pair of entries |
| G3 -- apex not reached | Widen register upper bound on the climax entry; replan entry register only |
| G4 -- front-loaded cadences | Replan episode lengths in the first half to push first cadence later |
| G5 -- cadence at climax | Shift the offending cadence `start_bar` forward by 1; replan that cadence only |
| G6 -- seam key mismatch | Adjust the `to_key` of the preceding episode to an intermediate key; replan that episode only |
| G7 -- episode before final cadence | Replan the final episode as an entry with plain treatment |
| G8 -- cadence too long | Replan the final cadence with the minimum valid span |

Each revision replans the minimum number of sections. The rest of the plan is
unchanged.

---

## 8. Items Not Addressable at Plan Level

The following gaps are real but require rendered output or are self-correcting.

**Perception-computation gap (Gap C):** Whether rendered tension at bar N matches
`arc.tension_curve[N]` can only be checked after rendering, using a Lerdahl/Farbood
tension model. Out of scope for the plan-level evaluator.

**Seam register and melodic approach (Gap F, partial):** Whether the last note of
an episode and the first note of the next entry form a good melodic approach is a
note-level question requiring rendered notes. G6 (key coherence) is the coarsest
available planning-level handle.

**Onset density at climax (Farbood parameter):** Planned treatment implies expected
onset density, but actual density depends on rendering.

**Compounding decisions (Gap I, residual):** G1-G8 catch the most common failures.
They do not guarantee all accumulated local decisions produce global coherence. A
post-render tension analysis would catch more but is a later concern.

---

## 9. Open Questions

**Q1 -- Key-relatedness definition.**
Criterion G6 requires a function that determines whether two key strings are
musically related. Must be a named function in `key_planner.py` or `music_math.py`,
not embedded logic. The definition -- same, dominant, subdominant, or relative
major/minor -- must be encoded as data (A003), not as if-chains (A001).

**Q2 -- Register measurability scope.**
Criterion G3 checks planned register bounds, not rendered pitches. The evaluator
cannot know whether the renderer will actually reach the apex. Accepted as a
planning-level proxy.

**Q3 -- Treatment ranking data source.**
Criteria G1 and G2 require an ordered ranking of treatment types. Must come from
YAML (A003) -- `data/rhetoric/treatment_ranking.yaml` or an extension of an
existing rhetoric file. The evaluator must not hardcode which treatments outrank
`plain`.

Suggested ranking (highest to lowest intensity, provisional):
1. stretto
2. inversion_stretto
3. inversion
4. augmentation
5. diminution
6. plain

---

## 10. Key References

- Lerdahl, F. & Krumhansl, C.L. (2007). Modeling Tonal Tension. *Music Perception* 24(4), 329-366.
- Lerdahl, F. (2001). *Tonal Pitch Space*. Oxford University Press.
- Lerdahl, F. & Jackendoff, R. (1983). *A Generative Theory of Tonal Music*. MIT Press.
- Farbood, M.M. (2012). A Parametric, Temporal Model of Musical Tension. *Music Perception* 29(4), 387-428.
- Herremans, D. & Chew, E. (2017). MorpheuS: Generating structured music with constrained patterns and tension. *IEEE Transactions on Affective Computing*.
- Anders, T. & Miranda, E.R. (2011). Constraint Programming Systems for Modeling Music Theories and Composition. *ACM Computing Surveys*.
- Mozer, M.C. (1991). Neural network music composition and the induction of multiscale temporal structure. In *Verteilte Kunstliche Intelligenz*.
- Wang, Z. et al. (2024). Whole-Song Hierarchical Generation of Symbolic Music Using Cascaded Diffusion Models. *ICLR 2024*.
