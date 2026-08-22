---
id: 0315
slug: minuet-gait-not-error-clean
severity: medium
disposition: open
scope: src/gait/renderer.py, src/gait/bass.py, src/gait/gait_span.py, src/gait/dev_span.py, src/composition_model/periodic.py
rules: [D010, E010]
blocked_by: []
---

# The minuet gait surface is not error-clean

The periodic/minuet gait renders with checker **errors** on clean master
(`d1c3923c`), so by E010 (a piece with errors is not fit for audition) the genre
cannot currently be auditioned. This predates the fallback sweep
(`s/fallback-sweep`) and is unrelated to it — it reproduces with `src/gait/bass.py`
reverted to master.

## Repro

```
tests/gait_test.py::check_minuet_gait_renders_fault_clean   (seed 3331, home_key C)
tests/gait_test.py::check_minuet_gait_clean_across_seeds     (seeds 1,7,13,42,99,256,3331)
```

Both assert `errors == []` and both FAIL. Equivalent driver call:
`compose(brief_dict={"genre": "minuet", "seed": 3331, "home_key": "C"}, output_dir=None)`.

## Observed faults (seed 3331)

- `unrooted_arrival` @ bar 1: "structural arrival on the I of C major: the lowest
  sounding note is E, not the root C — the arrival is inverted and does not plant
  its chord."
- `chord_not_stated` @ bar 8 (I of G), bar 15 (IV of C), bar 16 (V of C).
- `unrooted_arrival` @ bar 16 (V of C): "the lowest sounding note is C, not the
  root G."
- `chord_not_stated` @ bar 16 (I of C).

Seed 1 adds `chord_not_stated` at bars 11 (iii) and 12 (vii).

## Root-cause direction (not yet diagnosed)

Two distinct fault families, both bass-placement shaped:

1. **`unrooted_arrival` at structural arrivals** — the gait bass seats an inverted
   chord (third/fifth in the bass) at the piece's opening tonic and at the
   dominant arrival. The bass placement is register-nearest / imperfect-preferring
   (`_gait_bass_pos`) and does not force the ROOT under a structural arrival. A
   structural-arrival gate that pins the root in the bass is the likely fix
   (D010: prevent at source, not defer to the checker).

2. **`chord_not_stated`** — the two-voice gait states only melody + a single bass
   tone per slot, so a triad whose third or fifth never sounds in either voice is
   "planned but not heard." Same class as the two-voice episode residual in
   [[0314]]; a joint per-slot chord-statement guarantee is the shared root.

## Notes

The minuet is a two-voice texture, so a full triad cannot sound in one vertical —
the checker's chord-statement expectation and the gait's voice budget are in
tension, exactly as in #0314. Any fix must decide whether the arrival planting is
a bass-role duty (state the root at arrivals, tolerate incomplete interior slots)
or whether the checker over-fires on two-voice gait the way it once did on
two-voice episodes.
