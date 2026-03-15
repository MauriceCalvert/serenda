# Spike Findings

Recorded 2026-03-10 after running the vertical slice spike (subject09,
statement entry, 2 voices, C major, MIDI out).

The spike connected types → music_math → entry_renderer → midi_writer
without error and produced `output/spike.mid`. Every layer touched. Findings
below are gaps the spike made visible, not bugs in the spike code.

---

## 1. Voice index assumption in entry_renderer

`other_voice = 1 - spec.lead_voice` is a 2-voice identity. The design
says N voices but entry_renderer bakes in the 2-voice case.

**Required:** `entry_renderer` must derive the other voice from
`scoring.assignments` minus `lead_voice`, not from arithmetic. Otherwise
three-voice entries cannot be added without rewriting the renderer.

---

## 2. place_near greed causes register-ceiling collisions

Subject09's CS degree 1 (C) forces a climb to pitch 60 — the top of
the register [36, 60] — at beat 3/2. The next note (degree 3, E) then
drops 8 semitones to E3. `place_near` chases the previous pitch upward
without knowing the ceiling is near.

**Gap in the design:** No spec states what to do when the nearest
octave for a degree is at the register boundary. The spec says the
register is a "soft hint" (L003) but `place_near` currently treats
`register` as a hard clip with a hard assert. The interaction between
"soft hint" and "assert that at least one octave fits" is
underspecified.

**Also:** a large leap after a ceiling hit is a melodic fault. The
design gives no mechanism for `degrees_to_midi` to look ahead and
avoid the ceiling. This is a real gap; it will recur on any subject
whose CS touches degree 1 near a register boundary.

---

## 3. Inversion requires degrees, not MIDI pitches

`apply_treatment` for inversion reflects MIDI pitches arithmetically:
`anchor + (anchor - pitch)`. The spec (entry_renderer.md) says
diatonic inversion must use degree arithmetic:
`((2 × anchor_degree − degree − 1) % 7) + 1`.

The `Note` dataclass carries no degree field. So by the time
`apply_treatment` is called, the degree information is gone.

**Required:** Either `Note` carries a degree field (a schema change),
or inversion is performed before `degrees_to_midi` (a pipeline
reorder). This is an architectural gap: the spec describes inversion
in terms of degrees but the data pipeline discards degrees before
the treatment step.

---

## 4. CS end_offset clipping is silent

`end_offset` is derived from the subject duration only
(`_entry_bars(pair) * bar_length`). If CS total duration exceeds
subject total duration, CS notes beyond `end_offset` are clipped
without warning.

For subject09 both happen to be 8 beats. But the spec contains no
invariant requiring `sum(cs_durations) <= sum(subject_durations)`.
If a future CS is longer (e.g. for augmentation entries where the
subject is doubled but the CS is not), the CS will be silently
truncated.

**Required:** Assert `sum(pair.cs_durations) <= _entry_bars(pair) *
pair.bar_length` at pair validation time (validate_pair in planner),
or emit a warning at clip time.

---

## 5. verify_consonance duplicates the skeleton

`verify_consonance` recomputes strong-beat onset matching from raw
pitch arrays. `SubjectPair.skeleton` already stores the strong-beat
consonance invariants as `(beat_offset, vertical_interval)` pairs,
computed by the subject generator.

**Gap:** `verify_consonance` should validate against the stored
skeleton, not recompute it independently. The current approach will
diverge from the skeleton if either is updated without updating the
other.

---

## 6. prior_notes update contract is implicit

`render_entry` receives `prior_notes` for octave anchoring but does
not update it. The caller (`renderer.py`) is specified to update it
after each section. The spike bypasses the renderer — this contract
was never exercised.

**Observation:** The spec for `renderer.py` describes the update
loop correctly, but nothing enforces that a caller outside the
renderer provides a correctly updated `prior_notes`. If `render_entry`
is called standalone (as in the spike), the first note of each voice
is placed relative to `None`, which uses the register centre as
anchor. This is reasonable for a first entry but must be documented
as an explicit precondition.

---

## 7. FormalPlan coverage validation not exercised

The spike bypasses the planner. The coverage invariant (every bar from
1 to total_bars covered by exactly one section, no gaps, no overlaps)
was never tested end-to-end. This is the next thing the spike cannot
validate and the reason the stub-codebase + test-suite phase is the
natural next step.

---

## Summary: what connected cleanly

- domain.py dataclasses: no friction loading from YAML or constructing
  by hand.
- YAML subject format: parsed cleanly; Fraction strings round-trip
  correctly.
- degrees_to_midi: correct pitches for all 11 subject notes and 15
  CS notes in C major.
- verify_consonance: passed for all strong beats (intervals 3, 8
  throughout — minor thirds and minor sixths).
- midi_writer: wrote a valid type-1 MIDI file with two tracks plus
  tempo track; mido dependency present.
- The subject/CS split into two voices at correct register is audible.

---

## What to fix before full stub codebase

Priority order:

1. **Inversion degree gap** (finding 3) — requires a design decision
   (Note carries degree, or pipeline reordered) before entry_renderer
   can be fully specced.
2. **Voice index assumption** (finding 1) — one-line fix but must be
   done before 3-voice work begins.
3. **verify_consonance vs skeleton** (finding 5) — remove the
   duplicate and validate from the skeleton.
4. **place_near soft-hint vs assert** (finding 2) — clarify L003
   semantics for register in the spec.
5. **CS clipping warning** (finding 4) — add to validate_pair spec.
6. **prior_notes precondition** (finding 6) — document as a
   precondition in entry_renderer.md.
