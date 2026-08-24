---
id: 0326
slug: degree-arrival-detector-underfires-on-elided-interior-cadences
severity: high
disposition: open
scope: src/corpus/tools/canonical/interpret_cadence_scan.py, src/corpus/tools/canonical/interpret_cadences.py
rules: [E007]
blocked_by: []
---

# The `degree-arrival` cadence detector under-fires on ELIDED interior cadences, so the corpus states ~0 interior cadences for the two-part inventions

## Repro

Read `tCadence` (interior rows, `is_final = 0`) over the 15 two-part inventions of `canonical.db`:

```
BWV772 m1348: final 1  interior 1  keyareas 9
BWV773 m1349: final 1  interior 0  keyareas 5
BWV775 m13:   final 1  interior 0  keyareas 18
...
```

**All 15 inventions carry exactly 1 (final) cadence and ~0 interior** — 3 interior cadences across
the whole set, mean 0.2/piece — despite 4–27 stated key areas each. The clearest case is **BWV 772**
(Invention 1 in C):

```
tKeyArea: b1-2 C major | b3-9 G major (conf 0.172) | b10-11 D minor | ... | b19-22 C major
tCadence: b18 HC in F major (0.6) | b22 PAC in C major (0.9, FINAL)
```

The G-major area over bars 3–9 is the movement's strongest interior area, and BWV 772 has a textbook
**elided authentic cadence in G at its midpoint** (bar 6–7) — the corpus records **no cadence there
at all**.

Contrast the preludes (a continuous 2-voice figuration genre too): 96 movements, **338** interior
cadences (mean 3.5/piece). The detector is not globally broken — it fires ~18× more per prelude than
per invention.

## Root cause

Interior detection is `interpret_cadence_scan.interior_arrivals(rows, bass, median, final.onset,
local)`, called from `interpret_cadences._cadence_rows`. Its own module docstring
(`interpret_cadences.py:4`) states the gate: *"interior cadences in the LOCAL key from the T3 degree,
**at a rhythmic arrest**."* The scan finds an interior arrival only where a note **lengthens past the
movement's median duration** — a rhythmic braking the ear reads as a phrase-end.

An **elided** cadence has no such arrest: in a two-part invention the running 16ths spin straight
through the arrival (the subject re-enters *on* the cadential downbeat), so no note lengthens and the
scan never fires. `interpret_cadence.classify` additionally returns `UNKNOWN` for an arrival it cannot
resolve, and those are skipped (`interpret_cadences.py:95`) — a second filter dropping ambiguous
running arrivals. The net is a detector that reliably catches the FINAL cadence (all 15 inventions
have theirs) and the arrest-marked interior cadences of sectional/homophonic textures, but is
structurally blind to the elided interior cadence that IS the invention idiom.

## Why HIGH, and why the fault is silent

A mine of `tCadence` for any continuous imitative genre reads "≈0 interior cadences" and concludes
the genre does not cadence internally — the exact **wrong** answer, arriving through a layer with no
gate against it. It is the same failure class as
[#0231](archive/0231-detect-cannot-emit-d-modulate-so-a-mined-grammar-disables-modulation.md): a
detector that cannot emit a phenomenon silently erases it from every downstream mine. Here it would
have driven the interior-cadence-confirmation design (`docs/Tier3_Design/interior_cadence_confirmation.md`)
to confirm zero invention arrivals — re-deriving the very monotony the design fixes. That design
sidesteps it by using the **prelude** interior-cadence vocabulary as the invention's proxy (operator
ruling 2026-08-24), so this finding is not a blocker; it is the honest fix owed to the corpus layer.

## Fix

An elision-aware interior-cadence detector: recognise a cadential arrival by its HARMONY and
voice-leading, not by a rhythmic arrest — a local dominant (with its raised leading tone) resolving to
the local tonic, the bass moving 5→1, on a metrically strong beat, **whether or not** the surface
lengthens there. The arrest test becomes one sufficient signal among several, not the necessary gate.
Then re-measure interior-cadence recall against the inventions, whose midpoint dominant cadences are a
known ground truth.

## Reject fixture (E007)

A two-part invention with a known elided midpoint dominant cadence (BWV 772, G major ~bar 6) MUST
produce an `is_final = 0` `tCadence` in the dominant. The current detector produces none — the
fixture fails against today's code (this finding's gap) and must pass after the fix. A negative
fixture: a genuinely non-cadencing moto-perpetuo span must NOT gain a spurious interior cadence from
the relaxed arrest gate.

## Provenance

Found 2026-08-24 mining the prelude interior-cadence vocabulary
(`tools/mine_prelude_cadence.py`, `data/mined/preludes/prelude_interior_cadence.yaml`) for the
interior-cadence-confirmation design. The prelude mine is unaffected (arrest-marked cadences are
richly detected there); the invention floor is what exposed the gate.
