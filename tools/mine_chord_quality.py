"""Mine CHORD QUALITY from the canonical corpus (specs S18, measurements S8).

    python tools/mine_chord_quality.py [--slice preludes | --genre prelude]
                                       [--db corpus/canonical.db] [--out <path>]

The planner emits root motion and no quality: every degree takes its one diatonic triad,
so the engine plays 8 chord types where Bach plays 18 on the same roots (#0290). This
mine is the table that ends that.

A010: the argv parsing lives here, outside `src/`. It throws rather than degrading (L021).

**Three products, because S18 needs three different things and they are not the same
measurement.** Emitting only the first -- which is all the prose tables carry -- would
give a generator that reproduces the corpus mean exactly, and that is the pooled-mean
failure R4a and R5 both name:

  * `rows` -- the pooled conditional P(quality | degree, mode). The CONDITIONAL SHAPE is
    the grammar and is shared: degree 5 is dominant-flavoured in every prelude. This is
    measurements S8.1 / S8.2, and it is what Q1b draws from.
  * `marginal` -- the pooled P(quality). Used for ONE thing: the denominator of Q1b's
    tilt, `piece_profile[q] / marginal[q]`. Without it the tilt has no reference and the
    piece profile would multiply the conditional rows twice over.
  * `profiles` -- one row per movement, that movement's OWN quality shares. Q1a blends
    k >= 3 of these (R4e). Quality is OVERDISPERSED (S8.9: `major` runs .049 to .320
    across real preludes, X2/df 11.94) so the piece must draw its own colour. The prose
    carries only summary statistics of this matrix -- median, p10, p90 -- which cannot be
    blended; the matrix itself exists nowhere but here.

**The population is the SLICE, not the genre** (ruled 2026-08-07). `--slice preludes` is
the default and is authoritative; `--genre prelude` exists only to reproduce the wider
population for comparison. The reason is not tidiness: **chord quality is
texture-dependent.** You cannot sound a four-note chord in two voices, so in a 6-actuator
texture the identifier reads `dom7` off literal sounding pitches while in a 2-voice
keyboard texture it is inferring from context and passing tones. A table built over
movements with more than 4 actuators therefore describes *a different instrument from the
one the generator plays*. The slice carries `max_actuators=4` + `voice_roles=keyboard_2hand`
and the genre does not.

The corpus traps this honours, all of which silently corrupt the table:

  * **degree is DERIVED, not stored.** `tHarmony` has `root_pc` and `local_key` and no
    degree column. It is `decorate_music.degree(root_pc, tonic_pc, mode)` -- the same
    function the interpret pass labelled the corpus with -- never a hand-rolled
    `(root - tonic) % 12`, which would fold the chromatic degrees onto their diatonic
    neighbours and destroy exactly the rows that carry the applied dominants.
  * `local_key` spells `"F minor"` / `"F# major"`, NOT the project's internal `Fm`
    convention, so testing for a trailing `m` labels every movement major. It is split on
    the LAST space and the mode taken verbatim.
  * **the chromatic degrees are rows in their own right.** Five per mode, not the two the
    prose prints. A degree missing from this file is a degree `draw_quality` throws on.
  * a movement below `_PROFILE_MIN_CHORDS` gets no `profiles` row -- a quality histogram
    over a handful of chords is noise, and S8.9 measured the overdispersion at that same
    floor. It still contributes to `rows` and `marginal`, where every chord counts.
  * a slice's movement ids are **corpus-generation-scoped**: the build assigns them, so a
    stale slice read against a later corpus resolves silently to different music. The
    slice's own corpus stamp is checked against the DB's before a single id is used.
  * quality is a closed set of eight; an unknown value is refused rather than pooled.
  * `dim7` is attested but NOT usable: 3 chords in 162,461 corpus-wide (S8.9). It is
    carried at its measured zero rather than dropped, so the vector is the full eight and
    a reader never has to guess which column is missing.
"""
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.io.corpus_provenance import (                          # noqa: E402
    from_json, stamp_of, to_json,
)
from common.constants import HULL_MIN_POPULATION                     # noqa: E402
from corpus.tools.canonical.decorate_music import (                  # noqa: E402
    degree, name_to_pc,
)

_DEFAULT_DB: str = "corpus/canonical.db"
# The mine STAGES; promotion into data/grammars/ is a separate, deliberate manual act
# (S10.3). The leading underscore keeps `_corpus` out of the slice namespace.
_DEFAULT_OUT: str = "data/mined/_corpus/chord_quality.yaml"
_DEFAULT_SLICE: str = "preludes"
_MINED_DIR: str = "data/mined"

# The closed quality set, in the corpus's own descending-frequency order so a written row
# reads like the measurement it came from. `dim7` is last and is measured zero.
QUALITIES: tuple[str, ...] = (
    "dom7", "major", "minor7", "minor", "major7", "halfdim7", "diminished", "dim7",
)
# A movement needs this many chords before its own quality histogram means anything.
# S8.9 measured the overdispersion over exactly this floor (125 of 126 movements clear it).
_PROFILE_MIN_CHORDS: int = 20
# A conditional row below this many chords is REPORTED as thin, never dropped: it is still
# the only evidence for that degree, and an absent row is a degree `draw_quality` throws
# on. Same floor as the profile one -- both ask "is this histogram a measurement?".
_ROW_MIN_N: int = 20
_PLACES: int = 4

_GENRE_QUERY: str = """
    SELECT ID, catalog, catalog_number
    FROM vMovement
    WHERE COALESCE(NULLIF(genre, ''), work_genre) = ?
"""
_WORK_QUERY_TEMPLATE: str = """
    SELECT ID, catalog, catalog_number FROM vMovement WHERE ID IN ({placeholders})
"""
_CHORD_QUERY_TEMPLATE: str = """
    SELECT movement, local_key, root_pc, quality
    FROM tHarmony
    WHERE movement IN ({placeholders})
"""


def degree_label(*, root_pc: int, tonic_pc: int, mode: str) -> str:
    """The row key for one chord's root: `"1"`..`"7"` diatonic, `"+#4"` / `"+b7"`
    chromatic.

    The chromatic label carries its ACCIDENTAL, unlike measurements S8.2, which prints
    minor's raised 6th and 7th as bare `+6` / `+7`. Both modes spell the same way here
    because a reader of this file has no prose beside it to disambiguate, and `+7` is
    genuinely ambiguous: in major the attested inflection of degree 7 is FLAT and in minor
    it is SHARP, so the bare form names a different chord in each mode.
    """
    deg, inflection = degree(root_pc, tonic_pc, mode)
    if inflection == 0:
        return str(deg)
    return f"+{'#' if inflection > 0 else 'b'}{deg}"


def _split_local_key(*, local_key: str) -> tuple[int, str]:
    """`"F# minor"` -> (6, "minor"). Split on the LAST space: the mode is one word and the
    root may not be (it is not today, and an assumption about the root is the one that
    breaks silently). External data, so both halves are checked."""
    assert " " in local_key, (
        f"local_key {local_key!r} is not '<root> <mode>'; tHarmony spells the key in "
        f"full ('F minor'), never the internal 'Fm' convention")
    root, _, mode = local_key.rpartition(" ")
    assert mode in ("major", "minor"), (
        f"local_key {local_key!r} has mode {mode!r}; expected major or minor")
    return (name_to_pc(root), mode)


def _slice_movements(*, conn: sqlite3.Connection, db: Path,
                     slice_name: str) -> dict[int, str]:
    """The slice's movements as {id: work}, its corpus stamp checked against the DB first.

    Movement ids are assigned by the corpus build, so a slice staged against an earlier
    generation addresses DIFFERENT music through the same ids -- present, not absent, so
    membership cannot catch it. The stamp is the only thing that can, and it is checked
    before a single id is used.
    """
    path = Path(_MINED_DIR) / slice_name / "provenance.json"
    assert path.is_file(), (
        f"slice {slice_name!r} has no {path}; a slice is addressed through its staged "
        f"directory, and one that was never mined cannot be a population")
    raw = json.loads(path.read_text(encoding="utf-8"))
    staged = from_json(raw.get("corpus"), source=str(path))
    live = stamp_of(conn, str(db))
    assert staged == live, (
        f"{path} was staged against a DIFFERENT corpus generation than {db}:\n"
        f"  slice: {staged.derivations}\n  db:    {live.derivations}\n"
        f"Movement ids do not survive a rebuild, so these ids address different music. "
        f"Re-mine the slice; artefacts are regenerated, never repointed")
    ids = raw.get("movements")
    assert isinstance(ids, list) and ids, (
        f"{path}: `movements` must be a non-empty list, got {type(ids).__name__}")
    query: str = _WORK_QUERY_TEMPLATE.format(placeholders=",".join("?" * len(ids)))
    works: dict[int, str] = {
        int(mid): f"{catalog} {number}"
        for mid, catalog, number in conn.execute(query, ids)
    }
    assert len(works) == len(ids), (
        f"{path}: {len(ids) - len(works)} of {len(ids)} movement ids are absent from "
        f"{db} despite a matching corpus stamp -- the slice or the DB is corrupt")
    return works


def _genre_movements(*, conn: sqlite3.Connection, genre: str) -> dict[int, str]:
    """Every movement whose RESOLVED genre is `genre` -- the wider, texture-blind
    population. Kept only so the slice choice can be measured against it (the 126-vs-96
    delta); it is not the population the table is built on."""
    works: dict[int, str] = {
        int(mid): f"{catalog} {number}"
        for mid, catalog, number in conn.execute(_GENRE_QUERY, (genre,))
    }
    assert works, f"no movement resolves to genre {genre!r}"
    return works


def read_chords(*, db: Path, slice_name: str | None = None,
                genre: str | None = None) -> list[tuple]:
    """Every chord of the population, as (movement, work, mode, label, quality).

    Exactly one of `slice_name` / `genre` selects the population. The SLICE is
    authoritative (see the module docstring); the genre route exists to measure what that
    choice cost.
    """
    assert db.is_file(), f"corpus DB not found: {db}"
    assert (slice_name is None) != (genre is None), (
        f"select the population by EITHER --slice or --genre, not both and not neither "
        f"(got slice={slice_name!r}, genre={genre!r})")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works: dict[int, str] = (
        _genre_movements(conn=conn, genre=genre) if slice_name is None
        else _slice_movements(conn=conn, db=db, slice_name=slice_name)
    )
    placeholders: str = ",".join("?" * len(works))
    out: list[tuple] = []
    query: str = _CHORD_QUERY_TEMPLATE.format(placeholders=placeholders)
    for movement, local_key, root_pc, quality in conn.execute(query, list(works)):
        assert quality in QUALITIES, (
            f"movement {movement}: quality {quality!r} is outside the closed set "
            f"{QUALITIES}; the corpus and this mine disagree about the vocabulary")
        tonic_pc, mode = _split_local_key(local_key=str(local_key))
        label: str = degree_label(
            root_pc=int(root_pc), tonic_pc=tonic_pc, mode=mode,
        )
        out.append((int(movement), works[int(movement)], mode, label, str(quality)))
    conn.close()
    assert out, f"{db}: the population has movements but no tHarmony row"
    return out


def _shares(*, counts: Counter) -> dict[str, float]:
    """A count histogram over QUALITIES as a rounded share vector; absent = measured 0."""
    total: int = sum(counts.values())
    assert total > 0, "a share vector over an empty histogram"
    return {q: round(counts[q] / total, _PLACES) for q in QUALITIES}


def conditional_rows(*, chords: list[tuple]) -> dict[str, dict[str, dict]]:
    """P(quality | degree, mode) with the row's n -- measurements S8.1 / S8.2."""
    per: dict[tuple[str, str], Counter] = defaultdict(Counter)
    for _movement, _work, mode, label, quality in chords:
        per[(mode, label)][quality] += 1
    out: dict[str, dict[str, dict]] = {"major": {}, "minor": {}}
    for (mode, label), counts in per.items():
        out[mode][label] = {"n": sum(counts.values()), **_shares(counts=counts)}
    return out


def marginal(*, chords: list[tuple]) -> dict[str, float]:
    """Pooled P(quality) -- the denominator of Q1b's tilt, nothing else."""
    return _shares(counts=Counter(quality for *_rest, quality in chords))


def movement_profiles(*, chords: list[tuple]) -> list[tuple[int, str, int, dict]]:
    """Per-movement (id, work, n, share vector) for the Q1a hull blend, ascending by id.

    A movement below `_PROFILE_MIN_CHORDS` is omitted: its histogram is noise. It keeps
    its chords in `rows` and `marginal` regardless -- the floor is about whether one
    movement's COLOUR is measurable, not about whether its chords happened.
    """
    per: dict[int, Counter] = defaultdict(Counter)
    work_of: dict[int, str] = {}
    for movement, work, _mode, _label, quality in chords:
        per[movement][quality] += 1
        work_of[movement] = work
    rows: list[tuple[int, str, int, dict]] = [
        (movement, work_of[movement], sum(counts.values()), _shares(counts=counts))
        for movement, counts in sorted(per.items())
        if sum(counts.values()) >= _PROFILE_MIN_CHORDS
    ]
    assert len(rows) >= HULL_MIN_POPULATION, (
        f"{len(rows)} movement(s) clear the {_PROFILE_MIN_CHORDS}-chord profile floor, "
        f"below HULL_MIN_POPULATION ({HULL_MIN_POPULATION}); the hull blend R4e needs a "
        f"population, not a handful")
    return rows


def render(*, chords: list[tuple], kind: str, name: str, stamp: dict) -> str:
    """The emitter: hand-rolled flow YAML, line by line, never yaml.dump (S10.2).

    `kind` is "slice" or "genre" and `name` the population's name; both are written out,
    so a reader of the file never has to guess which population produced it.
    """
    assert kind in ("slice", "genre"), f"population kind must be slice/genre, got {kind!r}"
    rows = conditional_rows(chords=chords)
    profiles = movement_profiles(chords=chords)
    pooled = marginal(chords=chords)
    lines: list[str] = [
        "# data/grammars/chord_quality.yaml",
        "# P(quality | degree, mode) + the pooled marginal + per-movement profiles,",
        f"# over the {kind} {name} of canonical.db. Regenerable:",
        f"#   python tools/mine_chord_quality.py --{kind} {name}",
        "# `rows` is the shared conditional GRAMMAR (S18 Q1b); `profiles` is what a piece",
        "# blends to draw its own colour (S18 Q1a, R4e) -- the pooled row alone would hand",
        "# every piece the corpus mean, which is the failure R4a names.",
        "#",
        "# The population is the SLICE, not the genre (ruled 2026-08-07): chord quality is",
        "# TEXTURE-DEPENDENT -- a four-note chord cannot sound in two voices, so a table",
        "# built over movements with more than 4 actuators describes a different",
        "# instrument from the one the generator plays.",
        "#",
        f"# `profiles` carries {len(profiles)} movements against HULL_MIN_POPULATION "
        f"({HULL_MIN_POPULATION}),",
        "# so the R4e hull blend has a population and not a handful. Asked and answered;",
        "# no need to re-derive it. Profiles are NOT keyed by mode: a movement's colour is",
        "# a property of the movement, and its local keys change under it bar by bar.",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "population:",
        f"  {kind + ':':19} {name}",
        f"  movements:          {len({c[0] for c in chords})}",
        f"  chords:             {len(chords)}",
        f"  profile_movements:  {len(profiles)}",
        f"  profile_min_chords: {_PROFILE_MIN_CHORDS}",
        "qualities: [" + ", ".join(QUALITIES) + "]",
        "marginal:",
    ]
    for quality in QUALITIES:
        lines.append(f"  {quality + ':':14}{pooled[quality]:.4f}")
    lines.append("rows:")
    for mode in ("major", "minor"):
        lines.append(f"  {mode}:")
        for label in sorted(rows[mode], key=_label_order):
            row = rows[mode][label]
            shares = ", ".join(f"{q}: {row[q]:.4f}" for q in QUALITIES)
            key = f'"{label}":'
            lines.append(f"    {key:8} {{n: {row['n']}, {shares}}}")
    lines.append("# movement, work, n, then one share per quality in `qualities` order.")
    lines.append("profiles:")
    for movement, work, n, shares in profiles:
        vector = ", ".join(f"{shares[q]:.4f}" for q in QUALITIES)
        lines.append(f"  - [{movement}, \"{work}\", {n}, {vector}]")
    return "\n".join(lines) + "\n"


def thin_rows(*, chords: list[tuple]) -> list[tuple[str, str, int]]:
    """(mode, label, n) for every row too thin to trust, ascending by n.

    Reported, never dropped. A chromatic degree the corpus attests 12 times is still the
    only evidence there is for that degree, and dropping it would make `draw_quality`
    throw on music the corpus contains. The caller prints these so a narrowing population
    cannot thin a row out of significance silently.
    """
    rows = conditional_rows(chords=chords)
    return sorted(
        ((mode, label, row["n"])
         for mode in ("major", "minor")
         for label, row in rows[mode].items()
         if row["n"] < _ROW_MIN_N),
        key=lambda item: item[2])


def _label_order(label: str) -> tuple[int, int, str]:
    """Diatonic degrees ascending first, then the chromatic ones -- reading order."""
    if label.isdigit():
        return (0, int(label), "")
    return (1, int(label[2:]), label[1])


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    # The slice is the population; --genre is the wider, texture-blind one and is opt-in.
    genre: str | None = argv[argv.index("--genre") + 1] if "--genre" in argv else None
    slice_name: str | None = (
        argv[argv.index("--slice") + 1] if "--slice" in argv
        else (None if genre is not None else _DEFAULT_SLICE)
    )
    chords = read_chords(db=db, slice_name=slice_name, genre=genre)
    kind, name = ("genre", genre) if slice_name is None else ("slice", slice_name)
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    stamp = to_json(stamp_of(conn, str(db)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        render(chords=chords, kind=kind, name=name, stamp=stamp), encoding="utf-8")
    print(
        f"{out}: {kind} {name} -- {len(chords)} chords, "
        f"{len({c[0] for c in chords})} movements, "
        f"{len(movement_profiles(chords=chords))} profiles")
    for mode, label, n in thin_rows(chords=chords):
        print(f"  THIN ROW: {mode} degree {label} has n={n} (< {_ROW_MIN_N}); kept")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
