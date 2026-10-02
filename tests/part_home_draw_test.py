"""The part home draw (T1c: output/nvoice_parts/t1/design.md S16; docs/Tier3_Design/nvoice_parts.md S3.1).

Falsifiers: the trio sonata on flute / flute / cello draws its trebles in 71..76 and its bass in 47..50 with the
trebles within G; a narrow G binds the second treble to the first; each part draws on its own stream; the planning
band truncates. REJECT: a home group whose windows cannot meet (naming the group and the pair), a mined home (its
artefact is not promoted), a group coupling an undrawn home. A band_centre formation draws nothing.
"""
from dataclasses import replace

import pytest

from common.domain_formation import Formation, GapSource, HomeSource
from common.domain_formation_binding import FormationBinding, PartBinding
from common.formation_load import load_formation
from driver_scoring import scoring_from_formation
from planner.part_home_draw import draw_part_homes

_SEEDS = range(1, 201)


def _scoring(formation: Formation, stems: tuple[str, ...]):
    rows = tuple(PartBinding(part=p.name, instrument=s, actuators=()) for p, s in zip(formation.parts, stems))
    return scoring_from_formation(FormationBinding(formation=formation, rows=rows))


def _trio() -> Formation:
    return load_formation("trio_sonata")


def _with_home(formation: Formation, part: int, home: HomeSource) -> Formation:
    parts = tuple(replace(p, home=home) if i == part else p for i, p in enumerate(formation.parts))
    return replace(formation, parts=parts)


def _with_gap(formation: Formation, semitones: int) -> Formation:
    groups = tuple(replace(g, max_gap=GapSource(kind="bound", semitones=semitones)) for g in formation.home_groups)
    return replace(formation, home_groups=groups)


def check_the_trio_sonata_draws_its_bounds_on_flute_flute_cello() -> None:
    """Flute [60, 91]: .355 -> 71, .516 -> 76; cello [36, 74]: .29 -> 47, .37 -> 50; G = 5 never binds."""
    scoring = _scoring(_trio(), ("flute_concert", "flute_concert", "cello"))
    drawn = [draw_part_homes(scoring=scoring, seed=s) for s in _SEEDS]
    assert all([h.part for h in d.homes] == [0, 1, 2] for d in drawn)
    assert {d.centre(0) for d in drawn} == set(range(71, 77)), sorted({d.centre(0) for d in drawn})
    assert {d.centre(2) for d in drawn} == set(range(47, 51)), sorted({d.centre(2) for d in drawn})
    assert all(71 <= d.centre(1) <= 76 and abs(d.centre(1) - d.centre(0)) <= 5 for d in drawn)
    assert drawn[0].homes[0].window == (drawn[0].centre(0) - 5, drawn[0].centre(0) + 5)


def check_a_narrow_gap_binds_the_second_member_to_the_first() -> None:
    """Trebles bound over the whole flute, G = 2: treble II always within 2 of treble I, and the draw still varies."""
    whole = HomeSource(kind="bound", position=(0.0, 1.0), half_width=5)
    formation = _with_gap(_with_home(_with_home(_trio(), 0, whole), 1, whole), 2)
    drawn = [draw_part_homes(scoring=_scoring(formation, ("flute_concert", "flute_concert", "cello")), seed=s)
             for s in _SEEDS]
    assert all(abs(d.centre(1) - d.centre(0)) <= 2 for d in drawn)
    assert len({d.centre(0) for d in drawn}) > 10


def check_each_part_draws_on_its_own_stream() -> None:
    """The bass's home does not move when the trebles' bounds do (its own salt, outside their group)."""
    stems = ("flute_concert", "flute_concert", "cello")
    whole = HomeSource(kind="bound", position=(0.0, 1.0), half_width=5)
    moved = _with_home(_with_home(_trio(), 0, whole), 1, whole)
    for s in _SEEDS:
        assert draw_part_homes(scoring=_scoring(moved, stems), seed=s).centre(2) == (
            draw_part_homes(scoring=_scoring(_trio(), stems), seed=s).centre(2))


def check_the_planning_band_truncates_the_draw() -> None:
    """A cello whose tessitura tops out at 48 never draws a bass home above it."""
    scoring = _scoring(_trio(), ("flute_concert", "flute_concert", "cello"))
    cello = replace(scoring.assignments[2], tessitura_high=48)
    scoring = replace(scoring, assignments={**scoring.assignments, 2: cello})
    assert {draw_part_homes(scoring=scoring, seed=s).centre(2) for s in _SEEDS} == {47, 48}


def check_a_group_whose_windows_cannot_meet_is_refused() -> None:
    """REJECT: treble I low on the flute, treble II high, G = 2 -- no treble II home lies within 2 of treble I."""
    formation = _with_gap(_with_home(_with_home(
        _trio(), 0, HomeSource(kind="bound", position=(0.0, 0.1), half_width=5)),
        1, HomeSource(kind="bound", position=(0.9, 1.0), half_width=5)), 2)
    with pytest.raises(AssertionError, match=r"part 'treble_2': no home .* home group \['treble_1', 'treble_2'\]"):
        draw_part_homes(scoring=_scoring(formation, ("flute_concert", "flute_concert", "cello")), seed=1)


def check_a_mined_home_is_refused_until_its_artefact_exists() -> None:
    """REJECT: a mined home names the artefact to promote; nothing stands in for it."""
    formation = _with_home(_trio(), 2, HomeSource(kind="mined", artefact="trio/bass", half_width=5))
    with pytest.raises(AssertionError, match="MINED home or gap"):
        draw_part_homes(scoring=_scoring(formation, ("flute_concert", "flute_concert", "cello")), seed=1)


def check_a_group_coupling_an_undrawn_home_is_refused() -> None:
    """REJECT: a home group couples drawn homes; a band_centre member has no draw to couple."""
    formation = _with_home(_trio(), 1, HomeSource(kind="band_centre", half_width=5))
    with pytest.raises(AssertionError, match="couples DRAWN homes only"):
        draw_part_homes(scoring=_scoring(formation, ("flute_concert", "flute_concert", "cello")), seed=1)


def check_a_band_centre_formation_draws_nothing() -> None:
    """trio_3 (the sinfonia's wind trio) restates the weave's band midpoint: no part home is drawn."""
    scoring = _scoring(load_formation("trio_3"), ("flute_concert", "recorder_bass", "bassoon"))
    assert draw_part_homes(scoring=scoring, seed=1).homes == ()
