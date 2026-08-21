"""The manifest render path (subject_dcp_render): a survivor row round-trips back to
the pair the sweep held -- degrees, contour, rhythm, alterations -- and renders to
.mid/.note without a solve; a pre-fields manifest row is refused, never guessed."""
from fractions import Fraction
from pathlib import Path

import pytest

from subject_generator.subject_dcp_render import pair_from_survivor, render_survivor

_FRAME: dict = {"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"}


def _row(**over) -> dict:
    base = dict(
        seed=42, home_key="C",
        subject_degrees=[1, 5, 4, 3, 2, 1, 7, 1],
        subject_durations=["1/4"] * 8,
        subject_pitch_levels=[0, -3, -4, -5, -6, -7, -8, -7],
        cs_degrees=[3, 2, 1, 7, 6, 5, 4, 3],
        cs_durations=["1/4"] * 8,
        cs_pitch_levels=[0, -1, -2, -3, -4, -5, -6, -7],
        kopfmotiv_notes=5,
    )
    base.update(over)
    return base


def check_row_round_trips_to_the_pair() -> None:
    pair, brief = pair_from_survivor(row=_row(), frame=_FRAME)
    assert pair.subject_degrees == [1, 5, 4, 3, 2, 1, 7, 1]
    assert pair.subject_pitch_levels == [0, -3, -4, -5, -6, -7, -8, -7], (
        "the FALLING contour must survive -- degrees alone would read 1->5 as rising"
    )
    assert pair.subject_durations == [Fraction(1, 4)] * 8
    assert pair.cs1_pitch_levels[0] == 0 and pair.cs1_degrees[0] == 3
    assert pair.zones.kopfmotiv_end == 5, "the pinned head length must survive"
    assert pair.subject_alteration is None
    assert brief.metre == (4, 4) and brief.subject_length_bars == 2


def check_alterations_survive_when_present() -> None:
    pair, _ = pair_from_survivor(
        row=_row(home_key="Am", cs_alteration=[0, 0, 0, 1, 0, 0, 0, 0]), frame=_FRAME,
    )
    assert pair.cs1_alteration == [0, 0, 0, 1, 0, 0, 0, 0]
    assert pair.home_key == "Am"


def check_render_writes_the_audition_files(tmp_path: Path) -> None:
    from output.pdf_compile import lilypond_path
    paths = render_survivor(
        row=_row(), frame=_FRAME, out_dir=tmp_path, stem="prize00_C_s42", tempo=110,
    )
    assert all(p.exists() and p.stat().st_size > 0 for p in paths), paths
    suffixes = {p.suffix for p in paths}
    # The demonstration .mid/.note are always written; the engraved .pdf is best-effort
    # -- present iff LilyPond is installed, omitted (not failed) when it is absent.
    assert {".mid", ".note"} <= suffixes, suffixes
    assert (".pdf" in suffixes) == (lilypond_path() is not None), suffixes


def check_dcp_certifications_are_carried_when_present() -> None:
    pair, _ = pair_from_survivor(
        row=_row(
            invertible_at=[8, 10, 12],
            inversion_shifts=[
                {"distance": 8, "diatonic_shift": 14},
                {"distance": 10, "diatonic_shift": 16},
                {"distance": 12, "diatonic_shift": 11},
            ],
            stretto_offsets=[{"offset": "3/16", "overlap": 0.81, "quality": 0.91}],
        ),
        frame=_FRAME,
    )
    assert pair.invertible_at == (8, 10, 12)
    assert pair.inversion_shifts == ((8, 14), (10, 16), (12, 11))
    assert pair.stretto_offsets == ((Fraction(3, 16), 0.81, 0.91),)


def check_certifications_default_empty_when_absent() -> None:
    pair, _ = pair_from_survivor(row=_row(), frame=_FRAME)
    assert pair.invertible_at == ()
    assert pair.inversion_shifts == ()
    assert pair.stretto_offsets == ()


def check_certified_distance_without_a_shift_is_refused() -> None:
    with pytest.raises(AssertionError, match="every certified distance needs"):
        pair_from_survivor(
            row=_row(
                invertible_at=[8, 10, 12],
                inversion_shifts=[{"distance": 8, "diatonic_shift": 14}],
            ),
            frame=_FRAME,
        )


def check_pre_fields_row_is_refused() -> None:
    row = _row()
    del row["subject_pitch_levels"]
    with pytest.raises(AssertionError, match="predates the realisable-row fields"):
        pair_from_survivor(row=row, frame=_FRAME)


def check_frameless_manifest_is_refused() -> None:
    with pytest.raises(AssertionError, match="no `frame:` header"):
        pair_from_survivor(row=_row(), frame=None)
