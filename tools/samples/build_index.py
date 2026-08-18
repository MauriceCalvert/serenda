"""Build ``index.html`` for the ``corpus/samples/`` directory.

Walks every ``<composer>/<id>_<name>.note`` opening and emits a single
self-contained, searchable ``index.html`` listing each piece by its **title**
-- the source MIDI's basename, read from the ``## sourceFile`` header, which
preserves the real punctuation the sanitised ``.note`` filename drops -- next
to its ``.note`` filename. A handful of header fields (key, metre, tempo,
instrument) ride along for free since the header is already parsed, so the
index is browsable, not just a name list.

The ``.note``/``.mid`` samples are generated and gitignored (see this dir's
place in the repo ``.gitignore``); so is the ``index.html`` this writes. Only
this script is tracked. Run it against a *populated* samples directory:

    python build_index.py                 # indexes this script's own dir
    python build_index.py <samples_dir>   # indexes an explicit dir

The default matters: in an external worktree the local ``corpus/samples/`` is empty
(the samples live only in the main checkout), so point it at the checkout that
actually holds the ``.note`` files, e.g.

    python build_index.py "D:/projects/Barok/barok/source/serenda/corpus/samples"
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

# The ``## key value`` header ends at the first non-``##`` line (the CSV header
# row). We only need these keys; everything else in the header is ignored.
SOURCE_FILE_KEY: str = "sourceFile"
PITCH_KEY: str = "inferpitch"
MODE_KEY: str = "infermode"
TIMENUM_KEY: str = "timenum"
TIMEDEN_KEY: str = "timeden"
TEMPO_KEY: str = "tempo"
INSTRUMENTS_KEY: str = "instruments"
POLYPHONY_KEY: str = "polyphony"

# A MIDI basename may carry either extension; strip it for the display title.
MIDI_SUFFIXES: tuple[str, ...] = (".mid", ".midi")

# Shown when a header field is absent -- an index cell, not a musical value, so
# a visible dash is the honest default rather than a fabricated one.
MISSING: str = chr(0x2014)  # em dash (U+2014); chr() keeps the source ASCII per L019


def parse_header(note_path: Path) -> dict[str, str]:
    """Return the ``## key value`` header of *note_path* as a dict.

    Reads only up to the CSV header row (the first non-``##`` line), so it never
    pulls the note table into memory. A line ``## key rest of line`` maps
    ``key`` -> ``rest of line`` (the value keeps its own spaces)."""
    header: dict[str, str] = {}
    with note_path.open(encoding="utf-8") as handle:
        for raw in handle:
            line: str = raw.rstrip("\n").rstrip("\r")
            if not line.startswith("##"):
                break
            body: str = line[2:].strip()
            if not body:
                continue
            parts: list[str] = body.split(None, 1)
            key: str = parts[0]
            value: str = parts[1].strip() if len(parts) == 2 else ""
            header[key] = value
    return header


def title_from_source(source_file: str, fallback: str) -> str:
    """Derive the display title from a ``## sourceFile`` value.

    The title is the source MIDI's basename without its extension. The path may
    use either separator (it is a Windows path captured on Windows, but be
    defensive); an empty/absent source falls back to the ``.note`` stem so a
    stray malformed sample still lists under a sensible name."""
    if not source_file:
        return fallback
    base: str = source_file.replace("\\", "/").rsplit("/", 1)[-1]
    lowered: str = base.lower()
    for suffix in MIDI_SUFFIXES:
        if lowered.endswith(suffix):
            return base[: -len(suffix)]
    return base


def key_label(header: dict[str, str]) -> str:
    """Compact key label in Serenda notation: major as the bare pitch (``G``),
    minor as pitch+``m`` (``Am``); accidentals are already sharp in the data."""
    pitch: str = header.get(PITCH_KEY, "").strip()
    if not pitch:
        return MISSING
    mode: str = header.get(MODE_KEY, "").strip().lower()
    return f"{pitch}m" if mode == "minor" else pitch


def metre_label(header: dict[str, str]) -> str:
    """Time signature ``timenum/timeden`` as ``9/8``; dash if either is absent."""
    num: str = header.get(TIMENUM_KEY, "").strip()
    den: str = header.get(TIMEDEN_KEY, "").strip()
    if not num or not den:
        return MISSING
    return f"{num}/{den}"


def field(header: dict[str, str], key: str) -> str:
    """A single header field for display, or the em-dash when it is missing."""
    value: str = header.get(key, "").strip()
    return value if value else MISSING


def id_sort_key(note_path: Path) -> tuple[int, str]:
    """Sort within a composer by the leading numeric id (``5_...`` -> 5) so the
    listing follows generation order; non-numeric or id-less names sort last by
    name, never crashing the build."""
    stem: str = note_path.stem
    head: str = stem.split("_", 1)[0]
    if head.isdigit():
        return (int(head), stem)
    return (sys.maxsize, stem)


class Piece:
    """One indexed opening: its file, derived title, and display header fields."""

    def __init__(self, note_path: Path, samples_root: Path) -> None:
        header: dict[str, str] = parse_header(note_path)
        self.rel: str = note_path.relative_to(samples_root).as_posix()
        mid: Path = note_path.with_suffix(".mid")
        self.mid_rel: str = mid.relative_to(samples_root).as_posix() if mid.exists() else ""
        self.title: str = title_from_source(header.get(SOURCE_FILE_KEY, ""), note_path.stem)
        self.key: str = key_label(header)
        self.metre: str = metre_label(header)
        self.tempo: str = field(header, TEMPO_KEY)
        self.instrument: str = field(header, INSTRUMENTS_KEY)
        self.polyphony: str = field(header, POLYPHONY_KEY)


def collect(samples_root: Path) -> dict[str, list[Piece]]:
    """Map each composer subdirectory to its pieces, sorted by id. Composers are
    the immediate subdirectories that hold ``.note`` files."""
    by_composer: dict[str, list[Piece]] = {}
    for composer_dir in sorted(p for p in samples_root.iterdir() if p.is_dir()):
        notes: list[Path] = sorted(composer_dir.glob("*.note"), key=id_sort_key)
        if not notes:
            continue
        by_composer[composer_dir.name] = [Piece(n, samples_root) for n in notes]
    return by_composer


def e(text: str) -> str:
    """HTML-escape *text* (quotes included) for safe attribute/text embedding."""
    return html.escape(text, quote=True)


def render_rows(pieces: list[Piece]) -> str:
    """The ``<tr>`` rows for one composer's pieces. Each row carries a lowercased
    ``data-h`` haystack (title + filename) so the client filter matches on it."""
    rows: list[str] = []
    for piece in pieces:
        haystack: str = f"{piece.title} {piece.rel}".lower()
        note_link: str = f'<a href="{e(piece.rel)}">{e(Path(piece.rel).name)}</a>'
        listen: str = f' <a class="mid" href="{e(piece.mid_rel)}" title="listen (.mid)">&#9834;</a>' if piece.mid_rel else ""
        rows.append(
            "<tr data-h=\"" + e(haystack) + "\">"
            f"<td class=\"title\">{e(piece.title)}</td>"
            f"<td class=\"file\">{note_link}{listen}</td>"
            f"<td class=\"key\">{e(piece.key)}</td>"
            f"<td class=\"metre\">{e(piece.metre)}</td>"
            f"<td class=\"tempo\">{e(piece.tempo)}</td>"
            f"<td class=\"poly\">{e(piece.polyphony)}</td>"
            f"<td class=\"inst\">{e(piece.instrument)}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def render_html(by_composer: dict[str, list[Piece]]) -> str:
    """The whole self-contained ``index.html`` document as a string."""
    total: int = sum(len(v) for v in by_composer.values())
    sections: list[str] = []
    nav: list[str] = []
    for composer, pieces in by_composer.items():
        anchor: str = e(composer)
        nav.append(f'<a href="#{anchor}">{e(composer)} <span class="c">{len(pieces)}</span></a>')
        sections.append(
            f'<section id="{anchor}" data-composer="{anchor}">'
            f'<h2>{e(composer)} <span class="count">{len(pieces)}</span></h2>'
            '<table><thead><tr>'
            '<th>Title</th><th>.note file</th><th>Key</th><th>Metre</th>'
            '<th>Tempo</th><th>Poly</th><th>Instrument</th>'
            '</tr></thead><tbody>'
            f'{render_rows(pieces)}'
            '</tbody></table></section>'
        )
    return _PAGE.format(
        total=total,
        nav="\n".join(nav),
        sections="\n".join(sections),
    )


# The page shell: minimal embedded CSS + a dependency-free live filter. ``{`` /
# ``}`` in CSS/JS are doubled for ``str.format``; the three fields are injected.
_PAGE: str = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>S&eacute;renda &mdash; sample openings index</title>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{ font: 14px/1.45 -apple-system, Segoe UI, Roboto, sans-serif; margin: 0; padding: 1.5rem clamp(1rem, 4vw, 3rem); }}
  h1 {{ font-size: 1.4rem; margin: 0 0 .25rem; }}
  .sub {{ opacity: .7; margin: 0 0 1rem; }}
  .toolbar {{ position: sticky; top: 0; padding: .75rem 0; background: Canvas; border-bottom: 1px solid rgba(128,128,128,.3); z-index: 5; }}
  #q {{ width: 100%; max-width: 32rem; padding: .5rem .75rem; font-size: 1rem; border: 1px solid rgba(128,128,128,.5); border-radius: .4rem; background: Field; color: FieldText; }}
  nav {{ margin: .6rem 0 0; display: flex; flex-wrap: wrap; gap: .4rem .9rem; }}
  nav a {{ text-decoration: none; opacity: .85; }}
  nav a:hover {{ text-decoration: underline; }}
  nav .c {{ opacity: .55; font-variant-numeric: tabular-nums; }}
  section {{ margin: 1.6rem 0; }}
  h2 {{ font-size: 1.1rem; text-transform: capitalize; border-bottom: 2px solid rgba(128,128,128,.3); padding-bottom: .2rem; }}
  h2 .count {{ font-size: .8rem; opacity: .55; font-weight: normal; }}
  table {{ width: 100%; border-collapse: collapse; }}
  thead th {{ text-align: left; font-size: .72rem; text-transform: uppercase; letter-spacing: .04em; opacity: .6; padding: .3rem .5rem; position: sticky; top: 4.9rem; background: Canvas; }}
  td {{ padding: .28rem .5rem; border-top: 1px solid rgba(128,128,128,.15); vertical-align: top; }}
  td.title {{ font-weight: 500; }}
  td.file {{ font-family: ui-monospace, Consolas, monospace; font-size: .82rem; white-space: nowrap; }}
  td.file a {{ text-decoration: none; }}
  td.file a:hover {{ text-decoration: underline; }}
  a.mid {{ text-decoration: none; opacity: .6; }}
  td.key, td.metre, td.tempo, td.poly {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}
  td.inst {{ opacity: .8; }}
  tbody tr:hover {{ background: rgba(128,128,128,.08); }}
  .hidden {{ display: none; }}
  .empty {{ opacity: .6; font-style: italic; }}
  footer {{ margin-top: 2rem; opacity: .55; font-size: .8rem; }}
</style>
</head>
<body>
<h1>S&eacute;renda &mdash; sample openings index</h1>
<p class="sub">{total} pieces. Title is the source MIDI name from each <code>.note</code> header; Key is the header's <em>inferred</em> home key (may differ from the title), in S&eacute;renda notation (major = <code>G</code>, minor = <code>Am</code>).</p>
<div class="toolbar">
  <input id="q" type="search" placeholder="Filter by title or filename&hellip; (e.g. BWV779, minuet, prelude)" autocomplete="off" autofocus>
  <nav>{nav}</nav>
</div>
{sections}
<footer>Generated by <code>build_index.py</code>. Regenerate after rebuilding the samples.</footer>
<script>
(function () {{
  var q = document.getElementById('q');
  var sections = Array.prototype.slice.call(document.querySelectorAll('section'));
  var rowsBySection = sections.map(function (s) {{
    return {{ section: s, rows: Array.prototype.slice.call(s.querySelectorAll('tbody tr')) }};
  }});
  function apply() {{
    var needle = q.value.trim().toLowerCase();
    var terms = needle.split(/\\s+/).filter(Boolean);
    rowsBySection.forEach(function (grp) {{
      var shown = 0;
      grp.rows.forEach(function (tr) {{
        var hay = tr.getAttribute('data-h');
        var match = terms.every(function (t) {{ return hay.indexOf(t) !== -1; }});
        tr.classList.toggle('hidden', !match);
        if (match) shown++;
      }});
      grp.section.classList.toggle('hidden', shown === 0);
      var c = grp.section.querySelector('h2 .count');
      if (c) c.textContent = shown;
    }});
  }}
  q.addEventListener('input', apply);
  apply();
}})();
</script>
</body>
</html>
"""


def main(argv: list[str]) -> int:
    """Resolve the samples directory (arg or this script's dir), build the index,
    write ``index.html`` beside the samples, and report the count."""
    # corpus/samples/ is a repo directory, not package data: two levels up from
    # tools/samples/ is the checkout root.
    default_root: Path = Path(__file__).resolve().parents[2] / "corpus" / "samples"
    samples_root: Path = Path(argv[1]).resolve() if len(argv) > 1 else default_root
    assert samples_root.is_dir(), (
        f"samples directory does not exist: {samples_root}. Pass a populated "
        f"samples dir, e.g. python build_index.py "
        f'"D:/projects/Barok/barok/source/serenda/corpus/samples"'
    )
    by_composer: dict[str, list[Piece]] = collect(samples_root)
    total: int = sum(len(v) for v in by_composer.values())
    assert total > 0, (
        f"no .note files found under {samples_root}. In a worktree the local "
        f"samples/ is empty -- point this at the main checkout's samples dir."
    )
    out: Path = samples_root / "index.html"
    out.write_text(render_html(by_composer), encoding="utf-8")
    # Explicit file= stream: a CLI status line to stdout, the L016-sanctioned
    # exemption (this is deliberate output, not library logging).
    print(f"wrote {out}  ({total} pieces, {len(by_composer)} composers)", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
