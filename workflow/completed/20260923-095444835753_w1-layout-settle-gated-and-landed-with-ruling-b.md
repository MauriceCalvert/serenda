## 2026-09-23 (09:54) — W1 layout settle gated and landed with ruling (b): measured journey shape

The W1 layout settle (s/w1-layout) was gated and lands together with two changes it surfaced.

GATE. lawcheck is clean on every touched module and M008 is inside the LS3 budgets. validate.py
passes, and 487 targeted tests pass (1 skipped). The confirming compose reproduced LS6 bar for bar
on all five cells (duetto G/1 and C/1000, invention C/1000 1-bar, the 2-bar refusal, sinfonia
C/1000), and every composed cell is error-clean. Over seeds 1 and 1000-1019 the refusals match LS6.

EPISODE FIX (carried from the overnight session). In a two-voice texture a certified carrier takes
every non-prep repetition in one span, but an augment was charged two. The unconsumed span became a
looping free run-on, and W1's longer links grew it. The planner now schedules only transforms the
realising path sounds (episode_planner_schedule.admitted_transforms, gated on carrier_texture).

BOB'S GATE READ, 1: REFUSED. Duetto G/1: "the spacing of entries is not mechanical", so the clock
is gone, but "the first 20 bars never leave G ... 43% of the piece standing still". Sinfonia
C/1000: W8's weave saturation and W3's missing cadences, neither of them W1's.

RULING (B), taken under the unattended delegation on Bob's sentence. The imitative genres' key
journey is placed by the device_grammar slice's MEASURED station shares (entry_spacing.yaml:
first area 0.137, return 0.7913), not 0.35 / 0.80. The code is a new
planner/journey_station_shape.py (journey_shape_for). The executor (base.plan_spine) and the route
guard (journey_mode_balance via draw_route) read the same shape. Every other model keeps
HISTORICAL_SHAPE. Predictions were written before the compose. Three cells matched exactly; duetto
G/1's Bm@24 against a predicted 25 was the prediction's own arithmetic, a clamp misread as a jitter
draw. Every home area holds no panel.

CENSUS (error-clean over composed pieces; master / settle / settle+b): invention C 18/19, 16/18,
18/18. Duetto G 18/19, 16/19, 19/21, and the duetto now refuses nothing. Sinfonia C 21/21 with (b).
The one W6-class error left is duetto G/1001 at bar 36, a same-key D.sequence panel; it is W6
section 3's must-clear set, with the root recorded there.

BOB'S RE-READ with (b): REFUSED, but both faults named on master are gone ("the opening is
crisp"). The rest is owned in the campaign doc, LS10:
- W1 residue: a panel departs with a FULL statement, so same-key restatements repeat a seat. Bach
  departs on a head (fact 4: 24 of 30 runs).
- W2: no build past the far point, and the peroration stretto sits low.
- W3: the arrival inversion is buried.
- Sinfonia: W8's treadmill, and W3's cadences.
Landed as a step on the W4 precedent; the section 5.1 item 2 gate stays NOT MET.

One fixture moved: formal_planner_fixtures walks one development area at a 2-bar subject on the
length floor, because under (b) two middle areas are 8 bars, one short of a sequence panel.
