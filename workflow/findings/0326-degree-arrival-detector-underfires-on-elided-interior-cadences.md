---
id: 0326
slug: degree-arrival-detector-underfires-on-elided-interior-cadences
severity: high
disposition: implemented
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

## Analysis — findings-remainder 2026-08-25 (ground truth read; the fix is subtler than "drop the arrest gate")

Read BWV 772 (m1348) note-by-note over its elided G-major midpoint against the detector code.
Three findings sharpen the design and are why this is split to its own session (the handoff's
sanctioned move), not landed here:

1. **The bass tonic lands OFF the downbeat.** At the midpoint the upper voice completes to the
   local tonic G on bar 7 beat 1.0 (`beat_strength 1.0`, `local_degree 1`), but the BASS G arrives
   at bar 7 **beat 1.25** (`beat_strength 0.25`) -- the elision is precisely the subject re-entering
   on the downbeat while the bass resolves just after it. `interior_arrivals` requires a
   **strong-beat BASS** note (`beat_strength >= 0.75`) AND an arrest; this arrival fails the first
   gate before the arrest gate is even reached. So relaxing the arrest gate alone does **not** catch
   it -- the detector is keyed on the wrong voice for an elided close.

2. **The real signal is the SOPRANO arrival + bass 5->1 support, not a bass arrest.** The
   discriminating shape is: the top voice arrives on local degree 1 (or 3) ON a strong beat, with
   the bass supplying local 5->1 into that beat (possibly a beat late). `interpret_cadence.classify`
   already returns PAC/IAC from (approach_deg=5, arrival_deg=1, soprano_deg=1) -- the classifier is
   fine; the SCAN feeds it the wrong anchor. The redesign is in `interpret_cadence_scan`: anchor
   interior arrivals on the metric downbeat's top-voice tonic, read the bass 5->1 across it, and make
   the arrest one *sufficient* signal, not the *necessary* gate.

3. **The leading-tone discriminator only helps in MINOR keys.** In G major the leading tone F# is
   diatonic (`local_inflection = 0`), so "raised leading tone" adds nothing here; it is a signal for
   minor-key interior cadences only. The major-key discriminator must lean on the soprano-to-1
   arrival + bass 5->1 + metric position.

**Flood quantification (why calibration is the work):** for BWV 772, median note = 0.0625 (a 16th),
arrest threshold 5x = 0.3125; strong-beat bass local-5->1 candidates WITHOUT the arrest gate = **4**
(not the ~14 the arrest gate was calibrated against globally) -- and none of the 4 is the target
(off-downbeat) cadence. So the soprano-anchored signal must be measured across all 15 inventions
(recall: each known midpoint dominant cadence must fire) AND the 96 preludes (precision: the 338
arrest-marked cadences must not regress, and a moto-perpetuo span must gain none) before a threshold
is trusted. That is a corpus calibration loop, and it re-writes `tCadence` (a `build_canonical` +
`canonical_certify` rebuild), so it is owed a focused session rather than a tail-of-session change.

**Status: OPEN, analysis advanced.** The classifier is correct; the fix is a soprano-anchored,
arrest-optional rescan in `interpret_cadence_scan.interior_arrivals`, calibrated against the
invention/prelude split above, with the BWV 772 midpoint as the E007 positive fixture and a
moto-perpetuo span as the negative. Not a blocker (the interior-cadence-confirmation design uses the
prelude proxy, operator ruling 2026-08-24).

## Resolution — 2026-08-25 (`s/cadence-elision`)

`interpret_cadence_scan.interior_arrivals` now returns the **union of two arms**, deduped by onset:

- **arrest arm** (`_arrest_arrivals`) — the former detector, byte-unchanged. Preserves the 338
  arrest-marked interior cadences of the prelude slice exactly.
- **elided arm** (`_elided_arrivals`) — recognises an authentic close by voice-leading, no repose
  required: at a strong metric beat where the SOPRANO resolves to the local tonic by step (2→1 / 7→1)
  and the BASS moves local 5→1 across the beat (the bass tonic may lag the downbeat by up to a
  quarter-note — the elision itself). Emits the PAC inputs; `interpret_cadence.classify` names it.

**Why soprano-anchored, not "drop the arrest gate":** the analysis above showed the elided bass tonic
lands OFF the downbeat (BWV 772 b7 beat 1.25), so relaxing the arrest gate alone both misses the target
and floods. Anchoring on the soprano downbeat and requiring the cadential soprano step (the discriminator
that distinguishes a real close from a tonic the soprano merely passes through) is what makes it precise:
it halved the prelude additions (241→124) and collapsed BWV 887's tonic-prolongation cluster (18→2). The
signal is mode-agnostic (in major the leading tone is diatonic, finding point 3), so the elided arm is
deliberately PAC-only — an imperfect close without a repose is left to the arrest arm.

**Calibration (read-only reproduction of the rebuilt `tCadence`, real modified code):**
- RECALL — BWV 772 now records **b7 PAC** in the G-major (dominant) area (the E007 positive), and
  **11/15** inventions gain ≥1 interior cadence (was 3 total across the set, mean 0.2/piece).
- PRECISION — the prelude slice goes 338 → **462 = 338 preserved + 124 elided** (mean 1.29/piece), no
  flood (worst piece +7). The 4 inventions still at 0 (BWV 780/783/785/786) are the run-through
  moto-perpetuo textures where the elided arm correctly stays quiet.

**Reject fixtures (E007)** in `tests/corpus/interpret_cadence_scan_test.py`:
`check_an_elided_authentic_close_fires_without_an_arrest` (positive, the BWV 772 shape),
`check_a_running_tonic_the_soprano_merely_sits_on_is_not_an_elided_close` (negative, moto perpetuo — a
passing 5→1 the soprano does not reach by step gains nothing), and
`check_an_arrest_close_is_not_double_counted_by_the_elided_arm`.

Regenerating `tCadence` is a `canonical_interpret` (separately-invocable Tier-2 pass) + `canonical_certify`
over the existing decorated `canonical.db` — one pass, not a re-import.
