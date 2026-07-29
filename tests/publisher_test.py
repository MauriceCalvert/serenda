"""Falsifiable tests for the publisher's scala/temperament parsing and publish naming.

Each validator ships with a fixture it must REJECT (a malformed .scl), so a checker
that never fails cannot slip through. The bundle-side concerns -- brief dumping, FLAC
Vorbis comments, the render command -- live in publisher_bundle_test.py; this module
was split at that seam when the package moved under src/ (M008 module cap).
"""

import math
from datetime import date
from pathlib import Path

import pytest

from publisher import naming, scala

_WERCK3: Path = Path(__file__).resolve().parent.parent / "src" / "publisher" / "werck3.scl"


# --------------------------------------------------------------------------- #
# Scala parsing
# --------------------------------------------------------------------------- #
def check_parse_werck3_degrees() -> None:
    deg = scala.parse_scala(_WERCK3)
    assert len(deg) == 12
    assert abs(deg[0] - 90.225) < 1e-3      # 256/243
    assert abs(deg[-1] - 1200.0) < 1e-6     # the octave 2/1


def check_scala_ratio_and_cents(tmp_path: Path) -> None:
    scl = tmp_path / "tiny.scl"
    scl.write_text("! t\n3\n!\n100.0\n3/2\n2/1\n", encoding="utf-8")
    deg = scala.parse_scala(scl)
    assert abs(deg[0] - 100.0) < 1e-9
    assert abs(deg[1] - 1200.0 * math.log2(1.5)) < 1e-6
    assert abs(deg[2] - 1200.0) < 1e-9


def check_scala_rejects_non_octave(tmp_path: Path) -> None:
    scl = tmp_path / "bad.scl"
    scl.write_text("! t\n2\n!\n100.0\n1100.0\n", encoding="utf-8")  # last != 1200
    with pytest.raises(AssertionError):
        scala.parse_scala(scl)


def check_scala_rejects_wrong_count(tmp_path: Path) -> None:
    scl = tmp_path / "bad.scl"
    scl.write_text("! t\n12\n!\n256/243\n2/1\n", encoding="utf-8")  # says 12, has 2
    with pytest.raises(AssertionError):
        scala.parse_scala(scl)


# --------------------------------------------------------------------------- #
# Werckmeister III temperament (the .scl the render loads into Sforzando)
# --------------------------------------------------------------------------- #
def check_werckmeister_major_third() -> None:
    # C-E is 390.225 cents in Werckmeister III (between pure 386.31 and equal 400)
    # -- the temperament's signature. Guards the werck3.scl the operator loads into
    # Sforzando; FluidSynth's cents maths was retired 2026-07-08, so verify the
    # SOURCE .scl directly (pitch-class cents = 1/1 at 0 + the first 11 degrees).
    deg = scala.parse_scala(_WERCK3)
    pc = [0.0] + deg[:11]
    assert abs((pc[4] - pc[0]) - 390.225) < 1e-3


# --------------------------------------------------------------------------- #
# Naming
# --------------------------------------------------------------------------- #
def check_stem_major() -> None:
    assert naming.piece_stem(index=1, genre="prelude", home_key="C", mode="major") \
        == "001_Prelude_C_Major"


def check_stem_minor_strips_m() -> None:
    assert naming.piece_stem(index=2, genre="chaconne", home_key="Am", mode="minor") \
        == "002_Chaconne_A_Minor"


def check_next_index(tmp_path: Path) -> None:
    assert naming.next_index(tmp_path) == 1
    (tmp_path / "001_Prelude_C_Major").mkdir()
    (tmp_path / "003_Minuet_G_Major").mkdir()
    (tmp_path / "not_a_piece").mkdir()
    assert naming.next_index(tmp_path) == 4


def check_stem_appends_the_consort() -> None:
    # A published piece names its consort, so two renders of one piece through
    # different consorts get distinct bundles. Falsifiable against the bare stem.
    assert naming.piece_stem(
        index=5, genre="minuet", home_key="D", mode="major", consort="florence",
    ) == "005_Minuet_D_Major_Florence"


def check_stem_title_supersedes_genre_and_consort() -> None:
    # An explicit genre title (e.g. bwv1054 -> "Bach_ritornello") replaces the
    # genre string AND suppresses the consort suffix. Falsifiable: with no
    # title the SAME call keeps the genre + consort (check_stem_appends...).
    assert naming.piece_stem(
        index=9, genre="bwv1054", home_key="G", mode="major",
        consort="harpsichord", title="Bach_ritornello",
    ) == "009_Bach_ritornello_G_Major"


def check_title_supersedes_genre_in_metadata_title() -> None:
    assert naming.piece_title(
        genre="bwv1054", home_key="G", mode="major", title="Bach_ritornello",
    ) == "Bach ritornello in G Major"


def check_allocate_bundle_honours_explicit_index(tmp_path: Path) -> None:
    from types import SimpleNamespace

    from publisher.publish import _allocate_bundle

    brief = SimpleNamespace(
        genre="minuet", home_key="D", mode="major", consort="florence",
        title=None)
    idx, bundle = _allocate_bundle(brief, tmp_path, index=5)
    assert idx == 5 and bundle.name == "005_Minuet_D_Major_Florence" and bundle.is_dir()
    # An explicit slot that is already taken is REFUSED (not silently bumped).
    with pytest.raises(AssertionError, match="is taken"):
        _allocate_bundle(brief, tmp_path, index=5)
    # Auto-indexing still bumps past what exists (005 is now occupied).
    auto_idx, _auto = _allocate_bundle(brief, tmp_path)
    assert auto_idx == 6


def check_roman_date() -> None:
    assert naming.roman_date(date(2026, 7, 16)) == "16 VII 2026"
    assert naming.roman_date(date(2026, 1, 1)) == "1 I 2026"
    assert naming.roman_date(date(2026, 12, 31)) == "31 XII 2026"


def check_piece_title() -> None:
    assert naming.piece_title(genre="prelude", home_key="C", mode="major") \
        == "Prelude in C Major"
    assert naming.piece_title(genre="chaconne", home_key="Am", mode="minor") \
        == "Chaconne in A Minor"

