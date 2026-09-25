"""The companion (holder) voice (recipe_driven_realizer.md S4.6 / S7.4).

The runner runs the figure; the companion holds the frame the runner braids against (R.roleBraid).
Phase 1's pedal-GATHER companion is a DRONE: the held pedal degree (dominant, degree 5) re-struck
each strike and sustained -- a static pitch, oblique to the runner inside its window, so it forms no
parallel PERFECT by motion there (D013), and whose dissonances the pedal exemption covers (R015
amended). Its ENTRY is another matter: the motion from the previous span's close into its first
strike can parallel, and nothing vetoes it -- a pedal span only LOGS its seam, and only against a
pedal close (`realizer.seam_carry.seam_faults`); the checker's `parallel_perfect` warning is the
backstop (prelude_voices.md S4.7 "One seam carry"). The MOVING companions (`support`,
`peer`) that enumerate chord-tone candidates and veto each via find_pair_parallels (S7.4.1) are a
Phase-3 extension; Phase 1 needs only the drone.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote

# The pedal re-strike period (a half note): the same pitch re-struck and held to the next, so the
# span sounds as ONE continuous pedal on a plucked keyboard (the strike of the figuration_pedal
# renderer, excised at T10).
_DRONE_STRIKE: Fraction = Fraction(1, 2)

# The root-kick re-strike period (a beat: quarter of a 4/4 bar) and note length (a 16th -- a SHORT,
# detached kick, never a sustain). s/violin-capriccio: unlike the drone (fixed pitch, sustained) and
# the walk (voice-led nearest tone), the root kick states THIS bar's chord ROOT, re-struck short --
# the moving circle-of-fifths bass that "kicks off the arpeggio above" (D4: the bass states the root).
_KICK_STRIKE: Fraction = Fraction(1, 4)
_KICK_LENGTH: Fraction = Fraction(1, 16)


def root_kick_bar(
    *, bar_start: Fraction, bar_end: Fraction, root_pitch: int, root_degree: int,
) -> list[RawNote]:
    """One bar of the chord ROOT re-struck SHORT on every beat (`_KICK_STRIKE`), each a 16th
    (`_KICK_LENGTH`) so it detaches -- the staccato bass that launches each arpeggio turn."""
    out: list[RawNote] = []
    strike: Fraction = bar_start
    max_strikes: int = int((bar_end - bar_start) / _KICK_STRIKE) + 2      # L011 iteration bound
    for _ in range(max_strikes):
        if strike >= bar_end:
            break
        out.append((strike, min(_KICK_LENGTH, bar_end - strike), root_pitch, root_degree))
        strike += _KICK_STRIKE
    return out


def drone_bar(
    *, bar_start: Fraction, bar_end: Fraction, pedal_pitch: int, pedal_degree: int,
) -> list[RawNote]:
    """One drone bar: the fixed *pedal_pitch* re-struck each _DRONE_STRIKE and held to the next."""
    out: list[RawNote] = []
    strike = bar_start
    max_strikes = int((bar_end - bar_start) / _DRONE_STRIKE) + 2      # L011 iteration bound
    for _ in range(max_strikes):
        if strike >= bar_end:
            break
        strike_end = min(strike + _DRONE_STRIKE, bar_end)
        out.append((strike, strike_end - strike, pedal_pitch, pedal_degree))
        strike = strike_end
    return out
