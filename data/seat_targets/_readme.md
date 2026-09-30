# data/seat_targets/ -- a Form's root-anchor seat targets, by part

A **seat target** is the concert MIDI a part's chord root is seated nearest when the planner and the render choose
its octave (docs/Tier3_Design/nvoice_parts.md §3.3). It is a FORM fact, never the formation's: the prelude's 64/52
and the dance's 67 are different Forms on one formation. A file names each target by owner **selector**
(`first_in_order`, `foundation`: `constants_texture.OWNER_SELECTORS`), so one file serves every formation a Form
runs on (the keyboard's `upper`/`lower`, duo_2's `line_1`/`line_2`; design §10.6 item 45), and the **principal
lift**: the semitones a principal sits above its target when it is the upper line over a runner below.

A different space from the sounding-centre homes (register authority §4.1): a seat target anchors a root, a home
centres a band.

Loaded by `src/common/seat_targets_load.py` (exact keys, typed values, each refusal with a must-reject fixture);
resolved on the piece's formation (`SeatTargetTable.on`), and read part by part through
`register.span_frame.seat_target`. A part no selector names (an inner part) is refused there: its target derives
from its drawn home, which lands with the home windows (T1; nvoice_parts.md §10.6 item 68).

| File | Named by | Values |
|---|---|---|
| `ear_approved_2v.yaml` | the three spun texture presets (`data/grammars/device_schedule/textures/`), the chromatic probe's authored plan (`realizer.realize_authored`) | 64 / 52, lift 12 (ear-approved; D018 debt at N=2) |
| `gait_2v.yaml` | `gait.gait_parts.SEAT_TARGETS`, read by `gait/gait_parts.py` (the periodic gait) | 67 / 52, lift 0 (ear-approved dance values; D018 debt at N=2) |

The dances' 67/52 are the gait's: its file is `gait_2v.yaml` (since the parts core's K11; design §10.6 item 134).
