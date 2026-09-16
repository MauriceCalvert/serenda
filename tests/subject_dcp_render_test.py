"""The manifest render path (subject_dcp_render): a survivor row round-trips back to
the pair the sweep held -- degrees, contour, rhythm, alterations -- and, when the row
carries the harmonic skeleton, to the whole DcpSubjectResult, so the full demo family
(.mid/.note/.pdf/.yaml) regenerates without a solve. A pre-fields manifest row is
refused, never guessed; a skeleton-less (older) row still renders the audio/engraving
but skips the .yaml, which cannot be rebuilt losslessly."""
from fractions import Fraction
from pathlib import Path

import pytest

from subject_generator.subject_dcp_render import (
    pair_from_survivor, render_survivor, result_from_survivor,
)

_FRAME: dict = {"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"}


def _row(**over) -> dict:
    base = dict(
        seed=42, home_mode="major",
        subject_degrees=[1, 5, 4, 3, 2, 1, 7, 1],
        subject_durations=["1/4"] * 8,
        subject_pitch_levels=[0, -3, -4, -5, -6, -7, -8, -7],
        cs_degrees=[3, 2, 1, 7, 6, 5, 4, 3],
        cs_durations=["1/4"] * 8,
        cs_pitch_levels=[0, -1, -2, -3, -4, -5, -6, -7],
        kopfmotiv_notes=5,
        harmonic_skeleton=["I", "V"],
    )
    base.update(over)
    return base


def _certified_row(**over) -> dict:
    """A row with the full DCP verdict + quality figures a lossless reconstruction
    reads: invertibility, both stretto blocks and the three quality scores. It also carries the
    `subject_interest` a committed row swept before that score retired still holds, which the
    reconstruction must ignore."""
    return _row(
        invertible_at=[10, 12],
        inversion_shifts=[
            {"distance": 10, "diatonic_shift": 16},
            {"distance": 12, "diatonic_shift": 11},
        ],
        stretto_offsets=[{"offset": "1/4", "overlap": 0.75, "quality": 0.8}],
        inversion_stretto_offsets=[{"offset": "3/8", "overlap": 0.62, "quality": 0.6}],
        stretto_richness=0.6, inversion_richness=0.4,
        grail_quality=0.4, subject_interest=0.1234,
        **over,
    )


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
        row=_row(home_mode="minor", cs_alteration=[0, 0, 0, 1, 0, 0, 0, 0]), frame=_FRAME,
    )
    assert pair.cs1_alteration == [0, 0, 0, 1, 0, 0, 0, 0]
    assert pair.home_key == "Am"  # minor spelled in its canonical key for rendering


def check_dominant_opening_row_gets_a_tonal_answer() -> None:
    """The compose path (pair_from_survivor) answers a V-opening subject TONALLY and
    rebuilds a brief that opens on the dominant, matching the drawn subject -- not the
    old hardcoded 'real' answer / default opening degree."""
    pair, brief = pair_from_survivor(
        row=_row(subject_degrees=[5, 4, 3, 2, 1, 7, 6, 5]), frame=_FRAME,
    )
    assert brief.opening_degree == 5
    assert pair.answer_type == "tonal"
    assert pair.answer_degrees[0] == 1  # a dominant subject is answered on the tonic


def check_tonic_plain_head_row_gets_a_real_answer() -> None:
    """A tonic-opening subject whose head stays in the tonic region is answered REALLY
    (transposed up a diatonic fifth), the brief opening on the tonic."""
    pair, brief = pair_from_survivor(
        row=_row(subject_degrees=[1, 3, 2, 1, 2, 3, 4, 3]), frame=_FRAME,
    )
    assert brief.opening_degree == 1
    assert pair.answer_type == "real"
    assert pair.answer_degrees[0] == 5  # a tonic subject is answered on the dominant


def check_render_writes_the_audition_files(tmp_path: Path) -> None:
    from output.pdf_compile import lilypond_path
    paths = render_survivor(
        row=_row(), frame=_FRAME, out_dir=tmp_path, stem="prize00_C_s42", tempo=110,
    )
    assert all(p.exists() and p.stat().st_size > 0 for p in paths), paths
    suffixes = {p.suffix for p in paths}
    # The demonstration .mid/.note and the lean .yaml are always written (the row
    # carries the skeleton); the engraved .pdf is best-effort -- present iff LilyPond
    # is installed, omitted (not failed) when it is absent.
    assert {".mid", ".note", ".yaml"} <= suffixes, suffixes
    assert (".pdf" in suffixes) == (lilypond_path() is not None), suffixes


def check_render_skips_yaml_for_skeletonless_row(tmp_path: Path) -> None:
    """A legacy row (with the realisable lines but no harmonic_skeleton) still renders
    the audio/engraving family; the .yaml is skipped rather than guessed, since its
    real solved skeleton is gone."""
    row = _row()
    del row["harmonic_skeleton"]
    paths = render_survivor(
        row=row, frame=_FRAME, out_dir=tmp_path, stem="dcp00_C_s42", tempo=110,
    )
    suffixes = {p.suffix for p in paths}
    assert {".mid", ".note"} <= suffixes, suffixes
    assert ".yaml" not in suffixes, "the .yaml cannot be rebuilt without the skeleton"


def check_result_reconstructs_losslessly() -> None:
    """result_from_survivor rebuilds the quality figures, the skeleton and the certified
    distances a row carries -- the manifest alone rebuilds the result the .yaml needs."""
    result = result_from_survivor(row=_certified_row(), frame=_FRAME)
    assert result.skeleton == ("I", "V")
    assert result.richness == 0.6
    assert result.inversion_richness == 0.4
    assert result.grail_quality == 0.4                  # recomputed min(0.6, 0.4)
    assert result.certification.certified_distances == (9, 11)  # interval names -> steps
    assert result.certification.shift_at(9) == 16
    assert [(o.offset, o.quality) for o in result.stretto_offsets] == [
        (Fraction(1, 4), Fraction(4, 5))]               # quality 0.8 == 4/5, exact at 2 dp
    assert [(o.offset, o.quality) for o in result.inversion_stretto_offsets] == [
        (Fraction(3, 8), Fraction(3, 5))]               # quality 0.6 == 3/5


def check_reconstructed_result_writes_the_yaml() -> None:
    from subject_generator.subject_dcp_entry import CatalogueEntry  # noqa: F401
    from subject_generator.subject_dcp_output import write_entry
    import tempfile
    result = result_from_survivor(row=_certified_row(), frame=_FRAME)
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "prize_C_42_00.yaml"
        write_entry(result=result, path=out)
        text = out.read_text(encoding="ascii")
    assert "harmonic_skeleton: ['I', 'V']" in text, text
    assert "invertible_at: [10, 12]" in text, text
    assert "  degrees: [1, 5, 4, 3, 2, 1, 7, 1]" in text, text


def check_reconstruct_refuses_skeletonless_row() -> None:
    """FALSIFIABLE: a legacy row without harmonic_skeleton cannot rebuild the result
    losslessly, so result_from_survivor refuses it rather than guessing an empty one."""
    row = _certified_row()
    del row["harmonic_skeleton"]
    with pytest.raises(AssertionError, match="harmonic_skeleton"):
        result_from_survivor(row=row, frame=_FRAME)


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


def check_a_composed_row_round_trips_its_gesture() -> None:
    """A complex-product row carries its composed subject's recipe back onto the pair; a joint row,
    which has none, rebuilds a pair without one."""
    recipe = "scale(0, 1, 2)+seq(x2)+leap_fill+close(1/4)"
    pair, _ = pair_from_survivor(row=_row(gesture=recipe), frame=_FRAME)
    assert pair.gesture == recipe
    joint, _ = pair_from_survivor(row=_row(), frame=_FRAME)
    assert joint.gesture is None


def check_a_non_string_gesture_is_refused() -> None:
    """FALSIFIABLE: a hand-edited gesture that is not a string is refused, not stringified."""
    with pytest.raises(AssertionError, match="gesture must be a string"):
        pair_from_survivor(row=_row(gesture=42), frame=_FRAME)
