"""Index the local Music for Dummies pages for Composer Problems."""
import json
import re
from html import unescape
from pathlib import Path

_GUIDE = Path(__file__).resolve().parents[2] / "docs/Tier5_Guides/music4dummies"
_ROUTE = "/music4dummies/"
_TAG = re.compile(r"<[^>]+>")
_TITLE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.DOTALL | re.IGNORECASE)
_SECTION = re.compile(r'<h2\s+id="([^"]+)">(.+?)</h2>\s*<p>(.*?)</p>', re.DOTALL)
_DEFINITION = re.compile(r"<h2>Definition</h2>\s*<p>(.*?)</p>", re.DOTALL | re.IGNORECASE)
_PARAGRAPH = re.compile(r"<p\b[^>]*>(.*?)</p>", re.DOTALL | re.IGNORECASE)
_MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".svg": "image/svg+xml", ".txt": "text/plain; charset=utf-8"}


def _plain(fragment: str) -> str:
    return " ".join(unescape(_TAG.sub("", fragment)).split())


def _topics(page: Path) -> list[tuple[str, str, str, str, str]]:
    markup: str = page.read_text(encoding="utf-8-sig")
    title = _TITLE.search(markup)
    definition = _DEFINITION.search(markup) or _PARAGRAPH.search(markup)
    url: str = _ROUTE + page.name
    topic: str = _plain(title[1]) if title else page.stem.replace("_", " ")
    text: str = _plain(definition[1]) if definition else "Open the guide to read this topic."
    return [
        (topic, page.stem, text, url, _plain(markup.partition("<body")[2] or markup)),
        *((_plain(heading), anchor, _plain(body), url + "#" + anchor, _plain(body))
          for anchor, heading, body in _SECTION.findall(markup)),
    ]


def guide_asset(path: str) -> tuple[bytes, str] | None:
    """Serve the search data and its linked guide pages from the same source."""
    if path == "/composer_guide_index.js":
        topics = [topic for page in sorted(_GUIDE.glob("*.html")) for topic in _topics(page)]
        return ("const COMPOSER_GUIDE = " + json.dumps(topics) + ";\n").encode(), "text/javascript; charset=utf-8"
    name: str = path.removeprefix(_ROUTE)
    if name == path or not re.fullmatch(r"[a-zA-Z0-9_-]+\.(?:html|css|svg|txt)", name):
        return None
    page: Path = _GUIDE / name
    return (page.read_bytes(), _MIME[page.suffix]) if page.is_file() else None
