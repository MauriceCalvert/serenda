---
id: 128
slug: fortspinnung-voiced-dyad-is-a-third-voice
severity: medium
scope: src/composition_model/ (fortspinnung_plan) + src/checker (piece_checker_timeline)
rules: [D008]
blocked_by: []
disposition: wontfix
---

# The voiced fortspinnung prelude is a 3-voice texture the shared 2-voice checker rejects

The fortspinnung tower's voicing spine (`voiced=True`, the shipped/auditioned
default) deepens the static held floors into the **846 sustained dyad** -- "the
latent inner line" (`render_prelude` docstring). Concretely, this packs TWO
simultaneous pitches into the bass track: `voice == 1` sounds a dyad, so the
"bass" is really the two lower contrapuntal strands collapsed into one MIDI
voice. Measured on the C-major grand prelude: voice 1 has **23 simultaneous-onset
dyads + 19 sustain-overlaps** (max 2 notes at once); voice 0 (the figure) stays
strictly monophonic.

serenda's shared pipeline models each voice as a strict **monophonic** line
(`piece_checker_timeline._split_by_voice` *asserts* -- and raises, not reports --
that no two notes in a voice overlap; D008). So routing the voiced prelude
through `compose()` (the FortspinnungModel registry wrapper, item 1a.1) dies in
the checker: the sustained dyad is a third strand the 2-voice contrapuntal model
has no seat for.

`voiced=False` (the tower's bare-root floors, the plan's byte-identity anchor) is
strictly 2-monophonic-voice (zero overlaps) and composes cleanly end to end. So
1a.1 wraps `voiced=False`; the sustained-dyad inner line is a genuine 3-voice
object, which this 2-voice refactor defers.

## Repro

```python
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
ev, *_ = compose_full_prelude(home=Key(0, "major"), voiced=True)
by1 = [e for e in ev if e.voice == 1]
dyads = sum(1 for i in range(len(by1)) for j in range(i + 1, len(by1))
            if by1[i].onset == by1[j].onset)   # > 0: voice 1 is not monophonic
```

Through the wrapper: `compose_fortspinnung(home_key="C")` with `render_tower`
using `voiced=True` raises `AssertionError: check_piece: overlapping notes in
voice 1 ...` from `piece_checker_timeline`.

## Fix (design)

Two honest options, both out of 1a.1's 2-voice scope:

1. **Represent it as 3 voices.** Split the bass dyad into an inner voice
   (voice 1) and a bass voice (voice 2), voice-led across the sustained
   stretches; register the genre as `voice_count: 3` with 3-voice harpsichord
   scoring. This is faithful to the auditioned texture but rides the deferred
   3-voice lift (sinfonias/fugues), and the shared 3-voice counterpoint checks
   will fault a texture not written for them until reconciled.
2. **Keep 2 voices, drop the dyad** (`voiced=False`, the current 1a.1 choice).
   The sustained inner line is lost; the prelude is the pre-spine bare-floor
   version -- thinner than what the operator auditioned.

The operator judges by ear, so which of these the wrapped prelude ships is his
call (surfaced with 1a.1). Any 3-voice fix must ship a fixture (a voiced prelude
that composes with 3 monophonic voices) and must NOT weaken the D008 monophony
assert for the 2-voice models.

## Note

Related: the wrapped `voiced=False` prelude still draws a small number of
non-fatal checker verdicts on the tower's wide-register texture (C major: 1
`parallel_perfect` error + 52 `spacing` warnings; A minor: 13 errors). These are
dashboard observations on notes the tower composed, not wrapper defects; the
composed pitches are byte-identical to the tower. Whether to clean the tower's
2-voice writing to serenda's D013/R016 is a separate, later question.

## Disposition: wontfix (operator ruling 2026-07-06)

The sustained-dyad inner line is a genuine 3-voice object. Faithfully
representing it (option 1) rides the deferred 3-voice lift (sinfonias/fugues)
and would fault against 3-voice counterpoint checks not written for this
texture; dropping the dyad (option 2) is the current shipped `voiced=False`
wrapper. Neither is worth building inside the 2-voice model. The voiced texture
is re-openable when the 3-voice lift lands and the shared 3-voice checker exists
to seat it. Closed wontfix, not deferred-open: there is no 2-voice fix to
schedule. The 3-voice lift owns any future resolution.
