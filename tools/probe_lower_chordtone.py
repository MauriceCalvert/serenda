# lawcheck: M008 an analysis/reporting CLI -- it reads BOTH populations (Bach's two-voice
# preludes and our composed slots) through ONE classifier on purpose; splitting it at a
# statement count would put the two halves' classifiers in two files and the comparison
# this probe exists to make would stop being like-for-like
"""Is the LOWER voice a chord tone of the harmony in force? Bach's two-voice preludes against ours (#0404).

    PYTHONPATH=. .venv/Scripts/python.exe tools/probe_lower_chordtone.py --bach [--db <path>]
    PYTHONPATH=. .venv/Scripts/python.exe tools/probe_lower_chordtone.py <genre> <key> <seed>...

#0404's 2026-09-22 triage moved the root out of the quality draw and out of the cell draw and
onto the SECOND voice: on the `prelude` (`contract: swap_dialogue`) the peer counter-line is
under no chord-membership obligation at all except one root pin per bar, because
`spun_peer._band_candidates` scores every candidate by `_consonance_rank(fig_midi - m)` -- the
interval against the FIGURE, never against `slot.chord_pcs`. Nobody had measured what that costs.
This is that measurement, on both sides with one classifier.

THREE RATES, per voice:

  POOLED        every note of the voice, against the harmony its ONSET falls in;
  AT ONSET      the voice's note SOUNDING at the harmony's first instant -- does it state a
                tone of the chord that is starting;
  ROOT AT ONSET the same note, is it the chord's ROOT (the functional bass question).

A harmony whose first instant the voice does not sound at all is OPEN and is counted apart,
never folded into a denominator (the `beat_verticals` convention) -- a resting voice is neither
a chord tone nor a wrong one. Where the voice sounds more than one note there (an actuator with
a double stop) the LOWEST is taken: the root question is a question about the bass.

POPULATION. Bach: the `preludes` slice's TWO-ACTUATOR movements, which is the two-voice keyboard
writing `swap_dialogue` is modelled on; a thicker texture has no "the lower voice". The lower
actuator is the one with the lower MEAN MIDI (`movement_voices.mean_midi`'s convention -- the
actuator ordinal is MIDI ORDER and says nothing about register). Ours: voice 1, which L004 fixes
as the lower whichever line leads.

THE CONTRACTS ARE NOT POOLED. The HELD second voice is chord-constrained by construction
(`spun_support._ranked_support_positions` iterates `_SUPPORT_OFFSETS = (0, 2, 4)`, the slot
root's own triad) and `fixed_leaping_bass` reuses it, so those voices cannot commit this fault
and a pooled number would average a voice that cannot fail with one that can. Compose the
`prelude` and read the `swap_dialogue` number alone.

THE BIAS, STATED BEFORE THE NUMBER. Bach's harmony is INFERRED from his notes, the bass
included (`tHarmony`); ours is PLANNED before a note exists. Bach's rate is therefore an upper
bound on what an imposed grid could score, and the two are not a clean like-for-like. The
control is the OTHER voice, printed beside it on both sides: our figure is forced onto chord
tones at every strong beat by `realize_contract.assert_run_realizes`, so if Bach's upper and our
figure agree the instrument's bias is small and a lower-voice gap is the voice's, not the
instrument's.

The BLAS caps are the runbook's (section 0): uncapped, the worker pool emits garbage pieces.
"""
import sqlite3
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.io.mined_slice import slice_movements
from analysis.io.movement_voices import metre_or_refusal
from common import voice_layout
from common.domain import FigurationSpec
from corpus.tools.canonical.decorate_read import DecoNote, read_movement
from corpus.tools.canonical.interpret_chords import chord_pcs
from driver import compose
from register.span_frame import span_roles
from theory.metre import bar_length

_DEFAULT_DB: str = "corpus/canonical.db"
_SLICE: str = "preludes"
# L004 fixes voice 0 above voice 1 whichever line leads (register.span_frame), so the LOWER
# voice is an index on our side, not a register measurement.
_LOWER_VOICE: int = 1
_UPPER_VOICE: int = 0
# The two-voice keyboard texture `swap_dialogue` models. A thicker movement has no lower VOICE.
_ACTUATORS: int = 2
# Offsets are floats rounded to 6 dp upstream, so a span edge needs a tolerance.
_EPS: float = 1e-9
_RATES: tuple[str, ...] = ("pooled", "onset_chord", "onset_root")
# The at-onset population split by whether the voice STRUCK the note at the chord change or held
# one across it: a ranking term can only ever reach the struck half.
_SPLITS: tuple[str, ...] = ("onset_open", "onset_attacked", "attacked_chord", "held_chord")
_SPAN_QUERY: str = (
    "SELECT onset, span, root_pc, quality FROM tHarmony WHERE movement = ? ORDER BY onset")

# (onset, duration, midi) in whole notes -- one voice's sounding events, ascending by onset.
Event = tuple[float, float, int]
# (start, end, root_pc, chord pitch classes) -- one harmony, from either corpus.
Span = tuple[float, float, int, frozenset[int]]


def _sounding_lowest(*, events: list[Event], onsets: list[float], reach: float,
                     t: float) -> "tuple[int, bool] | None":
    """The LOWEST midi this voice sounds at instant `t` and whether it was ATTACKED there, or
    None where the voice is silent at `t`.

    The attack flag is what tells a RANKING fault from a COVERAGE one: a voice that struck a
    wrong note at the chord change chose it, and a ranking term can reach it; a voice holding a
    note across the change never had a choice to make there, and no ranking term can.

    `reach` is the voice's longest note, which bounds the backward scan: no event starting
    earlier than `t - reach` can still be sounding, so the scan is O(notes in reach) rather
    than O(notes) and the answer is unchanged.
    """
    index: int = bisect_right(onsets, t + _EPS)
    live: list[tuple[int, bool]] = []
    for onset, duration, midi in reversed(events[:index]):
        if onset < t - reach - _EPS:
            break
        if onset <= t + _EPS < onset + duration - _EPS:
            live.append((midi, abs(onset - t) <= _EPS))
    return min(live) if live else None


def tallies(*, events: list[Event], spans: list[Span]) -> dict[str, Counter]:
    """One voice's three rates against one harmony reading, plus the OPEN count.

    `pooled` is keyed on the note; the two `onset` rates are keyed on the HARMONY, so their
    denominator is the number of chords whose first instant this voice sounded at.
    """
    assert events, "a voice with no notes has no chord-tone rate"
    out: dict[str, Counter] = {name: Counter() for name in _RATES + _SPLITS}
    starts: list[float] = [start for start, _e, _r, _p in spans]
    onsets: list[float] = [onset for onset, _d, _m in events]
    reach: float = max(duration for _o, duration, _m in events)
    for onset, _duration, midi in events:
        index: int = bisect_right(starts, onset + _EPS) - 1
        if index < 0 or onset >= spans[index][1] - _EPS:
            continue
        out["pooled"][midi % 12 in spans[index][3]] += 1  # lawcheck: L028 midi -> pitch class
    for start, _end, root_pc, pcs in spans:
        sounding: "tuple[int, bool] | None" = _sounding_lowest(
            events=events, onsets=onsets, reach=reach, t=start)
        out["onset_open"][sounding is None] += 1
        if sounding is None:
            continue
        bass, attacked = sounding
        is_chord: bool = bass % 12 in pcs               # lawcheck: L028 midi -> pitch class
        out["onset_chord"][is_chord] += 1
        out["onset_root"][bass % 12 == root_pc] += 1    # lawcheck: L028 midi -> pitch class
        out["onset_attacked"][attacked] += 1
        out["attacked_chord" if attacked else "held_chord"][is_chord] += 1
    return out


def bar_spans(*, spans: list[Span], metre: tuple[int, int], end: float) -> list[Span]:
    """`spans` COARSENED to one chord per bar -- the granularity our own grid has.

    THE CONTROL THIS PROBE NEEDS. `tHarmony` names a chord per identifier window (two to four
    per bar in the preludes), so Bach's notes are tested against a harmony that TRACKS them,
    while a device-schedule grid names one chord per bar (`body_max_root_run: 1`) and ours are
    tested against a chord held over the whole bar. Passing tones that are inside a chord at the
    fine grain are outside it at the coarse one, so the two absolute rates are NOT comparable
    until one side is brought to the other's grain.

    The bar's chord is the row COVERING the bar's start instant -- the repository's own bar-root
    convention (`constants_harmonic_grammar`, the WTC prelude slice's definition), extended over
    the whole bar. A bar whose start falls in a withheld gap has no named root and is DROPPED,
    never bridged, which is that convention's rule too.
    """
    bar: Fraction = bar_length(metre=metre)
    starts: list[float] = [start for start, _e, _r, _p in spans]
    out: list[Span] = []
    t: Fraction = Fraction(0)
    while float(t) < end:
        index: int = bisect_right(starts, float(t) + _EPS) - 1
        if index >= 0 and float(t) < spans[index][1] - _EPS:
            out.append((float(t), float(t + bar), spans[index][2], spans[index][3]))
        t += bar
    return out


def granularity(*, spans: list[Span], label: str) -> str:
    """How fine the harmony being tested against is -- the line that makes two rates comparable."""
    assert spans, f"{label}: no spans to measure"
    mean: float = sum(end - start for start, end, _r, _p in spans) / len(spans)
    return f"  {label}: {len(spans)} chords, mean length {mean:.3f} whole notes"


def _add(into: dict[str, Counter], more: dict[str, Counter]) -> None:
    """Pool one movement's counters into the running totals."""
    for name, counter in more.items():
        into.setdefault(name, Counter()).update(counter)


def bach_streams(notes: list[DecoNote]) -> "dict[str, list[Event]] | None":
    """`{'lower': [...], 'upper': [...]}` for a two-actuator movement, or None for any other.

    Split by MEAN MIDI, which is `movement_voices.mean_midi`'s convention. That helper is not
    called here because it reads the `canonical_reader` axis, where offsets are derived from
    `onset_tick`; these events must stay on the `vNoteDeco` axis `tHarmony` is stated in, and
    the register decision has to be taken on the same notes the chord-tone test reads.
    """
    streams: dict[int, list[Event]] = {}
    for note in notes:
        streams.setdefault(note.actuator, []).append((note.offset, note.duration, note.midi))
    if len(streams) != _ACTUATORS:
        return None
    labels: list[int] = sorted(
        streams, key=lambda a: sum(m for _o, _d, m in streams[a]) / len(streams[a]))
    return {"lower": sorted(streams[labels[0]]), "upper": sorted(streams[labels[1]])}


def bach_tallies(*, db: Path, per_bar: bool = False
                 ) -> tuple[dict[str, dict[str, Counter]], int, list[Span]]:
    """The slice's two-actuator movements, pooled per voice, with the spans measured against.

    `per_bar` coarsens each movement's harmony to one chord per bar (`bar_spans`) -- the control
    reading. A movement whose metre the corpus refuses has no single bar length, so it is counted
    out of the coarse population by name rather than averaged in two units at once.
    """
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    works = slice_movements(conn=conn, db=str(db), slice_name=_SLICE)
    out: dict[str, dict[str, Counter]] = {"lower": {}, "upper": {}}
    measured: int = 0
    seen: list[Span] = []
    for movement in sorted(works):
        streams = bach_streams(read_movement(conn, movement, policy="flagged"))
        metre = metre_or_refusal(conn, movement)
        if streams is None or (per_bar and isinstance(metre, str)):
            continue
        spans: list[Span] = [
            (float(onset), float(onset) + float(span), int(root_pc),
             chord_pcs(int(root_pc), str(quality)))
            for onset, span, root_pc, quality
            in conn.execute(_SPAN_QUERY, (movement,)).fetchall() if float(span) > 0.0]
        if per_bar and spans:
            end: float = max(onset + duration for events in streams.values()
                             for onset, duration, _m in events)
            spans = bar_spans(spans=spans, metre=metre, end=end)
        if not spans:
            continue
        measured += 1
        seen += spans
        for name in ("lower", "upper"):
            _add(out[name], tallies(events=streams[name], spans=spans))
    conn.close()
    assert measured, f"{db}: slice {_SLICE!r} yielded no two-actuator movement"
    return out, measured, seen


def _figure_voice_by_bar(*, figurations: list[FigurationSpec], scoring: object) -> dict[int, int]:
    """1-based bar -> the voice index carrying the running FIGURE there.

    Read from the plan's own authority (`span_frame.span_roles` over the seated layout), never
    inferred from the rendered notes: on `swap_dialogue` the figure hands between the voices, so
    which voice is the PEER is a per-span fact and not a voice index.
    """
    layout = voice_layout.from_scoring(scoring=scoring)
    out: dict[int, int] = {}
    for spec in figurations:
        fig_voice: int = span_roles(spec=spec, layout=layout).fig_voice
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            out[bar] = fig_voice
    return out


def ours_streams(result: object) -> dict[str, list[Event]]:
    """Our piece's voices, by INDEX (`lower`/`upper`, L004) and by ROLE (`peer`/`figure`).

    The role split is the causal one -- a bar's peer is whichever voice the figure is not -- and
    it is taken from `plan.figurations`. A bar no figuration span covers (a close, a cadence)
    has no figure voice and its notes enter the index split only, so the role denominators are
    over spun bars alone.
    """
    bar_length: Fraction = result.plan.bar_length
    fig_by_bar: dict[int, int] = _figure_voice_by_bar(
        figurations=result.plan.figurations, scoring=result.scoring)
    out: dict[str, list[Event]] = {
        "lower": [], "upper": [], "peer": [], "figure": [], "peer.pin": [], "peer.free": []}
    for note in sorted(result.notes, key=lambda n: (n.onset, n.pitch)):
        event: Event = (float(note.onset), float(note.duration), note.pitch)
        out["lower" if note.voice == _LOWER_VOICE else "upper"].append(event)
        bar: int = int(note.onset // bar_length) + 1   # 1-based; bar 1 opens at onset 0
        if bar not in fig_by_bar:
            continue
        if fig_by_bar[bar] == note.voice:
            out["figure"].append(event)
            continue
        out["peer"].append(event)
        # `root_pin.stamp_root_pins` pins the seated layout's register BASS, which L004 fixes at
        # voice 1 for the whole piece; `window_root_pin` returns None for any other voice. So on a
        # BASS-LED span the peer is voice 0 and no root pin can reach it -- and a whole-bar window
        # carries no `change_pcs` either, which leaves its downbeat with no chord term at all.
        out["peer.pin" if note.voice == _LOWER_VOICE else "peer.free"].append(event)
    return out


def ours_tallies(*, genre: str, home_key: str, seed: int
                 ) -> tuple[dict[str, dict[str, Counter]], int, list[Span]]:
    """One composed piece's four voice readings, its bar count and the slots measured against."""
    brief: dict = {"genre": genre, "home_key": home_key, "seed": seed}
    result = compose(brief, output_dir=None, trace=False, humanise_profile=None)
    spans: list[Span] = [(float(s.start), float(s.end), s.root_pc, s.chord_pcs)
                         for s in result.plan.harmonic_grid.slots]
    streams = ours_streams(result)
    out: dict[str, dict[str, Counter]] = {
        name: tallies(events=events, spans=spans)
        for name, events in streams.items() if events}
    # The peer's onsets split by WHICH branch of `_ranked_peer_positions` ranked them: a window
    # that starts its bar takes the `states_root` branch (or, unpinned, the bare strong-beat key
    # with no chord term); one that starts inside the bar takes `change_rank`, which prefers a
    # tone of the new chord (`spun_dialogue._make_moving_peer`).
    bar: float = float(result.plan.bar_length)
    for name, at_bar in (("peer@bar", True), ("peer@mid", False)):
        subset: list[Span] = [s for s in spans
                              if (abs(s[0] / bar - round(s[0] / bar)) <= _EPS) == at_bar]
        if subset and streams["peer"]:
            out[name] = tallies(events=streams["peer"], spans=subset)
    return out, result.plan.total_bars, spans


def rate(counter: Counter) -> str:
    """`n_true/n` plus its share, or a dash where the cell is empty."""
    total: int = sum(counter.values())
    if total == 0:
        return "         --"
    return f"{counter[True]:6}/{total:<6} {counter[True] / total:.3f}"


def report(*, label: str, reading: dict[str, Counter]) -> list[str]:
    """One voice's three rates and the at-onset split, every statistic stated n/n beside its
    share. The second line is the one that says whether a ranking term could reach the fault."""
    return [f"  {label:9} pooled {rate(reading['pooled'])}   "
            f"at onset {rate(reading['onset_chord'])}   "
            f"ROOT at onset {rate(reading['onset_root'])}   "
            f"open {reading['onset_open'][True]}",
            f"  {'':9}   of those, STRUCK at the change {rate(reading['onset_attacked'])}"
            f"  -- struck and a chord tone {rate(reading['attacked_chord'])}"
            f"  -- held across and a chord tone {rate(reading['held_chord'])}"]


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    if "--bach" in argv:
        db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
        for per_bar in (False, True):
            grain: str = "ONE CHORD PER BAR (our grid's grain)" if per_bar else "tHarmony, as named"
            readings, measured, spans = bach_tallies(db=db, per_bar=per_bar)
            print(f"Bach {_SLICE} -- {grain}: {measured} two-actuator movements of "
                  f"{_ACTUATORS} actuators exactly")
            print(granularity(spans=spans, label="harmony"))
            for name in ("lower", "upper"):
                for line in report(label=name, reading=readings[name]):
                    print(line)
        return 0
    assert len(argv) >= 3, (
        f"needs --bach, or <genre> <home-key> <seed> [<seed> ...], got {argv} -- e.g. "
        f"`probe_lower_chordtone.py prelude C 1 2 3`")
    genre, home_key = argv[0], argv[1]
    for seed in argv[2:]:
        readings, bars, spans = ours_tallies(genre=genre, home_key=home_key, seed=int(seed))
        print(f"{genre} {home_key}/{seed}: {bars} bars")
        print(granularity(spans=spans, label="harmony"))
        for name in ("lower", "upper", "peer", "figure",
                     "peer.pin", "peer.free", "peer@bar", "peer@mid"):
            if name in readings:
                for line in report(label=name, reading=readings[name]):
                    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
