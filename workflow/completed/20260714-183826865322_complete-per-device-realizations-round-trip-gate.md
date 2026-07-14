## 2026-07-14 (18:38) — Complete per-device realizations + round-trip gate

Fixed the "only 2 devices in the .note" defect the operator caught: the mined
device grammar was discriminating 7 devices in the PLAN but collapsing them to 2
textures (spun/scalar) at realization, so the schedule could not be recovered from
the notes and the round-trip gate was red. Each device now performs its defining
behaviour and leaves a recoverable signature.

REALIZATIONS (src/composition_model/device_schedule_model.py):
- trade -> real carrier-swap: the mined cell hands between the voices
  (spun_gesture, alternating lead_role soprano/bass sub-spans; the BASS runs).
- pedal -> a real held dominant pedal (pedal_degree 5, bass sustains one pc) with
  the harmony MOVING above it (a static (5,)*bars looped the figure -> literal_repeat;
  fixed with a moving cursor progression over the held bass).
- solo -> a single unaccompanied voice (render_body drops v1 in solo bars).
- modulate -> a real key change via a plan_spine override: the schedule-driven key
  journey steps a fifth at each D.modulate and returns home for the close; keys move
  ONLY at modulate, so a key change in the notes is uniquely a modulate.
- spins -> the mined cell over a CONTINUOUS descending-fifths cursor, so a device
  revisited in the same key still differs (no literal repeat, no spurious modulation).

MONOTONOUS BASS fixed as a consequence: the bass walks under spins (6 distinct pcs),
RUNS the figure during the carrier-swap (32 notes vs 4 in the treble), holds a pedal
point (1 pc), is tacet under a solo -- its role varies by device.

ROUND-TRIP GATE (analysis/device_recover.py + tests/device_schedule_roundtrip_test.py):
recover the device chain from the generated .note ALONE (bass-motion / carrier-
migration / held-degree / voice-count / key-shift / cadence signatures) and assert it
equals the planned chain. GREEN across all six devices (seeds: fortspinnung 1000 =
spin/trade/pedal, 1001 = modulate, solo type = solo).

All 5 type genres compose clean (0 errors); 32 device_schedule tests pass. Committed
83968d5. Rendered fortspinnung seed 1000 -> D:/Downloads/prelude_fortspinnung_C_1000.
{flac,mid,trace}.

BOB (perceptual): the piece now has real textural VARIETY where before it was
spin-vs-scale filler -- the cell states, hands between the hands (you hear the figure
drop into the bass), spins down the fifths, gathers onto a dominant pedal, cadences.
The bass is alive. Faults: still harmonically plain (diatonic fifths, no chromatic
bite/suspensions); the cell states/hands/spins but does not DEVELOP (no inversion/
augmentation/fragmentation); the pedal-over-moving-harmony can sound thin. Presentable
as a characterful miniature with a form you can now HEAR device by device.

CHAZ (architectural): the device ISA is now complete -- each device binds a distinct
realisation with a recoverable signature, and the round-trip PROVES the schedule
survives realisation (grammar' == grammar). A002/A003 hold; one executor, the FORM is
data. Remaining debts: (1) imitate is realised as a spin, not real imitation (a proper
two-voice imitative realisation is the next device); (2) the cell does not develop
across sections (fragment/sequence it); (3) sequence.up folds onto sequence.down (same
surface); (4) the round-trip uses the plan's section boundaries (device detection is
from notes, boundaries are given) -- full boundary inference is a later hardening.

NEXT: audition verdict from the operator; then cell development in episodes, a real
imitate realisation, harmonic interest. Not merged to master (ear-gated).
