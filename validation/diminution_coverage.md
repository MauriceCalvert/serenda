# Diminution Vocabulary Coverage

Pre-coding analysis of `data/figuration/diminutions/` against the
intervals that `episode_renderer.fill_weak_beats` will actually request.
Rerun from scratch 2026-03-11 against current specs and YAML.
F3 and F4 resolved 2026-03-11.

---

## What the renderer requests

For each pair of consecutive strong-beat fragment notes (a → b),
`fill_weak_beats` looks up `vocab[delta]` where `delta = b_degree − a_degree`
(signed diatonic steps, 1-based degree convention).

Fragment degrees come from `fragment_from` in `episode_planner.py`, which
extracts 2–4 notes from the subject head or CS tail. `validate_pair` check 5
constrains all subject and CS degrees to [1, 7]. The maximum consecutive
delta from two values both in [1, 7] is ±6 (degree 1 to 7, or 7 to 1).
After `transpose_fragment`, degrees remain in [1, 7]; the octave displacement
accumulates separately and does not affect the delta.

The episode renderer also calls `substitute_passing_tone`, which iterates
alternatives in the same vocab entry and falls back through R014 before
accepting a parallel.

---

## YAML location

`data/figuration/diminutions/` — 15 files, one per interval group. Each
file carries a top-level `delta` integer field (the signed diatonic step
count this group covers) and an `entries` list. The loader enumerates all
`*.yaml` files in the directory, reads `delta` from each as the dict key,
and merges into a single `vocab` dict. No name-to-integer mapping is needed.

`data/figuration/diminutions.yaml` (the original monolithic file) is
retained alongside the directory until the loader is confirmed correct
against the split files, after which it should be deleted.

Note: `data/figuration/bass_diminutions.yaml` also exists but has a distinct
schema (fixed durations, `direction` field, no `cadential_safe` or `polarity`
fields). It is a vocabulary for bass accompaniment patterns, not melodic
figuration. It is not used by the episode renderer. Status: informational —
see F5 below.

---

## Delta coverage

| File | Delta | Entry count |
|---|---|---|
| unison.yaml | 0 | 4 |
| step_up.yaml | +1 | 5 |
| step_down.yaml | −1 | 5 |
| third_up.yaml | +2 | 4 |
| third_down.yaml | −2 | 4 |
| fourth_up.yaml | +3 | 5 |
| fourth_down.yaml | −3 | 5 |
| fifth_up.yaml | +4 | 6 |
| fifth_down.yaml | −4 | 6 |
| sixth_up.yaml | +5 | 6 |
| sixth_down.yaml | −5 | 6 |
| seventh_up.yaml | +6 | 2 |
| seventh_down.yaml | −6 | 2 |
| octave_up.yaml | +7 | 4 |
| octave_down.yaml | −7 | 4 |

Coverage range: delta −7 through +7. Fragment-derived deltas are bounded
at ±6 by the degree constraint (see Reachability). The octave_up/down
entries (delta ±7) are not reachable from the fragment extraction path;
they provide a defensive margin.

---

## Reachability analysis

**Fragment-derived delta bound.**
`validate_pair` check 5 constrains degrees to [1, 7]. The maximum delta
between any two degrees in this range is 7 − 1 = 6. Therefore
delta ∈ [−6, +6] for all fragment-derived strong-beat pairs. All deltas
in this range have entries. No KeyError is possible from a fragment
extracted from a valid pair.

`episode_planner.md` and `episode_renderer.md` state the guarantee as
"at most 7 diatonic steps." The actual maximum is 6. The claim is
conservative by 1 step and has no practical consequence, but the phrasing
should eventually be corrected to "at most 6 diatonic steps." Not a blocker.

**Defensive assert.**
`fill_weak_beats` asserts `delta` is in the vocabulary before the lookup.
If a delta outside [−7, +7] reaches the function it asserts loudly, naming
the missing delta. This fires only if `validate_pair` has been bypassed
upstream; it is defensive, not routine.

**Sustain fallback.**
When all vocabulary entries for a delta produce a parallel fifth or octave,
the preceding note is sustained. Oblique motion (one voice stationary)
cannot produce a parallel fifth or octave. The fallback is always sound.

**Entry count adequacy.**
Steps through sixths have 4–6 alternatives. With 2 additional fallbacks
(upper and lower neighbour tones) before sustain, each delta has at least
4 attempts before a parallel is accepted. In a 2-voice texture, exhausting
this set before accepting a parallel is sufficient. The 3-voice case is
out of scope for this phase.

---

## Findings

### F1 — Seventh interval (delta ±6) absent from YAML [CLOSED]

**Was:** No `seventh_up` or `seventh_down` key. Any fragment spanning a
seventh would cause a `KeyError` at runtime.

**Fix:** `seventh_up.yaml` (2 entries: `filled_seventh_up`,
`arpeggiated_seventh_up`) and `seventh_down.yaml` (2 entries:
`filled_seventh_down`, `arpeggiated_seventh_down`) added. Both files
`cadential_safe: false` for all entries — a seventh span is harmonically
tense and unsafe near phrase endings.

---

### F2 — No explicit span invariant in `validate_pair` [CLOSED, implicit]

**Was:** The original recommendation was to add an explicit span assert.

**Now:** `validate_pair` check 5 (degrees ∈ [1, 7]) provides an implicit
bound of ±6, which is tighter than the ±7 stated in the referencing specs.
No explicit span check is required; the implicit bound is sufficient. The
defensive assert in `fill_weak_beats` is the final safety net.

---

### F3 — M007 violation: `diminutions.yaml` exceeds 50 lines [CLOSED, 2026-03-11]

**Was:** `data/figuration/diminutions.yaml` was approximately 400 lines
across 15 interval groups, violating M007.

**Fix:** Split into 15 files under `data/figuration/diminutions/`. Each
file is self-contained and well within the 50-line limit. `episode_renderer.md`
data path updated from `data/figuration/diminutions.yaml` to
`data/figuration/diminutions/`. Loader schema documented in the spec.

---

### F4 — Key-name → delta mapping unspecified [CLOSED, 2026-03-11]

**Was:** `episode_renderer.md` said "the module maps [key names] to signed
diatonic step integers" but no rules file defined this mapping (A003
violation). The illustrative example key `"second_up"` was also wrong —
the actual key was `step_up`.

**Fix:** Each split file carries a top-level `delta` field. The loader reads
it directly as the dict key. No mapping file or name-parsing is required.
`episode_renderer.md` vocabulary section rewritten to document this schema;
the erroneous `"second_up"` example has been removed.

---

### F5 — `bass_diminutions.yaml` purpose [INFORMATIONAL]

`data/figuration/bass_diminutions.yaml` has a distinct schema from the
melodic diminution vocabulary and is not used by the episode renderer.
Its purpose (bass accompaniment patterns) and future consumers will be
specified when the bass-line renderer is designed.

No action required for the current phase.

---

## Summary of findings

| Finding | Severity | Status | Fix before stubbing? |
|---|---|---|---|
| F1: seventh_up/seventh_down absent | High — KeyError at runtime | CLOSED | Done |
| F2: No explicit span invariant | Low — implicit bound sufficient | CLOSED | No |
| F3: M007 violation — file >50 lines | Medium — law violation | CLOSED | Done |
| F4: Key-name → delta mapping unspecified | Medium — A003 violation | CLOSED | Done |
| F5: bass_diminutions.yaml purpose | Low — informational | OPEN | No |
