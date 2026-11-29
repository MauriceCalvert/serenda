"""Where in REGISTER does Bach seat a piece's LAST subject entries -- its closing pile above all?

    .venv/Scripts/python.exe tools/research/probe_peroration_register.py --db <canonical.db> \
        [--population exact|all] <slice> [<slice> ...]

The one question, asked of a design decision about where a piece's final stretto should sit: over
the two-voice movements of a staged slice, where do the last entries sit relative to the opening
entry and to each voice's own range? Per work it reports the opening entry, the LAST entry (voice,
first pitch, bar, journey station, pile membership), the LAST PILE (station, each entry's voice,
first pitch and delay from the pile's first entry, and the signed follower-minus-leader interval of
each successive pair), the last entry's first pitch against (a) the same voice's opening entry, (b)
that voice's median pitch and (c) its 90th-percentile pitch over the movement, and each entry's
rank by first pitch among its voice's entries. Then it pools those over the slice.

Every definition is the repo's own, reused rather than restated:

  * THE ENTRIES are `analysis.form.entry_population`'s EXACT population -- the corpus's `tTheme`
    head restatements, the same set `tools/research/mine_entry_spacing.py --population exact` counts. Two
    rows at one offset in two actuators are ONE entry there (parallel thirds); this probe keeps that
    merge and flags such an entry `both`. `--population all` adds the contour rows, as the mine's
    `all` series does: a sensitivity read, not a second answer -- the exact population leaves some
    works with only the exposition's two entries, and the contour rows are several times as many
    and noisier (sequential restatements read as entries).
  * A PILE is `analysis.form.entry_spacing.piles`: a maximal run of entries whose every successive
    gap is at most the movement's own subject length (`analysis.form.subject_length_read`). A gap
    EQUAL to the subject is a pile gap there, so a pile can abut rather than overlap; each pair
    says which (`overlap` / `abut`).
  * A STATION is `analysis.form.journey_stations.station_at` over the movement's `tKeyArea` rows.
  * UPPER and LOWER are the two actuators by MEAN pitch (`analysis.io.movement_voices.mean_midi`,
    the `deco_context` convention); the actuator ordinal is MIDI order and says nothing about
    register. Whether the MEDIAN pitch orders the pair the same way is checked and reported.
  * A voice's median and 90th percentile are nearest-rank values some note of it actually has
    (`analysis.form.sample_spread.quantile`), over every note it strikes in the movement.

An entry's FIRST PITCH is the note its actuator strikes at the entry's own offset; a statement the
corpus labels where that actuator strikes nothing, or strikes a double stop, is refused loudly.

Mechanical only: it reports where the pitches are, never where a composed piece should put them.
"""
# lawcheck: M008 a measurement script, one function per statistic, like its probe_* siblings.
import sqlite3
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

# Share the operational helper from the tools directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from blas_caps import cap_blas_threads

cap_blas_threads()   # before the engine (numpy/OpenBLAS) loads

from analysis.form.beat_grid import as_fraction
from analysis.form.entry_population import POPULATION_ROLES, Entry, bar_of, entries_from_rows
from analysis.form.entry_spacing import piles
from analysis.form.journey_stations import Area, areas_from_rows, station_at
from analysis.form.sample_spread import per_work_spread, quantile
from analysis.form.subject_length_read import subject_lengths
from analysis.io.corpus_provenance import require_current_interpret
from analysis.io.corpus_reader import pitch_name
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import mean_midi, metre_or_refusal, voice_rows
from analysis.io.tool_args import optional_flag, required_flag
from common.constants import JOURNEY_STATIONS
from theory.metre import bar_length, beat_length

_USAGE: str = ("python tools/research/probe_peroration_register.py --db <canonical.db> "
               "[--population exact|all] <slice> [<slice> ...]")
_POPULATIONS: tuple[str, ...] = ("exact", "all")
_THEME_SQL: str = ("SELECT off_lo, actuator, role, confidence FROM tTheme "
                   "WHERE movement = ? ORDER BY off_lo")
_AREA_SQL: str = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"
_VOICES: int = 2
_OCTAVE: int = 12
_P90: float = 0.9
_MEDIAN: float = 0.5
# Interval classes of a follower-minus-leader distance, by its size modulo the octave. A fourth is
# named apart from the fifth because it is the fifth's inversion, not the fifth.
_CLASS_BY_SIZE: dict[int, str] = {0: "octave", 7: "fifth", 5: "fourth"}
_CLASSES: tuple[str, ...] = ("unison", "octave", "fifth", "fourth", "other")

Rows = list[tuple[Fraction, Fraction, int]]


@dataclass(frozen=True)
class Seated:
    """One entry of the chosen population with the facts this probe reads off it."""
    entry: Entry
    voice: str          # "upper" | "lower"
    pitch: int          # the first note its actuator strikes
    bar: int
    both: bool          # the corpus states it in both actuators at this offset (merged)


@dataclass(frozen=True)
class Work:
    """One measured movement."""
    name: str
    metre: tuple[int, int]
    last_bar: int
    subject: Fraction | None
    seated: tuple[Seated, ...]
    areas: tuple[Area, ...]
    pitches: dict[str, list[int]]       # voice -> every pitch it strikes
    median_agrees: bool


def _voice_names(voices: dict[str, Rows]) -> dict[str, str]:
    """`{actuator label -> "upper" | "lower"}` by mean pitch, the repo's convention."""
    ordered: list[str] = sorted(voices, key=lambda label: mean_midi(voices[label]))
    return {ordered[0]: "lower", ordered[1]: "upper"}


def _median_agrees(voices: dict[str, Rows], names: dict[str, str]) -> bool:
    """Whether the MEDIAN pitch orders the two actuators as the mean does."""
    medians: dict[str, int] = {names[label]: quantile([m for _o, _d, m in rows], _MEDIAN)
                               for label, rows in voices.items()}
    return medians["upper"] > medians["lower"]


def _first_pitch(rows: Rows, offset: Fraction, *, work: str) -> int:
    """The one note the actuator strikes at the entry's own offset."""
    struck: list[int] = [midi for onset, _dur, midi in rows if onset == offset]
    assert len(struck) == 1, (
        f"{work}: the entry at offset {offset} finds {len(struck)} notes struck there by its own "
        f"actuator ({struck}); the corpus's tTheme offset and the note grid disagree, or the "
        f"statement opens on a double stop -- read the movement before trusting any pitch here")
    return struck[0]


def _merged_offsets(theme: list[tuple[float, int | None, str, float]]) -> set[Fraction]:
    """Offsets the corpus states an entry at in more than one actuator."""
    actuators: dict[Fraction, set[int | None]] = {}
    for off_lo, actuator, _role, _conf in theme:
        actuators.setdefault(as_fraction(off_lo), set()).add(actuator)
    return {offset for offset, members in actuators.items() if len(members) > 1}


def _seat(conn: sqlite3.Connection, *, work: str, movement: int, bar: Fraction,
          voices: dict[str, Rows], names: dict[str, str],
          exact_only: bool) -> tuple[Seated, ...]:
    """The movement's entries of the chosen population, each with its voice, first pitch, bar."""
    theme = [row for row in conn.execute(_THEME_SQL, (movement,)) if row[2] in POPULATION_ROLES]
    merged: set[Fraction] = _merged_offsets(theme)
    out: list[Seated] = []
    for entry in entries_from_rows(rows=theme, runs=(), bar_length=bar):
        if exact_only and not entry.exact:
            continue
        assert entry.actuator is not None, f"{work}: an entry row at {entry.off_lo} names no actuator"
        label: str = str(entry.actuator)
        assert label in voices, f"{work}: entry actuator {label} sounds no note in the movement"
        out.append(Seated(entry=entry, voice=names[label],
                          pitch=_first_pitch(voices[label], entry.off_lo, work=work),
                          bar=bar_of(off_lo=entry.off_lo, bar_length=bar),
                          both=entry.off_lo in merged))
    return tuple(out)


def _work(conn: sqlite3.Connection, *, work: str, movement: int,
          subject: Fraction | None, exact_only: bool) -> Work | str:
    """One movement measured, or the token naming why it is counted out."""
    metre = metre_or_refusal(conn, movement)
    if isinstance(metre, str):
        return metre
    voices: dict[str, Rows] = voice_rows(conn, movement)
    if len(voices) != _VOICES:
        return f"{len(voices)}_actuators"
    names: dict[str, str] = _voice_names(voices)
    bar: Fraction = bar_length(metre=metre)
    seated = _seat(conn, work=work, movement=movement, bar=bar, voices=voices, names=names,
                   exact_only=exact_only)
    if not seated:
        return "no_entry"
    last_onset: Fraction = max(onset for rows in voices.values() for onset, _d, _m in rows)
    return Work(name=work, metre=metre, last_bar=bar_of(off_lo=last_onset, bar_length=bar),
                subject=subject, seated=seated,
                areas=areas_from_rows(rows=conn.execute(_AREA_SQL, (movement,)).fetchall()),
                pitches={names[label]: [m for _o, _d, m in rows] for label, rows in voices.items()},
                median_agrees=_median_agrees(voices, names))


def _station(work: Work, seated: Seated) -> str:
    """The journey station of an entry's bar."""
    return station_at(areas=work.areas, bar=seated.bar)


def _last_pile(work: Work) -> tuple[Seated, ...]:
    """The entries of the LAST pile, in order, or () when the work has none (or no subject)."""
    if work.subject is None:
        return ()
    runs = piles(entries=tuple(s.entry for s in work.seated), subject_whole_notes=work.subject,
                 exact_only=False)
    if not runs:
        return ()
    _size, lo, hi = runs[-1]
    return tuple(s for s in work.seated if lo <= s.entry.off_lo <= hi)


def _all_piles(work: Work) -> list[tuple[Seated, ...]]:
    """Every pile's entries, in order."""
    if work.subject is None:
        return []
    runs = piles(entries=tuple(s.entry for s in work.seated), subject_whole_notes=work.subject,
                 exact_only=False)
    return [tuple(s for s in work.seated if lo <= s.entry.off_lo <= hi) for _n, lo, hi in runs]


def _opening_of(work: Work, voice: str) -> Seated:
    """The first entry that `voice` leads."""
    own: list[Seated] = [s for s in work.seated if s.voice == voice]
    assert own, f"{work.name}: the {voice} voice leads no entry"
    return own[0]


def _rank(work: Work, seated: Seated) -> str:
    """The entry's rank by first pitch among its voice's entries (1 = highest), ties shown."""
    own: list[int] = [s.pitch for s in work.seated if s.voice == seated.voice]
    higher: int = sum(1 for p in own if p > seated.pitch)
    tied: int = sum(1 for p in own if p == seated.pitch) - 1
    return f"{higher + 1}/{len(own)}" + (f"(tie {tied + 1})" if tied else "")


def _is_highest(work: Work, seated: Seated) -> bool:
    """Whether no entry of its voice starts higher."""
    return all(s.pitch <= seated.pitch for s in work.seated if s.voice == seated.voice)


def _register(work: Work, seated: Seated) -> tuple[int, int, int]:
    """(a) vs its voice's opening entry, (b) vs its voice's median, (c) vs its voice's p90."""
    pitches: list[int] = work.pitches[seated.voice]
    return (seated.pitch - _opening_of(work, seated.voice).pitch,
            seated.pitch - quantile(pitches, _MEDIAN),
            seated.pitch - quantile(pitches, _P90))


def _interval_class(semitones: int) -> str:
    """unison / octave / fifth / fourth / other, by size modulo the octave."""
    if semitones == 0:
        return "unison"
    return _CLASS_BY_SIZE.get(abs(semitones) % _OCTAVE, "other")


def _pairs(work: Work, pile: tuple[Seated, ...]) -> list[tuple[Seated, Seated, int, bool, bool]]:
    """(leader, follower, follower-minus-leader, cross_voice, overlaps) per successive pair."""
    assert work.subject is not None, f"{work.name}: a pile needs a subject length"
    return [(a, b, b.pitch - a.pitch, a.voice != b.voice,
             b.entry.off_lo - a.entry.off_lo < work.subject)
            for a, b in zip(pile, pile[1:])]


def _name(seated: Seated) -> str:
    """`upper C5(72)` -- voice, spelled pitch, midi; `+both` when merged across actuators."""
    return (f"{seated.voice} {pitch_name(seated.pitch)}({seated.pitch})"
            + (" +both" if seated.both else ""))


def _delay(work: Work, first: Seated, seated: Seated) -> str:
    """How far after the pile's first entry this one starts, in bars and beats."""
    gap: Fraction = seated.entry.off_lo - first.entry.off_lo
    return (f"+{gap / bar_length(metre=work.metre)} bar = "
            f"{gap / beat_length(metre=work.metre)} beat")


def _report_work(work: Work) -> list[str]:
    """One work's block."""
    opening, last = work.seated[0], work.seated[-1]
    pile = _last_pile(work)
    in_pile: str = ("n/a (no subject length)" if work.subject is None
                    else "yes" if pile and pile[-1] is last else "no")
    a, b, c = _register(work, last)
    lines: list[str] = [
        f"{work.name}  metre {work.metre[0]}/{work.metre[1]}  bars {work.last_bar}  "
        f"subject {work.subject if work.subject is not None else '-'} whole notes  "
        f"entries {len(work.seated)} (upper {sum(1 for s in work.seated if s.voice == 'upper')}, "
        f"lower {sum(1 for s in work.seated if s.voice == 'lower')})"
        + ("" if work.median_agrees else "  MEDIAN ORDERS THE VOICES THE OTHER WAY"),
        f"  opening  {_name(opening)} bar {opening.bar}",
        f"  last     {_name(last)} bar {last.bar} station {_station(work, last)} in_pile {in_pile}",
        f"           vs own opening {a:+d}  vs own median {b:+d}  vs own p90 {c:+d}  "
        f"rank in voice {_rank(work, last)}  highest {'yes' if _is_highest(work, last) else 'no'}",
        "  entries  " + "  ".join(f"b{s.bar}:{s.voice[0]}{s.pitch}" for s in work.seated)]
    if not pile:
        lines.append("  last pile: none" if work.subject is not None
                     else "  last pile: n/a (no subject length)")
        return lines
    lines.append(f"  last pile  station {_station(work, pile[0])}  bars {pile[0].bar}-{pile[-1].bar}"
                 f"  size {len(pile)}")
    for seated in pile:
        lines.append(f"    {_name(seated):<22} {_delay(work, pile[0], seated):<28} "
                     f"rank in voice {_rank(work, seated):<10} "
                     f"highest {'yes' if _is_highest(work, seated) else 'no'}")
    for lead, follow, semis, cross, overlaps in _pairs(work, pile):
        lines.append(f"    pair {lead.voice[0]}{lead.pitch}->{follow.voice[0]}{follow.pitch}: "
                     f"follower-minus-leader {semis:+d} ({_interval_class(semis)})  "
                     f"{'cross-voice' if cross else 'SAME voice'}  "
                     f"{'overlap' if overlaps else 'abut'}")
    return lines


def _spread(values: list[int]) -> str:
    """Every value sorted, its p10/p50/p90, and how many sit below / at / above zero."""
    return (f"n={len(values)}  p10/p50/p90 {per_work_spread(values)}  "
            f"below {sum(1 for v in values if v < 0)} / zero {sum(1 for v in values if v == 0)} / "
            f"above {sum(1 for v in values if v > 0)}  all {sorted(values)}")


def _pair_census(pairs: list[tuple[Seated, Seated, int, bool, bool]]) -> str:
    """Below / above / unison, and the interval classes, over a set of pairs."""
    classes: Counter = Counter(_interval_class(semis) for _a, _b, semis, _c, _o in pairs)
    return (f"n={len(pairs)}  follower BELOW {sum(1 for p in pairs if p[2] < 0)} / "
            f"ABOVE {sum(1 for p in pairs if p[2] > 0)} / unison {sum(1 for p in pairs if p[2] == 0)}"
            f"  classes {{{', '.join(f'{k}: {classes.get(k, 0)}' for k in _CLASSES)}}}"
            f"  signed {sorted(p[2] for p in pairs)}")


def _report_pooled(works: list[Work]) -> list[str]:
    """The slice pooled."""
    lasts = [(w, w.seated[-1]) for w in works]
    registers = [_register(w, s) for w, s in lasts]
    with_subject = [w for w in works if w.subject is not None]
    return_piles = [(w, p) for w in with_subject for p in _all_piles(w)
                    if _station(w, p[0]) == "return"]
    pairs = [pair for w, p in return_piles for pair in _pairs(w, p)]
    stretto = [pair for pair in pairs if pair[3] and pair[4]]
    last_piles = [(w, _last_pile(w)) for w in with_subject]
    counted: Counter = Counter(_station(w, p[0]) for w, p in last_piles if p)
    last_pile_stations: dict[str, int] = {k: counted.get(k, 0) for k in JOURNEY_STATIONS}
    pile_pairs = [pair for w, p in last_piles if p for pair in _pairs(w, p)]
    return [
        "POOLED",
        f"  works measured {len(works)}; with a subject length (pile-readable) {len(with_subject)}",
        f"  final entry voice: upper {sum(1 for _w, s in lasts if s.voice == 'upper')} / "
        f"lower {sum(1 for _w, s in lasts if s.voice == 'lower')}",
        f"  final entry station: {dict(Counter(_station(w, s) for w, s in lasts))}",
        f"  final entry in a pile: {sum(1 for w, p in last_piles if p and p[-1] is w.seated[-1])}"
        f" of {len(with_subject)}",
        f"  final entry is its voice's highest-starting entry: "
        f"{sum(1 for w, s in lasts if _is_highest(w, s))} of {len(lasts)}",
        f"  (4a) last entry vs own voice's opening entry: {_spread([r[0] for r in registers])}",
        f"  (4b) last entry vs own voice's median pitch:  {_spread([r[1] for r in registers])}",
        f"  (4c) last entry vs own voice's p90 pitch:     {_spread([r[2] for r in registers])}",
        f"  last pile station (works with any pile): "
        f"{last_pile_stations}  none "
        f"{sum(1 for _w, p in last_piles if not p)}",
        f"  last-pile pairs, every station: {_pair_census(pile_pairs)}",
        f"  works with a pile in `return`: {len({w.name for w, _p in return_piles})} of "
        f"{len(with_subject)} ({sorted({w.name for w, _p in return_piles}, key=work_sort_key)})",
        f"  return-pile pairs, all:                     {_pair_census(pairs)}",
        f"  return-pile pairs, cross-voice AND overlap: {_pair_census(stretto)}",
        f"  last-pile entries that are their voice's highest-starting entry: "
        f"{sum(1 for w, p in last_piles for s in p if _is_highest(w, s))} of "
        f"{sum(len(p) for _w, p in last_piles)}",
        f"  voices ordered the same by median as by mean: "
        f"{sum(1 for w in works if w.median_agrees)} of {len(works)}"]


def probe(conn: sqlite3.Connection, *, db: str, slice_name: str, population: str) -> list[str]:
    """One slice's full report."""
    by_work = works_to_movements(slice_movements(conn=conn, db=db, slice_name=slice_name))
    spans = subject_lengths(slice_name=slice_name)
    works: list[Work] = []
    refused: list[tuple[str, str]] = []
    for name in sorted(by_work, key=work_sort_key):
        got = _work(conn, work=name, movement=by_work[name],
                    subject=spans[name][0] if name in spans else None,
                    exact_only=population == "exact")
        if isinstance(got, str):
            refused.append((name, got))
            continue
        works.append(got)
    assert works, f"slice {slice_name!r}: no two-voice movement with an entry"
    no_subject = [w.name for w in works if w.subject is None]
    lines: list[str] = [
        f"=== {slice_name} ({population} population): {len(by_work)} works in slice, "
        f"{len(works)} measured, "
        f"refused {refused or 'none'}; no subject length (piles unreadable, register kept) "
        f"{no_subject or 'none'}", ""]
    for work in works:
        lines += _report_work(work) + [""]
    return lines + _report_pooled(works) + [""]


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name."""
    db: str = required_flag(argv, "--db", usage=_USAGE)
    population: str = optional_flag(argv, "--population", default=_POPULATIONS[0], usage=_USAGE)
    assert population in _POPULATIONS, f"--population must be one of {_POPULATIONS}; {_USAGE}"
    flags: set[int] = {i for i, a in enumerate(argv) if a in ("--db", "--population")}
    slices: list[str] = [a for i, a in enumerate(argv) if i not in flags and i - 1 not in flags]
    assert slices, f"name at least one slice; usage: {_USAGE}"
    assert Path(db).is_file(), f"corpus DB not found: {db}; usage: {_USAGE}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, db)
    for slice_name in slices:
        print("\n".join(probe(conn, db=db, slice_name=slice_name, population=population)))
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
