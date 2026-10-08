# Degree convention: 1-based. Duration convention: whole-note units.

"""The cantus variation Form's VOICES (docs/Tier3_Design/partite_genre.md S4, S11): the tune placed as given, the
certified level line placed where its certificate seated it against the tune, and the walking line solved at
compose time against everything already placed (`accompany.accompany_line.solve_line`, the walk built for the
trio continuo, whose stage was deleted 2026-10-07).

REGISTER. The tune on top sits where the figured voice of Bach's Aria variata does (BWV 989 variations 1-9: top
voice mean MIDI 71-75), the tune in the bass where its bass does (mean 52-57); each line takes the other side, in a
band clear of the tune.
"""
from dataclasses import replace
from fractions import Fraction

from accompany.accompany_frame import KeyArea, clear_seat, key_areas, seat_at
from accompany.accompany_grids import walk_grid
from accompany.accompany_line import AreaGrid, Voicing, solve_line
from common.domain import GeneratedSubjectPair, HarmonicGrid
from register.skeleton import key_pos_midi
from weave.weave_note import Placed

from composition_model.cantus_answer_rhythm import answering_grid
from composition_model.cantus_joint import avoiding, joint_double
from composition_model.cantus_ties import prepared_ties

TOP_MEAN: int = 72
BASS_MEAN: int = 53
# The walking line's band when it plays under a tune on top, and over a tune in the bass.
_UNDER_BAND: tuple[int, int] = (41, 61)
_OVER_BAND: tuple[int, int] = (64, 84)
_OCTAVES: range = range(2, 7)
# Semitones the walk's register falls each bar of a phrase.
_FALL: int = 3


def _line(*, key: str, base: int, levels: tuple[int, ...] | list[int], alteration: tuple[int, ...] | list[int] | None,
          ) -> list[int]:
    pm = key_pos_midi(key)
    alts = alteration or (0,) * len(levels)
    return [pm(base + pl - levels[0]) + a for pl, a in zip(levels, alts)]


def _placed(*, midis: list[int], durations: tuple[Fraction, ...] | list[Fraction], degrees: tuple[int, ...] | list[int],
            start: Fraction, voice: int, role: str, key: str) -> list[Placed]:
    onsets: list[Fraction] = [start + sum(durations[:i], Fraction(0)) for i in range(len(durations))]
    return [Placed(pitch=m, onset=o, duration=d, voice=voice, degree=g, role=role, prov=f"cantus.{role}", local_key=key)
            for m, o, d, g in zip(midis, onsets, durations, degrees)]


def tune_base(*, pair: GeneratedSubjectPair, key: str, mean: int) -> int:
    """The tune's first position, in the octave that puts its mean nearest *mean*."""
    def offset(octave: int) -> float:
        midis = _line(key=key, base=octave * 7 + pair.subject_degrees[0] - 1, levels=pair.subject_pitch_levels,
                      alteration=pair.subject_alteration)
        return abs(sum(midis) / len(midis) - mean)
    return min(_OCTAVES, key=offset) * 7 + pair.subject_degrees[0] - 1


def tune(*, pair: GeneratedSubjectPair, key: str, base: int, start: Fraction, voice: int) -> list[Placed]:
    """The tune as given, from position *base*."""
    return _placed(midis=_line(key=key, base=base, levels=pair.subject_pitch_levels, alteration=pair.subject_alteration),
                   durations=pair.subject_durations, degrees=pair.subject_degrees, start=start, voice=voice,
                   role="tune", key=key)


def without_pickup(*, line: list[Placed], pickup: int, end: Fraction) -> list[Placed]:
    """*line* without its last *pickup* notes -- the next statement's pick-up, which a last statement has none to
    lead into -- its arrival note held to *end* (partite_genre.md S13.2.4). A line without a pick-up is unchanged."""
    if not pickup:
        return line
    kept: list[Placed] = line[:-pickup]
    return kept[:-1] + [replace(kept[-1], duration=end - kept[-1].onset)]


def second_phrase(pair: GeneratedSubjectPair) -> Fraction:
    """Where the tune's second half begins: its first note at or after the midpoint ("Parsley" in Scarborough Fair)."""
    onsets: list[Fraction] = [sum(pair.subject_durations[:i], Fraction(0)) for i in range(len(pair.subject_durations))]
    middle: Fraction = sum(pair.subject_durations, Fraction(0)) / 2
    return next(o for o in onsets if o >= middle)


def _chunks(*, start: Fraction, end: Fraction, bar: Fraction,
            attacks: list[Fraction] | None) -> list[tuple[Fraction, Fraction]]:
    """[start, end) cut at its bar lines -- or, for a line of given *attacks*, at its first attack on or after each
    bar line (a syncopated line may not strike the bar line itself)."""
    lines: list[Fraction] = [bar * k for k in range(int(start // bar) + 1, int(end // bar) + 1)]  # lawcheck: L028 bar index to its onset, a coordinate conversion
    if attacks is not None:
        lines = [min((a for a in attacks if a >= t), default=end) for t in lines]
    cuts: list[Fraction] = list(dict.fromkeys([start] + [t for t in lines if start < t < end] + [end]))
    return list(zip(cuts, cuts[1:]))


def _under_ornament(*, v: Voicing, others: list[Placed], grid: HarmonicGrid, metre: tuple[int, int], start: Fraction,
                    end: Fraction, unit: Fraction, close: int | None) -> list[Placed]:
    """The walk under the ornamented tune, in ONE register, never in the treble's rhythm: an off-beat sounds only
    where the treble does not strike a plain quaver with it, and each note holds to the next. Under a run (the
    treble's semiquavers and demisemiquavers) the bass walks its quavers -- the beat, the half beat, the landing,
    Bach's own support of the run (canonical.db, 40 of 120); under the treble's plain quavers it strikes the beat and
    holds (the operator: "parallel rhythm in bars 29-31 is clumsy", 2026-10-05)."""
    beat: Fraction = Fraction(1, metre[1])
    plain: frozenset[Fraction] = frozenset(p.onset for p in others if p.duration == unit)

    def grid_of(area: KeyArea) -> AreaGrid:
        g: AreaGrid = walk_grid(area=area, grid=grid, beat=beat, unit=unit)
        return replace(g, sounds=tuple(o % beat == 0 or o not in plain for o in g.onsets))  # lawcheck: L028 time over time, a same-unit coordinate test

    if close is None:
        notes: list[Placed] = solve_line(
            fixed=others, areas=key_areas(grid=grid, start=start, end=end), v=v, grid=grid, metre=metre,
            grid_of=grid_of, close_midi=seat_at(grid=grid, onset=end, third=False, near=v.anchor, band=v.band))
    else:
        # Closing onto a real next note, the LAST BAR leaves the one register for the band's falling floor, as a
        # plain walk's last bar does: held at the anchor, the half-close's leading tone sat a seventh above the next
        # variation's opening tune note and never resolved (Bob 2026-10-06, bars 40-41: C#5 -> D4).
        last: Fraction = end - Fraction(*metre)
        low = replace(v, anchor=v.band[0] + _FALL)
        knot: int = clear_seat(grid=grid, onset=last, end=last + unit, over=others,
                               key=key_areas(grid=grid, start=last, end=end)[0].key, third=False, near=low.anchor,
                               band=v.band)
        double: int | None = joint_double(others=others, end=end, close=close)
        notes = (solve_line(fixed=others, areas=key_areas(grid=grid, start=start, end=last), v=v, grid=grid,
                            metre=metre, grid_of=grid_of, close_midi=knot)
                 + solve_line(fixed=others, areas=key_areas(grid=grid, start=last, end=end), v=low, grid=grid,
                              metre=metre, close_midi=close,
                              grid_of=lambda a: avoiding(g=grid_of(a), pc=double, key=a.key, last_beat=end - beat)))
    ends: list[Fraction] = [n.onset for n in notes[1:]] + [end]
    return [replace(n, duration=e - n.onset) for n, e in zip(notes, ends)]


def walk(*, fixed: list[Placed], grid: HarmonicGrid, metre: tuple[int, int], start: Fraction, end: Fraction,
         part: int, over: int | None, close: int | None, unit: Fraction,
         phrases: frozenset[Fraction] | None, attacks: list[Fraction] | None = None) -> list[Placed]:
    """The walking line of *part* over [start, end) in steps of *unit*: under the tune, or over it when *over* names
    the tune's part. It GOES somewhere: bar by bar its register falls from the top of its band, starting again at
    every phrase of the tune (*phrases*), so each phrase descends into its end instead of circling one seat (Bob,
    2026-10-05: "they tick over"). It closes toward *close* (the next variation's first note in this part), else
    toward its seat at *end*. *phrases* None keeps ONE register for the whole span (the steady walk under the
    ornamented tune, which the operator approved by ear). *attacks* gives the line its own rhythm (the answering,
    syncopated rhythm, cantus_answer_rhythm) instead of steps of *unit*."""
    band: tuple[int, int] = _UNDER_BAND if over is None else _OVER_BAND
    v0 = Voicing(part=part, prov="cantus.walk", anchor=band[1] - _FALL, band=band,
                 below=frozenset() if over is None else frozenset({over}), third=False, slot_relations=True)
    others: list[Placed] = [p for p in fixed if p.voice != part]   # its own part's other variations are not neighbours
    beat: Fraction = Fraction(1, metre[1])
    if phrases is None:
        return _under_ornament(v=replace(v0, anchor=BASS_MEAN if over is None else TOP_MEAN), others=others, grid=grid,
                               metre=metre, start=start, end=end, unit=unit, close=close)
    chunks: list[tuple[Fraction, Fraction]] = _chunks(start=start, end=end, bar=Fraction(*metre), attacks=attacks)
    anchors: list[int] = []
    for k, (chunk_start, _) in enumerate(chunks):
        fresh: bool = k == 0 or any(chunks[k - 1][0] < p <= chunk_start for p in sorted(phrases))
        anchors.append(v0.anchor if fresh else max(anchors[-1] - _FALL, band[0] + _FALL))
    double: int | None = joint_double(others=others, end=end, close=close)

    def grid_of(a: KeyArea) -> AreaGrid:
        g: AreaGrid = (walk_grid(area=a, grid=grid, beat=beat, unit=unit) if attacks is None
                       else prepared_ties(g=answering_grid(area=a, grid=grid, beat=beat, attacks=attacks), grid=grid,
                                          beat=beat))
        return avoiding(g=g, pc=double, key=a.key, last_beat=end - beat)

    out: list[Placed] = []
    for k, ((lo, hi), anchor) in enumerate(zip(chunks, anchors)):
        v = replace(v0, anchor=anchor)
        area: KeyArea = key_areas(grid=grid, start=lo, end=hi)[0]
        nxt: int = (clear_seat(grid=grid, onset=hi, end=hi + unit, over=others, key=area.key, third=False,
                               near=anchors[k + 1], band=band) if k + 1 < len(chunks)
                    else close if close is not None else seat_at(grid=grid, onset=end, third=False, near=anchor,
                                                                  band=band))
        out += solve_line(fixed=others, areas=key_areas(grid=grid, start=lo, end=hi), v=v, grid=grid, metre=metre,
                          grid_of=grid_of, close_midi=nxt)
    return out
