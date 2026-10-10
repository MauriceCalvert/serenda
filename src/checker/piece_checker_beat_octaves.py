"""D013's METRIC arm: octaves on consecutive BEATS (W4), and parallels on the metric grids (the
metric class) -- what D013's note-to-note walk cannot see.

D013 (`piece_checker_parallels`) judges two consecutive COMMON OFFSETS, so one passing note between
two perfects breaks the pair, and it exempts contrary motion by design. A perfect on one beat
followed by a perfect on the next, with a voice moving between them, is therefore invisible to it
at every seat. This module samples each voice pair on the metre's grids (`theory.metre_beats`, the
one beat model: every quarter of 4/4, every eighth of 3/8, every dotted quarter of 12/8, and the
beat's first subdivision) and holds two rules over them.

W4 (`beat_octaves`, fingerprints_w4_octaves.md): two successive BEAT verticals that are both a
perfect octave/unison class while at least one voice changed pitch -- similar, contrary or oblique,
with any notes between. A HELD octave (neither voice changed pitch, whatever figure it made between
the beats) is one sonority and is not a fault. An OPEN beat (either voice silent) yields no
vertical, so it breaks the chain. ONE predicate, three consumers (L017): the checker walk
(`_check_beat_octaves`, a WARNING by the 2026-09-18 ruling), the seats that PRICE the class
(`find_pair_beat_octaves`, the sibling of `find_pair_parallels`; its faults keep the default
severity and a seat counts them) and T3's census (`analysis.harmony.beat_verticals`).

The METRIC CLASS (`metric_parallels`, docs/Tier4_Specs/metric_parallels.md, delegated rulings
2026-09-25): a grid pair -- two points exactly one BEAT or one SUBDIVISION apart, both voices
sounding at both -- in which BOTH voices changed pitch CLASS and which is either D013's
similar-motion perfect (`is_parallel_perfect_pair`, the spine) or contrary octaves (the partner).
Held, oblique, contrary-fifth and pitch-class-static pairs are never in it. One member per (voice
pair, ARRIVAL) -- the arrival being the two notes sounding at t2, the audible event; the earliest
grid point sampling it names it, the beat on a tie. `find_pair_metric_parallels` is the whole
class, the one a pricing seat reads (the design's C2 was analysed and not built; since G3d.2p the
scarlatti `beat_bass` line search prices it with `find_pair_beat_octaves`, through
`surface.surface_beat_bass_price`); the checker's kind
(`_check_metric_parallels`) reports the class MINUS every arrival a sibling already reports (D013's
`parallel_perfect` or W4's `beat_octaves` into those same two notes), so it never names an event a
sibling names, and names each of its own once. (D013 and W4 can still both name one beat-grid
octave: that overlap predates this kind and is theirs.) Both read one walk, `metric_members`, the
class as a public record (`MetricMember`: t1, t2, the grid, the four notes, `reported`). Motion is
read on PITCH levels, never degrees.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_CLASS, PIECE_OCTAVE_SEMITONES
from common.domain import Note
from common.ticks import Ticks, of_ticks
from theory.metre import beat_length
from theory.metre_beats import grid_onsets_in_range, subdivision_length

from checker.piece_checker_applicator import _all_voice_pairs, verticals_for_pair
from checker.piece_checker_faults import MetricMember, PieceFault, VerticalPair
from checker.piece_checker_parallels import _pair_parallels_from_verticals, is_parallel_perfect_pair
from checker.piece_checker_render import midi
from checker.piece_checker_timeline import _walk_ticks

KIND: str = "beat_octaves"
METRIC_KIND: str = "metric_parallels"
# How two voices got from one beat vertical to the next (T3's four names).
MOTIONS: tuple[str, ...] = ("held", "oblique", "similar", "contrary")


def motion_name(*, a1: int, b1: int, a2: int, b2: int) -> str:
    """How voice a (a1 -> a2) and voice b (b1 -> b2) moved, in MIDI pitches: `held` when neither
    changed pitch, `oblique` when exactly one did, else `similar` or `contrary` by direction."""
    da: int = a2 - a1
    db: int = b2 - b1
    if da == 0 and db == 0:
        return "held"
    if da == 0 or db == 0:
        return "oblique"
    return "similar" if (da > 0) == (db > 0) else "contrary"


def is_beat_octave_pair(*, a1: int, b1: int, a2: int, b2: int) -> bool:
    """Two beat verticals (a1, b1) -> (a2, b2) are the W4 class: BOTH a perfect octave/unison class
    and at least one voice changed pitch. Direction is not tested -- similar, contrary and oblique
    all count; a held octave does not."""
    return ((a1 - b1) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
            and (a2 - b2) % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
            and motion_name(a1=a1, b1=b1, a2=a2, b2=b2) != "held")


def is_metric_parallel_pair(*, a1: int, b1: int, a2: int, b2: int) -> bool:
    """Two grid verticals (a1, b1) -> (a2, b2) are the METRIC CLASS: both voices changed pitch
    CLASS, and the pair is D013's similar perfect (the spine, verbatim) or contrary octaves (the
    partner). The pitch-class clause is the only new one: it drops the octave re-voicings (an
    oblique octave leap, a similar octave drop) Bach writes all the time."""
    moved: bool = (a1 % PIECE_OCTAVE_SEMITONES != a2 % PIECE_OCTAVE_SEMITONES  # lawcheck: L028 a pitch-class identity
                   and b1 % PIECE_OCTAVE_SEMITONES != b2 % PIECE_OCTAVE_SEMITONES)  # lawcheck: L028 a pitch-class identity
    return moved and (is_parallel_perfect_pair(a1=a1, b1=b1, a2=a2, b2=b2)
                      or (is_beat_octave_pair(a1=a1, b1=b1, a2=a2, b2=b2)
                          and motion_name(a1=a1, b1=b1, a2=a2, b2=b2) == "contrary"))


def grid_verticals_for_pair(*, va: int, vb: int, a_notes: list[Note], b_notes: list[Note],
                             metre: tuple[int, int], step: Fraction) -> list[VerticalPair]:
    """The grid-sampled sibling of the applicator's common-offset walk (`verticals_for_pair`): every
    grid point *step* apart from the earlier first onset to the latest note end -- phased on the
    piece's bar lines, so a fragment starting off the grid is read on the piece's grid, not its own
    -- one `_sounding_walk` per voice over them, and a VerticalPair only where BOTH voices sound.
    Each list non-empty and sorted by onset (the walk's precondition)."""
    start: Ticks = of_ticks(min(a_notes[0].onset.ticks, b_notes[0].onset.ticks))
    end: Ticks = of_ticks(max(n.onset.ticks + n.duration.ticks for n in a_notes + b_notes))
    points: list[Ticks] = grid_onsets_in_range(start=start, end=end, metre=metre, step=step)
    ticks: list[int] = [t.ticks for t in points]
    a_at: list[int | None] = _walk_ticks(a_notes, ticks)
    b_at: list[int | None] = _walk_ticks(b_notes, ticks)
    return [VerticalPair(va=va, vb=vb, t=t, na=a_notes[ia], nb=b_notes[ib])
            for t, ia, ib in zip(points, a_at, b_at) if ia is not None and ib is not None]


def _pair_beat_octaves(verticals: list[VerticalPair], *, beat: Fraction) -> list[PieceFault]:
    """The W4 class over one pair's beat verticals: two verticals exactly ONE beat apart (an open
    beat between them leaves a gap, and breaks the chain) that satisfy `is_beat_octave_pair`."""
    faults: list[PieceFault] = []
    for prev, cur in zip(verticals, verticals[1:]):
        pitches: dict[str, int] = {"a1": prev.na.pitch, "b1": prev.nb.pitch,
                                   "a2": cur.na.pitch, "b2": cur.nb.pitch}
        if cur.t - prev.t != beat or not is_beat_octave_pair(**pitches):
            continue
        faults.append(PieceFault(
            kind=KIND, onset=cur.t, voices=(cur.va, cur.vb),
            detail=(f"beat octaves ({motion_name(**pitches)}): "
                    f"{midi(prev.na.pitch, prev.nb.pitch)} -> {midi(cur.na.pitch, cur.nb.pitch)}")))
    return faults


def _sorted_pair(a_notes: list[Note], b_notes: list[Note], *, who: str) -> tuple[list[Note], list[Note]]:
    """Both voices sorted by onset, once every duration is known positive (the walks' precondition)."""
    assert all(n.duration > 0 for n in a_notes + b_notes), (
        f"{who}: a note with no duration sounds on no grid point -- fix the producer (D008), the "
        f"detector does not repair it")
    return sorted(a_notes, key=lambda n: n.onset.ticks), sorted(b_notes, key=lambda n: n.onset.ticks)


def find_pair_beat_octaves(a_notes: list[Note], b_notes: list[Note], *, metre: tuple[int, int],
                           va: int = 0, vb: int = 1) -> list[PieceFault]:
    """The realised-pitch beat-octave detector over two monophonic voices (any onset order, onsets
    absolute from the piece's bar-1 downbeat) -- the SINGLE authority the checker walk and the seats
    share, as `find_pair_parallels` is D013's. Needs the metre: there is no default (L021). A voice
    with no notes has no beat to sound on, so the pair has no beat octave -- the truth, not a
    fallback. Faults keep the default severity; a seat counts them."""
    if not a_notes or not b_notes:
        return []
    a_sorted, b_sorted = _sorted_pair(a_notes, b_notes, who="find_pair_beat_octaves")
    beat: Fraction = beat_length(metre=metre)
    return _pair_beat_octaves(grid_verticals_for_pair(
        va=va, vb=vb, a_notes=a_sorted, b_notes=b_sorted, metre=metre, step=beat), beat=beat)


def _check_beat_octaves(by_voice: dict[int, list[Note]], *, metre: tuple[int, int]) -> list[PieceFault]:
    """Every unordered voice pair once, higher voice first (the applicator's `_all_voice_pairs`),
    through `find_pair_beat_octaves` -- so the checker and the seats read one authority."""
    faults: list[PieceFault] = []
    for va, vb in _all_voice_pairs(sorted(by_voice)):
        faults.extend(find_pair_beat_octaves(by_voice[va], by_voice[vb], metre=metre, va=va, vb=vb))
    return faults


def metric_members(a_notes: list[Note], b_notes: list[Note], *, metre: tuple[int, int], va: int,
                   vb: int) -> list[MetricMember]:
    """THE metric class over one pair as a public record -- its ONE home: the checker's kind, the
    seats' class and the corpus miners all read it. One member per ARRIVAL -- the two notes sounding
    at t2, the audible event -- in time order, `reported` when a sibling already REPORTS that
    arrival: D013 (`parallel_perfect` names it at its own common offset, from whatever vertical
    precedes it there) or W4 (`beat_octaves` names it at its beat). Keyed on the arrival, never on
    the grid pair's t1 or on t2 alone: a member reached across a re-struck or off-grid note whose
    last step D013 names, or an arrival sampled at a subdivision and again at the next beat, is one
    event. The earliest grid point that samples the arrival names it, and the beat on a tie. An
    empty voice has no grid point to sound on, so the pair has no member."""
    if not a_notes or not b_notes:
        return []
    a_sorted, b_sorted = _sorted_pair(a_notes, b_notes, who="find_pair_metric_parallels")
    common: list[VerticalPair] = verticals_for_pair(va=va, vb=vb, a_notes=a_sorted, b_notes=b_sorted)
    grids: dict[str, Fraction] = {"beat": beat_length(metre=metre),
                                  "subdivision": subdivision_length(metre=metre)}
    walks: dict[str, list[VerticalPair]] = {name: grid_verticals_for_pair(
        va=va, vb=vb, a_notes=a_sorted, b_notes=b_sorted, metre=metre, step=step)
        for name, step in grids.items()}
    # The notes sounding at a time are one pair whichever walk sampled it, so one map serves both.
    sounding: dict[int, tuple[Note, Note]] = {v.t.ticks: (v.na, v.nb) for v in common + walks["beat"]}
    reported: set[tuple[Note, Note]] = {sounding[f.onset.ticks] for f in _pair_parallels_from_verticals(common)
                                        + _pair_beat_octaves(walks["beat"], beat=grids["beat"])}
    members: dict[tuple[Note, Note], MetricMember] = {}
    for name, step in grids.items():
        for prev, cur in zip(walks[name], walks[name][1:]):
            if cur.t - prev.t != step or not is_metric_parallel_pair(
                    a1=prev.na.pitch, b1=prev.nb.pitch, a2=cur.na.pitch, b2=cur.nb.pitch):
                continue
            member: MetricMember = MetricMember(
                t1=prev.t, t2=cur.t, grid=name, step=step, va=cur.va, vb=cur.vb, a1=prev.na, b1=prev.nb,
                a2=cur.na, b2=cur.nb, reported=(cur.na, cur.nb) in reported)
            # min keeps the member already held on a tie, and the beat grid is walked first.
            members[(cur.na, cur.nb)] = min(members.get((cur.na, cur.nb), member), member, key=lambda m: m.t2.ticks)
    return sorted(members.values(), key=lambda m: m.t2.ticks)


def metric_fault(member: MetricMember) -> PieceFault:
    """The `metric_parallels` fault naming *member*: reported at its arrival (t2), its detail spelling
    the interval, the grid, the motion and the four pitches -- the text the checker prints."""
    pitches: dict[str, int] = {"a1": member.a1.pitch, "b1": member.b1.pitch,
                               "a2": member.a2.pitch, "b2": member.b2.pitch}
    interval: str = ("octaves/unisons" if (member.a1.pitch - member.b1.pitch)
                     % PIECE_OCTAVE_SEMITONES == PIECE_OCTAVE_CLASS  # lawcheck: L028 a pitch-class identity
                     else "fifths")
    return PieceFault(
        kind=METRIC_KIND, onset=member.t2, voices=(member.va, member.vb),
        detail=(f"{interval} on consecutive {member.grid}s ({motion_name(**pitches)}): "
                f"{midi(member.a1.pitch, member.b1.pitch)} -> {midi(member.a2.pitch, member.b2.pitch)}"))


def find_pair_metric_parallels(a_notes: list[Note], b_notes: list[Note], *, metre: tuple[int, int],
                               va: int = 0, vb: int = 1) -> list[PieceFault]:
    """The WHOLE metric class over two monophonic voices (any onset order, onsets absolute from the
    piece's bar-1 downbeat): the single authority a pricing seat reads (`surface.surface_beat_bass_price`,
    G3d.2p; the design's C2, analysed and not built:
    metric_parallels.md). It counts the members D013 and W4 already report too -- a seat prices the event,
    whoever reports it. Needs the metre: there is no default (L021). Faults keep the default
    severity; a seat counts them."""
    return [metric_fault(m) for m in metric_members(a_notes, b_notes, metre=metre, va=va, vb=vb)]


def piece_metric_members(by_voice: dict[int, list[Note]], *, metre: tuple[int, int]) -> list[MetricMember]:
    """The WHOLE class over every voice pair once, higher voice first, each pair's members in time order
    (`metric_members`). The checker's kind and the subject library's class count (`subject_dcp_class`) read it."""
    members: list[MetricMember] = []
    for va, vb in _all_voice_pairs(sorted(by_voice)):
        members.extend(metric_members(by_voice[va], by_voice[vb], metre=metre, va=va, vb=vb))
    return members


def _check_metric_parallels(by_voice: dict[int, list[Note]], *, metre: tuple[int, int]) -> list[PieceFault]:
    """The checker's `metric_parallels` kind: the class (`piece_metric_members`) MINUS every arrival D013 or W4
    already reports (`MetricMember.reported`), so this kind never names an event a sibling names."""
    return [metric_fault(m) for m in piece_metric_members(by_voice, metre=metre) if not m.reported]
