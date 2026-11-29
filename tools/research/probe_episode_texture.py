# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""Bach's episode TEXTURE: how often do his two voices split broken-chord against a line?

    .venv/Scripts/python.exe tools/research/probe_episode_texture.py --db <canonical.db> --slice inventions

#0496 axis 3, the corpus half. Our episode renderer realises a repetition by DIVISION OF
LABOUR -- one voice arpeggiates the grid chord while the other runs the subject
(`episode.render_certified_arpeggio`, corpus-grounded at #0314 on BWV 779 b12-14) -- and it
takes 52 of 58 repetitions in `invention C/1000`. Bach's side of that rate has never been
measured, and the finding recorded it as blocked on W6's diatonic matcher.

IT IS NOT BLOCKED, because it is a TEXTURE question and not a QUOTATION one. Nothing here
asks whether a voice quotes the subject, so nothing here needs a matcher that survives
diatonic transposition; `episode_material.py`'s semitone-exact caveat does not reach it. The
committed figure-family classifier already partitions one voice-bar's notes
(`analysis.device.figure_shapes.classify`: F.arpeggio / F.scale / V.neighbour / ...), and
this runs it over the bars the corpus's own `tTheme` episode rows cover, per voice.

THE TWO COORDINATE SYSTEMS ARE RECONCILED, NOT ASSUMED. The episode spans are whole-note
offsets read from the DB; the classifier's input is the decorated `.txt`, keyed by BAR. Both
derive a bar the same way -- `form_windows.bar_of` behind `rebar` for the `.txt`,
`int(offset // bar_length) + 1` for the spans -- and `reconcile` PROVES it per movement by
comparing every bar's per-voice note count between the two reads. A movement whose two reads
disagree ends the run by name; nothing is snapped, defaulted or skipped past.

A PARTIAL bar is excluded, and that is the unit decision. An episode opening on beat 4.5 does
not own the bar it opens in, and classifying the whole of that bar would attribute a subject
entry's notes to the episode. `whole_bars` keeps only the bars the span covers outright.

ARPEGGIO-LED means F.arpeggio claims more of the voice-bar's notes than any other family --
the classifier's own partition, read at its plurality rather than at a threshold this tool
would have to invent. A tie is counted and reported so its size can be judged.
"""
import math
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.device.decorated_read import DecoratedPiece, Tok
from analysis.device.discovery_io import load_decorated
from analysis.device.figure_shapes import classify
from analysis.form.beat_grid import as_fraction
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import bar_length

_USAGE: str = ("python tools/research/probe_episode_texture.py --db <canonical.db> "
               "--slice <name>")
# The population is the two-voice movement, as it is for every W6 measurement: the carrier
# this probe is the counterpart of only fires on a two-voice texture (`_arpeggio_mode`).
_VOICES: int = 2
_EPISODES: str = ("SELECT off_lo, off_hi FROM tTheme WHERE movement = ? AND role = 'episode' "
                  "ORDER BY off_lo")
_ARPEGGIO: str = "F.arpeggio"
# The decorated `.txt` labels voices HIGH->LOW; two voices are therefore S over A.
_DECO_LABELS_LOW_TO_HIGH: tuple[str, str] = ("A", "S")


def whole_bars(*, lo: Fraction, hi: Fraction, bar: Fraction) -> tuple[int, ...]:
    """The 1-based bars the span `[lo, hi)` covers WHOLLY -- the bars the episode owns."""
    assert bar > 0, f"bar length must be positive whole notes, got {bar}"
    first: int = math.ceil(lo / bar) + 1
    last: int = math.floor(hi / bar)
    return tuple(range(first, last + 1))


def read_voice(toks: tuple[Tok, ...]) -> tuple[frozenset[str], Counter]:
    """One voice-bar as `(the families tied at the top, notes claimed per family)`.

    NO TIE IS BROKEN HERE. The leader is the family claiming the most NOTES of the bar, and
    when two share that count the bar genuinely has two leaders; inventing a precedence to
    pick one would put a rule of this tool's own inside a number about Bach. The caller reads
    the tie as a BAND instead -- strict (arpeggio alone at the top) to loose (arpeggio among
    the top) -- and `classify` partitions every note, `unclaimed` included, so the counts are
    the whole bar."""
    counts: Counter = Counter({figure: sum(len(run) for run in runs)
                               for figure, runs in classify(toks).items()})
    assert counts, "a voice-bar with no notes has no leading figure"
    top: int = max(counts.values())
    return (frozenset(figure for figure, n in counts.items() if n == top), counts)


def bar_tally(lines: list[tuple[Tok, ...]]) -> Counter:
    """One episode bar's contribution: how the pair of voices splits, and its note census."""
    tally: Counter = Counter({"bars": 1})
    if len(lines) != _VOICES:
        tally["bars_one_voice_silent"] += 1
        return tally
    reads = [read_voice(toks) for toks in lines]
    sole: int = sum(1 for top, _counts in reads if top == frozenset({_ARPEGGIO}))
    among: int = sum(1 for top, _counts in reads if _ARPEGGIO in top)
    tally["two_voice_bars"] += 1
    tally["tie_bars"] += any(len(top) > 1 for top, _counts in reads)
    tally["division_strict"] += sole == 1 and among == 1
    tally["division_loose"] += among == 1
    tally["both_voices_arpeggio_led"] += among == 2
    tally["any_voice_arpeggio_led"] += among >= 1
    tally["any_voice_arpeggio_run"] += any(counts[_ARPEGGIO] for _top, counts in reads)
    for _top, counts in reads:
        tally.update(Counter({f"notes:{figure}": n for figure, n in counts.items()}))
    return tally


def span_tally(*, deco: DecoratedPiece, lo: Fraction, hi: Fraction, bar: Fraction) -> Counter:
    """One episode's tally over the bars it owns outright."""
    tally: Counter = Counter({"episodes": 1})
    for number in whole_bars(lo=lo, hi=hi, bar=bar):
        assert number in deco.bars, (
            f"episode bar {number} is absent from the decorated piece {deco.piece_id}, whose "
            f"bars run 1..{max(deco.bars)}. The span and the decoration disagree about how "
            f"long the movement is; re-decorate the slice rather than skipping the bar")
        tally.update(bar_tally([toks for toks in deco.bars[number].values() if toks]))
    return tally


def bar_counts(rows: list[tuple[Fraction, Fraction, int]], bar: Fraction) -> Counter:
    """`{bar -> notes}` for one voice, the bar derived as `form_windows.bar_of` derives it."""
    return Counter(int(offset // bar) + 1 for offset, _duration, _midi in rows)


def reconcile(*, deco: DecoratedPiece, voices: dict, bar: Fraction, work: str) -> None:
    """PROVE the DB offsets and the decorated `.txt` bars are one coordinate system.

    Every bar's per-voice note count, both ways. A disagreement ends the run naming the work,
    the bar and the two counts: the systems are reconciled here or the share is not believed."""
    order = sorted(voices, key=lambda label: mean_midi(voices[label]))
    for label, actuator in zip(_DECO_LABELS_LOW_TO_HIGH, order):
        counted = bar_counts(voices[actuator], bar)
        for number in sorted(set(counted) | set(deco.bars)):
            got: int = len(deco.bars.get(number, {}).get(label, ()))
            assert got == counted.get(number, 0), (
                f"{work} bar {number} voice {label}: the decorated .txt holds {got} notes "
                f"and the DB holds {counted.get(number, 0)} in "
                f"[{(number - 1) * bar}, {number * bar}). The episode spans are DB offsets "
                f"and the classifier reads the .txt by bar, so a share derived from both is "
                f"meaningless until they agree. Re-decorate the slice; adjust nothing here")


def whole_movement_tally(deco: DecoratedPiece) -> Counter:
    """The same tally over EVERY bar -- the control that makes the episode share readable.

    Without it an episode number has no scale: a classifier that leaves a third of Bach's
    notes `unclaimed` inside episodes may be doing the same everywhere, and then the episode
    figure carries no information about episodes at all. Keys are prefixed `all:`."""
    control: Counter = Counter()
    for number in sorted(deco.bars):
        control.update(bar_tally([toks for toks in deco.bars[number].values() if toks]))
    return Counter({f"all:{key}": n for key, n in control.items()})


def movement_tally(*, conn: sqlite3.Connection, movement: int, deco: DecoratedPiece,
                   bar: Fraction, work: str) -> Counter:
    """One movement's episode-texture tally, its two reads reconciled first."""
    reconcile(deco=deco, voices=voice_rows(conn, movement), bar=bar, work=work)
    tally: Counter = whole_movement_tally(deco)
    for lo, hi in conn.execute(_EPISODES, (movement,)):
        span: tuple[Fraction, Fraction] = (as_fraction(lo), as_fraction(hi))
        assert span[1] > span[0], f"{work}: episode span [{lo}, {hi}) runs backwards or is empty"
        tally.update(span_tally(deco=deco, lo=span[0], hi=span[1], bar=bar))
    return tally


def collect(*, db: Path, slice_name: str) -> tuple[Counter, list[str], dict[str, Counter]]:
    """`(pooled tally, skipped works, per-work tallies)` over the slice's two-voice movements."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    pooled: Counter = Counter()
    per_work: dict[str, Counter] = {}
    skipped: list[str] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        actuators: int = len(voice_rows(conn, movement))
        if isinstance(metre, str) or actuators != _VOICES:
            assert not isinstance(metre, str) or metre in METRE_REFUSALS, f"{work}: {metre}"
            skipped.append(f"{work} ({metre if isinstance(metre, str) else actuators} voices)")
            continue
        per_work[work] = movement_tally(conn=conn, movement=movement, work=work,
                                        deco=decorated[movement], bar=bar_length(metre=metre))
        pooled.update(per_work[work])
    conn.close()
    return (pooled, skipped, per_work)


def share(tally: Counter, key: str, *, of: str) -> str:
    """`n/n` then the share, the house form -- or a dash when the denominator is empty."""
    total: int = tally[of]
    if total == 0:
        return f"{tally[key]:5}/{total:<5}     --"
    return f"{tally[key]:5}/{total:<5}  {tally[key] / total:.3f}"


def report(*, pooled: Counter, skipped: list[str], per_work: dict[str, Counter],
           slice_name: str) -> list[str]:
    """Every statistic stated n/n beside its share, and the leading-family histogram."""
    lines: list[str] = [
        f"{slice_name}: {len(per_work)} two-voice movements, {pooled['episodes']} stated "
        f"episodes, {pooled['bars']} bars owned outright ({pooled['two_voice_bars']} with "
        f"both voices sounding).",
        f"  skipped: {', '.join(skipped) if skipped else 'none'}",
        f"  DIVISION OF LABOUR, strict (arpeggio alone atop ONE voice) "
        f"{share(pooled, 'division_strict', of='two_voice_bars')}",
        f"  DIVISION OF LABOUR, loose  (arpeggio among ONE voice's top)"
        f"{share(pooled, 'division_loose', of='two_voice_bars')}",
        f"  both voices arpeggio-led                                   "
        f"{share(pooled, 'both_voices_arpeggio_led', of='two_voice_bars')}",
        f"  ANY voice arpeggio-led                                     "
        f"{share(pooled, 'any_voice_arpeggio_led', of='two_voice_bars')}",
        f"  ANY voice holds an arpeggio RUN (upper bound)              "
        f"{share(pooled, 'any_voice_arpeggio_run', of='two_voice_bars')}",
        f"  bars with a TIED leader (why strict and loose differ)      "
        f"{share(pooled, 'tie_bars', of='two_voice_bars')}",
        f"  bars with one voice silent                                 "
        f"{share(pooled, 'bars_one_voice_silent', of='bars')}",
        "  CONTROL, the same statistics over EVERY bar of the same movements:",
        f"    division of labour, strict .. loose                       "
        f"{share(pooled, 'all:division_strict', of='all:two_voice_bars')} .. "
        f"{share(pooled, 'all:division_loose', of='all:two_voice_bars')}",
        f"    ANY voice arpeggio-led                                    "
        f"{share(pooled, 'all:any_voice_arpeggio_led', of='all:two_voice_bars')}",
        "  family by NOTES claimed over every episode voice-bar (no tie-break needed),",
        "  then the same family's share over every bar of the movement:"]
    notes: Counter = Counter({key[6:]: n for key, n in pooled.items()
                              if key.startswith("notes:")})
    control: Counter = Counter({key[10:]: n for key, n in pooled.items()
                                if key.startswith("all:notes:")})
    total, whole = sum(notes.values()), sum(control.values())
    lines += [f"    {figure:14s} {n:5} {n / total:.3f}     whole movement {control[figure]:5} "
              f"{control[figure] / whole:.3f}" for figure, n in notes.most_common()]
    lines += ["  per work (strict..loose division of labour / two-voice episode bars):"]
    lines += [f"    {work:10s} {share(tally, 'division_strict', of='two_voice_bars')}  .. "
              f"{share(tally, 'division_loose', of='two_voice_bars')}"
              for work, tally in sorted(per_work.items(), key=lambda kv: work_sort_key(kv[0]))]
    return lines


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name: str = required_flag(argv, "--slice", usage=_USAGE)
    pooled, skipped, per_work = collect(db=db, slice_name=slice_name)
    for line in report(pooled=pooled, skipped=skipped, per_work=per_work,
                       slice_name=slice_name):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
