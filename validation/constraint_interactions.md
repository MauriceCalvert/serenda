# Constraint Interaction Analysis

Paper trace of all pairwise constraint conflicts that can arise during
passing-tone substitution. The question is: when two constraints bind
simultaneously on the same candidate note, does R014 produce a unique
resolution, or is the outcome arbitrary or undefined?

Rerun from scratch against `docs/Tier1_Normative/laws.md` and
`docs/Tier3_Specs/episode_renderer.md` on 2026-03-11.

---

## Scope

This analysis covers the substitution logic in `episode_renderer`:
`fill_weak_beats` and `substitute_passing_tone`. These are the only
code sites where multiple voice-leading constraints are simultaneously
applied to the same candidate note.

Entry-level constraints (register, skeleton consonance) are enforced
by separate functions with clear priority and are noted here only where
they interact with substitution.

---

## Constraint Inventory

The following constraints are active during passing-tone generation
and substitution. Priority column refers to R014 levels; "absolute"
means the constraint sits above all R014 levels and is never relaxed.

| ID | Constraint | Enforcement site | R014 priority |
|----|-----------|-----------------|---------------|
| C1 | Parallel fifth or octave | `find_parallels` + `substitute_passing_tone` | Level 3 — last resort |
| C2 | Hidden fifth or octave | `find_hidden_fifths` + `substitute_passing_tone` | Level 6.5 — relax before ugly intervals |
| C3 | Augmented second | S01 check in `fill_weak_beats` vocabulary loop | Level 6 — ugly melodic interval |
| C4 | Step approach and step departure | R015, checked in `substitute_passing_tone` | Absolute — above all R014 levels |
| C5 | Voice crossing | Voice-crossing check in `substitute_passing_tone` | Level 2 — never relaxed |
| C6 | Register bounds | Hard assert; enforced by planner (`plan_entries`) | Level 1 — never relaxed |

C1 and C2 are detected by separate passes (first `find_parallels`,
then `find_hidden_fifths`) but are both checked within each call to
`substitute_passing_tone`: "if that also creates a parallel **or hidden
fifth**, try the lower diatonic neighbour" (episode_renderer.md,
`substitute_passing_tone` strategy step 3). A single substitution
therefore avoids introducing either fault.

The check order within `fill_weak_beats` is: C3 (augmented second)
applied per vocabulary candidate, then C1/C2 checked inside
`substitute_passing_tone` when a parallel or hidden fifth is detected
post-assembly.

---

## Processing Order

```
fill_weak_beats:
  for each vocabulary candidate:
    1. C3 check (augmented second) — reject candidate if 3 semitones
    2. [candidate reaches output list]

render_episode:
  assemble strong-beat notes + fill_weak_beats output
  find_parallels -> substitute_passing_tone per fault onset (C1, C2, C4, C5 checked)
  find_hidden_fifths -> substitute_passing_tone per fault onset (C1, C2, C4, C5 checked)
```

---

## Pairwise Interaction Table

For each pair: can both constraints bind simultaneously on the same
candidate decision? If yes, does the spec produce a unique resolution?

| Pair | Can co-occur? | Resolution mechanism | Status |
|------|--------------|---------------------|--------|
| C1 + C2 | Yes, at different fault onsets | R014 explicit ordering (level 3 > level 6.5); both checked within `substitute_passing_tone`; single-pass rationale documented | Resolved |
| C1 + C3 | Yes | C3 checked before C1; C3-failing candidate never enters substitution | Resolved |
| C1 + C4 | Yes | R015 absolute; C4-failing candidates skipped first; sustain resolves C1 and is not subject to R015 (sustain is not a dissonance) | Resolved |
| C1 + C5 | Yes | C5 checked per candidate in `substitute_passing_tone` before accepting; C5 has higher priority (level 2) than C1 (level 3); if sustain also crosses, WARNING logged and sustain accepted | Resolved |
| C1 + C6 | Degenerate | C6 enforced by planner; passing-tone pitch is between bounding strong notes (L025), which are already in-register; C6 cannot bind independently of C1 in a valid plan | N/A |
| C2 + C3 | No — different stages | C3 checked during vocabulary iteration in `fill_weak_beats`; C2 detected by `find_hidden_fifths` after assembly; they do not fire at the same decision point | N/A |
| C2 + C4 | Yes | Same as C1 + C4; R015 absolute; sustain resolves C2 (oblique motion cannot be a hidden fifth) | Resolved |
| C2 + C5 | Yes | Same as C1 + C5; C5 checked per candidate; higher priority than C2 | Resolved |
| C2 + C6 | Degenerate | Same reasoning as C1 + C6 | N/A |
| C3 + C4 | No — different stages | C3 fires in `fill_weak_beats` vocabulary loop; C4 fires in `substitute_passing_tone`; a C3-rejected candidate never reaches C4 checking | N/A |
| C3 + C5 | No — different stages | C3 fires in `fill_weak_beats` vocabulary loop; C5 fires in `substitute_passing_tone`; same separation as C3 + C4 | N/A |
| C3 + C6 | No — different stages | Same; C3 rejects before C6 assert is reachable | N/A |
| C4 + C5 | Yes | Both checked in `substitute_passing_tone` per candidate; both cause skip independently; order does not matter (both = skip) | Resolved |
| C4 + C6 | No — different stages | C4 rejects candidate at strategy level; C6 is a planner-enforced assert that fires before rendering | N/A |
| C5 + C6 | Cannot co-occur | `plan_entries` register separation (S10) asserts voice i min > voice j min by ≥3 semitones for all higher/lower voice pairs; a note in-register for the higher voice cannot be below a note in-register for the lower voice in a valid plan | N/A |

---

## Findings

### Finding 1 — Hidden fifth position in R014 (RESOLVED)

**Original problem.** C2 (hidden fifth) was detected by `find_hidden_fifths`
but had no explicit position in R014, leaving the relative priority of
open parallels and hidden fifths undefined.

**Current spec.** R014 now contains level 6.5: "Hidden fifth or octave
(same-direction motion into a perfect interval) — relax before ugly
melodic intervals; more severe than a consecutive leap but less severe
than an open parallel." The ordering is now explicit: C1 (level 3) is
more severe than C2 (level 6.5). `substitute_passing_tone` checks for
both within each call (strategy step 3: "creates a parallel or hidden
fifth"), so a substitution that resolves C1 cannot introduce C2 at the
same onset, and vice versa.

**Status: RESOLVED.** (laws.md, R014 level 6.5.)

---

### Finding 2 — Voice-crossing check in substitute_passing_tone (RESOLVED)

**Original problem.** `substitute_passing_tone` did not check C5 (voice
crossing) for any candidate. R014 level 2 states voice crossing is never
relaxed, but the code path did not enforce this.

**Current spec.** `substitute_passing_tone` (episode_renderer.md) now
contains an explicit voice-crossing check for every candidate including
the sustain fallback: "For each candidate (including sustain), compute
whether the candidate pitch crosses the other voice's concurrent pitch...
If a candidate causes voice crossing, skip it and continue down the
strategy list (R014 level 2). If sustain also causes voice crossing,
accept it anyway and log a WARNING naming the voices and pitches."

The WARNING-on-sustain path indicates an upstream register-overlap error
that `plan_entries` should have caught (S10). Accepting sustain with a
WARNING is correct: the renderer has no authority to raise on a valid
`FormalPlan`, but the WARNING flags the planning-layer defect.

**Status: RESOLVED.** (episode_renderer.md, `substitute_passing_tone`,
voice-crossing check.)

---

### Finding 3 — Single-pass substitution (RESOLVED as design decision)

**Original problem.** `render_episode` calls `find_parallels` once and
`find_hidden_fifths` once. A substitution at onset T may introduce a
new fault at a different onset T' not in the original fault list.

**Current spec.** `render_episode` (episode_renderer.md) contains an
explicit single-pass rationale: "A substitution at onset T may introduce
a new parallel or hidden fifth at a different onset T' not in the original
list. This is accepted by design: multi-pass iteration risks oscillation...
with no guaranteed termination. The sustain fallback guarantees that the
resolved onset T remains fault-free after substitution."

The sustain guarantee holds because `substitute_passing_tone` verifies
its output does not create a parallel or hidden fifth with `other_note`
at onset T. The substituted note at T cannot be a parallel with the note
it was checked against. A new fault at T' is a different pair and a
different call, not a reintroduction.

**Status: RESOLVED as documented design decision.** Not a gap; the
trade-off (deterministic single-pass vs. non-terminating multi-pass) is
explicit in the spec.

---

### Finding 4 — R014 level 8 vs R015 scope ambiguity (RESOLVED)

**Original problem.** R014 level 8 lists step recovery after a leap as
the first constraint to relax. R015 states passing dissonances must be
left by step with "no exception." Taken literally together, these
contradict.

**Current spec.** R015 now contains an explicit scope clause: "This law
applies to dissonant passing tones, neighbour tones, and suspensions
only. Consonant leaps in subject, CS, and fragment degrees are governed
by R014." The conflict was apparent rather than real: the two rules have
different scopes. R015 governs dissonant notes only; R014 level 8 governs
consonant melodic motion.

**Status: RESOLVED.** (laws.md, R015 scope clause.)

---

## No Infinite-Loop Risks

For completeness: no substitution cycle is possible.

`substitute_passing_tone` is called once per fault onset from a
pre-computed fault list. It tries at most four candidates (next vocab
entry, upper neighbour, lower neighbour, sustain) and returns after the
first acceptable one. Sustain is always accepted as a last resort (it
resolves C1 by producing oblique motion, and it resolves C2 by the
same argument). The function terminates in O(vocab_size + 3) steps with
no loop.

`render_episode` iterates the pre-computed fault list once, calling
`substitute_passing_tone` per fault. The list is fixed before iteration
begins. No new entries are added during iteration (single-pass). The
outer loop terminates unconditionally.

---

## Summary

| # | Finding | Status |
|---|---------|--------|
| 1 | Hidden fifth not in R014 | RESOLVED — level 6.5 added to R014 |
| 2 | No C5 check in `substitute_passing_tone` | RESOLVED — voice-crossing check added; WARNING if sustain also crosses |
| 3 | Single-pass leaves substitution-introduced faults at new onsets | RESOLVED as design decision — rationale in `render_episode` spec |
| 4 | R014 level 8 vs R015 scope ambiguity | RESOLVED — R015 scope clause added |

No open findings. No infinite-loop risks. All pairwise constraint
interactions produce a unique, deterministic resolution or are
structurally impossible in a valid plan.
