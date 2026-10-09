"""analysis.binary_journey: the measured key journey of a two-half piece (scarlatti_genre.md S2.6)."""
from analysis.binary_journey import BinaryRow, binary_row, binary_table, relation

# A 4-measure piece, a repeat after measure 2: the second half starts at tick 200.
_MEASURES: list[tuple[int, int, str | None]] = [(1, 0, "2"), (2, 100, "1,3"), (3, 200, "4"), (4, 300, None)]
C, G, A_MINOR, C_MINOR = (0, 0), (7, 0), (9, 1), (0, 1)


def _chord(tick: int, key: tuple[int, int], root: int) -> tuple[int, int, int, int]:
    return (tick, key[0], key[1], root)


def check_relations_are_named_by_degree_and_mode() -> None:
    assert relation(home=C, key=G) == "V"
    assert relation(home=A_MINOR, key=(4, 1)) == "v"
    assert relation(home=A_MINOR, key=C) == "bIII"
    assert relation(home=C_MINOR, key=(3, 1)) == "biii"


def check_a_first_half_that_modulates_and_a_second_that_reopens_there() -> None:
    chords = [_chord(0, C, 0), _chord(50, C, 7), _chord(100, G, 7), _chord(150, G, 7),
              _chord(200, G, 2), _chord(250, C, 0), _chord(399, C, 0)]
    row = binary_row(measures=_MEASURES, chords=chords)
    assert row == BinaryRow(mode="major", medial="V", first_half=0.5, settle=0.5, reopens=True, regain=0.25)


def check_a_half_close_at_home_is_the_half_medial() -> None:
    """MUST CLASS as `half`: A ends in the home key on the dominant chord -- never as a modulation."""
    chords = [_chord(0, A_MINOR, 9), _chord(150, A_MINOR, 4), _chord(250, A_MINOR, 9), _chord(399, A_MINOR, 9)]
    row = binary_row(measures=_MEASURES, chords=chords)
    assert row is not None and row.medial == "half" and row.settle is None and not row.reopens


def check_a_first_half_closing_on_its_own_tonic_is_home() -> None:
    chords = [_chord(0, C, 0), _chord(150, C, 0), _chord(250, C, 5), _chord(399, C, 0)]
    row = binary_row(measures=_MEASURES, chords=chords)
    assert row is not None and row.medial == "home"


def check_a_piece_with_no_repeat_has_no_row() -> None:
    """MUST REJECT: no measure jumps back, so there is no double bar to measure from."""
    no_repeat = [(1, 0, "2"), (2, 100, "3"), (3, 200, "4"), (4, 300, None)]
    assert binary_row(measures=no_repeat, chords=[_chord(0, C, 0), _chord(250, C, 0)]) is None


def check_the_table_counts_reopenings_per_medial() -> None:
    rows = [BinaryRow("major", "V", 0.5, 0.3, True, 0.4), BinaryRow("major", "V", 0.48, 0.2, False, None),
            BinaryRow("minor", "half", 0.5, None, False, None)]
    table = binary_table(rows)
    assert table["population"] == 3 and table["first_half"] == [0.48, 0.5, 0.5]
    assert table["modes"]["major"] == {"settle": [0.2, 0.3], "regain": [0.4], "medials": {"V": {"n": 2, "reopens": 1}}}
    assert table["modes"]["minor"]["medials"] == {"half": {"n": 1, "reopens": 0}}
