# Continuation Plan: Address S01–S13 gaps in specs

Started in chat on 2026-03-11. entry_renderer.md already done (step 1).
Each step below is one chat. Tick the checkbox when done.

---

## Context for every chat

You are addressing findings from the musical edge-case matrix in
`D:\projects\Barok\barok\source\serenda\validation\problem_scenarios.md`.
The scenarios and their verdicts are documented there. Each step below
names the scenario codes being addressed, the spec file to rewrite, and
exactly what must change. Rewrite the full file; no diffs.

The specs live in:
`D:\projects\Barok\barok\source\serenda\docs\Tier3_Specs\`

---

## Step 1 — entry_renderer.md ✓ Done

Addressed S02, S04, S13. File already rewritten.

---

## Step 2 — episode_renderer.md ✓ Done

- [x] Done

**File:** `docs/Tier3_Specs/episode_renderer.md`

**Read first:** `docs/Tier3_Specs/episode_renderer.md` (current),
`docs/Tier3_Specs/domain.md`

**Changes required:**

### S01 — Augmented second in minor episode

In `fill_weak_beats`: after selecting each passing tone degree from the
vocabulary, check whether the chromatic interval between the preceding
strong-beat note and the candidate passing tone is 3 semitones (augmented
second). Compute via `music_math.degree_to_pitch_class(candidate_degree,
key, sharpen_leading_tone=True)` minus the preceding note's pitch class.
If the interval mod 12 == 3, skip that vocabulary entry and try the next
one. If all entries produce an augmented second, use sustain (the same
last-resort as a parallel fifth). Log the substitution. Add this check
to the spec prose and add test `test_fill_weak_beats_no_augmented_second`.

### S07 — Static episode from repeated fallback

After `render_episode` assembles all notes, compute the fill rate:
`filled_beats / total_weak_beats` across the episode. Assert (not raise)
that the fill rate is >= 0.5 if the episode is longer than 1 bar. Log a
WARNING (do not assert) if the fill rate is below 0.5 in a 1-bar episode.
The assert fires only if the subject pair is so constrained that the
fallback is invoked on more than half of all weak beats — this indicates
a pair that should have been rejected at validate_pair time. Add test
`test_render_episode_fill_rate_assert`.

### S08 — Dead air from aligned silences

In `render_episode`, after assembling notes for each bar, assert that at
least one voice has a sounding note (onset <= bar_onset and onset +
duration > bar_onset) at beat 1 of that bar. If both voices are silent
at beat 1 of any bar in the episode, raise `ValueError` naming the bar
number. This covers the aligned-silence scenario without requiring a Rest
type in the domain. Add test `test_render_episode_no_silent_bars`.

### S11 — Hidden fifth at cadential approach

Add a new function `find_hidden_fifths(voice_a: list[Note], voice_b:
list[Note]) -> list[Fraction]`. Returns onset times where both voices
move in the same direction (compared to their preceding notes) and arrive
on a perfect fifth (7 semitones mod 12) or octave (0 semitones mod 12).
Uses the same union-of-onsets sampling as `find_parallels`. Call
`find_hidden_fifths` from `render_episode` immediately after
`find_parallels`; apply the same `substitute_passing_tone` resolution
for each returned onset. Add test `test_find_hidden_fifths_detects_direct_fifth`.

---

## Step 3 — episode_planner.md ✓ Done

- [x] Done

**File:** `docs/Tier3_Specs/episode_planner.md`

**Read first:** `docs/Tier3_Specs/episode_planner.md` (current),
`docs/Tier3_Specs/domain.md`

**Changes required:**

### S12 — Tritone outline in episode fragment

In `fragment_from`, after selecting the candidate degrees (subject_head
or cs_tail), compute the chromatic span of the fragment: for each
consecutive pair of degrees `(a, b)` in the fragment, compute
`abs(degree_to_pitch_class(b, "C") - degree_to_pitch_class(a, "C")) % 12`.
If any consecutive pair spans exactly 6 semitones (augmented fourth /
diminished fifth), reject this fragment and try the other source
(`"cs_tail"` if `"subject_head"` was tried, vice versa). If both sources
produce a tritone span, accept the fragment anyway and log a WARNING naming
the fragment degrees and key. The key used for the chromatic check is `"C"`
(major scale, no accidentals) as a proxy; the actual key varies per episode
but the diatonic interval structure is key-invariant.

Add this logic to the `fragment_from` spec prose. Add test
`test_fragment_from_rejects_tritone_outline`.

---

## Step 4 — entry_planner.md ✓ Done

- [x] Done

**File:** `docs/Tier3_Specs/entry_planner.md`

**Read first:** `docs/Tier3_Specs/entry_planner.md` (current),
`docs/Tier3_Specs/arc_planner.md`, `docs/Tier3_Specs/domain.md`

**Changes required:**

### S10 — Voice crossing from overlapping registers

In `plan_entries`, after deriving the register for each voice via
`arc_planner.register_target`, assert that for every pair of voices
(voice i, voice j) where i < j (i is higher-pitched, j is lower-pitched
by instrument assignment), the minimum MIDI pitch of voice i's register
is strictly greater than the minimum MIDI pitch of voice j's register by
at least 3 semitones. If not, raise `ValueError` naming the two voices
and their computed register bounds. The upstream arc_planner and scoring
are responsible for producing non-overlapping registers; `plan_entries`
enforces this as a precondition, not a correction.

Add this separation check to the `plan_entries` spec prose. Add test
`test_plan_entries_registers_non_overlapping`.

---

## Step 5 — renderer.md ✓ Done

- [x] Done

**File:** `docs/Tier3_Specs/renderer.md`

**Read first:** `docs/Tier3_Specs/renderer.md` (current),
`docs/Tier3_Specs/domain.md`

**Changes required:**

### S03 — False relation at key boundary

In `Renderer.render`, after assembling all notes from all sections
(step 5, before `validate_render`), add a cross-boundary melodic check:
for each voice, find the last note of section N and the first note of
section N+1 (by onset, within the assembled note list). Compute the
chromatic interval between them: `abs(pitch_b - pitch_a) % 12`. If this
equals 1 (augmented prime, i.e. a note chromatically inflected by one
semitone) log a WARNING naming the voice, the bar boundary, and the two
pitches. Do not raise — a false relation is a musical problem, not a
structural error, and the renderer has no authority to reject a valid
FormalPlan. Add test `test_render_logs_false_relation_at_key_boundary`.

### S05 — Cross-section parallel fifth

In `Renderer.render`, after assembling all notes (step 5, same pass as
S03), for each pair of adjacent sections N and N+1, extract the last note
of each voice in section N and the first note of each voice in section
N+1. For each pair of voices (i, j), check: do both voices move in the
same direction from section N to section N+1, and is the interval between
voice i and voice j in section N+1 a perfect fifth (7 semitones mod 12)
or octave (0 semitones mod 12)? If yes, log a WARNING naming the voices,
the bar boundary, and the pitches. Same rationale as S03 — do not raise.
Add test `test_render_logs_cross_section_parallel_fifth`.

---

## Step 6 — problem_scenarios.md ✓ Done

- [x] Done

**File:** `validation/problem_scenarios.md`

**Read first:** `validation/problem_scenarios.md` (current), plus the
rewritten spec files from steps 1–5.

**Change:** Update the verdict line and fix-layer entry for each addressed
scenario. Specifically:

- S01: ADDRESSED — `fill_weak_beats` now rejects augmented-second passing tones
- S02: ADDRESSED — `verify_consonance` called after `apply_treatment`
- S03: ADDRESSED (warning) — `renderer.render` cross-boundary melodic check
- S04: ADDRESSED — register assert (4a) and coincident-onset dissonance check (4b)
- S05: ADDRESSED (warning) — `renderer.render` cross-boundary parallel check
- S07: ADDRESSED — fill-rate assert >= 0.5 for multi-bar episodes
- S08: ADDRESSED — beat-1 sounding-voice assert in `render_episode`
- S10: ADDRESSED — register separation enforced in `plan_entries`
- S11: ADDRESSED — `find_hidden_fifths` called and resolved in `render_episode`
- S12: ADDRESSED — tritone-outline fragment rejection in `fragment_from`
- S13: ADDRESSED — stretto path re-places pitches via `degrees_to_midi` into CS register

Update the summary table verdicts and the disposition paragraph at the end
of technique 4.

Also update `validation/design_validations.md` technique 4 findings table
to change all entries from "GAP" / "PARTIAL" to "ADDRESSED" with a note
"fixed in specs 2026-03-11".

---

## Step 7 — REMOVED

Originally proposed writing to `workflow/todo.md`. Illegal: todo.md is
the player's file; the conductor never writes to it. Residual limitations
(S03/S05 warning-only, S07 fill-rate safety net, S12 tritone fallback)
are already documented in the updated verdicts in
`validation/problem_scenarios.md`.
