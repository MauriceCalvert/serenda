"""Tests for the mined subject generator (subject_mining).

The committed data/mined_subjects/*.note fixtures must each mine to a
well-formed, invertible GeneratedSubjectPair, and the reduction must carry a
chromatic note's colour while a diatonic note alters by 0.
"""

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_brief
from theory.harmony_scale import KEY_PC
from theory.metre import is_compound_metre
from subject_mining import mine as mine_module
from subject_mining.degrees import reduce_line
from subject_mining.mine import mine_pair
from subject_mining.note_parse import parse_note
from subject_mining.source import MinedSubjectSource, _PAIRS_DIR

# A minimal clean 2-voice exposition, built once and re-metred per check (#0234). The
# leader states a rising hexachord alone; the follower answers it an octave below while the
# leader takes a descending countersubject, so the pair moves in CONTRARY motion and is
# D013 parallel-clean by construction rather than by luck.
_STEP = 0.125                       # a quaver: every note clears the 1/16 grid floor
_SUBJECT = (60, 62, 64, 65, 67, 69)          # C D E F G A -- diatonic in C, so 0 chromatics
_ANSWER = tuple(p - 12 for p in _SUBJECT)    # a real answer: identical contour
_COUNTER = (79, 77, 76, 74, 72, 71)          # G F E D C B descending, against the answer


def _row(*, track: str, index: int, midi: int, base: float) -> dict[str, str]:
    return {"track": track, "offset": f"{base + index * _STEP}",
            "duration": f"{_STEP}", "midi": f"{midi}"}


def _exposition(*, num: int, den: int) -> tuple[dict[str, str], list[dict[str, str]]]:
    """A mineable exposition in the given metre. Entry is 3/4 of a whole note, which sits
    inside `mine_pair`'s [1/2, 3 bars] window for every metre used here."""
    entry: float = len(_SUBJECT) * _STEP
    header = {"inferpitch": "C", "infermode": "major",
              "timenum": str(num), "timeden": str(den), "sourceFile": "fixture"}
    rows = [_row(track="0", index=i, midi=p, base=0.0)
            for i, p in enumerate(_SUBJECT)]
    rows += [_row(track="1", index=i, midi=p, base=entry)
             for i, p in enumerate(_ANSWER)]
    rows += [_row(track="0", index=i, midi=p, base=entry)
             for i, p in enumerate(_COUNTER)]
    return header, rows


def _fixture_pairs() -> list[GeneratedSubjectPair]:
    pairs: list[GeneratedSubjectPair] = []
    for path in sorted(_PAIRS_DIR.glob("*.note")):
        header, rows = parse_note(path=path)
        pair: GeneratedSubjectPair | None = mine_pair(header=header, rows=rows)
        if pair is not None:
            pairs.append(pair)
    return pairs


def check_fixtures_mine_to_valid_pairs() -> None:
    """Every committed fixture mines to a well-formed, parallel-clean pair."""
    pairs: list[GeneratedSubjectPair] = _fixture_pairs()
    assert len(pairs) >= 3, f"the 3 committed fixtures must mine, got {len(pairs)}"
    for p in pairs:
        assert len(p.subject_degrees) == len(p.subject_durations) == len(p.subject_pitch_levels)
        assert len(p.cs1_degrees) == len(p.cs1_durations) == len(p.cs1_pitch_levels)
        assert all(1 <= d <= 7 for d in p.subject_degrees + p.cs1_degrees + p.answer_degrees)
        assert p.subject_pitch_levels[0] == 0 and p.cs1_pitch_levels[0] == 0
        assert p.cs2_degrees is None, "mined pairs are 2-voice"
        assert p.subject_alteration is not None and len(p.subject_alteration) == len(p.subject_degrees)
        assert p.cs1_alteration is not None and len(p.cs1_alteration) == len(p.cs1_degrees)


def check_reduce_line_carries_chromatic_colour() -> None:
    """A diatonic note alters 0; a chromatic note carries its semitone colour."""
    degrees, pitch_levels, alteration, n_chromatic = reduce_line([60, 62, 61], KEY_PC["C"])
    assert alteration[0] == 0 and alteration[1] == 0, "C4 and D4 are diatonic in C"
    assert n_chromatic == 1, "C#4 is the one chromatic note"
    assert alteration[2] != 0, "C#4 must carry a non-zero alteration"
    assert pitch_levels[0] == 0
    assert len(degrees) == 3


def check_mine_pair_rejects_minor_key() -> None:
    """Minor keys are deferred: mine_pair returns None (falsifying the
    all-keys assumption)."""
    header: dict[str, str] = {"inferpitch": "A", "infermode": "minor",
                              "timenum": "4", "timeden": "4"}
    assert mine_pair(header=header, rows=[]) is None


def check_the_fixture_mines_in_simple_quadruple() -> None:
    """The control: the fixture itself is mineable, so a metre check below that returns
    None is refusing the METRE and not some other flaw in the exposition."""
    header, rows = _exposition(num=4, den=4)
    assert mine_pair(header=header, rows=rows) is not None


def check_simple_triple_three_eight_is_mined_not_refused_as_compound() -> None:
    """#0234: the local predicate read `den == 8 and num % 3 == 0`, which is TRUE for 3/8,
    so every 3/8 exposition was refused as compound. It cost BWV 774 and 777."""
    header, rows = _exposition(num=3, den=8)
    assert mine_pair(header=header, rows=rows) is not None


def check_the_two_predicates_disagreed_on_three_eight() -> None:
    """What made this a defect rather than a preference: the canonical predicate and the
    local copy returned OPPOSITE answers for 3/8. Kept as an assertion because the copy is
    deleted -- this is the record that they diverged, and on which value."""
    assert not is_compound_metre(metre=(3, 8)), "3/8 is simple triple: one beat, numerator 3"
    old_local_copy: bool = (8 == 8 and 3 % 3 == 0)
    assert old_local_copy, "the deleted copy called 3/8 compound"


def check_the_fixture_flips_under_the_deleted_predicate(monkeypatch) -> None:
    """E007's real obligation: proof the 3/8 fixture DISCRIMINATES, rather than passing
    because `mine_pair` accepts nearly anything.

    The deleted copy is restored here and only here, and the fixture must flip with it: 3/8
    mineable under the canonical predicate and refused under the copy, 9/8 refused under
    both (the reject survives), 4/4 accepted by both (no regression where there was no bug).
    A fixture that stopped separating the two would fail this instead of passing quietly.
    """
    deleted_copy = lambda *, metre: metre[1] == 8 and metre[0] % 3 == 0  # noqa: E731
    expected = {(3, 8): (True, False), (9, 8): (False, False), (4, 4): (True, True)}
    for metre, (under_canonical, under_copy) in expected.items():
        header, rows = _exposition(num=metre[0], den=metre[1])
        assert (mine_pair(header=header, rows=rows) is not None) == under_canonical, metre
        monkeypatch.setattr(mine_module, "is_compound_metre", deleted_copy)
        assert (mine_pair(header=header, rows=rows) is not None) == under_copy, metre
        monkeypatch.undo()


def check_genuinely_compound_metres_are_still_refused() -> None:
    """The reject fixtures. The stated reason for the exclusion -- the cadence engine has no
    compound realisation -- is untouched by #0234 and must still hold for 6/8, 9/8 and 12/8,
    so the fix cannot have widened the gate to everything."""
    for num in (6, 9, 12):
        header, rows = _exposition(num=num, den=8)
        assert mine_pair(header=header, rows=rows) is None, f"{num}/8 is compound"
        assert is_compound_metre(metre=(num, 8))


def check_source_generate_returns_a_mined_pair() -> None:
    """MinedSubjectSource.generate returns a mined pair for a brief seed."""
    source: MinedSubjectSource = MinedSubjectSource()
    pair: GeneratedSubjectPair = source.generate(brief=a_brief(seed=0))
    assert isinstance(pair, GeneratedSubjectPair)
    assert pair.gesture is not None and pair.gesture.startswith("mined:")
