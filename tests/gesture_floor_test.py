"""Falsifiable validator for the gesture FLOOR (SG Session 4; docs/Tier3_Design/gesture_floor.md).

Two tiers, like the ruler's own battery. The UNIT tier (no corpus) proves each condition can FAIL:
a set nearest another composer is refused (NEAREST), a set nearest Bach but far outside Bach's genre
spread is refused (INSIDE), the scatter discount is exact, and undersized sets and rosters are
refused rather than judged. The CORPUS tier is skipped when the gitignored corpus DBs are absent: it
runs in the main checkout, or anywhere with SERENDA_CORPUS pointing at one. It is the acceptance
battery on canonical.db. Bach's own inventions, left out of the Bach they are judged against, PASS.
A Telemann set FAILS. Bach's inventions re-ordered into scalar runs, or contour-scrambled, FAIL.
And a directory of scale exercises read through the composed `.note`/`.brief` route FAILS -- the
composed side's rejecting fixture (E007).

`invention` below is the CORPUS catalogue genre (canonical.db's `vMovement.genre`), the namespace
M010 leaves legal, never a `data/genres/` preset.
"""

import os
import random
from fractions import Fraction

import pytest

from analysis.gesture.gesture_features import feature_vector
from analysis.gesture.gesture_figures import FEATURES
from analysis.gesture.gesture_floor import BACH, MIN_SET, centre_shift, genre_shifts, judge
from analysis.gesture.gesture_note_set import note_set_vectors
from analysis.gesture.gesture_regions import piece_tonics, region_by_unit
from analysis.gesture.gesture_signed_region import signed_region_by_unit, signed_rows
from analysis.gesture.gesture_stats import centroid, distance, zscore
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.movement_genre import movement_genres

_CORPUS = os.environ.get("SERENDA_CORPUS") or os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "corpus")
_ROSTER = ("telemann", "handel", "pachelbel", "vivaldi", "rameau")
_HAVE = all(os.path.isfile(os.path.join(_CORPUS, f"{name}.db"))
            for name in ("canonical",) + _ROSTER)
_needs_corpus = pytest.mark.skipif(not _HAVE, reason=f"corpus DBs absent under {_CORPUS}")
_CACHE: dict = {}
_SET = 20


# ---------------------------------------------------------------- unit tier: synthetic regions

def _cloud(center: float, n: int, rng: random.Random) -> list[list[float]]:
    """n jittered vectors around a constant per-feature ``center``."""
    return [[center + rng.uniform(-0.5, 0.5) for _ in FEATURES] for _ in range(n)]


def _world(rng: random.Random) -> tuple[dict[int, list[float]], dict[int, str], dict[str, list]]:
    """A Bach of three genres (centres 0, +0.4, -0.4; 20 units each) and one composer at +0.5 --
    NEAR Bach, inside his genre spread, so NEAREST alone can be what refuses a set drawn like it."""
    bach: dict[int, list[float]] = {}
    genres: dict[int, str] = {}
    for g, (name, centre) in enumerate((("a", 0.0), ("b", 0.4), ("c", -0.4))):
        for i, row in enumerate(_cloud(centre, 20, rng)):
            bach[100 * g + i] = row
            genres[100 * g + i] = name
    return bach, genres, {"other": _cloud(0.5, 30, rng)}


def _judge_in_world(sample: list[list[float]], rng: random.Random):
    bach, genres, composers = _world(rng)
    return judge(sample=sample, bach_raw=list(bach.values()), bach_signed=bach, genres=genres,
                 composers=composers)


def check_centre_shift_is_zero_when_the_offset_is_exactly_the_scatter() -> None:
    """Constructed so |c_a - c_b|^2 == tr(S_a)/n_a + tr(S_b)/n_b per feature: the sample {c+1,
    c-1} has variance 2 (/2 = 1), the region {-1,+1,-1,+1} variance 4/3 (/4 = 1/3), and c^2 = 4/3.
    Pooled z-scaling divides both sides by one variance, so the shift is exactly 0 while the raw
    centroid distance is not -- a centre_shift that returned the raw distance fails here."""
    c = (4.0 / 3.0) ** 0.5
    sample = [[c + 1.0] * len(FEATURES), [c - 1.0] * len(FEATURES)]
    region = [[s] * len(FEATURES) for s in (-1.0, 1.0, -1.0, 1.0)]
    a, b = zscore(regions=[sample, region])
    assert distance(a=centroid(region=a), b=centroid(region=b)) > 1.0
    assert centre_shift(sample=sample, region=region) < 1e-6


def check_centre_shift_measures_a_real_offset() -> None:
    """Two clouds three units apart per feature are far apart after the discount."""
    rng = random.Random(3)
    assert centre_shift(sample=_cloud(3.0, 20, rng), region=_cloud(0.0, 60, rng)) > 5.0


def check_the_floor_passes_a_set_drawn_like_bach() -> None:
    rng = random.Random(4)
    verdict = _judge_in_world(_cloud(0.0, _SET, rng), rng)
    assert verdict.passed and verdict.ranked[0][0] == BACH, verdict
    assert verdict.shift <= verdict.bound, verdict


def check_the_floor_refuses_a_set_nearest_another_composer() -> None:
    """REJECT (NEAREST): a set drawn like the other composer, which sits inside Bach's genre
    spread -- so INSIDE holds and NEAREST alone refuses it (a floor without NEAREST fails here)."""
    rng = random.Random(5)
    verdict = _judge_in_world(_cloud(0.5, _SET, rng), rng)
    assert verdict.shift <= verdict.bound, verdict
    assert not verdict.passed and verdict.ranked[0][0] == "other", verdict


def check_the_floor_refuses_limbo_even_when_bach_is_nearest() -> None:
    """REJECT (INSIDE): a set on the far side of Bach from every composer is nearest Bach, and
    still refused -- the case NEAREST alone passed 200 times in 200 on Bach's notes as runs."""
    rng = random.Random(6)
    verdict = _judge_in_world(_cloud(-4.0, _SET, rng), rng)
    assert verdict.ranked[0][0] == BACH, verdict
    assert not verdict.passed and verdict.shift > verdict.bound, verdict


def check_the_floor_refuses_a_set_too_small_to_have_a_centre() -> None:
    rng = random.Random(7)
    with pytest.raises(AssertionError):
        _judge_in_world(_cloud(0.0, MIN_SET - 1, rng), rng)


def check_the_floor_refuses_a_roster_naming_bach_or_a_small_region() -> None:
    rng = random.Random(8)
    bach, genres, _composers = _world(rng)
    for roster in ({BACH: _cloud(3.0, 30, rng)}, {"tiny": _cloud(3.0, MIN_SET - 1, rng)}, {}):
        with pytest.raises(AssertionError):
            judge(sample=_cloud(0.0, _SET, rng), bach_raw=list(bach.values()), bach_signed=bach,
                  genres=genres, composers=roster)


def check_genre_shifts_ignore_withheld_and_small_genres() -> None:
    """A withheld genre ('') and a genre below MIN_SET calibrate nothing; with no genre left the
    bound cannot exist, and the floor refuses rather than inventing one."""
    rng = random.Random(9)
    bach, genres, _composers = _world(rng)
    for i, row in enumerate(_cloud(0.2, 20, rng)):
        bach[300 + i], genres[300 + i] = row, ""
    for i, row in enumerate(_cloud(-0.2, MIN_SET - 1, rng)):
        bach[400 + i], genres[400 + i] = row, "small"
    assert [g for g, _n, _s in genre_shifts(bach=bach, genres=genres)] == ["a", "b", "c"]
    with pytest.raises(AssertionError):
        genre_shifts(bach=bach, genres={unit: "" for unit in bach})


# ------------------------------------------------------- unit tier: the composed-set reader

def _two_voice_rows(tonic: int, bars: int, step: int) -> list[Row]:
    """A 4/4 two-voice exercise: a sixteenth-note scale line over an eighth-note one."""
    rows: list[Row] = []
    for track, value, low in (("0", Fraction(1, 16), 72), ("1", Fraction(1, 8), 48)):
        for k in range(int(bars / value)):
            onset = k * value
            rows.append(Row(offset=float(onset), midi=low + tonic + (k * step) % 12,
                            duration=float(value), track=track, bar=int(onset) + 1,
                            beat=float(1 + (onset - int(onset)) * 4), pitch=""))
    return rows


def _write_piece(directory: str, stem: str, rows: list[Row], home_key: str | None) -> None:
    lines = ["offset,midi,duration,track,bar,beat,pitch"]
    lines += [f"{r.offset:g},{r.midi},{r.duration:g},{r.track},{r.bar},{r.beat:.2f},X"
              for r in sorted(rows, key=lambda r: (r.offset, -r.midi))]
    with open(os.path.join(directory, f"{stem}.note"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    if home_key is None:
        return
    with open(os.path.join(directory, f"{stem}.brief"), "w", encoding="utf-8") as handle:
        handle.write(f"genre: test\nhome_key: {home_key}\nseed: 1\n")


def check_note_set_reads_vectors_and_reports_the_pieces_it_drops(tmp_path) -> None:
    """A clean piece yields the vector of its own rows; a piece that is not a two-voice texture
    is returned BY STEM, never silently lost."""
    rows = _two_voice_rows(tonic=9, bars=4, step=1)
    _write_piece(str(tmp_path), "piece_Am_1", rows, "Am")
    bass_only = [r for r in _two_voice_rows(tonic=0, bars=2, step=1) if r.track == "1"]
    _write_piece(str(tmp_path), "piece_C_2", bass_only, "C")
    vectors, dropped = note_set_vectors(directory=str(tmp_path))
    assert list(vectors) == ["piece_Am_1"] and dropped == ("piece_C_2",), (vectors, dropped)
    assert vectors["piece_Am_1"] == feature_vector(rows=rows, tonic=9)


def check_note_set_refuses_a_note_without_its_brief(tmp_path) -> None:
    """REJECT: the tonic is read from the compose's .brief, never assumed."""
    _write_piece(str(tmp_path), "loose_1", _two_voice_rows(tonic=0, bars=4, step=1), None)
    with pytest.raises(AssertionError):
        note_set_vectors(directory=str(tmp_path))


# ---------------------------------------------------------- corpus tier: canonical.db battery

def _corpus() -> dict:
    """Bach raw and signed, genres, and the roster regions, loaded once."""
    if _CACHE:
        return _CACHE
    canonical = os.path.join(_CORPUS, "canonical.db")
    raw = region_by_unit(db_path=canonical)
    signed, _refusals = signed_region_by_unit(db_path=canonical, movements=tuple(raw))
    conn = open_ro(db_path=canonical)
    genres = movement_genres(conn=conn, movements=tuple(signed))
    conn.close()
    _CACHE.update(raw=raw, signed=signed, genres=genres, composers={
        name: region_by_unit(db_path=os.path.join(_CORPUS, f"{name}.db")) for name in _ROSTER})
    return _CACHE


def _inventions() -> tuple[int, ...]:
    world = _corpus()
    return tuple(unit for unit in world["signed"] if world["genres"][unit] == "invention")


def _judge_without(sample: list[list[float]], units: tuple[int, ...]):
    """Judge `sample` against Bach with `units` left out of both his readings."""
    world = _corpus()
    out = set(units)
    return judge(sample=sample,
                 bach_raw=[v for u, v in world["raw"].items() if u not in out],
                 bach_signed={u: v for u, v in world["signed"].items() if u not in out},
                 genres=world["genres"],
                 composers={n: list(r.values()) for n, r in world["composers"].items()})


def _reordered_inventions(reorder) -> list[list[float]]:
    """The inventions' signed notes passed through `reorder(rows, rng)`, as vectors."""
    conn = open_ro(db_path=os.path.join(_CORPUS, "canonical.db"))
    tonics = piece_tonics(conn=conn, movements=_inventions())
    rng = random.Random(1729)
    vectors = []
    for movement in _inventions():
        rows, _refused = signed_rows(conn=conn, movement=movement)
        vectors.append(reorder(rows, tonics[movement], rng))
    conn.close()
    assert all(v is not None for v in vectors)
    return vectors


def _noodled(rows: list[Row], tonic: int, _rng: random.Random) -> list[float] | None:
    """Each voice's bar re-ordered into a run: Bach's slots, durations and pitches, no contour."""
    by_bar: dict[tuple[str, int], list[Row]] = {}
    for row in rows:
        by_bar.setdefault((row.track, row.bar), []).append(row)
    out: list[Row] = []
    for (track, bar), bar_rows in by_bar.items():
        bar_rows.sort(key=lambda r: (r.offset, -r.midi))
        pitches = sorted((r.midi for r in bar_rows), reverse=bar % 2 == 0)
        out.extend(Row(offset=r.offset, midi=p, duration=r.duration, track=track, bar=r.bar,
                       beat=r.beat, pitch="") for r, p in zip(bar_rows, pitches))
    return feature_vector(rows=out, tonic=tonic)


@_needs_corpus
def check_corpus_floor_passes_bach_inventions_left_out() -> None:
    """MUST-NOT-FLAG: Bach's inventions, signed as a composed set would be, against the rest
    of Bach -- the bound then comes from his other genres alone."""
    world = _corpus()
    units = _inventions()
    assert len(units) >= MIN_SET, units
    verdict = _judge_without([world["signed"][u] for u in units], units)
    assert verdict.passed, verdict


@_needs_corpus
def check_corpus_floor_refuses_a_telemann_set() -> None:
    """MUST-FLAG: twenty Telemann pieces, left out of Telemann's region, are nearest Telemann."""
    world = _corpus()
    telemann = world["composers"]["telemann"]
    pick = sorted(telemann)[:_SET]
    composers = {n: [v for u, v in r.items() if not (n == "telemann" and u in pick)]
                 for n, r in world["composers"].items()}
    verdict = judge(sample=[telemann[u] for u in pick], bach_raw=list(world["raw"].values()),
                    bach_signed=world["signed"], genres=world["genres"], composers=composers)
    assert not verdict.passed and verdict.ranked[0][0] != BACH, verdict


@_needs_corpus
def check_corpus_floor_refuses_bach_noodled_into_runs() -> None:
    """ORDER, the realistic case: Bach's inventions with every bar's pitches run up or down."""
    verdict = _judge_without(_reordered_inventions(_noodled), _inventions())
    assert not verdict.passed and verdict.shift > verdict.bound, verdict


@_needs_corpus
def check_corpus_floor_refuses_bach_contour_scrambled() -> None:
    """ORDER, the ruler's own control: the inventions with each voice's (pitch, duration)
    pairs permuted across its slots."""
    verdict = _judge_without(_reordered_inventions(
        lambda rows, tonic, rng: feature_vector(rows=rows, tonic=tonic, rng=rng)), _inventions())
    assert not verdict.passed and verdict.shift > verdict.bound, verdict


@_needs_corpus
def check_corpus_floor_refuses_a_composed_directory_of_scale_exercises(tmp_path) -> None:
    """E007 for the composed side: twelve scale exercises written as a compose writes them
    (.note + .brief), read back through note_set_vectors, and judged against all of Bach."""
    for i, key in enumerate(("C", "Am", "G", "Em", "D", "Bm", "F", "Dm", "Bb", "Gm", "Eb", "Cm")):
        tonic = (0, 9, 7, 4, 2, 11, 5, 2, 10, 7, 3, 0)[i]
        _write_piece(str(tmp_path), f"scales_{key}_{i}", _two_voice_rows(
            tonic=tonic, bars=8 + i % 4, step=1 + i % 2), key)
    vectors, dropped = note_set_vectors(directory=str(tmp_path))
    assert not dropped and len(vectors) >= MIN_SET, dropped
    world = _corpus()
    verdict = judge(sample=list(vectors.values()), bach_raw=list(world["raw"].values()),
                    bach_signed=world["signed"], genres=world["genres"],
                    composers={n: list(r.values()) for n, r in world["composers"].items()})
    assert not verdict.passed, verdict
