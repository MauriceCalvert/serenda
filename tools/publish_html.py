r"""Write ``publish/index.html``: the page that exhibits the published pieces.

    .venv\Scripts\python.exe tools\publish_html.py

The page is ``tools/publish_page/template.html`` with its two markers replaced by tables, one row per bundle
(``publish/NNN_*/``, the runbook's section 4): a player for the ``.flac`` (video.js over an ``<audio>`` element,
the player Wikipedia's media handler uses), the title (the folder name without its index, underscores read as
spaces), the score ``.pdf`` and the MusicXML (one ``.mxl``, or one per movement of a work, ``.m1.mxl`` ...).
A bundle whose ``.brief`` names the genre ``partite`` -- variations on a borrowed tune -- goes in the second table.
A folder without the ``NNN_`` index (``_superseded``) is no bundle and is skipped. Every link is relative, so the
page works opened from disk or served from the folder. Rewritten whole each run.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

from publisher._paths import PUBLISH_DIR

TEMPLATE: Path = Path(__file__).resolve().parent / "publish_page" / "template.html"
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


def _row(folder: Path) -> str:
    title: str = _BUNDLE.match(folder.name).group(2).replace("_", " ")
    scores: list[Path] = _scores(folder)
    xml: str = " ".join(
        f'<a href="{_href(p)}">{"MusicXML" if len(scores) == 1 else f"Movement {k}"}</a>'
        for k, p in enumerate(scores, start=1))
    return (f'<tr><td class="player"><audio class="video-js" controls preload="none" '
            f"data-setup='{_PLAYER_SETUP}'><source src=\"{_href(_one(folder, '.flac'))}\" type=\"audio/flac\">"
            f"</audio></td><td>{html.escape(title)}</td>"
            f'<td><a href="{_href(_one(folder, ".pdf"))}">PDF</a></td><td>{xml}</td></tr>')


def build_page(*, publish_dir: Path, template: str) -> str:
    """The page (module docstring) for the bundles under *publish_dir*, from *template*."""
    for marker in (PIECES_MARKER, TUNES_MARKER):
        assert template.count(marker) == 1, (
            f"the template holds {template.count(marker)} {marker!r}; it needs exactly one, where its table's rows go")
    bundles: list[Path] = sorted(p for p in publish_dir.iterdir() if p.is_dir() and _BUNDLE.match(p.name))
    assert bundles, f"{publish_dir} holds no NNN_ bundle; publish a piece first (runbook section 4)"
    tunes: list[Path] = [b for b in bundles if _genre(b) == _TUNE_GENRE]
    pieces: list[Path] = [b for b in bundles if b not in tunes]
    return (template.replace(PIECES_MARKER, "\n".join(_row(b) for b in pieces))
            .replace(TUNES_MARKER, "\n".join(_row(b) for b in tunes)))


def main() -> int:
    out: Path = PUBLISH_DIR / "index.html"
    out.write_text(build_page(publish_dir=PUBLISH_DIR, template=TEMPLATE.read_text(encoding="utf-8")),
                   encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
