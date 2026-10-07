"""The accompanying-line kit (docs/Tier3_Design/trio_continuo.md S3): the walking line, its frame and its seats. The
trio continuo's accompany stage, its support producer and their tests were deleted 2026-10-07 (trio_continuo.md S11);
what stays is what the partite's walks read (docs/Tier3_Design/partite_genre.md).

Must-pass: the walking bass attacks only on 8ths (never a 16th) and sounds a chord tone of its slot on every beat; a
line over it prices the degree it holds in another form; a knot seats the first clear chord member.
"""
from fractions import Fraction

from accompany.accompany_frame import KeyArea, key_areas
from accompany.accompany_grids import walk_grid
from accompany.accompany_line import Voicing, solve_line
from common.testing.dto_builders import a_grid, a_slot
from theory.grid_harmony import slot_at
from weave.weave_note import Placed

_F = Fraction
# Two bars of 4/4 in C: I | V, then I where the line closes.
_GRID = a_grid(slots=(
    a_slot(start=_F(0), end=_F(1)),
    a_slot(start=_F(1), end=_F(2), function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2})),
    a_slot(start=_F(2), end=_F(3))))
# lead 1: quarters, then a held minim on bar 2's second half; lead 2: minims.
_LEADS: list[Placed] = [
    Placed(pitch=p, onset=_F(o), duration=_F(d), voice=v, degree=1, role="S", prov="lead")
    for v, notes in ((0, ((72, 0, "1/4"), (76, "1/4", "1/4"), (79, "1/2", "1/4"), (76, "3/4", "1/4"),
                          (74, 1, "1/4"), (71, "5/4", "1/4"), (67, "3/2", "1/2"), (72, 2, 1))),
                     (1, ((64, 0, "1/2"), (67, "1/2", "1/2"), (67, 1, "1/2"), (62, "3/2", "1/2"), (64, 2, 1))))
    for p, o, d in notes]
_AREAS: tuple[KeyArea, ...] = key_areas(grid=_GRID, start=_F(0), end=_F(2))


def _walk() -> list[Placed]:
    v = Voicing(part=2, prov="accompany.walk", anchor=64 - 17, band=(36, 62), below=frozenset(), third=False)
    return solve_line(fixed=_LEADS, areas=_AREAS, v=v, grid=_GRID, metre=(4, 4), close_midi=48,
                      grid_of=lambda area: walk_grid(area=area, grid=_GRID, beat=_F(1, 4)))


def check_the_walk_attacks_every_8th_and_takes_a_chord_tone_on_every_beat() -> None:
    walk = _walk()
    assert [p.onset for p in walk] == [_F(i, 8) for i in range(16)]
    on_beats = [p for p in walk if p.onset % _F(1, 4) == 0]
    assert len(on_beats) == 8
    assert all(p.pitch % 12 in slot_at(grid=_GRID, onset=p.onset).chord_pcs for p in on_beats), on_beats


def check_the_walk_grid_never_attacks_a_16th() -> None:
    area = KeyArea(key="C", start=_F(0), end=_F(2))
    assert all(o % _F(1, 8) == 0 for o in walk_grid(area=area, grid=_GRID, beat=_F(1, 4)).onsets)


def _over(pitch: int) -> list[Placed]:
    return [Placed(pitch=pitch, onset=_F(0), duration=_F(1, 2), voice=0, degree=4, role="S", prov="lead")]


def check_a_lead_s_raised_degree_forbids_the_line_its_natural() -> None:
    """Must-reject: an F#5 over a C-major slot that declares no raise of F forbids the line its F (a false relation);
    the same F# over a slot that declares it allows it, and a natural F forbids nothing; a note sounding after the
    window forbids nothing."""
    from accompany.accompany_frame import false_relations
    plain = a_grid(slots=(a_slot(start=_F(0), end=_F(1)),))
    raising = a_grid(slots=(a_slot(start=_F(0), end=_F(1), numeral="V/V", root_pc=2, chord_pcs=frozenset({2, 6, 9}),
                                   raised_natural_pcs=frozenset({5})),))
    assert false_relations(over=_over(78), onset=_F(0), end=_F(1, 4), key="C", grid=plain) == {4}
    assert false_relations(over=_over(78), onset=_F(0), end=_F(1, 4), key="C", grid=raising) == frozenset()
    assert false_relations(over=_over(77), onset=_F(0), end=_F(1, 4), key="C", grid=plain) == frozenset()
    assert false_relations(over=_over(78), onset=_F(1, 2), end=_F(3, 4), key="C", grid=plain) == frozenset()
    assert false_relations(over=_over(77), onset=_F(0), end=_F(1, 4), key="C", grid=raising) == {4}


def check_beat_pairs_mark_the_8th_grid_s_beats_and_never_a_beat_grid() -> None:
    """A beat whose previous beat is two onsets back: every quarter of an 8th grid from its third onset on; none in a
    grid of quarters (one attack per beat has no passing note to hide a beat octave behind)."""
    from accompany.accompany_line import _beat_pairs
    eighths = tuple(_F(i, 8) for i in range(6))
    assert _beat_pairs(eighths, _F(1, 4)) == (False, False, True, False, True, False)
    assert not any(_beat_pairs(tuple(_F(i, 4) for i in range(6)), _F(1, 4)))


def check_the_walk_never_doubles_a_line_on_two_consecutive_beats() -> None:
    """Bob 2026-10-03 (the bass recorder doubling the viol on the beat): an octave/unison with a fixed line on a beat
    AND the previous beat, a voice having moved, is priced (`beat_octaves`); the fixture's walk takes none."""
    walk = {p.onset: p.pitch for p in _walk()}
    beats = sorted(o for o in walk if o % _F(1, 4) == 0)

    def sounding(voice: int, t: Fraction) -> int:
        return max((p for p in _LEADS if p.voice == voice and p.onset <= t), key=lambda p: p.onset).pitch

    for a, b in zip(beats, beats[1:]):
        for voice in (0, 1):
            pa, pb = sounding(voice, a), sounding(voice, b)
            both: bool = (pa - walk[a]) % 12 == 0 and (pb - walk[b]) % 12 == 0
            assert not (both and (pa != pb or walk[a] != walk[b])), (voice, a, b)


_AM = a_grid(slots=(a_slot(start=_F(0), end=_F(1), numeral="vi", root_pc=9, chord_pcs=frozenset({9, 0, 4})),))


def _lead(pitch: int) -> Placed:
    return Placed(pitch=pitch, onset=_F(0), duration=_F(1, 2), voice=0, degree=1, role="S", prov="lead")


def check_a_knot_seat_is_the_first_clear_chord_member() -> None:
    """A line seating on the third (a chordal support) takes it; under a lead's C# the A-minor chord's C is a false relation, so it takes the
    fifth (E); with nothing over it, the third. The walk seats on the root."""
    from accompany.accompany_frame import clear_seat
    kw = dict(grid=_AM, onset=_F(0), end=_F(1, 4), key="C", near=62, band=(53, 77))
    assert clear_seat(over=[], third=True, **kw) == 60                     # C4, the third
    assert clear_seat(over=[_lead(73)], third=True, **kw) == 64            # C#5 over it: E4, the fifth
    assert clear_seat(over=[_lead(73)], third=False, **kw) == 57           # the root A3 is clear


def check_a_knot_with_no_clear_member_seats_its_first_member() -> None:
    """A bare-fifth slot (C, G) under a lead's C# and G# has no clear member: the false relation is a checker WARNING,
    so it ranks the members and never refuses (operator ruling 2026-10-07) -- the first member, the root C3, seats.
    Must-reject: a refusal."""
    from accompany.accompany_frame import clear_seat
    bare = a_grid(slots=(a_slot(start=_F(0), end=_F(1), chord_pcs=frozenset({0, 7})),))
    assert clear_seat(grid=bare, onset=_F(0), end=_F(1, 4), over=[_lead(73), _lead(80)], key="C", third=False,
                      near=48, band=(36, 62)) == 48

