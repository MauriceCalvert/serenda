"""Falsifiable tests for the publisher's bundle side: the resolved-brief dumper (a bundle
deliverable; the serialiser itself moved to `brief.brief_dump` when compose began writing the
`.brief` at the subject draw, #0377), FLAC Vorbis-comment metadata, and the render-command wiring.

Split out of publisher_test.py when the package moved under src/ (M008 module cap);
scala parsing, the Werckmeister-III temperament and publish naming stayed there.
(Corrected 2026-09-15: publisher_test.py was deleted at ca21c0b0; the temperament, and
parse_scala through it, are now tested by tests/temperament_test.py.) Each
validator ships with a fixture it must REJECT (an un-YAML-able brief leaf, a non-FLAC
stream), so a checker that never fails cannot slip through.
"""

import dataclasses
import struct
from pathlib import Path

import pytest
import yaml

from brief import brief_dump
from publisher import flac_tags, naming, publish, render
from tests.genre_fixture import a_composable_genre


# --------------------------------------------------------------------------- #
# Resolved-brief dumper
# --------------------------------------------------------------------------- #
def _resolve_prelude(genre: str):
    from brief.brief_resolver import resolve
    from driver_scoring import AFFECTS_DIR, GENRES_DIR
    return resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": genre, "home_key": "C", "seed": 42},
    )


def check_brief_dump_roundtrip(tmp_path: Path) -> None:
    g = a_composable_genre()
    rb = _resolve_prelude(g)
    out = brief_dump.dump_brief(rb, tmp_path / "x.brief", drawn_subject=None)
    loaded = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert loaded["genre"] == g
    assert loaded["home_key"] == "C"
    # tuple -> list on dump. Compare to the resolved brief's OWN metre, not a golden
    # constant: prelude metre is seed-drawn (brief_resolver_metre), so a fixed [4,4] was
    # stale (metre-seed-drawn landing 357bdde4).
    assert loaded["metre"] == list(rb.metre)
    assert isinstance(loaded["metre"], list) and len(loaded["metre"]) == 2
    assert loaded["seed"] == 42
    assert loaded["drawn_subject"] is None


def check_brief_dump_sorts_keys_and_names_the_drawn_subject(tmp_path: Path) -> None:
    """The .brief lists keys alphabetically and records the played library row for an unpinned draw."""
    rb = _resolve_prelude(a_composable_genre())
    out = brief_dump.dump_brief(rb, tmp_path / "x.brief", drawn_subject="prize_C_1022_24")
    loaded = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert loaded["subject_stem"] is None
    assert loaded["drawn_subject"] == "prize_C_1022_24"
    keys: list[str] = list(loaded)
    assert keys == sorted(keys)


def check_brief_dump_rejects_a_drawn_subject_that_contradicts_the_pin(tmp_path: Path) -> None:
    """FALSIFIABLE: a pinned brief draws exactly its pin, so a dump naming a different played
    subject is refused, never written as a self-contradicting .brief."""
    rb = dataclasses.replace(
        _resolve_prelude(a_composable_genre()), subject_stem="prize_C_1022_24")
    with pytest.raises(AssertionError, match="pins subject"):
        brief_dump.dump_brief(rb, tmp_path / "x.brief", drawn_subject="prize_Am_1013_08")


def check_brief_dump_accepts_a_pin_differing_only_by_case(tmp_path: Path) -> None:
    """A pin names its row ignoring case (`stem_names`, operator ruling 2026-09-28): the .brief
    keeps the pin as typed and names the played row in its own spelling."""
    rb = dataclasses.replace(
        _resolve_prelude(a_composable_genre()), subject_stem="prize_c_42_09")
    out = brief_dump.dump_brief(rb, tmp_path / "x.brief", drawn_subject="prize_C_42_09")
    loaded = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert loaded["subject_stem"] == "prize_c_42_09"
    assert loaded["drawn_subject"] == "prize_C_42_09"


def check_brief_dump_rejects_a_pin_with_no_played_row(tmp_path: Path) -> None:
    """FALSIFIABLE: a pinned brief whose piece played no library row contradicts its pin."""
    rb = dataclasses.replace(
        _resolve_prelude(a_composable_genre()), subject_stem="prize_C_1022_24")
    with pytest.raises(AssertionError, match="pins subject"):
        brief_dump.dump_brief(rb, tmp_path / "x.brief", drawn_subject=None)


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

# --------------------------------------------------------------------------- #
# Render command wiring (the --reverb / --no-reverb passthrough)
# --------------------------------------------------------------------------- #
def check_render_cmd_reverb_on_is_the_default(tmp_path: Path) -> None:
    cmd = render._render_cmd(
        human_mid=tmp_path / "x.human.mid", out_flac=tmp_path / "x.flac",
        consort="harpsichord", reaper_config=None, reverb=True)
    assert "--no-reverb" not in cmd            # reverb on: no dry flag
    assert cmd[cmd.index("--consort") + 1] == "harpsichord"


def check_render_cmd_no_reverb_appends_the_dry_flag(tmp_path: Path) -> None:
    cmd = render._render_cmd(
        human_mid=tmp_path / "x.human.mid", out_flac=tmp_path / "x.flac",
        consort="harpsichord", reaper_config=None, reverb=False)
    assert "--no-reverb" in cmd                # reverb off: dry-render flag appended


def check_render_cmd_never_lifts_the_dynamics_guard(tmp_path: Path) -> None:
    """MUST-REJECT the old default (the reversal of archived #0488's "no target lifts the guard"):
    the render gate judges every voice by its own consort mix's dialect, so no render is waived --
    a velocity voice needs no waiver, and a cc voice without its curve must be refused."""
    for reverb in (True, False):
        cmd = render._render_cmd(
            human_mid=tmp_path / "x.human.mid", out_flac=tmp_path / "x.flac",
            consort="harpsichord", reaper_config=None, reverb=reverb)
        assert "--allow-flat-dynamics" not in cmd


# --------------------------------------------------------------------------- #
# Bundle rehome: deliverables move, build intermediates stay behind (#0303)
# --------------------------------------------------------------------------- #
def check_rehome_moves_deliverables_and_drops_the_rpp(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    bundle = tmp_path / "bundle"
    staging.mkdir()
    bundle.mkdir()
    trace = f"{a_composable_genre()}_C_42"
    # Every artifact compose+render writes into staging, deliverables and the
    # build-intermediate .rpp alike, each trace-named (.mp4: a --video publish's score video; .lines: a
    # gripping piece's line sidecar, G3d design S7.1).
    deliverables = (".note", ".formation", ".lines", ".mid", ".human.mid", ".trace", ".flac", ".mxl",
                    ".pdf", ".brief", ".mp4")
    for suffix in deliverables + (".rpp",):
        (staging / f"{trace}{suffix}").write_text("x", encoding="utf-8")
    publish.rehome(staging, bundle, trace, "001_Prelude_C_Major")
    moved = {p.name for p in bundle.iterdir()}
    assert "001_Prelude_C_Major.rpp" not in moved          # intermediate excluded
    assert moved == {f"001_Prelude_C_Major{s}" for s in deliverables}
    assert (staging / f"{trace}.rpp").exists()             # left behind in staging


def check_rehome_bundles_a_works_movement_mxls_and_no_other(tmp_path: Path) -> None:
    """A multi-movement work ships one MusicXML a movement (`output.engrave_book`), numbered 1 to
    publish.MAX_MOVEMENTS; a movement number outside that, and the book's `.ly`, stay behind."""
    staging, bundle = tmp_path / "staging", tmp_path / "bundle"
    staging.mkdir()
    bundle.mkdir()
    trace = "capriccio_work_Am_1001"
    beyond = f".m{publish.MAX_MOVEMENTS + 1}.mxl"
    for suffix in (".note", ".m1.mxl", ".m2.mxl", ".m0.mxl", beyond, ".ly"):
        (staging / f"{trace}{suffix}").write_text("x", encoding="utf-8")
    publish.rehome(staging, bundle, trace, "015_Capriccio_and_Fugue_A_Minor")
    assert {p.name for p in bundle.iterdir()} == {
        f"015_Capriccio_and_Fugue_A_Minor{s}" for s in (".note", ".m1.mxl", ".m2.mxl")}


def check_rehome_rejects_a_foreign_file(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    bundle = tmp_path / "bundle"
    staging.mkdir()
    bundle.mkdir()
    trace = f"{a_composable_genre()}_C_42"
    (staging / f"{trace}.note").write_text("x", encoding="utf-8")
    (staging / "stray.txt").write_text("x", encoding="utf-8")   # not trace-named
    with pytest.raises(AssertionError, match="unexpected file"):
        publish.rehome(staging, bundle, trace, "001_Prelude_C_Major")


def check_titled_bundle_keeps_the_consort_suffix() -> None:
    assert naming.piece_stem(
        index=1, genre="invention", title="Invention", home_key="F#m", mode="minor",
        consort="harpsichord",
    ) == "001_Invention_F#_Minor_Harpsichord"
