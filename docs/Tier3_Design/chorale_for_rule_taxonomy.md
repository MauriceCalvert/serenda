# CHORAL's Rule Taxonomy (Ebcioğlu): Ideas to Lift

**Status:** RETIRED 2026-06-28 — the chorale genre / chordal texture was
excised (branch `s/excise-3voice`). Kept as a historical design note. Sibling
to `strasheela.md`. Records the
one durable architectural idea from CHORAL — a *typed* rule taxonomy — and
how it maps onto Sérenda's already-implicit hard/soft/generator split.
This is a hygiene-and-organisation lever (like the applicator), not a
music lever; it does not by itself change a note.

**Source:** Kemal Ebcioğlu, *An Expert System for Harmonizing Four-Part
Chorales* (Computer Music Journal, 1988; PhD thesis, 1986). CHORAL
harmonises Bach chorales from ~350 rules written in **BSL** (Backtracking
Specification Language), using generate-and-test with dependency-directed
(intelligent) backtracking.

---

## 1. The idea worth lifting: rules have *roles*, declared

CHORAL's 350 rules are not a flat pile. Each rule is **typed by the job it
does** in the search:

| CHORAL role | What it does | Effect on candidates |
|---|---|---|
| **Production rule (P)** | proposes candidate values for the next decision | *generates* the move set |
| **Constraint rule (C)** | absolute prohibition | *prunes* — a violator is never legal |
| **Heuristic rule (H)** | soft stylistic preference, weighted | *ranks* survivors — never prunes |

The engine treats each role uniformly: P-rules enumerate, C-rules filter,
H-rules score. A new rule's author must declare which role it plays. That
declaration is the architecture — it makes a 350-rule corpus auditable,
because every rule states whether it is inviolable (C), advisory (H), or
generative (P).

CHORAL also reasoned over **multiple simultaneous viewpoints** of the same
passage (chord skeleton, the filled-in four parts, a Schenkerian
background, the melodic strings), each carrying its own rules kept
mutually consistent. That validates a layered representation — see §4.

## 2. Sérenda already has this split — implicitly, un-named

The three roles exist in the codebase but are not a first-class, declared
taxonomy:

| CHORAL role | Sérenda counterpart today |
|---|---|
| **P** (production) | the **generators** — they propose candidate degrees/pitches. Hard-coded, not data. |
| **C** (constraint) | **hard constraints / guards** — consonance gates, parallel-perfect forbidden assignments; `data/rules/hard_constraints.yaml`. Aligns with **D010** (guards detect, generators prevent). |
| **H** (heuristic) | **`ObjectiveWeights` / `objective_terms`**; `data/rules/soft_constraints.yaml`. |

So the C/H split is already half-realised *as YAML* (the two rule files),
and the P role lives in code. CHORAL's lesson is to **finish the job**:
make the role an explicit field so the loader, not the reader's memory,
knows whether a rule prunes, ranks, or generates.

## 3. Integration plan (when unblocked)

This is an **A003 (rules are data) + A007 (DRY)** organisational refactor,
the same family as the Strasheela applicator — and best sequenced *with*
it, since both touch the rule/loader layer.

1. **Add a `role` field** `{production | constraint | heuristic}` to the
   rule YAML schema (Tier 1 `grammar.md` is the home for the schema
   change — update it in the same commit; doc drift is a defect).
2. **Unify the loader** so `role` dispatches behaviour: `constraint` →
   emit a hard CP-SAT constraint; `heuristic` → emit an objective term
   with its weight; `production` → (later) drive candidate enumeration.
   Today `hard_constraints.yaml` and `soft_constraints.yaml` are
   *documented but not loaded by the solver* (per the Strasheela recon) —
   closing that gap is the concrete deliverable, and it finally makes
   A003 real rather than aspirational.
3. **P-rules as data is the stretch goal, not the first cut.** Lifting
   generation choices out of code into typed production rules is the
   expensive, risky part. Defer it; the cheap, high-value win is the C/H
   `role` tagging + a loader that actually consumes the YAML.

**Acceptance bar:** bit-for-bit-equivalent checker/solver output on
Full/{13,42,3331} — like the applicator, this is a pure reorganisation
and must change no music. If it changes a note, the migration was wrong.

## 4. Why the multi-viewpoint idea matters too

CHORAL keeping a chord-skeleton view and a note-level view mutually
consistent is the 1980s ancestor of Sérenda's **declare-then-fill** and
**three-level planning hierarchy** (skeleton concept → realisation). It is
not something to build — it is *external corroboration* that the planner/
realiser layering (Tier 2 `planner_architecture.md`) is the right shape.
Cite it there if that architecture is ever defended in writing.

## 5. What NOT to lift

- **BSL** the language, and the 1980s LISP engine. We have YAML + Python.
- **Dependency-directed backtracking.** CHORAL hand-rolled intelligent
  backtracking because it had no modern solver. **CP-SAT's CDCL gives us
  this for free** — exactly the same verdict as Strasheela's distribution
  layer. Do not reimplement search control.

## 6. Relationship to the other notes

- **`strasheela.md`:** the applicator (how a rule is *applied across a
  context*) and this taxonomy (what *role* a rule plays) are orthogonal
  and complementary — together they make the rule corpus both DRY in
  application and typed in intent. Sequence them together.
- **`Pachet_Roy_Markov_Constraints.md` (feasible — corpus found):** a
  learned Markov model is just a large set of **H-rules** (weighted
  preferences), and a role-tagged loader is the natural socket it plugs
  into. With `D:\projects\Barok\barok\db\bach.db` identified as a usable
  corpus (1,883 pieces, key already inferred), the learned-H-rule path is
  back on the table — build the taxonomy first and the learned objective
  terms have a clean home alongside the hand-authored ones.

## 7. One-line summary

Make every rule declare its role — production / constraint / heuristic —
and have the loader actually consume the YAML, finishing the A003 split
the codebase already half-built; lift the taxonomy, not BSL and not the
hand-rolled backtracking CP-SAT already supersedes.
