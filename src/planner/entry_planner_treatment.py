"""Treatment selection for a planned entry: which contrapuntal device the subject enters under.

Split from entry_planner_lines under M008 (2026-09-17, when #0368 made the inversion a capability). A device is
proposed only where the pair admits it: a stretto needs a certified offset, a mirror stretto a certified inversion
offset, and an inversion a free counter-line constructed against the inverted subject
(counterpoint.inversion_counter).
"""

from fractions import Fraction

from common.domain import DeviceSchedule, GeneratedSubjectPair
from counterpoint.inversion_counter import inversion_counter
from planner.entry_planner_mirror import mirror_stretto_viable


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
    # An inversion sets a free counter-line against the inverted subject (#0368); a pair against whose
    # inversion none constructs and certifies admits no inversion entry, as one without an offset admits
    # no stretto.
    admits_inversion: bool = inversion_counter(pair) is not None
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
            if admits_stretto:
                return "stretto"
            return "inversion" if admits_inversion else "statement"
        if (
            voice_count >= 2
            and admits_inversion
            and dev_index % INVERSION_DEV_PERIOD == INVERSION_DEV_PERIOD - 1  # lawcheck: L028 the pre-L028 rotating inversion schedule, moved verbatim from entry_planner_lines under M008 (#0368); its conversion to a drawn placement is in workflow/todo.md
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
