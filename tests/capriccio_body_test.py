"""The Adagio body's witness rows, draw and key-area layout (planner.body_witnesses, planner.body_draw,
composition_model.sectional_body; docs/Tier3_Design/toccata.md S6h)."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants_sweep import APPROACH_BARS
from composition_model.sectional_body import approach_value, body_areas, body_journey, merged_areas
from planner.body_draw import draw_body
from planner.body_witnesses import BodyRow, load_body_witnesses
from planner.cell_rows import CellRow, Line
from planner.opening_witnesses import opening_witnesses_path

_REAL: str = "manualiter_toccata/t2.yaml"
_BAR: Fraction = Fraction(1)


def _write(tmp_path: Path, mutate) -> Path:
    doc = yaml.safe_load(opening_witnesses_path(named=_REAL, source="test").read_text(encoding="utf-8"))
    mutate(doc)
    path = tmp_path / "t2.yaml"
    path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    return path


def _row(work: str) -> BodyRow:
    w = load_body_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    return next(r for r in w.adagio_body if r.work == work)


def check_the_mined_rows_load_and_are_chordal_4_4() -> None:
    w = load_body_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    assert sorted(r.work for r in w.adagio_body) == ["BWV 910/1", "BWV 911/1", "BWV 913/3", "BWV 915/2", "BWV 916/2"]
    assert all(r.metre == (4, 4) and sum(b for _l, b in r.key_areas) == r.body_bars for r in w.adagio_body)


def check_no_mined_cell_holds_a_dotted_sixteenth() -> None:
    """His "hold off on 3/32 for now" (S6k.6): no line of any cell plays a dotted 16th, and the vocabulary keeps
    Bach's 32nd runs (the RUN kind's)."""
    w = load_body_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    for cells in (w.cells, w.recit_cells):
        assert not [c for c in cells for line in (c.top, c.bass, c.inner) if Fraction(3, 32) in line.lengths]
    assert any(c.speed == Fraction(1, 32) for c in w.cells)
    assert w.recit_cells and all(c.works == ("BWV 903/1",) for c in w.recit_cells), "S6l: the Recitativ's own cells"


def _line_as_bass(c: CellRow) -> bool:
    """A bass following the top for its first three attacks, onsets and steps: 903's lone line misread (S6l.16)."""
    return len(c.bass.onsets) >= 3 and c.bass.onsets[:3] == c.top.onsets[:3] and c.bass.steps[:3] == c.top.steps[:3]


def _figured_lines(c: CellRow) -> int:
    return sum(1 for line in (c.top, c.bass, c.inner) if len(line.onsets) >= 3)


def check_every_fast_cell_is_counterpoint() -> None:
    """S6n (his "intricate is the key idea"): every fast cell moves two lines or more at once, read from Bach's fast
    sections; a cell moving one line over held chords is refused."""
    one = CellRow(top=Line((Fraction(0), Fraction(1, 16), Fraction(1, 8)), (0, 2, 2)), bass=Line((Fraction(0),), (0,)),
                  inner=Line((), ()), count=1, works=("BWV 911/2",))
    assert _figured_lines(one) < 2, "the fixture must be refused"
    w = load_body_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    assert w.fast_cells and all(_figured_lines(c) >= 2 for c in w.fast_cells)
    assert all(not set(c.works) & {"BWV 903/1"} for c in w.fast_cells), "the Recitativ is not a fast section"


def check_no_recit_cell_reads_its_lone_line_as_a_bass() -> None:
    """S6l.16 (Bob's BLOCKER on C/1000 b16): the played file releases the chords under 903's line, so the lowest note
    sounding is the line itself; read as a bass it doubled the run, realised in parallel twelfths."""
    run = Line((Fraction(0), Fraction(1, 32), Fraction(1, 16), Fraction(3, 32)), (0, 2, 2, 1))
    assert _line_as_bass(CellRow(top=run, bass=Line(run.onsets, (0, 2, 2, -3)), inner=Line((), ()), count=1,
                                 works=("BWV 903/1",))), "the fixture must be refused"
    w = load_body_witnesses(opening_witnesses_path(named=_REAL, source="test"))
    assert not [c for c in w.recit_cells if _line_as_bass(c)]


@pytest.mark.parametrize("mutate,match", [
    (lambda d: d["adagio_body"][0].update(key_areas=[["II", 17]]), "key area"),
    (lambda d: d["adagio_body"][0].update(key_areas=[["i", 3]]), "sum to the body"),
    (lambda d: d["adagio_body"][0].update(key_areas=[]), "non-empty"),
    (lambda d: d["adagio_body"][0].update(approach_onsets=[3]), "approach_onsets"),
    (lambda d: d["adagio_body"][0].update(body_bars=40), "body_bars"),
    (lambda d: d["adagio_body"][0]["movers"].pop("bass"), "keys"),
    (lambda d: d["cells"][0].update(top_steps=[]), "one int of semitones"),
    (lambda d: d["cells"][0].update(top_onsets=["1/8"], bass_onsets=["1/4"], inner_onsets=[], top_steps=[1],
                                    bass_steps=[1], inner_steps=[]), "strikes at the half bar"),
    (lambda d: d["cells"][0].update(inner_onsets=["0", "1/4"], inner_steps=[0]), "one int of semitones"),
    (lambda d: d["cells"][0].pop("inner_steps"), "keys"),
    (lambda d: d["cells"][0].update(inner_onsets=["1/2"]), "inside a half bar"),
    (lambda d: d.pop("cells"), "keys"),
    (lambda d: d.pop("recit_cells"), "keys"),
    (lambda d: d.update(recit_cells=[]), "non-empty lists"),
    (lambda d: d["adagio_body"][0].update(inner_value="3/8"), "no note value"),
    (lambda d: d["adagio_body"][0]["suspension_places"].pop("bass"), "keys"),
    (lambda d: d["adagio_body"][0].pop("top_onsets"), "keys"),
])
def check_a_malformed_body_file_is_refused(tmp_path: Path, mutate, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        load_body_witnesses(_write(tmp_path, mutate))


def check_the_draw_is_whole_and_metre_gated() -> None:
    drawn = {draw_body(named=_REAL, genre="capriccio", metre=(4, 4), seed=s).work for s in range(1000, 1040)}
    assert len(drawn) >= 3, f"forty seeds drew {drawn}: the pool is five rows"
    with pytest.raises(AssertionError, match="no adagio_body row in 3/2"):
        draw_body(named=_REAL, genre="capriccio", metre=(3, 2), seed=1)


def check_a_short_area_joins_its_neighbour() -> None:
    """913's one-bar home islands join the area before (the first joins the next): every region holds a phrase."""
    assert merged_areas((("i", 1), ("III", 2), ("i", 1), ("bVI", 3), ("i", 2), ("iv", 2), ("i", 7))) == [
        ("III", 4), ("bVI", 3), ("i", 2), ("iv", 2), ("i", 7)]


def check_areas_too_short_for_a_phrase_are_refused() -> None:
    with pytest.raises(AssertionError, match="no area"):
        merged_areas((("i", 1), ("III", 1)))


def check_the_areas_keep_bachs_order_and_bars() -> None:
    """911 tours i III v, its own bars, and its body ENDS in v (the 2026-10-09 re-mine's key areas, DCML S4): in C minor
    that is Cm Eb Gm, and the body gains the appended home area its close is in."""
    areas = body_areas(row=_row("BWV 911/1"), home="Cm", start_bar=9)
    assert [(a.key, a.bars) for a in areas] == [("Cm", 8), ("Eb", 3), ("Gm", 11), ("Cm", 3)]
    assert body_journey(areas=areas, home="Cm") == [(1, "Cm"), (17, "Eb"), (20, "Gm"), (31, "Cm")]


def check_a_body_ending_away_gains_a_home_area() -> None:
    row = replace(_row("BWV 916/2"), key_areas=(("III", 18),))
    areas = body_areas(row=row, home="Em", start_bar=1)
    assert [(a.key, a.bars) for a in areas] == [("G", 18), ("Em", 3)]


def check_a_major_home_maps_the_areas_by_function() -> None:
    """916 tours III then i: in D major that is vi then I."""
    assert [a.key for a in body_areas(row=_row("BWV 916/2"), home="D", start_bar=9)] == ["Bm", "D"]


def check_the_approach_runs_only_where_bach_runs_faster() -> None:
    """910 runs into its close in 16ths over a body in 8ths; 915/2 slows into its close, so it has no approach."""
    assert approach_value(row=_row("BWV 910/1"), bar=_BAR) == Fraction(1, 16)
    assert approach_value(row=_row("BWV 915/2"), bar=_BAR) is None
    assert APPROACH_BARS == 2
