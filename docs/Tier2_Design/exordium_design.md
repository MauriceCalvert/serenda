# Exordium Design

*Design document. Scope: 2-voice imitative genres (invention, fugue_2).
3-4 voice fugue exposition is deferred — clean seams are left for it.
Last updated: 2026-03-21.*

---

## 1. What this document adds

The existing system generates a piece that starts with a solo subject
statement followed by an answer at the 5th (tonal or real), with an
optional codetta between them. This covers one exordium pattern.

This document adds:

- **Octave answers** for inventions. The answer is the subject
  transposed down (or up) by an octave, staying in the tonic key.
- **Answer interval as a genre/brief parameter**, replacing the
  implicit assumption that all answers are at the 5th.
- **Key journey adjustment** so that octave-answer expositions do
  not falsely claim the exposition visits the dominant.
- **Architectural seams** for future extension to 3-4 voice fugue
  expositions, free accompaniment during the solo, and
  counter-expositions.

Nothing else changes. The codetta mechanism, the subject generator,
the CS generator, the rendering pipeline, and the formal plan
structure are all unaffected.

---

## 2. The two exordium patterns (2-voice)

### Pattern A: Answer at the 5th (fugue standard)

```
Bar 1-2:   Voice 0 states the subject in the tonic (I).
           Voice 1 is silent.
Bar 2-3:   Optional codetta (1-2 bars). Voice 0 alone.
Bar 3-5:   Voice 1 enters with the answer in the dominant (V).
           Voice 0 plays the counter-subject against the answer.
```

The answer is a tonal or real transposition of the subject to the
dominant. Tonal answers apply a mutation at the tonic-dominant
boundary (subject_architecture.md §10). The codetta reorients the
harmony from the subject's closing chord to the answer's opening
chord when needed.

**Key during exposition:** The exposition spans two key areas — I
then V. The key journey's first stop after I is V, which coincides
with the answer entry. This is the current behaviour and is correct
for this pattern.

**Used by:** `fugue_2` (mandatory), `invention` (when answer_interval
is 5).

### Pattern B: Answer at the octave (invention standard)

```
Bar 1-2:   Voice 0 states the subject in the tonic (I).
           Voice 1 is silent.
Bar 3-4:   Voice 1 enters with the answer in the tonic (I),
           one octave lower.
           Voice 0 plays the counter-subject against the answer.
```

The answer is the subject transposed down by an octave. No pitch is
altered. No tonal mutation. No mutation zone. The answer_type field
is suppressed (neither "tonal" nor "real" — it is "octave").

**Key during exposition:** The entire exposition stays in I. There
is no key change until the first episode. The key journey must not
place its first departure during the exposition.

**Codetta:** Rarely needed. The answer's opening harmony is
identical to the subject's (same key, same degrees, different
octave). A codetta is generated only if the registral gap between
the subject's closing note and the answer's opening note in the
other voice would produce a voice-crossing or range violation.
The brief can still force or suppress the codetta as before.

**Used by:** `invention` (when answer_interval is 8).

---

## 3. New parameter: answer_interval

Added to the genre YAML schema (subject_architecture.md §7) and to
the brief schema.

| Field | Type | Values | Default |
|---|---|---|---|
| `answer_interval` | int | `5` or `8` | `5` |

**Meaning:**

- `5`: the answer enters a diatonic 5th above (or 4th below) the
  subject's opening degree. Standard fugal answer. Tonal/real
  distinction applies. Key changes to V during the exposition.
- `8`: the answer enters an octave below (or above) the subject's
  opening degree. Same key throughout. No tonal mutation.

**Genre defaults:**

| Genre | answer_interval |
|---|---|
| `invention` | `8` |
| `fugue_2` | `5` |

The brief can override: `answer_interval: 5` in an invention brief
produces a fugal-style invention (Bach Invention 1, BWV 772, works
this way). `answer_interval: 8` in a fugue brief is unusual but
not forbidden.

**Downstream consequences of answer_interval = 8:**

1. `answer_type` is forced to `"octave"`. The tonal/real distinction
   does not apply. `detect_answer_type` is not called. No mutation
   point is computed.

2. The answer degree sequence is identical to the subject degree
   sequence. No degrees are altered.

3. The answer is placed one octave below (if subject is in voice 0)
   or one octave above (if subject is in voice 1). Octave placement
   uses the instrument profile's range — the answer must fit within
   the other voice's register.

4. The CS is designed against the subject as before. Invertibility
   at the specified Jv still applies. The CS must work both above
   and below the subject. Nothing changes in pair design.

5. Stretto checking: subject against subject at the stretto offset
   is unchanged (same degrees, octave apart). Subject against tonal
   answer is not applicable — there is no tonal answer. Only one
   stretto check is needed instead of two.

---

## 4. Key journey adjustment

### The problem

The genre YAML currently stores a static key journey:

```yaml
key_journey_major: [I, V, vi, ii, I]
```

The skeleton builder reads this list and assigns keys to slots in
order. The first two stops (I, V) fall during the exposition. This
is correct when answer_interval is 5 — the answer enters in V. But
when answer_interval is 8, the answer enters in I. The exposition
is entirely tonic. Assigning V to an exposition slot is wrong.

### The fix

The key journey describes the **development and peroration**, not
the exposition. The exposition's key(s) are determined by
answer_interval:

- answer_interval = 5: exposition keys are [I, V].
- answer_interval = 8: exposition keys are [I, I].

The skeleton builder derives the exposition keys from
answer_interval. It then reads the development journey from the
genre YAML. The full piece key sequence is:

```
exposition_keys + development_journey + [I]
```

The genre YAML field is renamed to make this clear:

```yaml
# OLD (ambiguous — does it include the exposition?)
key_journey_major: [I, V, vi, ii, I]

# NEW (unambiguous — development only, tonic return appended)
development_journey_major: [V, vi, ii]
development_journey_minor: [III, v, iv]
```

The skeleton builder constructs the full journey:

```
answer_interval = 5:
  [I, V] + [V, vi, ii] + [I]  →  [I, V, V, vi, ii, I]
  (exposition enters V; development starts in V)

answer_interval = 8:
  [I, I] + [V, vi, ii] + [I]  →  [I, I, V, vi, ii, I]
  (exposition stays in I; first departure is the first episode)
```

The `scope` field still governs how many stops from the development
journey are used (truncate_journey is applied to the development
journey, not the full sequence).

---

## 5. Changes to answer_type

The `answer_type` field currently has two values: `"tonal"` and
`"real"`. A third value is added:

| Value | When | Mutation | Key change |
|---|---|---|---|
| `tonal` | answer_interval=5, subject crosses tonic-dominant boundary | Yes, one point | I → V |
| `real` | answer_interval=5, subject stays within tonic region | No | I → V |
| `octave` | answer_interval=8 | No | None (I → I) |

When answer_interval is 8, `detect_answer_type` is bypassed and
answer_type is set to `"octave"` unconditionally.

The answer generator receives answer_type. When answer_type is
`"octave"`:
- Degree sequence = subject degree sequence (no alteration).
- Octave = subject octave ± 1 (direction determined by voice
  assignment: if subject is voice 0, answer is voice 1, placed
  one octave lower).
- No codetta is generated unless the brief forces it or a range
  check fails.

---

## 6. Genre YAML changes

### invention.genre.yaml (revised)

```yaml
name:                invention
composition_model:   imitative
default_affect:      Freude
metre:               [4, 4]
voice_count:         2
subject_length_bars: [2, 2]
inversion_distances: [7]
stretto:             expected
opening_degree:      1
harmonic_rhythm:     bar
scope:               medium
codetta:             optional
subject_modulates:   false
opening_octave:      5
answer_interval:     8

development_journey_major: [V, vi, ii]
development_journey_minor: [III, v, iv]

archetype_bias: [scalar, sequence, triadic, compound]

instrument_profile:
  name:          harpsichord
  max_leap:      12
  requires_rest: false
```

### fugue_2.genre.yaml (revised)

```yaml
name:                fugue_2
composition_model:   imitative
default_affect:      Klage
metre:               [4, 4]
voice_count:         2
subject_length_bars: [3, 3]
inversion_distances: [7]
stretto:             required
opening_degree:      1
harmonic_rhythm:     half_bar
scope:               extended
codetta:             optional
subject_modulates:   false
opening_octave:      5
answer_interval:     5

development_journey_major: [V, vi, ii, IV]
development_journey_minor: [III, VII, v, iv]

archetype_bias: [triadic, chromatic, compound]

instrument_profile:
  name:          harpsichord
  max_leap:      12
  requires_rest: false
```

---

## 7. What does not change

- **Subject generator.** The subject is generated before the answer
  interval is applied. The subject's own constraints (zones, degrees,
  stretto, invertibility) are independent of the answer interval.
  One difference: when answer_interval is 8, only one stretto check
  is needed (subject vs subject) instead of two (subject vs subject
  + subject vs tonal answer). This simplifies the kopfmotiv filter
  in sg_kopfmotiv.py — fewer candidates are rejected.

- **CS generator.** The CS is designed against the subject. The
  answer interval does not affect invertibility requirements or
  the CS derivation strategy.

- **Codetta mechanism.** Unchanged. The codetta decision (generate
  or skip) is still based on harmonic reorientation need. For
  octave answers, the need is almost always absent, so the codetta
  will be skipped in most cases. The mechanism itself is untouched.

- **Renderers.** Entry renderer, episode renderer, cadence renderer
  are all unchanged. The entry renderer already transposes degrees
  to a local key and places octaves from the instrument profile.
  An octave answer is just a transposition to the same key at a
  different octave — no new rendering logic.

- **Formal plan structure.** FormalPlan, EntrySpec, EpisodeSpec,
  CadenceSpec are unchanged. The entry spec for an octave answer
  has `key = home_key` and `treatment = "statement"`, which are
  already valid values.

---

## 8. Seams for future extension

The following are explicitly deferred. The architecture must not
prevent them; no code should assume the 2-voice cases are the
only possibilities.

### 8.1 Solo accompaniment (silent | free | pedal)

When voice_count > 2, voices not yet entered may play free
counterpoint or a pedal during the solo subject statement. This
requires a new genre YAML field:

```yaml
# DEFERRED — not implemented
solo_accompaniment: silent    # silent | free | pedal
```

When implemented, the opening generator produces free-voice material
using the constrained-search mechanism already designed for pedal
points (design.md §4.7). The current system always uses `silent`
and this field is not read.

### 8.2 Entry order (3-4 voice fugue)

The order in which voices enter the exposition is a list of
(voice_index, role) pairs:

```yaml
# DEFERRED — not implemented
entry_order:
  - [0, subject]
  - [1, answer]
  - [2, subject]
  - [3, answer]
```

For 2-voice genres, entry order is always `[[0, subject], [1, answer]]`
and is not stored — it is implied by voice_count and answer_interval.

### 8.3 Counter-exposition

A second round of entries where roles are swapped (voices that
carried the subject now carry the answer). This adds slots to
the exordium region of the skeleton.

```yaml
# DEFERRED — not implemented
counter_exposition: false    # true | false
```

### 8.4 Bridge passages

Short (1-2 bar) connecting passages between exposition entry-pairs
in 3+ voice fugues. These are micro-episodes: skeleton slots of type
"episode" with `rhetorical_function: exordium`. No new section type
is needed.

### 8.5 answer_interval extensions

Other answer intervals are historically attested but not supported:

- `4` (answer at the 4th) — some canzonas and ricercars.
- `1` (answer at the unison) — some canzonas.
- `2` (answer at the 2nd) — rare, usually a special effect.

The field is an int, not an enum, so these values can be added later
without schema changes. Validation currently rejects anything other
than 5 or 8.

---

## 9. Implementation plan

### Phase 1: Genre YAML and brief resolver

1. Add `answer_interval` to the genre YAML schema
   (subject_architecture.md §7).
2. Update `invention.genre.yaml`: add `answer_interval: 8`,
   rename `key_journey_major` → `development_journey_major`,
   rename `key_journey_minor` → `development_journey_minor`,
   remove the leading I and trailing I from the lists.
3. Same for `fugue_2.genre.yaml` with `answer_interval: 5`.
4. Update `brief_resolver.py` to read `answer_interval` and
   resolve it (brief value if present, else genre default).
5. Update `domain.py`: add `answer_interval: int` to
   `ResolvedBrief`.

### Phase 2: Answer type derivation

1. In `sg_generate.py` (or wherever `detect_answer_type` is
   called): when `answer_interval == 8`, set `answer_type` to
   `"octave"` and skip mutation point detection.
2. Add `"octave"` to the `answer_type` vocabulary in
   definitions.md.
3. In the answer generator: when `answer_type == "octave"`,
   return the subject's degree sequence unaltered, placed one
   octave lower (or higher, depending on voice assignment).

### Phase 3: Key journey

1. Rename the genre YAML fields as described in §4.
2. Update `key_journey_resolver.py` (or the skeleton builder,
   when built) to construct the full journey from:
   - exposition keys (derived from answer_interval)
   - development journey (from genre YAML, truncated by scope)
   - tonic return [I]
3. Update tests for `resolve_journey` and `truncate_journey`.

### Phase 4: Stretto simplification (optional)

When `answer_interval == 8`, the kopfmotiv filter in
`sg_kopfmotiv.py` currently runs two stretto checks:
subject vs subject, and subject vs tonal answer. With octave
answers, there is no tonal answer — only subject vs subject is
needed. This is a minor optimisation that may produce more
kopfmotiv candidates (fewer are rejected). Low priority.

---

## 10. What this enables musically

With answer_interval = 8, an invention exposition sounds like this:

- The soprano plays the subject. The listener hears the theme.
- The bass enters with the exact same theme, one octave lower.
  The listener recognises it immediately — same rhythm, same
  intervals, same character, lower register.
- The soprano plays the CS against the bass's subject. The two
  voices are now both active.
- Development begins. The first episode is the first moment the
  music leaves the home key.

This is the standard Bach invention opening. BWV 772 (C major)
works exactly this way: soprano states the subject bars 1-2, bass
enters bar 3 with the subject at the octave, soprano plays a free
countersubject above it.

With answer_interval = 5, the same invention sounds different:

- The soprano plays the subject in C major.
- The bass enters with the subject transposed to G major (the
  dominant). The listener hears a closely related but
  harmonically shifted version.
- The soprano plays the CS against the bass's answer.
- The exposition itself has already visited two keys (C and G).

Both are valid. The choice is a genre-level stylistic decision,
now exposed as a parameter rather than hardcoded.

---

*End of design document.*
