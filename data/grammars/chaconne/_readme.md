# grammars/chaconne

**The solo string chaconne's rules.** A chaconne is a solo line over an implied harmonic ground, statement after
statement. The `ground_line` line engine of the `solo_line` Form reads these rules (`docs/Tier3_Design/chaconne/_readme.md`
§8.9). `composition_model/ground_line_rules.py` loads the slice; `tests/ground_line_rules_test.py` and
`tests/ground_line_harmony_test.py` hold it.

**Authored from one movement.** The study (§1–§3) measured the one solo-string chaconne in the corpus. Each value
here is a RECORD held by `composition_model/solo_line_frame_records.py`. A value from that movement enters through
`door: ruling`, tagged C4 (the operator's ruling that the second sources serve as inspiration). A value the source
cannot supply enters through `door: provisional`, tagged C-S1. Each file quotes its rulings in its own header.
`_population.yaml` names the catalogue the piece-free valve keeps out of every `value`.

| File | What it decides | Design section |
|---|---|---|
| `form.yaml` | the metre; the statement (four bars, entering on beat 2) and the count of sixteen; the three sections by mode (home, parallel, home: 8, 5, 3); the reprise of statement 1 as statement 16; the ARC, one row per statement naming its rate, texture, ground family and any high point; the high points as semitones below the compass top and where one sounds; the floor at the lowest open string; the ordinary ceiling above the highest open string; the bass octave | §3.1, §7, §8.5 |
| `ground.yaml` | the eight windows of a statement and its cadence on the tonic; the ground FAMILIES (T theme, L lament, C chromatic, R rising, P pedal, H hinge), each a pool of bass paths in semitones above the tonic, each option naming the modes it serves | §3.2, §8.7 |
| `harmony.yaml` | the chord over each window, derived from the bass path: the cadence, the approach, a pedal, a leading tone, a chromatic descent, the rule of the octave by mode and direction, a leap, a repeat | §8.2 |
| `texture.yaml` | the five RATES as beat rhythms; the stop share by texture; where stops fall; the stop sizes and the double-stop intervals; the arpeggiation and bariolage patterns | §3.3, §3.5, §8.3 |
| `figure.yaml` | a fresh contour on every moving beat; the window's bass as its lowest note; the contour POOLS per rate, weighted by count | §8.4 |
| `similarity.yaml` | the run of shared tokens at which the checker refuses a piece as a copy of the source (12) | §8.6 |

Every value is key-free and instrument-free: degrees count from the tonic of the statement's mode, and pitches from
the instrument file's open strings and compass. The loader refuses a slice whose files disagree. Its tests name the
ten disagreements it must refuse.
