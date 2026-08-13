> **ARCHIVED 2026-08-13** — Ideas-to-lift: §2 was delivered (now in src/checker/), the rest is marked do-not-lift. Design value spent. Kept for history; not current direction.

# Strasheela: Ideas to Lift

**Status:** §2 **delivered** (v1.6 Phase A1, 2026-06-20). The
`for_simultaneous_pairs` applicator and the `VerticalPair` record live in
`src/checker/piece_checker.py`; the sites (`_check_voice_crossing`,
`_check_parallel_perfects`; `_check_spacing` also, until the spacing gate was
removed 2026-07-11) consume it, and
`find_pair_parallels` shares the `_verticals_for_pair` offset walk. Landed
bit-for-bit identical on Full/{13,42,3331} with the falsifiable applicator
fixture §6.4 names. §1's "leave" rows and §3/§5's "do not lift" boundaries
stand unchanged. This document records *what* was taken from Strasheela and
*what* was deliberately left, so the boundary is not re-litigated.

**Source studied:** `D:\Downloads\strasheela-master\strasheela` — Torsten
Anders' constraint-based CAC system in Oz/Mozart (2014 release). Relevant
files: `source/ScoreCore.oz`, `source/ScoreMapping.oz`,
`source/ScoreDistribution.oz`.

**Companion papers:** Anders & Miranda, *"Higher-Order Constraint
Applicators"* (Computer Music Journal, 2010); Anders, *Composing Music by
Composing Rules* (thesis, 2011) — ch. 7 (distribution), the variable-
ordering chapter.

---

## 1. Verdict: three layers, two left alone

Strasheela makes three separable contributions. Our system (CP-SAT /
OR-Tools) should treat them differently.

| Strasheela layer | Their mechanism | Our position | Action |
|---|---|---|---|
| **Representation** | Hierarchic `seq`/`sim` containers of score objects; any attribute reachable from any object | Flat `d[i]`/`pl[i]` integer arrays + zones as index ranges in `ctx` metadata | **Leave.** Ours is the leaner fugue-specific equivalent; rebuilding the generic tree is a regression. |
| **Rule application** | Higher-order applicators (`ForSimultaneousPairs`, `ForContexts`, …) separate *which objects* from *what rule* | Bespoke `for` loops, each re-deriving its own context set | **Lift the interface, not the implementation.** This is the one worth taking. See §2. |
| **Search / distribution** | Hand-built variable-ordering kit (`MakeLeftToRight`, `MakeTimeParams`, `Dom`/`Width`/`Deg`) | CP-SAT's CDCL + restarts + LNS + portfolio | **Leave.** The solver gives us for free the chapter Anders hand-tuned. Copying it would handcuff the search. |

The rest of this document is about the middle row.

---

## 2. The idea worth lifting: the context applicator

### 2.1 Strasheela's abstraction

Strasheela never writes the iteration that applies a constraint. It
applies an *abstracted rule across a context* via a higher-order
applicator. The two that matter for us:

- `ForContexts Xs GetContext P` — apply rule `P` to the context of every
  element of `Xs`, where `GetContext` returns *which objects* form the
  context (`ScoreMapping.oz:595`).
- `ForSimultaneousPairs Xs P Args` — apply binary rule `P` to every pair
  of simultaneous score objects (`ScoreMapping.oz:1034`).

The shape is always **`(context-selector, rule)`**: the function that
decides *which* objects to constrain is a separate, named, reusable
argument from the rule itself.

### 2.2 We have already discovered this — three times, by copy-paste

The checker contains three vertical rules that each open with the
*identical* walk:

```python
voices = sorted(by_voice.keys())
for i, va in enumerate(voices):
    for vb in voices[i + 1:]:
        offsets = _pair_common_offsets(a_notes=by_voice[va], b_notes=by_voice[vb])
        for t in offsets:
            na = _note_sounding_at(vnotes=by_voice[va], position=t)
            nb = _note_sounding_at(vnotes=by_voice[vb], position=t)
            ...  # the only part that differs: the rule
```

Sites:

- `_check_voice_crossing` — `src/checker/piece_checker.py:211`
- `_check_spacing` — `src/checker/piece_checker.py:461`
- `_check_parallel_perfects` / `_check_pair_parallels` — `src/checker/piece_checker.py:564`

That walk *is* `ForSimultaneousPairs`. The de-dup convention is already
present — `voices[i + 1:]` is exactly Strasheela's `PosX > PosY` rule
(`ScoreMapping.oz:997`): a symmetric binary rule is applied once per
unordered voice pair, higher voice canonical-first. We arrived at the
same convention independently; it is currently re-stated at each site
instead of named once.

This is an **A007 (DRY)** defect, not a missing feature. The applicator
is the canonical fix.

### 2.3 Proposed primitive (realized-pitch domain)

A single higher-order function in the checker, consumed by every vertical
rule:

```python
def for_simultaneous_pairs(
    by_voice: dict[int, list[Note]],
    rule: Callable[[VerticalPair], list[PieceFault]],
) -> list[PieceFault]:
    """Apply `rule` once to every pair of voices, at every common offset
    where both are sounding (D013). Higher voice is canonical-first
    (Strasheela's PosX>PosY de-dup). The context selection — which voice
    pairs, which offsets, what is sounding there — lives HERE and nowhere
    else."""
```

where the rule receives a small immutable context record (the two
sounding `Note`s at `t`, and where needed the previous offset's pair, as
`_check_pair_parallels` already threads via `zip(offsets, offsets[1:])`).

`_pair_common_offsets` (`piece_checker.py:492`) and `_note_sounding_at`
(`piece_checker.py:365`) become the *internals* of this primitive and
stop being called from rule sites. Each `_check_*` vertical rule shrinks
to the line that differs — the rule body — passed in as `rule`.

**Win:** "which verticals does a rule see" becomes one definition. The
next vertical rule (a future hidden-motion check, a new spacing variant)
reuses it instead of pasting the walk a fourth time. This is also
**D013** consolidation: the law's "common offsets, sustain-aware"
semantics live in exactly one place.

### 2.4 The interface shape also organizes the solver — but no shared code

The same `(context-selector, rule)` split can *organize* the solver's
constraint loops (`src/subject_generator/solver.py`) for readability, but
the solver and checker **cannot share the context-set implementation**,
and must not pretend to. See §3.

---

## 3. The hard boundary: do not lift the dataflow trick

This is the part the papers undersell and the source admits.

`ForSimultaneousPairs` works over an *undetermined* temporal structure in
Strasheela only because Oz has **dataflow suspension**: the constraint
blocks until the rhythm variables resolve enough to reveal its own scope
(`getSimultaneousItems` runs on a concurrent filter returning partially-
determined lists). Anders' own comment:

> "even works if the rhythmical structure is indetermined … but it will
> block until the rhythmic structure is determined enough to tell which
> score objects are simultaneous." (`ScoreMapping.oz:975`)
>
> "**BUG: does not work for score with partially undetermined temporal
> structure — which makes this def pretty useless for CSPs so far.**"
> (`ScoreMapping.oz:979`)

CP-SAT has **no analogue**. You cannot post a propagator whose *scope*
(the set of variables it touches) depends on the values of other
variables. This is precisely why our D013 could not survive as an in-
model hard constraint and was demoted to a realized-surface post-filter
(`solver.py` ~558; `find_pair_parallels` called at source by the
generators, `piece_checker.py:538`).

**Consequence — the two domains stay split:**

| Domain | When | What it knows | Vertical-rule mechanism |
|---|---|---|---|
| **Solver** (`solve_pitch_sequence`) | before pitch realization | degree variables (`%7`), attack samples | in-model *approximation* at strong-beat attacks (`solver.py` ~494) |
| **Checker / at-source guard** | after realization | exact realized pitches and offsets | `find_pair_parallels` — the SINGLE authority (`piece_checker.py:538`) |

The §2.3 applicator belongs to the **checker domain only**, where rhythm
is fully determined and simultaneity is a static, total precompute. Do
**not** try to make the solver's in-model constraint consume it — that is
the road that forced the demotion, and it cannot be undone without Oz-
style suspension. The solver's approximation and the checker's authority
are correctly separate (**D010** guards detect / generators prevent;
**D008** no downstream fixes — the generator already calls the authority
at source).

This sharpens the trade we made: we gave up fine-grained search control
(Strasheela's strength) for a far stronger black-box solver, and we gave
up dataflow-scoped constraints (their other strength) — but we never
needed the latter for *verticals*, because our verticals run over fixed-
onset voices. The hard case Anders couldn't make work is the case we
don't have.

---

## 4. The de-dup convention, formalized

When the checker generalizes beyond two voices (it already loops
`voices[i+1:]`, so this is in force today), a symmetric binary vertical
rule must fire **once per unordered voice pair**, not twice. Convention,
lifted from Strasheela (`ScoreMapping.oz:997`, `FindHierarchicDifference
Position` → `PosX > PosY`):

> **Higher voice is canonical-first.** For voices `va < vb` (lower index
> = upper staff in our encoding), the pair is `(va, vb)` and the rule is
> applied exactly once.

This already holds at the three sites in §2.2. The applicator makes it a
single guaranteed invariant rather than three independent restatements.

---

## 5. What NOT to lift (explicit)

- **The score-object tree.** No `seq`/`sim` container classes, no
  `getTemporalContainersRecursively`. Zones-as-index-ranges stay.
- **Variable orderings / distribution strategies.** None of
  `ScoreDistribution.oz`. CP-SAT owns search. (**A005** — RNG in planner,
  determinism in executor — is unaffected; the solver stays deterministic.)
- **Dataflow-suspended simultaneity.** §3. Not expressible in CP-SAT.
- **`MapContexts`/`ForContextsR` reified-counting machinery.** Their
  "rule holds for N of M contexts" reification (`ScoreMapping.oz:624`) is
  an Oz-FD idiom; CP-SAT expresses cardinality directly. Skip.

---

## 6. Integration plan (when unblocked)

Single, self-contained refactor — checker only, no solver changes, no
behaviour change.

1. **Add `for_simultaneous_pairs`** (and the `VerticalPair` context
   record) to `piece_checker.py`. Make `_pair_common_offsets` /
   `_note_sounding_at` its internals.
2. **Migrate the three sites** (`_check_voice_crossing`, `_check_spacing`,
   `_check_parallel_perfects`) to call it, each reduced to its rule body.
3. **Bit-for-bit equivalence is the acceptance bar.** This is a pure DRY
   refactor: the full checker output on the regression corpus must be
   identical before and after. Verify on Full/{13,42,3331} (the queue-
   drain corpus).
4. **Falsifiable validator obligation.** Per CLAUDE.md "validators must be
   falsifiable": the applicator ships with a fixture pair that *must* be
   rejected — a clanging parallel fifth that sustains across an offset
   where only one voice attacks (the #0023/#0028 leak class). If the
   applicator ever stops walking common offsets and reverts to attack-
   only sampling, that fixture fails.
5. **Doc drift:** if any Tier 2/3 doc describes the per-rule walk, update
   it in the same commit. Add a one-line pointer from
   `subject_architecture.md`'s zone/checker discussion to this note.

**Laws touched:** A001 (declarative rule application), A007 (DRY — the
motivating defect), D010, D013 (single locus for common-offset
semantics). **Not** a generator change, so D008/D009 are unaffected.

**Explicitly out of scope for the first cut:** any solver-side change,
any attempt to unify solver and checker vertical logic, any new vertical
rule. Those are separate findings if wanted.

---

## 7. One-line summary

Take Strasheela's `(context-selector, rule)` *interface* and collapse the
checker's three copy-pasted vertical walks into one `for_simultaneous_
pairs` applicator. Take nothing else: not the container tree, not the
distribution kit, and emphatically not the dataflow-scoped simultaneity
that Anders himself flagged as not working for CSPs.
