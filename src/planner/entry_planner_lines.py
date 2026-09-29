"""The line/octave assignment per treatment.

Splits out of entry_planner.py under the M008 size law. Maps a voice under a
treatment to the (degrees, pitch_levels) it plays, mirrors the inversion, and
fits each active voice's register before assigning explicit octaves. The
treatment itself is chosen in entry_planner_treatment.
"""

from fractions import Fraction

from common.constants_formation import SIDE_ABOVE
from common.domain import GeneratedSubjectPair, Scoring
from common.domain_formation import Formation
from counterpoint.stretto_tail import StatedLine, companion_line, lead_line, subject_line
from counterpoint.inversion_counter import CounterLine, inversion_counter
from planner.entry_planner_octaves import (
    MIDI_OCTAVE_MAX,
    MIDI_OCTAVE_MIN,
    _degree_octave_midi,
    pl_anchored_octaves,
)
from planner.entry_planner_mirror import mirror_stretto_follower_line


def _inversion_octaves(
    pair: GeneratedSubjectPair,
    key: str,
    register: tuple[int, int],
    instrument_range: tuple[int, int],
) -> tuple[list[int], list[int]]:
    """(inverted_degrees, octaves) mirroring the forward statement
    around its opening pitch (entry_planner.md inversion rule).

    Mirror targets are clamped: candidate octaves outside the
    instrument are excluded, and candidates inside the register are
    preferred -- an unconstrained mirror of a descending subject
    anchored near the apex rides above both."""
    anchor: int = pair.subject_degrees[0]
    inv_degrees: list[int] = [
        ((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees
    ]
    # Forward reference line from the pair's explicit pitch levels
    # (#0011): the register is a soft hint (L003) and the mirror must
    # reflect the pair's true contour, not a greedy re-derivation --
    # assign_octaves also raises when a narrow register contains no
    # octave of the opening degree (e.g. (76, 84) has no D for Dm).
    forward: list[int] = pl_anchored_octaves(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        key=key, register=register,
    )
    anchor_midi: int = _degree_octave_midi(degree=anchor, octave=forward[0], key=key)
    ilo, ihi = instrument_range
    lo, hi = register
    octaves: list[int] = []
    for i, inv_d in enumerate(inv_degrees):
        fwd_midi: int = _degree_octave_midi(
            degree=pair.subject_degrees[i], octave=forward[i], key=key,
        )
        mirror: int = 2 * anchor_midi - fwd_midi
        candidates: list[tuple[int, int]] = [
            (o, _degree_octave_midi(degree=inv_d, octave=o, key=key))
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
        ]
        playable: list[tuple[int, int]] = [
            (o, m) for o, m in candidates if ilo <= m <= ihi
        ]
        assert playable, (
            f"Inverted degree {inv_d} has no octave on the instrument "
            f"({ilo}, {ihi}) in {key!r}"
        )
        in_register: list[tuple[int, int]] = [
            (o, m) for o, m in playable if lo <= m <= hi
        ]
        pool: list[tuple[int, int]] = in_register if in_register else playable
        best_o, _m = min(pool, key=lambda t: (abs(t[1] - mirror), t[0]))
        octaves.append(best_o)
    return inv_degrees, octaves


def _line_for_voice(
    treatment: str,
    pair: GeneratedSubjectPair,
    voice_is_lead: bool,
    delay: Fraction | None = None,
) -> tuple[list[int], list[int]]:
    """The (degrees, pitch_levels) a voice plays under this treatment.

    The pair's explicit pitch levels ARE the validated contour; entry
    octaves derive from them via one anchor octave per voice. Per-note
    greedy octave assignment re-invented the contour and manufactured
    parallels the pair never had.

    Under a DELAYED treatment the LEAD's line does not stop at the subject: its follower is
    still playing, so the lead carries on with cs1's tail (#0500, `counterpoint.stretto_tail`).
    Returning it as ONE longer line is the point -- the octave assignment below seats the
    continuation off the same anchor, on `lead_line`'s one contour (the tail moved into the
    subject's frame, the line the stretto certifier judges), so nothing downstream has to know
    where the join is. `delay=None` reproduces the undelayed line exactly, so every other
    treatment is untouched."""
    if voice_is_lead and delay is not None:
        line: StatedLine = lead_line(
            subject=subject_line(pair), companion=companion_line(pair), delay=delay)
        return list(line.degrees), list(line.pitch_levels)
    if voice_is_lead or treatment == "stretto":
        return pair.subject_degrees, pair.subject_pitch_levels
    if treatment == "mirror_stretto":
        # The follower plays the subject's certified MELODIC inversion (entry_planner_mirror).
        return mirror_stretto_follower_line(pair)
    if treatment == "inversion":
        # The free counter-line against the inverted subject, not the countersubject (#0368).
        counter: CounterLine | None = inversion_counter(pair)
        assert counter is not None, "an inversion entry was planned for a pair that admits none (treatment_for)"
        return list(counter.degrees), list(counter.pitch_levels)
    return pair.cs1_degrees, pair.cs1_pitch_levels


def _first_target(
    *, formation: Formation, voice: int, lead_voice: int, is_lead: bool, lead_first_pitch: int | None,
    cs_anchor: int, lead_drop: int, lead_target: int | None, register: tuple[int, int],
) -> int | None:
    """Where one voice's OPENING pitch aims, or None for its register centre.

    The counter voice anchors a clean interval from the lead's actual opening pitch (not its own
    register centre), on the side the FORMATION seats it: a CS whose part sits above the lead's
    (`Formation.partner_side`: its body's declared order within a body, the part order across bodies,
    nvoice_parts.md S10.6 item 121) rides ABOVE the lead, one below it below. Anchoring below
    unconditionally collapsed the upper voice into the lower's octave whenever the LOWER voice led the
    subject -- the answer's soprano CS must ride above a bass-led subject (invertible counterpoint), not
    under it (register-collision report 2026-07-18). Computed here once, explicitly -- not render-time
    proximity (L025). The lead aims at a pinned `lead_target` when one is given (the peroration
    stretto, ruling (a)), else a `lead_drop` below its register centre, else nowhere in particular."""
    if not is_lead and lead_first_pitch is not None:
        above: bool = formation.partner_side(runner=lead_voice, partner=voice) == SIDE_ABOVE
        return lead_first_pitch + cs_anchor if above else lead_first_pitch - cs_anchor
    if is_lead and lead_target is not None:
        return lead_target
    if is_lead and lead_drop:
        return (register[0] + register[1]) // 2 - lead_drop
    return None


def _fit_and_assign(
    treatment: str,
    pair: GeneratedSubjectPair,
    key: str,
    register: dict[int, tuple[int, int]],
    lead_voice: int,
    cs_voice: int | None,
    scoring: Scoring,
    bar: int,
    cs_anchor: int = 9,
    lead_drop: int = 0,
    delay: Fraction | None = None,
    lead_target: int | None = None,
) -> tuple[dict[int, tuple[int, int]], dict[int, list[int]]]:
    """Fit each active voice's register to its line, then assign explicit
    octaves. Returns the (possibly widened) register dict and octaves.

    `delay` is the delayed treatment's imitation offset and is passed straight to
    `_line_for_voice`, which lengthens the LEAD's line by cs1's tail (#0500). The lead's
    register is therefore fitted to the line it actually plays, continuation included, rather
    than to a statement that stops while its follower is still sounding.

    `lead_target` (the peroration stretto's pinned seat, ruling (a)) is where the LEAD's opening
    aims, in place of the register centre; the follower then aims `cs_anchor` from the lead's
    actual opening as ever. Both voices' registers are widened to hold their aims, because a pinned
    aim is the piece's own measured seat and not the arc's, so the arc's window must not clamp it.
    The planning band still outranks the aim (`pl_anchored_octaves`). None leaves every other entry
    exactly as before."""
    assert scoring.formation is not None, (
        "an entry's countersubject anchors on the side the formation seats it (Formation.partner_side), but this "
        "scoring carries no formation; score the piece from its formation binding "
        "(driver_scoring.scoring_from_formation)")
    fitted: dict[int, tuple[int, int]] = dict(register)
    octaves: dict[int, list[int]] = {}
    voices: list[tuple[int, bool]] = [(lead_voice, True)]
    if cs_voice is not None:
        voices.append((cs_voice, False))
    lead_first_pitch: int | None = None
    for voice, is_lead in voices:
        degrees, pls = _line_for_voice(
            treatment=treatment, pair=pair, voice_is_lead=is_lead, delay=delay,
        )
        inst = scoring.assignments[voice]
        if is_lead and treatment == "inversion":
            inv_degrees, octs = _inversion_octaves(
                pair=pair, key=key, register=fitted[voice],
                instrument_range=(inst.sounding_low, inst.sounding_high),
            )
            octaves[voice] = octs
            lead_first_pitch = _degree_octave_midi(
                degree=inv_degrees[0], octave=octs[0], key=key,
            )
        else:
            target: int | None = _first_target(
                formation=scoring.formation, voice=voice, lead_voice=lead_voice, is_lead=is_lead,
                lead_first_pitch=lead_first_pitch, cs_anchor=cs_anchor, lead_drop=lead_drop,
                lead_target=lead_target, register=fitted[voice])
            if lead_target is not None and target is not None:
                fitted[voice] = (min(fitted[voice][0], target), max(fitted[voice][1], target))
            # The voice's own body planning band (#0079): a keyboard's two
            # hands share one body, so this is the historic piece-wide union
            # (byte-identical); a consort voice rides its own instrument, so
            # the line is anchored inside THAT recorder's compass instead of
            # the consort-wide union it used to overflow (A006, A007 via the
            # single-source Scoring.voice_planning_band).
            band_floor, band_ceiling = scoring.voice_planning_band()[voice]
            octaves[voice] = pl_anchored_octaves(
                degrees=degrees,
                pitch_levels=pls,
                key=key,
                register=fitted[voice],
                first_target=target,
                ceiling=band_ceiling,
                floor=band_floor,
            )
            if is_lead:
                lead_first_pitch = _degree_octave_midi(
                    degree=degrees[0], octave=octaves[voice][0], key=key,
                )
    return fitted, octaves
