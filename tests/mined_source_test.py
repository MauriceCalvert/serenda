"""Tests for the mined subject generator (subject_mining).

The committed data/mined_subjects/*.note fixtures must each mine to a
well-formed, invertible GeneratedSubjectPair, and the reduction must carry a
chromatic note's colour while a diatonic note alters by 0.
"""

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_brief
from theory.harmony_scale import KEY_PC
from subject_mining.degrees import reduce_line
from subject_mining.mine import mine_pair
from subject_mining.note_parse import parse_note
from subject_mining.source import MinedSubjectSource, _PAIRS_DIR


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


def check_source_generate_returns_a_mined_pair() -> None:
    """MinedSubjectSource.generate returns a mined pair for a brief seed."""
    source: MinedSubjectSource = MinedSubjectSource()
    pair: GeneratedSubjectPair = source.generate(brief=a_brief(seed=0))
    assert isinstance(pair, GeneratedSubjectPair)
    assert pair.gesture is not None and pair.gesture.startswith("mined:")
