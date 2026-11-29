"""The closing WINDOW of a Bach final: where it is CUT, sounding lengths, and the final-chord hold.

Split from extract_bach_finals for M008. Pure functions over rows already read from the corpus
plus the movement's own bar grid; no I/O. See extract_bach_finals.py for how they compose into a
vocabulary entry, finding #0347 for why a note's SOUNDING length is not its inter-onset interval,
and #0425/#0525 for the cut.

**The window is cut ON THE BARLINE** (operator ruling 2026-09-21, #0425). It used to be cut back
from the last sounding note's END -- `start = max(onset + duration) - WINDOW_BARS * bar` -- which
is a barline only where the movement's music happens to stop on one. It usually does not: a rolled
final chord, a bass restrike after the arrival, or a doubtful final chord restored to `last onset +
one bar` all put that end mid-bar, and the whole stored gesture then sits at that phase. Measured on
the rebuilt `canonical.db` over the 1102 candidate final movements: **584 of them open off a
barline** -- at phases 1/2 (120), 3/4 (69), 2/3 (67), 1/4 (37), 7/8 (27), 1/3 (26) and finer -- and
596 windows move once the cut is the barline. A consumer stamps window
onset 0 on the downbeat of the close's first bar (`cadence_gesture_render._render_voice_line`), so
every one of those had Bach's downbeat sounding off ours -- Bob, on the #0346 checkpoint: "each note
a quaver late, the tonic arrives off the beat".

Anchoring on the moment the final chord ARRIVES was refused with the ruling: it is safer wherever
OUR barring is wrong, which is why it is worse -- it inherits a barring error silently instead of
exposing it.

**The barring is the corpus's own** (`analysis.io.canonical_grid`, L017): the one grid derived from
`tMovement.origin_tick` and the metre RELATION, and the only one that already treats a numerator-1
signature as an anacrusis marker rather than a metre (#0220). The anacrusis check the ruling folded
in is that grid's, measured rather than assumed: over the same 1102 movements the onset population
PEAKS exactly on the derived downbeat in 994, and of the 108 exceptions all but ten are ties within
10% of the downbeat's own count (a running texture weighting the half-bar equally). The single real
exception, BWV 1058/1, has its onsets off any bar grid and the dyadic gate already refuses it. No
movement shows the rotated-grid signature of an unmarked anacrusis, so the re-cut straightens
nothing the corpus already had right.

**One bar length must govern the whole window** (#0525). A movement that changes metre has no single
bar length, so where the change falls inside the last WINDOW_BARS bars the window is refused BY NAME
and counted out -- never averaged. The metre the entry stores is the window's own, read from the
metre relation, not the movement's head signature: BWV 212.4 and 212.6 close in 4/4 under a 3/4 head
signature, and storing the head is what made 212.4 the vocabulary's only 3-voice major close in 3/4.
"""

from dataclasses import dataclass
from fractions import Fraction

from analysis.io.canonical_grid import MovementGrid
from corpus.tools.canonical.quantise_rebar import segment_at

from bach_finals_features import FINALS_GRID, WINDOW_BARS
from common.currency import currency_class


@dataclass(frozen=True)
class ClosingWindow:
    """The last ``bars`` bars of a movement, in whole notes from its NOTATED origin.

    ``start`` is a barline and ``bar`` the one bar length governing every bar of the window, so
    ``end`` is the barline the movement's last bar closes on. The metre is carried beside them
    because it is the WINDOW's, which is the movement's head signature only where the metre never
    changes (#0525).
    """
    start: float
    bar: float
    bars: int
    num: int
    den: int

    @property
    def span(self) -> float:
        """The window's length in whole notes -- what a stamped gesture is normalised into."""
        return round(self.bars * self.bar, 6)

    @property
    def end(self) -> float:
        """The offset of the barline the window closes on."""
        return round(self.start + self.span, 6)


def closing_window(*, grid: MovementGrid, last_onset_tick: int) -> ClosingWindow | None:
    """The WINDOW_BARS bars ending with the bar the movement's last onset falls in, or None when
    the movement cannot supply them: fewer than WINDOW_BARS bars of music before that bar, or a
    metre change inside the window so that no single bar length governs it (#0525).
    """
    offset: Fraction = grid.offset(onset_tick=last_onset_tick)
    segment = segment_at(offset=offset, metre=grid.metre)
    bar: Fraction = Fraction(segment.num, segment.den)
    bars_in: int = int((offset - segment.at_whole) / bar)
    start: Fraction = segment.at_whole + (bars_in + 1 - WINDOW_BARS) * bar
    if start < 0 or segment_at(offset=start, metre=grid.metre) != segment:
        return None
    return ClosingWindow(start=float(start), bar=float(bar), bars=WINDOW_BARS,
                         num=segment.num, den=segment.den)


# The eighth-note compound metres whose closes serve one another (his ruling (a1), 2026-10-02): a 12/8 bar is two
# 6/8 bars, two 3/8 bars one 6/8 bar. 9/8 is outside (three beats).
COMPOUND_FAMILY: frozenset[tuple[int, int]] = frozenset({(3, 8), (6, 8), (12, 8)})


def rebarred_windows(*, grid: MovementGrid, native: ClosingWindow) -> list[ClosingWindow]:
    """The movement's close cut as WINDOW_BARS bars of each SIBLING compound metre (his ruling (a1)): ending on the
    barline the native window closes on, inside the one metre segment that governs it (a window reaching back past a
    metre change is not cut). The same musical length as a native close of the target metre -- the last 12/8 bar is
    a 2-bar 6/8 close -- never the native window re-labelled (which would double or halve it)."""
    if (native.num, native.den) not in COMPOUND_FAMILY:
        return []
    end: Fraction = Fraction(native.end).limit_denominator(FINALS_GRID)
    segment = segment_at(offset=end - Fraction(1, FINALS_GRID), metre=grid.metre)
    out: list[ClosingWindow] = []
    for num, den in sorted(COMPOUND_FAMILY - {(native.num, native.den)}):
        bar: Fraction = Fraction(num, den)
        start: Fraction = end - WINDOW_BARS * bar
        if start < segment.at_whole or segment_at(offset=start, metre=grid.metre) != segment:
            continue
        out.append(ClosingWindow(start=float(start), bar=float(bar), bars=WINDOW_BARS, num=num, den=den))
    return out


def sounding_rows(rows: list, window: ClosingWindow) -> list:
    """(actuator, offset, duration, midi), with the FINAL CHORD restored (#0347).

    ``vNoteStrict.Duration`` is the inter-onset interval and is NULL wherever ``durationDoubt`` is
    set -- 399068 of the 2007005 notes in Bach's final-cadence movements, 20%. Filtering those out
    (what this miner did) did not shorten them, it DELETED them: in BWV 528, BWV 1000 and BWV 543
    EVERY voice of the final chord carries a doubtful duration, so the closing window was built with
    the final sonority missing and the stored close landed on whatever sounded before it.

    A doubtful note is re-admitted only where its absence is that defect -- when it belongs to the
    FINAL CHORD, i.e. it is still sounding at the movement's last onset. Its gate answers only that
    yes/no question and is never stored as a length: a MIDI gate is a release time, not notation, and
    storing one puts an off-grid duration into the window that `is_dyadic` then rejects outright
    (measured: doing so cost 305 of the 537 gestures). The stored length is notational -- it runs to
    the movement's last BARLINE, which since #0425 is `window.end` rather than one bar from the last
    onset, and `_hold_final_chord` then normalises it to the window end, so every duration stays
    dyadic.

    Doubtful notes elsewhere in the movement stay excluded, exactly as before: their IOI is truncated
    rather than undefined, and rescuing them is a different question from this finding's.
    """
    # Over EVERY row: offsets are never NULL, and where the whole final chord is doubtful (BWV 528,
    # BWV 1000) a last onset taken from the reliable notes alone would point BEFORE that chord.
    last_onset: float = max((float(o) for _a, o, _d, _m, _ot, _rt, _p in rows), default=0.0)
    out: list = []
    for actuator, offset, duration, midi, onset_tick, release_tick, ppq in rows:
        if duration is not None:
            out.append((int(actuator), float(offset), float(duration), int(midi)))
            continue
        assert release_tick is not None and onset_tick is not None, (
            f"note on actuator {actuator} at offset {offset} has neither a Duration nor a "
            f"release_tick, so it cannot be placed at all -- the corpus build is wrong")
        sounds_at_close: bool = float(offset) + (release_tick - onset_tick) / (ppq * 4) >= last_onset
        if sounds_at_close:
            # It sounds THROUGH the close -- which is why it is re-admitted -- so it sounds until
            # the last barline. Length runs to the window's END, not one bar from its own onset:
            # a note sustaining in from earlier would otherwise stop before the final chord it is
            # being restored for, leaving a spurious short note mid-window.
            assert window.end > float(offset), (
                f"a note of the final chord starts at {offset}, at or after the window end "
                f"{window.end}: the window does not contain the movement's last bar, so the grid "
                f"and these offsets were read from different movements")
            out.append((int(actuator), float(offset), round(window.end - float(offset), 6),
                        int(midi)))
    return out


def body_currency(rows: list, window: ClosingWindow) -> str | None:
    """The `common.currency` class of a movement's BODY -- every sounding note that starts before
    the closing window, the music the final closes -- or None for a movement with nothing before its
    window. The running-final draw admits a final only for a piece running in this currency
    (`cadence.finals_surface`). The close's own motion is NOT stored: it is judged at the draw on the
    lines a piece actually stamps, which a whole-window measure cannot see."""
    body: list[float] = [d for _a, o, d, _m in rows if o < window.start]
    return currency_class(body) if body else None


def actuated_window(rows: list, window: ClosingWindow) -> list:
    """The window as (actuator, onset, duration, midi), each note clipped to the window's own span
    so the gesture is exactly those bars (onsets normalise into it).

    Both ends are clipped now, where only the start used to be: the end was `max(onset + duration)`,
    which made it whatever the music's last sound happened to be, and it is the movement's last
    BARLINE since #0425 -- so a note sustaining past that barline is cut at it.

    A voice sounding at the window's LAST attack is then held to the window end (#0347): a final
    cadence is held, and a MIDI gate that lifts early is a performance artefact, not the notation --
    BWV 913's final chord gates at a sixteenth. Only a voice present at that last attack is held, so
    one that dropped out earlier still rests through the close (which the >=3-voice draw relies on).
    """
    start: float = window.start
    end: float = window.end
    clipped: list = []
    for actuator, o, d, m in rows:
        if o + d > start and o < end:
            onset: float = max(o, start)
            clipped.append((actuator, round(onset - start, 6), round(min(o + d, end) - onset, 6), m))
    return _hold_final_chord(clipped, span=window.span)


def _hold_final_chord(clipped: list, *, span: float) -> list:
    """Extend to ``span`` every voice's last note that is still sounding at the window's last attack. A window in
    which nothing sounds (a re-barred cut that falls inside a held or doubtful-length close) yields none."""
    if not clipped:
        return clipped
    last_attack: float = max(o for _a, o, _d, _m in clipped)
    last_of: dict = {}
    for i, (actuator, o, _d, _m) in enumerate(clipped):
        if actuator not in last_of or o > clipped[last_of[actuator]][1]:
            last_of[actuator] = i
    held: list = list(clipped)
    for i in last_of.values():
        actuator, o, d, m = held[i]
        if o + d > last_attack:            # sounding at the final attack -> it is in the last chord
            held[i] = (actuator, o, round(span - o, 6), m)
    return held
