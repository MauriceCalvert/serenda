"""Tests for the render temperament (publisher.temperament, findings #0366, #0469).

The temperament used to live in each fx_source's Sforzando microtuning, which provably never
reached the audio, and then in per-note pitch bends, which one channel could not give two
simultaneous notes. These pin the replacement: A-anchored per-pitch-class offsets from a Scala
scale, the tuned patch copy each render loads (where it lives, that writing it is idempotent),
and the refusals that stop a render loading a patch tuned wrongly -- the library's own, a copy
tuned to another temperament, and a stale or hand-edited copy.
"""
from pathlib import Path

import pytest

from publisher.temperament import (
    Temperament, assert_tuned_patch, load_temperament, tuned_patch_path, write_tuned_patch,
)

_WERCK3: Path = Path(__file__).resolve().parent.parent / "data" / "tuning" / "werck3.scl"


def _scl(tmp: Path, degrees: list[str], name: str = "t.scl") -> Path:
    p: Path = tmp / name
    p.write_text("! test\n" + f"{len(degrees)}\n!\n" + "\n".join(degrees) + "\n", encoding="utf-8")
    return p


def _werckmeister() -> Temperament:
    return load_temperament(scale=_WERCK3, tonic="C")


# --- the offsets ------------------------------------------------------------

def check_werckmeister_is_anchored_on_a() -> None:
    """A keeps the host's reference pitch; the rest move by their tempered deviation. The
    values are the retired FFT-verified MTS chain's (C4 = 248.5 Hz at A4 = 415)."""
    offsets = _werckmeister().offsets_cents
    assert offsets[9] == 0.0                       # A
    # F# sits where A does, to the scale's written precision: werck3.scl gives A as the rounded
    # "888.26999" cents but F# as the exact ratio 1024/729, so they differ by ~5e-6 cents.
    assert offsets[6] == pytest.approx(0.0, abs=1e-3)
    assert offsets[0] == pytest.approx(11.73, abs=0.01)        # C
    assert offsets[4] == pytest.approx(1.955, abs=0.01)        # E
    assert offsets[7] == pytest.approx(7.82, abs=0.01)         # G


def check_an_equal_tempered_scale_moves_nothing(tmp_path: Path) -> None:
    equal = [f"{100.0 * k:.1f}" for k in range(1, 13)]
    temperament = load_temperament(scale=_scl(tmp_path, equal), tonic="C")
    assert temperament.offsets_cents == pytest.approx((0.0,) * 12, abs=1e-9)


def check_the_tonic_decides_where_the_scale_sits() -> None:
    """Werckmeister on A is a different tuning from Werckmeister on C: its major third lands
    on C#, not E."""
    on_a = load_temperament(scale=_WERCK3, tonic="A").offsets_cents
    assert on_a[1] == pytest.approx(390.225 - 400.0, abs=0.01)   # C# = degree 4 above A
    assert on_a != _werckmeister().offsets_cents
    assert (_werckmeister().label, load_temperament(scale=_WERCK3, tonic="A").label) == (
        "werck3 on C", "werck3 on A")


def check_rejects_a_scale_that_is_not_twelve_degrees(tmp_path: Path) -> None:
    seven = ["200.0", "400.0", "500.0", "700.0", "900.0", "1100.0", "1200.0"]
    with pytest.raises(AssertionError, match="12 degrees"):
        load_temperament(scale=_scl(tmp_path, seven), tonic="C")


def check_rejects_an_unknown_tonic() -> None:
    with pytest.raises(AssertionError, match="not a pitch name"):
        load_temperament(scale=_WERCK3, tonic="H")


def check_rejects_a_label_that_is_not_a_file_name_fragment() -> None:
    with pytest.raises(AssertionError, match="file-name fragment"):
        Temperament(offsets_cents=(0.0,) * 12, label="werck3/on C")


# --- the tuned patch copy ---------------------------------------------------

def _library(tmp_path: Path) -> Path:
    patch = tmp_path / "Harpsichord - Normal.sfz"
    patch.write_text("<group>\ntrigger=attack\n<region>\nsample=h/C4.wav\npitch_keycenter=60\n"
                     "lokey=60\nhikey=61\n", encoding="utf-8")
    return patch


def check_the_tuned_copy_sits_beside_its_library_patch_named_for_the_temperament(
        tmp_path: Path) -> None:
    """HOLD: beside the library's own, so its relative sample paths resolve."""
    library = _library(tmp_path)
    copy = write_tuned_patch(library, _werckmeister())
    assert copy == tuned_patch_path(library, _werckmeister())
    assert copy.name == "Harpsichord - Normal (werck3 on C).sfz" and copy.parent == tmp_path
    text = copy.read_text(encoding="utf-8")
    assert "tune=11.73" in text and "lokey=60" in text and "lokey=61" in text
    assert_tuned_patch(copy, _werckmeister())


def check_writing_the_copy_again_leaves_it_untouched_and_rewrites_a_stale_one(
        tmp_path: Path) -> None:
    library = _library(tmp_path)
    copy = write_tuned_patch(library, _werckmeister())
    stamp = copy.stat().st_mtime_ns
    assert write_tuned_patch(library, _werckmeister()).stat().st_mtime_ns == stamp
    copy.write_text("<region>\nsample=h/C4.wav\n", encoding="utf-8")
    write_tuned_patch(library, _werckmeister())
    assert_tuned_patch(copy, _werckmeister())


def check_refuses_the_library_patch_itself(tmp_path: Path) -> None:
    """MUST-REJECT: the library's own patch sounds equal temperament."""
    with pytest.raises(AssertionError, match="is not tuned to werck3 on C"):
        assert_tuned_patch(_library(tmp_path), _werckmeister())


def check_refuses_a_copy_tuned_to_another_temperament(tmp_path: Path) -> None:
    """MUST-REJECT: Werckmeister on A is not the declared Werckmeister on C."""
    on_a = write_tuned_patch(_library(tmp_path), load_temperament(scale=_WERCK3, tonic="A"))
    with pytest.raises(AssertionError, match="is not tuned to werck3 on C"):
        assert_tuned_patch(on_a, _werckmeister())


def check_refuses_a_stale_or_hand_edited_copy(tmp_path: Path) -> None:
    """MUST-REJECT: a copy that no longer holds its library patch tuned -- the library changed
    under it, or someone edited it -- sounds whatever it now says."""
    library = _library(tmp_path)
    copy = write_tuned_patch(library, _werckmeister())
    copy.write_text(copy.read_text(encoding="utf-8").replace("tune=11.73", "tune=0"),
                    encoding="utf-8")
    with pytest.raises(AssertionError, match="stale or edited by hand"):
        assert_tuned_patch(copy, _werckmeister())
    fresh = write_tuned_patch(library, _werckmeister())
    library.write_text(library.read_text(encoding="utf-8").replace("hikey=61", "hikey=62"),
                       encoding="utf-8")
    with pytest.raises(AssertionError, match="stale or edited by hand"):
        assert_tuned_patch(fresh, _werckmeister())
