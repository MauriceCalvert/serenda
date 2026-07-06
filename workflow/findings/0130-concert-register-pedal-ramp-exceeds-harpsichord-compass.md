---
id: 130
slug: concert-register-pedal-ramp-exceeds-harpsichord-compass
severity: medium
disposition: open
scope: src/figuration/fortspinnung (register profile + pedal ramp + head gate)
rules: [L003, L025]
blocked_by: []
---

# concert register + pedal ramp + wide seed-picked heads exceed the harpsichord compass

## Repro

On master (@9c0e106; confirmed in the main checkout -- NOT introduced by the
per-leg engine branch):

```python
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
ev, _p, head, _e = compose_full_prelude(home=Key(0, "major"), voiced=False,
    bass_climax=True, applied=True, form=load_form("concert"),
    final_repeats=1, seed=47)
max(e.midi for e in ev)   # 91 (G6); 5 events above 89
```

The wrapped genre surfaces it as checker hard faults: `range: pitch 91
outside [29, 89]` (e.g. `fortspinnung_C_43` in Downloads, 2026-07-05). A
10-seed sweep of home C: roughly half the seeds overshoot -- concert seeds
47/48/50 top out at 91; concert_step seeds 42/44 reach 93 (A6), 43/45/51
reach 91. All overshoots sit in the dominant-pedal build (the ramp region).

## Cause

The tower has NO physical-compass concept. The `concert` register profile is
a soft target by design (operator ruling 2026-07-05: tessiture are targets,
not clamps), and `prelude.pedal_ramp_anchor` lifts the figure's anchor to
`soprano_anchor + 9` (= 79) across the build. A head whose bar-walk reaches
~+12 above its seat -- exactly the wide heads the gate's distinct-pitch floor
favours (#0125 Goodhart pressure) -- then tops out at 91-93, above the
harpsichord's F6 (the compose() checker compass ceiling 89). Nothing between
the head gate and the checker knows the instrument's physical bound, so
physically unplayable notes reach the engraved score; L003 says range is a
HARD physical bound at realisation (born-in-compass).

## Candidate fixes (design decision, not a patch)

1. **Gate-level headroom (preferred shape):** the head gate gains a compass
   criterion -- a candidate must stay within the physical compass under the
   MAXIMUM anchor the piece will use (the ramp top), computed per form. Pure
   selection among heads (L025-clean: no note is moved), and the soft-target
   ruling is untouched (the register still guides; the compass is the
   instrument's physical fact, not a tessitura preference).
2. Lower the ramp height / arch so `anchor + max head reach <= compass`
   (changes the approved climax sound -- needs the ear).
3. An explicit `compass` field on the register profile, asserted at
   realisation (throw -> feeds back to the gate; no silent exclusion).

Whichever is chosen must NOT clamp or transpose sounded notes (D008/L025:
generators construct correct output; no nearest-pitch repair).
