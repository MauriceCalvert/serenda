# data/seat_targets/ -- a Form's root-anchor seat targets, by part

A seat target gives the planner a concert MIDI pitch to aim at when choosing a part's chord-root octave. It belongs to the Form. Two Forms can use different anchors while sharing a formation. The file names the part through the owner selector.

A different space from the sounding-centre homes (register authority §4.1): a seat target anchors a root, a home
centres a band.

Loaded by `src/common/seat_targets_load.py` (exact keys, typed values, each refusal with a must-reject fixture);
resolved on the piece's formation (`SeatTargetTable.on`), and read part by part through
`register.span_frame.seat_target`. A part no selector names (an inner part) is refused there: its target derives
from its drawn home, which lands with the home windows (T1; nvoice_parts.md §10.6 item 68).

| File | Named by | Values |
|---|---|---|
| `ear_approved_2v.yaml` | the two spun texture presets (`data/grammars/device_schedule/textures/`), the chromatic probe's authored plan (`realizer.realize_authored`) | 64 / 52, lift 12 (ear-approved; D018 debt at N=2) |
| `gait_2v.yaml` | `gait.gait_parts.SEAT_TARGETS`, read by `gait/gait_parts.py` (the periodic gait) | 67 / 52, lift 0 (ear-approved dance values; D018 debt at N=2) |

The dances' 67/52 are the gait's: its file is `gait_2v.yaml` (since the parts core's K11; design §10.6 item 134).
