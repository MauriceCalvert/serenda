"""`tools/publish_html.py`: the page exhibiting the published bundles. Every fixture is a bundle built in `tmp_path`.

Must-reject first (E007): a template missing a marker or holding it twice, a bundle with no `.flac` or two, a
publish folder with no bundle. Then the rows: one per bundle in index order, the tune partitas in the second table,
a folder without an index skipped, a work's MusicXML one link per movement, spaces in a name escaped.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_html as tool  # noqa: E402

_TEMPLATE: str = f"<h2>A</h2>{tool.PIECES_MARKER}<h2>B</h2>{tool.TUNES_MARKER}"


def _bundle(root: Path, name: str, *, genre: str = "prelude", key: str = "genre",
            suffixes: tuple[str, ...] = (".flac", ".pdf", ".mxl")) -> Path:
    """A bundle folder whose brief names *genre* under *key* (`genre` for a piece, `occasion` for a work)."""
    folder: Path = root / name
    folder.mkdir()
    (folder / f"{name}.brief").write_text(f"{key}: {genre}\nhome_key: C\n", encoding="utf-8")
    for s in suffixes:
        (folder / f"{name}{s}").write_text("x", encoding="utf-8")
    return folder


def check_a_template_missing_or_doubling_a_marker_is_refused(tmp_path: Path) -> None:
    _bundle(tmp_path, "001_Prelude_C_Major")
    with pytest.raises(AssertionError, match="exactly one"):
        tool.build_page(publish_dir=tmp_path, template=tool.PIECES_MARKER)
    with pytest.raises(AssertionError, match="exactly one"):
        tool.build_page(publish_dir=tmp_path, template=_TEMPLATE + tool.TUNES_MARKER)


def check_a_bundle_without_one_flac_is_refused(tmp_path: Path) -> None:
    _bundle(tmp_path, "001_Prelude_C_Major", suffixes=(".pdf", ".mxl"))
    with pytest.raises(AssertionError, match=r"0 \.flac"):
        tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)


def check_a_brief_naming_no_genre_or_occasion_is_refused(tmp_path: Path) -> None:
    _bundle(tmp_path, "001_Prelude_C_Major", key="home")
    with pytest.raises(AssertionError, match="names no"):
        tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)


def check_an_empty_publish_folder_is_refused(tmp_path: Path) -> None:
    (tmp_path / "_superseded").mkdir()
    with pytest.raises(AssertionError, match="no NNN_ bundle"):
        tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)


def check_the_rows_sort_into_their_tables(tmp_path: Path) -> None:
    _bundle(tmp_path, "011_Prelude_arch_C_Major_Harpsichord")
    _bundle(tmp_path, "004_Duetto_A_Major_Harpsichord", genre="duetto")
    _bundle(tmp_path, "013_scarborough_fair_partite_D_Minor", genre="partite")
    _bundle(tmp_path, "008_Pour Albane_D_Major", genre="invention")
    (tmp_path / "_superseded").mkdir()
    page: str = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)
    pieces, tunes = page.split("<h2>B</h2>")
    assert pieces.index("Duetto A Major Harpsichord") < pieces.index("Pour Albane D Major") < pieces.index(
        "Prelude arch C Major Harpsichord")
    assert "scarborough" not in pieces and "scarborough fair partite D Minor" in tunes
    assert "008_Pour%20Albane_D_Major/008_Pour%20Albane_D_Major.flac" in pieces      # a space escaped in the link
    assert 'type="audio/flac"' in pieces and "video-js" in pieces and "_superseded" not in page


def check_a_work_links_each_movements_musicxml(tmp_path: Path) -> None:
    _bundle(tmp_path, "015_Capriccio_and_Fugue_A_Minor", genre="capriccio_work", key="occasion",
            suffixes=(".flac", ".pdf", ".m2.mxl", ".m1.mxl"))
    page: str = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)
    first, second = page.index("Movement 1"), page.index("Movement 2")
    assert first < second and page.index(".m1.mxl") < page.index(".m2.mxl")
