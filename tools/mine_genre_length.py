"""Mine per-genre PIECE bar counts from the canonical corpus (S4.3b).

    python tools/mine_genre_length.py [--db corpus/canonical.db] [--out <path>]

Corpus-wide, NOT per slice. Writes `data/grammars/genre_length.yaml`: an empirical CDF of
total bars per genre, replacing `GENRE_BARS_RANGE`'s authored tuples -- numbers nobody
measured -- with a corpus fact.

A010: the argv parsing lives here, outside `src/`. It throws rather than degrading (L021).

The corpus traps this honours, all of which silently corrupt the count:
  * `span_bars` is NULL or 0 for 92 movements that carry no bar numbers at all -- those are
    EXCLUDED, never counted as zero;
  * genre resolves as COALESCE(NULLIF(genre, ''), work_genre), and a movement still without
    one is excluded rather than pooled under an empty name;
  * dedup on (catalog, catalog_number, ordinal, title) -- keying on the WORK alone would
    collapse a suite to one movement and delete three dance movements in four;
  * a genre below HULL_MIN_POPULATION is omitted ENTIRELY rather than written with a
    distribution nobody should trust; absent means the authored route, explicitly (S4.3b).
"""
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.io.corpus_provenance import stamp_of, to_json        # noqa: E402
from common.constants import HULL_MIN_POPULATION                   # noqa: E402

_DEFAULT_DB: str = "corpus/canonical.db"
# The mine STAGES; promotion into data/grammars/ is a separate, deliberate manual act
# (S10.3). A corpus-wide mine stages for the same reason a per-slice one does, and more
# so: re-mining one slice moves the genres built on it, but re-mining this file moves the
# length of EVERY piece the engine produces. The leading underscore keeps `_corpus` out
# of the slice namespace.
_DEFAULT_OUT: str = "data/mined/_corpus/genre_length.yaml"
_QUERY: str = """
    SELECT m.catalog, m.catalog_number, m.ordinal, COALESCE(m.movement_title, ''),
           COALESCE(NULLIF(m.genre, ''), m.work_genre), x.span_bars
    FROM vMovement m
    JOIN tMovementMetric x ON x.movement = m.ID
    WHERE x.span_bars IS NOT NULL AND x.span_bars > 0
"""


def bar_counts(*, db: Path) -> dict[str, list[int]]:
    """Per-genre bar counts, deduped and with the unnamed genre excluded."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    seen: set[tuple] = set()
    out: dict[str, list[int]] = defaultdict(list)
    for catalog, number, ordinal, title, genre, span in conn.execute(_QUERY):
        key = (catalog, number, ordinal, title)
        if key in seen or not str(genre).strip():
            continue
        seen.add(key)
        out[str(genre).strip()].append(int(span))
    conn.close()
    assert out, f"{db}: no movement carries both a genre and a bar count"
    return dict(out)


def to_cdf(*, counts: list[int]) -> list[tuple[int, float]]:
    """An ascending (bars, cumulative) CDF over the observed counts; last cumulative 1."""
    histogram = Counter(counts)
    total = len(counts)
    cumulative = 0
    out: list[tuple[int, float]] = []
    for bars in sorted(histogram):
        cumulative += histogram[bars]
        out.append((bars, round(cumulative / total, 4)))
    out[-1] = (out[-1][0], 1.0)
    return out


def render(*, per_genre: dict[str, list[int]], stamp: dict) -> str:
    """The emitter: hand-rolled flow YAML, line by line, never yaml.dump (S10.2)."""
    mined = {g: c for g, c in per_genre.items() if len(c) >= HULL_MIN_POPULATION}
    assert mined, (
        f"no genre reaches HULL_MIN_POPULATION ({HULL_MIN_POPULATION}); largest is "
        f"{max((len(c), g) for g, c in per_genre.items())[::-1]}")
    lines = [
        "# data/grammars/genre_length.yaml",
        "# Per-genre PIECE bar counts from canonical.db. Regenerable:",
        "#   python tools/mine_genre_length.py",
        f"# A genre appears here only when at least {HULL_MIN_POPULATION} movements back "
        "it; a genre",
        "# absent from this file draws from the authored GENRE_BARS_RANGE instead, and "
        "that table",
        "# shrinks as this one grows. Corpus-wide, NOT per slice.",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "counts:",
    ]
    for genre in sorted(per_genre):
        note = "" if genre in mined else "   # below the floor -- omitted from `lengths`"
        lines.append(f"  {genre + ':':24}{len(per_genre[genre])}{note}")
    lines.append("lengths:")
    for genre in sorted(mined):
        lines.append(f"  {genre}:")
        for bars, cumulative in to_cdf(counts=mined[genre]):
            lines.append(f"    - [{bars}, {cumulative:.4f}]")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    per_genre = bar_counts(db=db)
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    stamp = to_json(stamp_of(conn, str(db)))
    conn.close()
    text = render(per_genre=per_genre, stamp=stamp)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    mined = sum(1 for c in per_genre.values() if len(c) >= HULL_MIN_POPULATION)
    print(f"{out}: {mined} genre(s) mined of {len(per_genre)} seen")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
