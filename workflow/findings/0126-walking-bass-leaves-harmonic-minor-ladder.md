---
id: 126
slug: walking-bass-leaves-harmonic-minor-ladder
severity: medium
scope: src/figuration/fortspinnung/ (bass_engines, engine)
rules: [L021]
blocked_by: []
disposition: implemented
---

# The walking bass throws when the engine's chord roots leave the harmonic-minor ladder

`bass_engines._seat` builds the walking line's ladder from the CHORD's scale
(harmonic minor for a minor key), then seats the target bass pitch class on it:

```python
def _seat(lad, pc, target):
    rungs = [k for k, m in enumerate(lad) if m % 12 == pc]
    assert rungs, f"bass pc {pc} is not a scale tone of the ladder {lad[:2]}..{lad[-1:]}"
```

But the `descending_fifths` engine, in a minor key, includes the **bVII** chord
(G major in A minor) -- rooted on the **natural-minor** subtonic (pc 7, G), which
is NOT a tone of the **harmonic-minor** ladder (which carries G#=pc 8). So when a
walking leg has to aim at that chord's bass, `_seat` asserts and the render dies.

The engine's chord vocabulary (natural-minor bVII) and the walking ladder's scale
(harmonic minor) disagree about the sixth/seventh degree -- a real scale mismatch,
not a bad input.

## Repro

Put a **walking** leg in the **home** (tonic-minor) position of a minor prelude,
where the full descending-fifths circle -- including its bVII -- is spun:

```python
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.slot_figure import StepFigure
from figuration.fortspinnung.textures import LegTexture
S = StepFigure(slots=True, gain=2)
walk_home = (LegTexture(intensity="walking", figure=S),
             LegTexture(intensity="held", chords_per_lead=4),
             LegTexture(intensity="sparse", chords_per_lead=3),
             LegTexture(intensity="ornament", suspend=True, figure=S),
             LegTexture(intensity="pulse", settle_to="held", solo_tail=1, figure=S))
compose_full_prelude(home=Key(9, "minor"), notes=5, repeats=2, textures=walk_home)
# AssertionError: bass pc 7 is not a scale tone of the ladder [33, 35]..[50]
```

C and G (major homes) render fine; A minor throws. The pre-refactor `evolved`
form kept `walking` on a station leg (the minor dominant, E minor for an A-minor
home), where the visited chords stayed inside that leg's harmonic-minor scale, so
the bug never fired. Finding #0125's leg reorder (open with an expanded static
leg) surfaced it by trying `walking` as the home leg; that form now opens with a
`held` pedal instead (workaround), leaving this latent for any future form that
walks the tonic-minor leg.

## Fix (design)

The walking ladder must admit whatever scale tones the engine's chords actually
root on. Options: build the ladder from the union of the leg's chord pitch
classes (not a fixed harmonic-minor scale); or seat a non-scale bass on the
CHORD-tone ladder (every chord root is a chord tone by definition) rather than
the scale ladder; or have the engine declare the minor mode (natural vs harmonic)
per step so the ladder matches. Any fix must stay R015-clean (weak-slot passing
tones reached and left by step) and ship a rejecting fixture -- a walking line
that steps onto a non-scale, non-chord tone must still throw.

## Resolution

Fixed in s/fixbatch-jul05 (2026-07-05), option (a)/(b) combined. The walking
ladder (`bass_engines._ladder`) now takes an `extra_pcs` set and admits the chord
tones the engine seats or lands on -- the chord's own pcs, the seat pc, and the
next chord's root -- so the natural-minor bVII root (G, pc 7) that the
harmonic-minor scale omits earns a rung, and the seat sounds the ACTUAL chord
root rather than a substituted scale tone (G#). `_seat` keeps its guard (now
"no rung on the ladder"), so a genuinely unseatable pc still throws. A diatonic
engine passes only scale tones, so the ladder is unchanged and the default forms
stay byte-identical (fortspinnung reproduction tests green). Falsifiable fixtures
in `prelude_accompany_test.py`: the A-minor bVII walk renders and its seat sounds
pc 7 (repro); `_seat` rejects a pc absent from the ladder (reject).
