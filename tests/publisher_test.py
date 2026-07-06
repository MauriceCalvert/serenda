"""Falsifiable tests for the publisher package: scala parsing, the A4=415
Werckmeister tuning maths, publish naming, and the resolved-brief dumper.

Each validator ships with a fixture it must REJECT (a malformed .scl, an
un-YAML-able brief leaf), so a checker that never fails cannot slip through.
"""

import math
import struct
from datetime import date
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from publisher import brief_dump, flac_tags, naming, scala, tuning

_WERCK3: Path = Path(__file__).resolve().parent.parent / "publisher" / "werck3.scl"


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
# Tuning maths (A4 = 415, Werckmeister III)
# --------------------------------------------------------------------------- #
def check_a4_is_415() -> None:
    deg = scala.parse_scala(_WERCK3)
    assert abs(tuning.key_frequency(69, deg) - 415.0) < 1e-6


def check_octaves_of_a() -> None:
    deg = scala.parse_scala(_WERCK3)
    assert abs(tuning.key_frequency(57, deg) - 207.5) < 1e-4   # A3
    assert abs(tuning.key_frequency(81, deg) - 830.0) < 1e-4   # A5


def check_werckmeister_major_third() -> None:
    # C-E is 390.225 cents in Werckmeister III (between pure 386.31 and equal
    # 400) -- the temperament's signature, not equal temperament.
    deg = scala.parse_scala(_WERCK3)
    pc = tuning.pitch_class_cents(deg)
    assert abs((pc[4] - pc[0]) - 390.225) < 1e-3


def check_negative_pitches_clamped() -> None:
    deg = scala.parse_scala(_WERCK3)
    pitches = tuning.fluid_pitches(deg)
    assert len(pitches) == 128
    assert all(p >= 0.0 for p in pitches)
    assert pitches[0] == 0.0            # MIDI 0 falls below 0 and is clamped


def check_tuning_commands_shape() -> None:
    deg = scala.parse_scala(_WERCK3)
    lines = tuning.tuning_commands(deg).splitlines()
    assert sum(1 for ln in lines if ln.startswith("tuning ")) == 1
    assert sum(1 for ln in lines if ln.startswith("tune ")) == 128
    assert sum(1 for ln in lines if ln.startswith("settuning ")) == 16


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


def check_roman_date() -> None:
    assert naming.roman_date(date(2026, 7, 16)) == "16 VII 2026"
    assert naming.roman_date(date(2026, 1, 1)) == "1 I 2026"
    assert naming.roman_date(date(2026, 12, 31)) == "31 XII 2026"


# --------------------------------------------------------------------------- #
# Resolved-brief dumper
# --------------------------------------------------------------------------- #
def _resolve_prelude():
    from brief.brief_resolver import resolve
    from driver_scoring import AFFECTS_DIR, GENRES_DIR
    return resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "prelude", "home_key": "C", "seed": 42},
    )


def check_brief_dump_roundtrip(tmp_path: Path) -> None:
    rb = _resolve_prelude()
    out = brief_dump.dump_brief(rb, tmp_path / "x.brief")
    loaded = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert loaded["genre"] == "prelude"
    assert loaded["home_key"] == "C"
    assert loaded["metre"] == [4, 4]                 # tuple -> list
    assert Fraction(loaded["anacrusis"]) == rb.anacrusis  # Fraction -> str, round-trips
    assert loaded["seed"] == 42


def check_brief_dump_rejects_unyamlable() -> None:
    with pytest.raises(AssertionError):
        brief_dump._yamlify({"bad": {1, 2, 3}})       # a set is not YAML-safe here


# --------------------------------------------------------------------------- #
# FLAC Vorbis-comment metadata
# --------------------------------------------------------------------------- #
def _minimal_flac(*, with_comment: bool) -> tuple[bytes, bytes]:
    """A tiny valid-shaped FLAC: 'fLaC' + STREAMINFO (+ optional VORBIS_COMMENT)
    + fake audio frames. Returns (bytes, audio_tail)."""
    out = bytearray(b"fLaC")
    streaminfo = bytes(34)
    audio = b"AUDIOFRAMES-DEADBEEF"
    if with_comment:
        out += bytes([0x00]) + len(streaminfo).to_bytes(3, "big") + streaminfo
        vc = struct.pack("<I", 7) + b"libtest" + struct.pack("<I", 0)
        out += bytes([0x80 | 4]) + len(vc).to_bytes(3, "big") + vc
    else:
        out += bytes([0x80]) + len(streaminfo).to_bytes(3, "big") + streaminfo
    return bytes(out) + audio, audio


def check_flac_tags_roundtrip(tmp_path: Path) -> None:
    composer = "S" + chr(0xE9) + "renda"              # "Serenda" with acute e (UTF-8)
    data, audio = _minimal_flac(with_comment=True)
    p = tmp_path / "x.flac"
    p.write_bytes(data)
    tags = {"TITLE": "Prelude in C Major", "COMPOSER": composer,
            "ARTIST": composer, "GENRE": "Prelude", "DATE": "2026/07/06"}
    flac_tags.write_vorbis_comments(p, tags)
    assert flac_tags.read_vorbis_comments(p) == tags   # UTF-8 acute-e round-trips
    assert p.read_bytes()[:4] == b"fLaC"
    assert p.read_bytes().endswith(audio)              # audio frames byte-preserved


def check_flac_tags_inserted_when_absent(tmp_path: Path) -> None:
    data, audio = _minimal_flac(with_comment=False)   # STREAMINFO only, no comment block
    p = tmp_path / "y.flac"
    p.write_bytes(data)
    flac_tags.write_vorbis_comments(p, {"TITLE": "Minuet in G Major"})
    assert flac_tags.read_vorbis_comments(p) == {"TITLE": "Minuet in G Major"}
    assert p.read_bytes().endswith(audio)


def check_flac_tags_rejects_non_flac(tmp_path: Path) -> None:
    p = tmp_path / "bad.flac"
    p.write_bytes(b"NOTaFLACstream")
    with pytest.raises(AssertionError):
        flac_tags.write_vorbis_comments(p, {"TITLE": "x"})


def check_piece_title() -> None:
    assert naming.piece_title(genre="prelude", home_key="C", mode="major") \
        == "Prelude in C Major"
    assert naming.piece_title(genre="chaconne", home_key="Am", mode="minor") \
        == "Chaconne in A Minor"
