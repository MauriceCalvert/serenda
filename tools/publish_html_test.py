"""`tools/publish_html.py`: the page exhibiting the published bundles. Every fixture is a bundle built in `tmp_path`.

Must-reject first (E007): a template missing a marker or holding it twice, a bundle with no `.flac` or two, a
publish folder with no bundle. Then the rows: one per bundle in index order, the tune partitas in the second table,
a folder without an index skipped, a work's MusicXML one link per movement, spaces in a name escaped.
"""
from __future__ import annotations

import shutil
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
    assert 'href="004_Duetto_A_Major_Harpsichord/004_Duetto_A_Major_Harpsichord.brief" download>Brief</a>' in pieces


def check_a_work_links_each_movements_musicxml(tmp_path: Path) -> None:
    _bundle(tmp_path, "015_Capriccio_and_Fugue_A_Minor", genre="capriccio_work", key="occasion",
            suffixes=(".flac", ".pdf", ".m2.mxl", ".m1.mxl"))
    page: str = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)
    first, second = page.index("Movement 1"), page.index("Movement 2")
    assert first < second and page.index(".m1.mxl") < page.index(".m2.mxl")


_VOCABULARY: dict = {
    "movement": "Mouvement",
    "names": {"Prelude arch": "Pr\u00e9lude en arche", "Capriccio and Fugue": "Capriccio et fugue"},
    "consorts": {"Harpsichord": "clavecin"},
    "notes": {"C": "do", "F": "fa", "A": "la"},
    "accidentals": {"#": "di\u00e8se"},
    "modes": {"Major": "majeur", "Minor": "mineur"},
}


def check_a_translated_title_reads_name_key_mode_and_consort(tmp_path: Path) -> None:
    folder = tmp_path / "011_Prelude_arch_F#_Minor_Harpsichord"
    assert tool.translated_title("Prelude arch F# Minor Harpsichord", vocabulary=_VOCABULARY, folder=folder) == (
        "Pr\u00e9lude en arche en fa di\u00e8se mineur, clavecin")
    assert tool.translated_title("Capriccio and Fugue A Minor", vocabulary=_VOCABULARY, folder=folder) == (
        "Capriccio et fugue en la mineur")


def check_an_untranslated_phrase_or_title_is_refused(tmp_path: Path) -> None:
    """REJECT: a name the vocabulary lacks stops the page, naming it -- never a title half in English."""
    folder = tmp_path / "016_Toccata_C_Major"
    with pytest.raises(AssertionError, match="'Toccata' has no translation under .names."):
        tool.translated_title("Toccata C Major", vocabulary=_VOCABULARY, folder=folder)
    with pytest.raises(AssertionError, match="cannot be translated"):
        tool.translated_title("Untitled piece", vocabulary=_VOCABULARY, folder=folder)


def check_the_french_page_translates_titles_and_movements(tmp_path: Path) -> None:
    _bundle(tmp_path, "015_Capriccio_and_Fugue_A_Minor", genre="capriccio_work", key="occasion",
            suffixes=(".flac", ".pdf", ".m1.mxl", ".m2.mxl"))
    page: str = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE, vocabulary=_VOCABULARY)
    assert "Capriccio et fugue en la mineur" in page and "Mouvement 2" in page and "Movement" not in page


def check_the_shipped_french_vocabulary_covers_every_page_it_writes() -> None:
    """The shipped florence.yaml loads as a mapping with every table the titles read."""
    import yaml
    words = yaml.safe_load((tool.PAGE_DIR / "florence.yaml").read_text(encoding="utf-8"))
    assert {"movement", "names", "consorts", "notes", "accidentals", "modes"} <= set(words)
    assert [p for _t, p, _v in tool.PAGES] == ["index.html", "indexfr.html"]


@pytest.mark.parametrize("suffixes", [(".mp3", ".pdf", ".mxl"), (".flac", ".mp3", ".pdf", ".mxl")])
def check_the_catalogue_uses_mp3_when_available(tmp_path: Path, suffixes: tuple[str, ...]) -> None:
    bundle: Path = _bundle(tmp_path, "001_Prelude_C_Major", suffixes=suffixes)
    page: str = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)
    assert f'src="{bundle.name}/{bundle.name}.mp3" type="audio/mpeg"' in page
    assert "audio/flac" not in page



def check_downloads_link_raw_midi_and_skip_performance_midi(tmp_path: Path) -> None:
    bundle = _bundle(tmp_path, "001_Prelude_C_Major",
                     suffixes=(".mp3", ".pdf", ".mxl", ".mid", ".human.mid", ".mp4", ".note", ".trace"))
    page = tool.build_page(publish_dir=tmp_path, template=_TEMPLATE)
    cell = page.split('<td class="downloads">')[1].split("</td>")[0]
    for label, suffix in zip(("Score", "MusicXML", "MIDI", "Audio", "Video", "Brief", "Note", "Trace"),
                             (".pdf", ".mxl", ".mid", ".mp3", ".mp4", ".brief", ".note", ".trace"), strict=True):
        assert f'{bundle.name}/{bundle.name}{suffix}" download>{label}</a>' in cell
    assert ".human.mid" not in page


def check_both_pages_and_their_logo_are_written(tmp_path: Path) -> None:
    """The shipped templates show the logo, and a run writes it beside both pages."""
    publish: Path = tmp_path / "publish"
    publish.mkdir()
    _bundle(publish, "001_Prelude_C_Major")
    tool.write_pages(publish)
    assert (publish / tool.LOGO_NAME).read_bytes() == tool.LOGO_SOURCE.read_bytes()
    for page in ("index.html", "indexfr.html"):
        assert f'<img src="{tool.LOGO_NAME}"' in (publish / page).read_text(encoding="utf-8")


def check_a_template_without_the_logo_or_a_missing_logo_is_refused(tmp_path: Path) -> None:
    pages: Path = tmp_path / "pages"
    shutil.copytree(tool.PAGE_DIR, pages)
    publish: Path = tmp_path / "publish"
    publish.mkdir()
    _bundle(publish, "001_Prelude_C_Major")
    with pytest.raises(AssertionError, match="page logo"):
        tool.write_pages(publish, page_dir=pages, logo=tmp_path / "absent.png")
    fr: Path = pages / "indexfr.html"
    fr.write_text(fr.read_text(encoding="utf-8").replace(f'src="{tool.LOGO_NAME}"', 'src="other.png"'),
                  encoding="utf-8")
    with pytest.raises(AssertionError, match="does not show the logo"):
        tool.write_pages(publish, page_dir=pages)
