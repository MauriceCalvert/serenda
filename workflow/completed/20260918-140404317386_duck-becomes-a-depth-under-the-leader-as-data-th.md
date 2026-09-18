## 2026-09-18 (14:04) — Duck becomes a depth under the leader, as data; the ride never reached a harpsichord render (#0482)

Operator, 2026-09-18: "in harpsichord renders the follow hand ducks too much", then two rulings --
the -3 dB duck as the HOUSE default everywhere, "ducking must be data in a yaml, adjustable for
each instrument and voice, not hard-coded", and fix the seat/duck stacking now.

BUILT (worktree s/duck-data, uncommitted).

1. The duck is a CONTRAST, not a subtraction. `mix/mix_resolve_reference.py` (new): on the common
   refinement of every voice's lead spans, ref(t) = max seat among the LEADING voices,
   follow(i,t) = min(seat(i), ref(t) - depth(i)), ride(i,t) = follow - seat (relative, because the
   seat is a separate VOLPAN stage). A moment with no leader throws; a ride past DUCK_DB_MIN throws.
   On the harpsichord (seats 0 / -3) the handoff was 8 dB one way and 2 dB the other; it is 3 dB
   both ways. A voice already further back than the depth -- flute_harpsichord's hands at -6/-9 --
   keeps its seat and its ride goes flat, instead of stacking to -9/-12.
2. Every balance number is data. `data/humanisation/balance.yaml` (new) carries duck_depth_db 3.0,
   keyboard_bass_seat_db -3.0, accompanying_keyboard_db -6.0, read by `mix/balance_house.py` (new);
   the two module-private floats in consort_keyboard_seat / consort_accompaniment are gone. The
   depth resolves voice -> consort -> instrument -> house; `ConsortVoice.duck_depth_db` and
   `InstrumentMix.duck_depth_db` are new authorable keys. `DuckTreatment.level_db` became
   `depth_db` (positive); the retired key is refused BY NAME in every consort descriptor. All 18
   consorts rewritten: the three solo rigs author `depth_db: 0.0`, the other fifteen author nothing
   and take the house depth.
3. Tests: `tests/render_duck_depth_test.py` (new, 17) with the must-reject fixtures; the old
   pre-change-resolver ORACLE in consort_duck_exemption_test is deleted and replaced by the
   contrast invariant, parameterised over every shipped consort. 163 pass. Docs updated in the same
   change: render_mix.md 2/2.2/4.3/4.4/5.3, render_mix_model.md, consort_hand_binding.md 8,
   data/consorts/_readme.md, data/humanisation/_readme.md, bowed_string_dynamics.md.

THE SURPRISE (hard stop, way_of_working): the confirming render has NO <VOLENV>, and neither the
new nor the baseline .human.mid carries any control change. exordium_buildmid:117 emits the ride
as CC7 only `if target is not None`; reaper_render:248 builds the VOLENV by STRIPPING CC7 from the
MIDI; --target defaults to None and a harpsichord render never takes one. So the level ride has
never reached a velocity-path render -- spec 5.2 specifies it unconditionally. Filed #0482 (high).
What the operator actually hears between the hands is the -3.0 dB left-hand seat, the -0.35 pan,
and a follow fill of 1.0 against the instrument's 0.92; the velocity trim is inaudible on a
velocity-deaf patch. Fixing #0482 would ADD ducking where he hears none, so it is ear-gated.

DELIVERED for his ear, `d:\downloads\serenda\lh_seat_ab`: toccata_prelude G seed 4 (21 bars, 297
notes, 0 errors), one .human.mid rendered three times at left-hand seats -3.0 / -1.5 / 0.0 --
note-identical, one lever. Awaiting his pick before anything commits.
