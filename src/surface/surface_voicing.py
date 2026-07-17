"""The voicing family -- a shared service injected into ACCOMPANY (surface_algebra.md S4.5).

`VOICER` is the (5) voicing service: a table from a voicing name to a candidate-ordering function.
`voice_led_veto` IS the arioso's `candidate_voicings` verbatim (S7.1): it enumerates the bar chord's
seatings, orders them by voice-leading cost (smoothest first), and the accompaniment loop takes the
first the `find_pair_parallels` authority clears -- the veto lives in the accompaniment (S4.4), the
voicer only orders. A `consonant_line` voicer (the gait bass consonance walk) is the second entry when
a second accompaniment uses it (S7.4); only the exercised entry ships (E007).
"""
from __future__ import annotations

from figuration.arioso_voicing import candidate_voicings

from surface.surface_types import Voicer

VOICER: dict[str, Voicer] = {
    "voice_led_veto": candidate_voicings,
}
