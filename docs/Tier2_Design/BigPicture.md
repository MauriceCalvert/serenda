
# Big Picture

*Last updated: 2026-03-12*

---

## What the design validation actually tests

Every validation technique in `design_validations.md` answers one question:
*is the system internally consistent?* None answers the different question:
*does this system produce baroque music?* Rule satisfaction is a necessary
condition; it is not sufficient.

---

## Gaps that are accepted or self-correcting

**Gap A — Evaluation mechanism.** Bob cannot hear. The human composer
(Maurice) can listen, judge, and articulate why something sounds wrong.
Aesthetics are therefore at least partially addressed: Bob catches
blatant structural faults; the human ear catches everything else for
pieces actually generated during development.

**Gaps B, E, G, H — Output space, run-to-run variety, affect
realisation, subject-system fit.** These are real unknowns, but they
are self-correcting by use. When N consecutive generated pieces all
please the human ear, the model is demonstrably working in an
adequate region of the output space. No upfront engineering action
is warranted; these gaps close through iteration.

---

## The real gap: no global planner

Gaps C, D, F, and I all point to the same root cause: the system
plans and validates locally, but musical quality is partly global.

**Gap C — Perception-computation gap.** The system's model is
computational (degrees, fractions, tension values). Musical quality
is perceptual (tension, energy, repose, memorability). The assumption
that local rule-following produces the intended global perceptual result
is a hypothesis, not a guarantee.

**Gap D — Local validation, global quality.** Every check applies to
notes, bars, or sections. No check asks whether the piece as a whole
feels like a journey — whether the opening and close are in balance,
whether the climax actually sounds climactic.

**Gap F — Unspecified seams.** Each section is validated internally.
The transition between sections is not. The registral relationship,
harmonic preparation, and melodic approach at every section boundary
are unspecified. A system that validates sections but not transitions
will produce music that sounds stitched together.

**Gap I — Compounding local decisions.** Every planning decision is
locally reasonable. But locally reasonable decisions compound:
tension at bar 9 drives treatment, which constrains register, which
constrains episode fragments, which constrains cadence approach. By
bar 22, the accumulated effect may be globally incoherent. There is
no global optimiser, no backtracking, and no detection mechanism.

### Consequence

The current architecture is a pipeline: plan sections sequentially,
render each, assemble. A pipeline cannot correct a bad global shape
because each stage has committed before the next begins. A global
planner must exist above the pipeline — able to evaluate the whole
before committing to any part, and to adjust or reject plans that
are locally valid but globally wrong.

What form the global planner should take is an open design question.
It has not yet been designed.

---

## Full gap inventory

**Gap A — No valid evaluation mechanism**

Bob reads score data and cannot hear. The conductor.md acknowledges this but
offers no mitigation. More deeply: even if Bob could hear, a language model's
aesthetic model is derived from text about music, not from music itself. Bob's
evaluation is not a proxy for a trained human ear — it is a proxy for what
music critics write about music. Those are different things. *Mitigated: the
human composer can listen, judge, and articulate why something sounds wrong.*

**Gap B — The output space is unknown**

The system has been run on 3 subjects, 1 metre, 1 genre, 2 voices, 1 affect.
The actual output space is the cross-product of all YAML parameters, all
subjects, all affects, all genres, all voice counts, all piece lengths, all
scorings. That space has never been sampled. There may be large degenerate
regions that are entirely invisible. *Accepted: self-correcting by use.*

**Gap C — The perception-computation gap has no bridge**

The system's model is computational: degrees, fractions, intervals, tension
values. Musical quality is perceptual: tension, energy, repose, memorability.
There is no validated mapping between the two. The assumption that rule-following
in the computational model produces the intended global perceptual result is a
hypothesis, not a guarantee. *Addressed by the global planner.*

**Gap D — All validation is local; music quality is partly global**

Every check in the system — voice-leading rules, budget closure, consonance
checks — is local: it applies to notes, bars, sections. The quality of a piece
is partly global: whether the opening and close are in balance, whether the
climax actually sounds like a climax, whether the piece feels like a journey
rather than a sequence of episodes. No local check can guarantee global
coherence. No global check exists. *Addressed by the global planner.*

**Gap E — Variety across runs is completely unaddressed**

The design validation addresses variety within a piece (treatment types,
register arcs). It does not address variety across runs. The tension curve is
a deterministic mathematical formula. Given the same subject and genre, does
the system produce pieces that sound different from each other? Nobody knows.
*Accepted: self-correcting by use.*

**Gap F — Seams between sections are unspecified**

Each section (entry, episode, cadence) has been validated internally. The
transition from one section to the next has not. The last note of an episode
and the first note of an entry — their registral relationship, harmonic
preparation, melodic approach — are unspecified. A system that validates
sections but not transitions will produce music that sounds stitched together.
*Addressed by the global planner.*

**Gap G — Affect and genre realisation are unverified**

The system accepts affect and genre parameters. Is a piece generated with
Freudigkeit perceptibly joyful? Is a piece marked as a fugue structurally
distinct from one marked as an invention beyond the number of entries? These
parameterisations are accepted but their perceptual effect has never been
tested. They may be labels rather than forces. *Accepted: self-correcting by use.*

**Gap H — Subject-system fit is assumed, not validated**

The system's quality is bounded above by the subject's contrapuntal potential.
Three subjects have been tested for structural correctness. Their suitability —
whether they are memorable, singable, harmonically rich, and contrapuntally
flexible — has been assumed. What happens with an unusual subject is unknown.
*Accepted: self-correcting by use.*

**Gap I — Locally correct decisions compound**

Every planning decision is locally reasonable. But locally reasonable decisions
compound: a tension value at bar 9 drives a treatment choice; that choice
constrains the voice assignment; that constrains the register; that constrains
the episode fragment; that constrains the cadence approach. By bar 22, the
accumulated effect of individually defensible decisions may be globally
incoherent. There is no global optimiser, no backtracking, and no detection
mechanism. *Addressed by the global planner.*