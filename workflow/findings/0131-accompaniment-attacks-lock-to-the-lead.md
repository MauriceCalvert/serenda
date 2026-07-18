---
id: 131
slug: accompaniment-attacks-lock-to-the-lead
severity: medium
disposition: implemented
scope: src/figuration/fortspinnung (bass_engines attack placement; dialogue follower)
rules: []
blocked_by: []
---

# accompaniment attacks lock to the lead's grid -- the composed "elbows"

## Repro (measured 2026-07-05)

`fortspinnung_C_43.mid` (concert_step, seed 43, ZERO humanisation -- flat
velocity, 100% gates): **68% of bass attacks (123/181) land exactly on a lead
attack**. The real BWV 846 opening (samples/bach/521_bwv0846_01.note, 128
notes, 3 voices): **zero** simultaneous onsets -- Bach staggers every entry
(the held C4 enters on the beat, the held E4 an eighth later, the run alone).

Operator ear-verdicts that isolate this cause: the zero-humanisation render
through the exonerated chain (real Bach through the identical
Zell/Werckmeister/415 chain = "correct") was still "harsh, over-emphasised,
beginner with elbows" -- with velocity flat and gates seamless, the only
emphasis left is the COMPOSED simultaneity: on a harpsichord every
coincident two-note strike is a doubled pluck = an accent. A beginner plays
hands locked; a harpsichordist displaces.

## Cause

The accompaniment engines (bass.py / bass_engines.py: held / sparse / pulse /
walking / ornament) and the dialogue follower place their attacks ON the
metric grid the lead's running 16ths already occupy, by construction. Nothing
in the texture vocabulary can displace an accompaniment attack off the lead's
onset; the humaniser's 28 ms melodic lead only flams the coincidence, it
cannot remove it.

## Fix direction (design, its own session)

~~A displacement scheme~~ -- REJECTED BY EAR (2026-07-05 late): the +1/32
whole-bass displacement preview (`fortspinnung_C_43_stagger.werck3-a415.wav`)
was judged "plinky, harsher" -- shifting attacks off-grid DOUBLES the attack
moments per beat instead of removing emphasis. Bach's actual device is FEWER
attacks: held voices with staggered ENTRIES (each held note attacks once per
half-bar; the run is the only moving voice). Revised direction: reduce
accompaniment attack DENSITY -- longer holds, single broken entries,
pulse/walking reserved for moments that earn them -- composed, deterministic,
per-texture data (A003), not a humaniser nudge and not displacement.
Related same-evening measurement: ours 22 attacks/bar vs 846's 16.

## Progress (data change IN, EAR-GATE pending)

Applied the fewer-attacks direction to the shipped default forms (the genre's
seed picks `concert`/`concert_step`, not `grand`): the two INTERIOR dialogue
followers dropped `sparse` (2 attacks/chord) -> `held` (1) in
`src/figuration/fortspinnung/forms.yaml`, so the accompaniment holds under the one
running line instead of doubling its grid on every off-beat; `pulse` stays
reserved for the lock (the arrival earns the drive). Composed, deterministic,
per-texture DATA (A003) -- not a humaniser nudge, not displacement (the +1/32
displacement was ear-rejected 2026-07-05).

Measured effect (C/Am/C seeds 42/42/47): accompaniment attacks 8.2 -> 7.6 /bar;
the share of accompaniment attacks landing on a lead attack (the "doubled-pluck
accent") 70% -> 62%. Fault-neutral (no new errors; the residual `parallel_perfect`
are the pre-existing classic-broken-bass ones filed as #0141). Total attacks
21 -> 20 /bar -- the lead's running 16ths (~12.5/bar) are the prelude's defining
surface and are intrinsic, so the accompaniment cannot fall to 846's 16-total
without going threadbare. This is a CONSERVATIVE first step that reduces the
elbows without gutting the texture. EAR-GATE: the operator auditions vs the
2026-07-05 map and rules how much further to hold; kept OPEN pending that verdict.

## Resolution

The EAR-GATE closed: the operator ACCEPTED the held-follower fix (the conservative
fewer-attacks step described in Progress above). The change is landed on `master`
in `src/figuration/fortspinnung/forms.yaml` -- the two interior dialogue followers
of both shipped default forms (`concert`, `concert_step`) carry
`intensity: held` (1 attack/chord) in place of the former `sparse` (2), each tagged
with a `#0131:` rationale comment (forms.yaml lines 153-163 and 193-199). `pulse`
stays reserved for the arrival lock. No further code change is required; this
disposition flip records the operator's acceptance of the shipped design.

Falsifiable check (ranking-invariant of the design, not a byte-compare with past):
`src/figuration/fortspinnung/forms.yaml` shows the `concert`/`concert_step` interior
dialogue followers as `intensity: held`, never `sparse`; the pieces still compose
fault-neutral (the residual `parallel_perfect` are the pre-existing classic-broken-bass
ones filed as #0141, not introduced here).
