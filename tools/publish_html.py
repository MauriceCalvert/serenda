r"""Write ``publish/index.html`` and its French twin ``publish/indexfr.html``: the pages that exhibit the
published pieces.

    .venv\Scripts\python.exe tools\publish_html.py

Each page is its template in ``tools/publish_page/`` (``template.html``, ``indexfr.html``) with its two markers
replaced by tables, one row per bundle
(``publish/NNN_*/``, the runbook's section 4): a player for the ``.mp3`` (or legacy ``.flac``) (video.js over an ``<audio>`` element,
the player Wikipedia's media handler uses), the title (the folder name without its index, underscores read as
spaces), the score ``.pdf``, the MusicXML (one ``.mxl``, or one per movement of a work, ``.m1.mxl`` ...) and the
``.brief`` that republishes it.
A bundle whose ``.brief`` names the genre ``partite`` -- variations on a borrowed tune -- goes in the second table.
A folder without the ``NNN_`` index (``_superseded``) is no bundle and is skipped. Every link is relative, so the
page works opened from disk or served from the folder. Rewritten whole each run.

The French page translates each title from its vocabulary, ``tools/publish_page/florence.yaml``: the folder is
``NNN_<name>_<key>_<mode>[_<consort>]`` and the title reads ``<name> en <key> <mode>[, <consort>]`` ("Prelude arch C
Major Harpsichord" is "Prelude en arche en do majeur, clavecin"). A phrase missing from the vocabulary STOPS the run,
naming it -- never a title left half in English.

Each run also copies the logo the titles show (``docs/assets/logo-readme.png``, the README's) beside the pages as
``serenda_logo.png``, so the folder served or exported carries it; a template that does not show it stops the run.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

from publisher._paths import PUBLISH_DIR

PAGE_DIR: Path = Path(__file__).resolve().parent / "publish_page"
# The logo beside each page's title: one source (the README's), copied beside the pages on every run so a served or
# exported publish folder carries it. Each template names it by LOGO_NAME.
LOGO_SOURCE: Path = Path(__file__).resolve().parent.parent / "docs" / "assets" / "logo-readme.png"
LOGO_NAME: str = "serenda_logo.png"
TEMPLATE: Path = PAGE_DIR / "template.html"
# (template, the page it writes in publish/, its vocabulary or None for the titles as the folders spell them)
PAGES: tuple[tuple[str, str, str | None], ...] = (
    ("template.html", "index.html", None),
    ("indexfr.html", "indexfr.html", "florence.yaml"),
)
_FOLDER_TITLE: re.Pattern[str] = re.compile(
    r"^(?P<name>.+?) (?P<note>[A-G])(?P<acc>[#b]?) (?P<mode>Major|Minor)(?: (?P<consort>.+))?$")
PIECES_MARKER: str = "<!-- PIECES -->"
TUNES_MARKER: str = "<!-- TUNES -->"
_TUNE_GENRE: str = "partite"
_BUNDLE: re.Pattern[str] = re.compile(r"^(\d+)_(.+)$")
_MOVEMENT_MXL: re.Pattern[str] = re.compile(r"\.m(\d+)\.mxl$")
_PLAYER_SETUP: str = '{"audioOnlyMode": true, "controlBar": {"pictureInPictureToggle": false}}'


def _one(folder: Path, suffix: str) -> Path:
    found: list[Path] = sorted(p for p in folder.iterdir() if p.name.endswith(suffix) and not _MOVEMENT_MXL.search(p.name))
    assert len(found) == 1, (
        f"{folder.name}: {len(found)} {suffix} files ({[p.name for p in found]}); a published bundle holds exactly one "
        f"(runbook section 4) -- republish it, or move it out of publish/")
    return found[0]


def _scores(folder: Path) -> list[Path]:
    """The bundle's MusicXML: its one ``.mxl``, or a work's one per movement in movement order."""
    movements: list[Path] = sorted((p for p in folder.iterdir() if _MOVEMENT_MXL.search(p.name)),
                                   key=lambda p: int(_MOVEMENT_MXL.search(p.name).group(1)))
    return movements or [_one(folder, ".mxl")]


def _genre(folder: Path) -> str:
    """What the bundle is: a piece brief's `genre`, or a work brief's `occasion` (`tools/capriccio_fugue.py`)."""
    brief: Path = _one(folder, ".brief")
    loaded: object = yaml.safe_load(brief.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict), f"{brief} is not a YAML mapping, so it is no brief"
    kind: object = loaded.get("genre", loaded.get("occasion"))
    assert isinstance(kind, str) and kind, (
        f"{brief}: names no `genre` (a piece) or `occasion` (a work); every published brief names one")
    return kind


def _href(path: Path) -> str:
    return html.escape(f"{quote(path.parent.name)}/{quote(path.name)}")


def _word(vocabulary: dict, table: str, phrase: str, folder: Path) -> str:
    words: object = vocabulary.get(table)
    assert isinstance(words, dict) and isinstance(words.get(phrase), str), (
        f"{folder.name}: {phrase!r} has no translation under `{table}` in tools/publish_page/florence.yaml; add it")
    return words[phrase]


def translated_title(title: str, *, vocabulary: dict, folder: Path) -> str:
    """*title* (the folder's own, spaces for underscores) in the vocabulary's language (module docstring)."""
    found = _FOLDER_TITLE.match(title)
    assert found, (f"{folder.name}: the title {title!r} is not '<name> <key> Major|Minor [<consort>]', so it cannot be "
                   f"translated; publish it under the naming rule (publisher.naming)")
    key: str = _word(vocabulary, "notes", found["note"], folder) + (
        " " + _word(vocabulary, "accidentals", found["acc"], folder) if found["acc"] else "")
    out: str = (f"{_word(vocabulary, 'names', found['name'], folder)} en {key} "
                f"{_word(vocabulary, 'modes', found['mode'], folder)}")
    return out + (f", {_word(vocabulary, 'consorts', found['consort'], folder)}" if found["consort"] else "")


def _downloads(folder: Path, audio: Path, vocabulary: dict | None) -> str:
    movement = "Movement" if vocabulary is None else str(vocabulary["movement"])
    scores = _scores(folder)
    links = [(_one(folder, ".pdf"), "Score")]
    links.extend((path, "MusicXML" if len(scores) == 1 else f"MusicXML {movement} {index}")
                 for index, path in enumerate(scores, start=1))
    brief = _one(folder, ".brief")
    links.extend(((brief.with_suffix(".mid"), "MIDI"), (audio, "Audio"),
                  (brief.with_suffix(".mp4"), "Video"), (brief, "Brief"),
                  (brief.with_suffix(".note"), "Note"), (brief.with_suffix(".trace"), "Trace")))
    return " ".join(f'<a href="{_href(path)}" download>{label}</a>' for path, label in links if path.is_file())


def _row(folder: Path, vocabulary: dict | None = None) -> str:
    title: str = _BUNDLE.match(folder.name).group(2).replace("_", " ")
    if vocabulary is not None:
        title = translated_title(title, vocabulary=vocabulary, folder=folder)
    suffix: str = ".mp3" if any(folder.glob("*.mp3")) else ".flac"
    audio = _one(folder, suffix)
    media_type: str = "audio/mpeg" if suffix == ".mp3" else "audio/flac"
    return (f'<tr><td class="player"><audio class="video-js" controls preload="none" '
            f"data-setup='{_PLAYER_SETUP}'><source src=\"{_href(audio)}\" type=\"{media_type}\">"
            f"</audio></td><td>{html.escape(title)}</td>"
            f'<td class="downloads">{_downloads(folder, audio, vocabulary)}</td></tr>')


def build_page(*, publish_dir: Path, template: str, vocabulary: dict | None = None) -> str:
    """The page (module docstring) for the bundles under *publish_dir*, from *template*, its titles translated by
    *vocabulary* where one is given."""
    for marker in (PIECES_MARKER, TUNES_MARKER):
        assert template.count(marker) == 1, (
            f"the template holds {template.count(marker)} {marker!r}; it needs exactly one, where its table's rows go")
    bundles: list[Path] = sorted(p for p in publish_dir.iterdir() if p.is_dir() and _BUNDLE.match(p.name))
    assert bundles, f"{publish_dir} holds no NNN_ bundle; publish a piece first (runbook section 4)"
    tunes: list[Path] = [b for b in bundles if _genre(b) == _TUNE_GENRE]
    pieces: list[Path] = [b for b in bundles if b not in tunes]
    return (template.replace(PIECES_MARKER, "\n".join(_row(b, vocabulary) for b in pieces))
            .replace(TUNES_MARKER, "\n".join(_row(b, vocabulary) for b in tunes)))


def write_pages(publish_dir: Path = PUBLISH_DIR, *, page_dir: Path = PAGE_DIR, logo: Path = LOGO_SOURCE) -> None:
    """Both pages into *publish_dir* from the templates in *page_dir*, and the logo they show beside them."""
    assert logo.is_file(), f"the page logo {logo} is missing; restore it or point LOGO_SOURCE at the logo"
    for template, page, words in PAGES:
        vocabulary: object = None if words is None else yaml.safe_load((page_dir / words).read_text(encoding="utf-8"))
        assert vocabulary is None or isinstance(vocabulary, dict), f"{page_dir / str(words)} is not a YAML mapping"
        text: str = (page_dir / template).read_text(encoding="utf-8")
        assert f'src="{LOGO_NAME}"' in text, (
            f"{page_dir / template} does not show the logo; its <h1> needs <img src=\"{LOGO_NAME}\" ...>")
        out: Path = publish_dir / page
        out.write_text(build_page(publish_dir=publish_dir, template=text, vocabulary=vocabulary), encoding="utf-8")
        print(f"wrote {out}")
    shutil.copyfile(logo, publish_dir / LOGO_NAME)
    print(f"wrote {publish_dir / LOGO_NAME}")


def main() -> int:
    write_pages()
    return 0


if __name__ == "__main__":
    sys.exit(main())
