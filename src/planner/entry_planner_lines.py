"""Treatment selection and the line/octave assignment per treatment.

Splits out of entry_planner.py under the M008 size law. Chooses the
treatment for a span/tension, maps a voice under a treatment to the
(degrees, pitch_levels) it plays, mirrors the inversion, and fits each
active voice's register before assigning explicit octaves.
"""

from fractions import Fraction

from common.domain import DeviceSchedule, GeneratedSubjectPair, Scoring
from planner.entry_planner_octaves import (
    MIDI_OCTAVE_MAX,
    MIDI_OCTAVE_MIN,
    _degree_octave_midi,
    pl_anchored_octaves,
)
from planner.entry_planner_mirror import (
    mirror_stretto_follower_line,
    mirror_stretto_viable,
)


# Development device arc (grounded in the Bach two-part inventions, BWV 775/780):
# the subject re-enters densely under prime + INVERSION (~1/3 of entries, BWV775's
# ~30%), with STRETTO concentrated near the dramaturgic peak. Augmentation and
# diminution are fugue/sinfonia devices -- ABSENT from the two-part inventions --
# so the invention/dialogue arc does not deploy them (a fugue may, on its own band).
INVERSION_DEV_PERIOD: int = 3        # every 3rd development entry inverts (~30%)
STRETTO_DEV_TENSION: float = 0.75    # stretto only near the dramaturgic peak


def certified_stretto_delays(pair: GeneratedSubjectPair) -> list[Fraction]:
    """The pair's certified viable stretto entry delays, best first (highest
    quality, then widest overlap). A DCP subject-library row carries these
    (offset, overlap, quality) certifications; empty for a pair that certifies
    no viable stretto (or a non-DCP pair). These are the offsets the render grid
    seeds from, so the deployed delay is one the DCP sweep proved a real,
    invertible-consonant stretto -- not a beat-grid guess re-judged after the fact."""
    return [
        off for off, _overlap, _quality
        in sorted(pair.stretto_offsets, key=lambda t: (-t[2], -t[1]))
    ]


def stretto_viable(pair: GeneratedSubjectPair) -> bool:
    """Whether the subject admits a stretto entry: the legacy single offset the
    old generator stores once its stretto gates pass, OR the DCP library's
    certified viable offsets (`stretto_offsets`). A DCP pair leaves the scalar
    unset, so viability must read the certified list too, else stretto never
    fires on a certified subject."""
    return pair.stretto_offset is not None or bool(pair.stretto_offsets)


def treatment_for(
    span: str,
    tension: float,
    voice_count: int,
    pair: GeneratedSubjectPair,
    dev_index: int = 0,
    on_structural_arrival: bool = False,
    schedule: DeviceSchedule | None = None,
) -> str:
    """Select the contrapuntal DEVICE the subject enters under (entry_planner.md).

    The development travels the tour keys re-stating the subject densely under a
    device arc: prime between, INVERSION on a rotating ~1/3 schedule
    (INVERSION_DEV_PERIOD), and STRETTO near the climax (STRETTO_DEV_TENSION) --
    the shape a real invention's middle draws (BWV 775/780). Stretto requires a
    viable offset on the pair -- the old generator's single scalar, or the DCP
    library's certified viable offsets (`stretto_viable`).

    A stretto is REFUSED on a structural arrival (a key-area start or cadence): it
    states the subject in BOTH voices, so it has no independent bass to plant the
    arrival's chord root when the subject does not open on it -- the arrival would
    sound unrooted, a fault the pre-grid entry gate cannot see (the harmonic grid
    is planned after entries). There the peak inverts instead; its independent CS
    can carry the root.

    The table PROPOSES; _build_entry's realisation gate disposes: a proposed
    device is admitted only if some anchor candidate renders fault-free, else the
    entry falls back to statement (v1.1 item 2, finding #0009)."""
    admits_stretto: bool = stretto_viable(pair) and not on_structural_arrival
    # The duetto's mirror stretto (bicinium_genre.md Device C/S2.2): the leader states the prime
    # subject, the follower its own melodic INVERSION at a certified delay -- the fourth grail
    # capability, the dramatic apex. Deployed only under the device schedule and only when the pair
    # certifies one; like the self-stretto it states the subject in both voices, so it is REFUSED on
    # a rooting arrival (no independent bass to plant the chord root). Off the schedule this is False
    # for every entry, so the invention's peak is byte-identical.
    admits_mirror_stretto: bool = (
        schedule is not None
        and schedule.deploy_mirror_stretto
        and mirror_stretto_viable(pair)
        and not on_structural_arrival
    )
    if span == "exposition":
        return "statement"
    if span == "development":
        if tension >= STRETTO_DEV_TENSION and voice_count >= 2:
            # The peak deploys the tightest device: the duetto's mirror stretto when scheduled,
            # else a self-stretto if the pair admits one (and the entry is not a rooting arrival),
            # else the subject inverted against itself.
            if admits_mirror_stretto:
                return "mirror_stretto"
            return "stretto" if admits_stretto else "inversion"
        if (
            voice_count >= 2
            and dev_index % INVERSION_DEV_PERIOD == INVERSION_DEV_PERIOD - 1
        ):
            return "inversion"
        return "statement"
    if span == "peroration":
        # The climactic entry driving into the close: the tightest statement (a
        # stretto) when viable and not landing on a rooting arrival, else a plain
        # statement.
        if voice_count >= 2 and admits_stretto:
            return "stretto"
        return "statement"
    assert False, f"Unknown span {span!r}"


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
) -> tuple[list[int], list[int]]:
    """The (degrees, pitch_levels) a voice plays under this treatment.

    The pair's explicit pitch levels ARE the validated contour; entry
    octaves derive from them via one anchor octave per voice. Per-note
    greedy octave assignment re-invented the contour and manufactured
    parallels the pair never had."""
    if voice_is_lead or treatment == "stretto":
        return pair.subject_degrees, pair.subject_pitch_levels
    if treatment == "mirror_stretto":
        # The follower plays the subject's certified MELODIC inversion (entry_planner_mirror).
        return mirror_stretto_follower_line(pair)
    return pair.cs1_degrees, pair.cs1_pitch_levels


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
) -> tuple[dict[int, tuple[int, int]], dict[int, list[int]]]:
    """Fit each active voice's register to its line, then assign explicit
    octaves. Returns the (possibly widened) register dict and octaves."""
    fitted: dict[int, tuple[int, int]] = dict(register)
    octaves: dict[int, list[int]] = {}
    voices: list[tuple[int, bool]] = [(lead_voice, True)]
    if cs_voice is not None:
        voices.append((cs_voice, False))
    lead_first_pitch: int | None = None
    for voice, is_lead in voices:
        degrees, pls = _line_for_voice(
            treatment=treatment, pair=pair, voice_is_lead=is_lead,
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
            # The counter voice anchors a clean interval from the lead's actual
            # opening pitch (not its own register centre), on the side its ROLE
            # demands: a higher-role CS (lower voice index) rides ABOVE the lead, a
            # lower-role CS below. Anchoring below unconditionally collapsed the
            # upper voice into the lower's octave whenever the LOWER voice led the
            # subject -- the answer's soprano CS must ride above a bass-led subject
            # (invertible counterpoint), not under it (register-collision report
            # 2026-07-18). Computed here once, explicitly -- not render-time
            # proximity (L025).
            target: int | None = None
            if not is_lead and lead_first_pitch is not None:
                cs_above: bool = voice < lead_voice
                target = (
                    lead_first_pitch + cs_anchor if cs_above
                    else lead_first_pitch - cs_anchor
                )
            elif is_lead and lead_drop:
                lo_r, hi_r = fitted[voice]
                target = (lo_r + hi_r) // 2 - lead_drop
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
