# FMEA — Failure Mode and Effects Analysis

Pre-coding inventory of every `ValueError` (and equivalent hard failure)
in the specification layer. For each, classifies the failure origin and
recommends the correct response.

---

## Classification key

- **User input** — the caller passed bad data; raise is correct.
- **Internal** — the planners produced an inconsistent state that
  should never reach this point; raise signals a bug, not bad input.
- **Musical** — a valid musical situation the design should handle
  gracefully rather than crash on.

---

## Inventory

### V1 — Invalid scoring: voice count mismatch  
**Source:** `planner.validate_scoring`  
**Classification:** User input  
**Effect:** Plan cannot proceed; user passed inconsistent arguments.  
**Recommendation:** Raise. Correct response.

### V2 — Invalid subject pair  
**Source:** `planner.validate_pair`  
**Classification:** User input  
**Effect:** Plan cannot proceed; pair invariants (inversion_interval,
answer_type, degree ranges) violated.  
**Recommendation:** Raise. Correct response. Ensure the error message
names the specific violated invariant.

### V3 — Coverage gap  
**Source:** `planner._validate_coverage`  
**Classification:** Internal  
**Effect:** One or more bars in [1, total_bars] are not covered by any
section. The plan is corrupt.  
**Recommendation:** Raise. This is a bug in a sub-planner, not a user
error. The message must identify which bars are uncovered.

### V4 — Coverage overlap  
**Source:** `planner._validate_coverage`  
**Classification:** Internal  
**Effect:** Two sections claim the same bar. The plan is corrupt.  
**Recommendation:** Raise. As V3; identify the overlapping sections
and bars.

### V5 — total_bars < 8  
**Source:** `arc_planner.plan_arc`, `key_planner.plan_key_journey`  
**Classification:** Musical — but borderline user input  
**Effect:** The arc cannot produce a meaningful tension curve;
the key journey cannot visit the required areas.  
**Concern:** The floor of 8 is arbitrary and not cross-checked against
genre defaults. The bicinium default is 18 bars, well above the floor.
But if a caller requests a custom length of, say, 6 bars for a bicinium,
they get a `ValueError`. Is a 6-bar bicinium musically impossible? No —
Fux has examples. The floor belongs in the genre configuration, not
hardcoded to 8.  
**Recommendation:** Move the floor to a per-genre minimum in
`treatments.yaml` or a genre constants table. The validator then
raises with "6 bars is below the minimum of N for genre bicinium"
rather than a generic floor.

### V6 — Key arrivals fewer than 3 bars apart  
**Source:** `cadence_planner.plan_cadences`  
**Classification:** Musical  
**Effect:** Two key areas are so close that their cadences would
overlap. The cadence planner raises rather than resolving the conflict.  
**Concern:** This is a foreseeable consequence of the key journey
proportions for short pieces. Rather than raising, the planner could
merge the two arrivals into one cadence covering both key areas
(demoting the closer arrival to a passing modulation with no cadence).
The current behaviour forces the caller to handle the exception and
retry with a different total_bars, which is not specified anywhere.  
**Recommendation:** Define a merge strategy: if two key arrivals are
fewer than 3 bars apart, the earlier arrival is dropped from the
cadence sequence and its key area is treated as a passing modulation.
Log a warning. Do not raise.

### V7 — entry_voice_order not a permutation  
**Source:** `entry_planner.plan_entries`  
**Classification:** User input  
**Effect:** The voice ordering is invalid (duplicate or out-of-range).  
**Recommendation:** Raise. Correct response.

### V8 — No register fit for an entry  
**Source:** `entry_planner.plan_entries`  
**Classification:** Internal  
**Effect:** The planner has selected a key and register target for an
entry that leaves no valid octave for the subject or CS. The renderer
would be unable to execute it.  
**Concern:** This is the most dangerous failure in the system. It
means the specification layer has produced an unexecutable plan —
a direct violation of the design principle that the realisation layer
should be deterministic. Raising here is correct as a safety net, but
the real fix is upstream: `entry_planner` should call `register_fits`
before finalising any EntrySpec and adjust the register target (widen
it, shift it, or try the other orientation) before giving up.
Raising should be the last resort after all register adjustments are
exhausted, with an error message identifying which voice and which key.  
**Recommendation:** Add a register adjustment loop to `plan_entries`:
try both orientations (subject above CS; CS above subject), then try
adjacent octave targets, then raise if all fail. The `register_fits`
function already exists for this purpose.

### V9 — Bad source string in `fragment_from`  
**Source:** `episode_planner.fragment_from`  
**Classification:** Internal  
**Effect:** The caller passed a source name that is not
"subject_head" or "cs_tail".  
**Recommendation:** Assert, not ValueError. This is an internal call
from `plan_episodes` which only passes the two permitted strings. A
ValueError implies a recoverable user error; an assert signals a
programming mistake.

### V10 — Dissonance at strong beat  
**Source:** `entry_renderer.verify_consonance`  
**Classification:** Internal  
**Effect:** The subject/CS pair produces a dissonant interval at a
shared strong-beat onset after transposition and mutation.  
**Concern:** The subject pair is validated by `validate_pair` before
the renderer is called. If the pair was valid at composition time but
produces a dissonance after tonal answer mutation, this is a gap in
`validate_pair` — it should verify the mutated answer, not just the
original degrees. Currently `verify_consonance` is the first place
this is caught, which is too late.  
**Recommendation:** Add a post-mutation consonance check to
`validate_pair`: apply all `tonal_answer_mutations` and verify the
resulting skeleton. If the mutated answer is dissonant, the pair is
invalid and should be rejected at construction time, not at render time.

### V11 — No octave fits in register  
**Source:** `entry_renderer.degrees_to_midi` (assert)  
**Classification:** Internal  
**Effect:** `place_near` cannot find any octave of a pitch class within
the given register bounds.  
**Concern:** This is an assert, not a ValueError. An assert is
appropriate here because it signals that the plan is inconsistent —
`entry_planner.register_fits` should have caught this before the plan
was finalised. As noted in spike_findings.md (finding 2), the
interaction between the "soft hint" semantics of L003 and the hard
assert in `place_near` is underspecified. If the register is a soft
hint, the assert should not fire; if it is a hard constraint, the
assert is correct and `register_fits` must be strict enough to prevent
it.  
**Recommendation:** Clarify in the spec whether `register` is a hard
constraint or a soft hint. If hard, the assert is correct; document
the L003 exception explicitly. If soft, replace the assert with a
warning and a nearest-boundary fallback.

### V12 — Parent directory not found  
**Source:** `midi_writer.write_midi`  
**Classification:** User input  
**Effect:** The output path is invalid.  
**Recommendation:** Raise. Correct response.

### V13 — Empty note list  
**Source:** `midi_writer.write_midi`  
**Classification:** Internal  
**Effect:** The renderer produced nothing. This indicates a bug in the
renderer or an empty plan.  
**Recommendation:** Raise. But the message should distinguish between
"renderer returned empty list" (bug) and "plan has no sections"
(upstream error).

### V14–V16 — validate_notes violations (voice/duration/onset)  
**Source:** `midi_writer.validate_notes`  
**Classification:** Internal  
**Effect:** Notes produced by the renderer violate basic invariants.  
**Recommendation:** Assert, not ValueError. These are invariants that
the renderer guarantees; violation is a bug. Use the same conventions
as the existing asserts in `entry_renderer.py`.

---

## Summary table

| ID  | Source                      | Class    | Raise? | Action needed                              |
|-----|-----------------------------|----------|--------|--------------------------------------------|
| V1  | validate_scoring            | User     | Yes    | None                                       |
| V2  | validate_pair               | User     | Yes    | Name the violated invariant                |
| V3  | _validate_coverage gap      | Internal | Yes    | Identify uncovered bars in message         |
| V4  | _validate_coverage overlap  | Internal | Yes    | Identify overlapping sections in message   |
| V5  | plan_arc / plan_key_journey | Musical  | Maybe  | Move floor to per-genre config             |
| V6  | plan_cadences overlap       | Musical  | No     | Define merge strategy, log warning         |
| V7  | plan_entries voice order    | User     | Yes    | None                                       |
| V8  | plan_entries register fit   | Internal | Last   | Add register adjustment loop upstream      |
| V9  | fragment_from bad source    | Internal | No     | Change to assert                           |
| V10 | verify_consonance           | Internal | Yes    | Add post-mutation check to validate_pair   |
| V11 | degrees_to_midi assert      | Internal | Assert | Clarify soft-hint vs hard-constraint       |
| V12 | write_midi bad path         | User     | Yes    | None                                       |
| V13 | write_midi empty notes      | Internal | Yes    | Distinguish renderer bug vs empty plan     |
| V14–16 | validate_notes           | Internal | Assert | Change to assert                           |

---

## Priority order for spec fixes

1. **V8** — register fit failure is the only way a valid plan becomes
   unexecutable. Must be resolved by register adjustment in
   `entry_planner` before stubbing begins.
2. **V10** — post-mutation dissonance check belongs in `validate_pair`,
   not deferred to render time.
3. **V6** — cadence overlap should be a merge, not a raise, or the
   planner has an unhandled error path with no specified recovery.
4. **V5** — per-genre floor belongs in config, not code.
5. **V11** — soft-hint vs hard-constraint must be resolved before the
   register logic can be implemented correctly.
