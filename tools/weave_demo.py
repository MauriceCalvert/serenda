# lawcheck: M008 analysis tool
"""weave_demo -- an AUDIBLE probe of the chop-and-weave, grounded in the mined grammar.

The raw triple-invertible complex `{S, CS1, CS2}` sounds like a BLOCK (three continuous
co-equal lines, fixed roles, no rest). This tool applies the mined weave grammar
(`data/mined/sinfonias/weave_grammar.yaml`, report `nvoice_weave_grammar.md`) as a
COUNTERPOINT-SAFE weave, so the operator can hear the mechanism and steer it:

  * ROLE ROTATION (grammar 2.3: lead switches ~every 1-2 bars) -- the subject S MIGRATES
    through the three registers by rotating which certified clean ordering seats the stack
    (`theory.stack_seat.seat_triple`); every ordering used is `check_piece`-clean, so the
    verticals stay inside the certified set (invertible complex -> any clean ordering is clean).
  * FRAGMENTATION (grammar 1.1/1.2: cells ~a bar, then a breath; ~10% rest; support rotates,
    inner/slow voice holds most) -- deterministic whole-bar and cell-boundary rests drop a
    voice for a span (a SUBSET of a clean vertical is clean), never adding a pitch.
  * DOVETAIL (grammar 2.1) -- carried by the lines' own native rhythms (S busy, CS2 slow), so
    at the 16th grid the co-sounding voices rarely attack together.

DIAGNOSTIC, NOT AN AUDITION (nvoice_weave_grammar.md sec 3.2, D015/L030 -- rendering is not
auditioning). This tool's own schedule (S migrating every 2 bars + cell-fragmentation) FAULTS on
`check_piece` -- the diagnostic that first exposed the periodicity/seam behaviour. The corrected
arrange-only approach (S migrating every 1 bar through N certified orderings + resting the note that
masks each seam resolution) DOES pass `check_piece` up to ~(N*3-1) bars (8 with 3 orderings, 12 with
a stretto exposition). BUT two blind Bob reads judged those clean renders INERT -- an ostinato loop
with no direction, no development, no cadence, the lead flickering every bar. So the checker is a
FLOOR, not the goal: rearrangement supplies register separation and nothing else. A perceptually-fit
weave needs the REALIZER (dep-b) -- genuine material variation (harmonic journey, answer/inversion/
stretto/cell-redistribution) giving each line somewhere to GO (sec 2), and rests that let the texture
fall silent. Determinism holds (no RNG through the surface, CLAUDE.md); the weave is a pure function
of the bar index. `--block` renders the un-woven reference for A/B.

Usage:
  .venv\\Scripts\\python.exe tools\\weave_demo.py <triple.yaml> [--out DIR] [--bars N] [--block]
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import mido
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))  # noqa: E402

from checker.piece_checker import check_piece  # noqa: E402
from common.constants import FULL_MIDI_RANGE, PITCH_CLASS_NAMES  # noqa: E402
from common.domain import Note  # noqa: E402
from theory.stack_seat import seat_triple  # noqa: E402

_BAR = Fraction(1)                       # 4/4 -> 1 whole note per bar
_TICKS_PER_QUARTER = 480
_VOICE_VEL = {0: 74, 1: 64, 2: 58}       # treble / inner / bass render velocities
# The three certified-clean orderings that put the SUBJECT (line 0) in each register, top to
# bottom: S-top, S-middle, S-bottom. The two voice_crossing orderings are excluded (probe).
S_TOP, S_MID, S_BOT = (0, 1, 2), (1, 0, 2), (2, 1, 0)
_MIGRATION = (S_TOP, S_MID, S_BOT)       # S migrates every 2 bars through the registers
_LEAD_TENURE = 2                         # bars the lead holds a register (grammar 2.3: ~50%/bar)


@dataclass(frozen=True)
class Triple:
    lines: list[tuple[list[int], list[Fraction], list[int]]]   # [(deg,dur,pl)] for S, CS1, CS2
    key: str
    metre: tuple[int, int]


def load_triple(path: Path) -> Triple:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))

    def line(block: dict) -> tuple[list[int], list[Fraction], list[int]]:
        return ([int(d) for d in block["degrees"]],
                [Fraction(x) for x in block["durations"]],
                [int(p) for p in block["pitch_levels"]])
    lines = [line(raw["subject"]), line(raw["counter_subject"]), line(raw["counter_subject_2"])]
    metre = tuple(int(x) for x in raw["frame"]["metre"])
    return Triple(lines=lines, key=str(raw["home_key"]), metre=metre)


# --- the weave schedule (deterministic in the bar index) ----------------------

def _ordering(bar: int) -> tuple[int, int, int]:
    """Which clean ordering seats bar `bar` -- S migrates every _LEAD_TENURE bars."""
    tenure_index = bar // _LEAD_TENURE
    return _MIGRATION[tenure_index % len(_MIGRATION)]  # lawcheck: L028 tenure count -> table cycle index


def _s_position(order: tuple[int, int, int]) -> int:
    """The register position (0=top) that carries the subject (line 0) in this order."""
    return order.index(0)


def _sounding(bar: int, order: tuple[int, int, int], n_bars: int) -> dict[int, Fraction]:
    """Which register positions sound in `bar`, and for how long (a Fraction < 1 = a rest tail).

    Exposition (bars 0-1): a staggered fugal entry -- one then two voices. Body: all three,
    minus deterministic rests -- the support (the non-S, non-CS1 line) drops whole bars for
    interior tacet (grammar 2.2), and CS1 sheds its last beat for a breath (grammar 1.2). The
    LEAD (S) always sounds its full statement (grammar 2.3 tenure / 1.2 role stability)."""
    s_pos = _s_position(order)
    others = [p for p in (0, 1, 2) if p != s_pos]   # [cs1_pos, cs2_pos] top-to-bottom
    cs1_pos, cs2_pos = others[0], others[1]
    if bar == 0:
        return {s_pos: _BAR}                          # subject alone
    if bar == 1:
        return {s_pos: _BAR, cs1_pos: _BAR}           # subject + one countersubject
    out = {s_pos: _BAR, cs1_pos: _BAR, cs2_pos: _BAR}
    if (bar - 2) % 5 == 4 and bar < n_bars - 1:  # lawcheck: L028 body bar-index schedule (tacet every 5th)
        del out[cs2_pos]
    if bar % 3 == 2:  # lawcheck: L028 bar-index schedule (CS1 sheds its last beat every 3rd bar)
        out[cs1_pos] = Fraction(3, 4)
    return out


def _keep(note: Note, tail: Fraction) -> bool:
    """A note survives the bar's rest tail if it starts before the cutoff."""
    return note.onset < tail - Fraction(1, 1000)


# --- realisation --------------------------------------------------------------

def weave(triple: Triple, n_bars: int, *, block: bool) -> list[Note]:
    """The woven piece as absolute-onset Notes (voice = register position 0=top..2=bottom).

    `block=True` renders the un-woven reference: the home ordering, all three voices, every
    bar, no rest -- the texture the operator rejected, for A/B."""
    piece: list[Note] = []
    for bar in range(n_bars):
        order = _MIGRATION[0] if block else _ordering(bar)
        seated = seat_triple(lines=triple.lines, order=order, key=triple.key, metre=triple.metre)
        keep = {0: _BAR, 1: _BAR, 2: _BAR} if block else _sounding(bar, order, n_bars)
        base = _BAR * bar
        for n in seated:
            if n.voice in keep and _keep(n, keep[n.voice]):
                piece.append(Note(pitch=n.pitch, onset=base + n.onset, duration=n.duration,
                                  voice=n.voice, degree=n.degree))
    return piece


def faults_of(piece: list[Note], metre: tuple[int, int]) -> list:
    ranges = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
    return check_piece(notes=piece, metre=metre, voice_ranges=ranges)


# --- writers (mido, mirroring subject_writer_midi) ----------------------------

def _ticks(x: Fraction) -> int:
    return int(x * 4 * _TICKS_PER_QUARTER)   # whole note = 4 quarters


def write_mid(piece: list[Note], metre: tuple[int, int], key: str, path: Path,
              tempo_bpm: int = 84) -> None:
    mid = mido.MidiFile(type=1, ticks_per_beat=_TICKS_PER_QUARTER)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("set_tempo", tempo=60_000_000 // tempo_bpm, time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=metre[0], denominator=metre[1],
                                 time=0))
    mid.tracks.append(meta)
    for ch in sorted({n.voice for n in piece}):
        raw: list[tuple[int, int, mido.Message]] = []
        for n in piece:
            if n.voice != ch:
                continue
            raw.append((_ticks(n.onset), 1, mido.Message(
                "note_on", channel=ch, note=n.pitch, velocity=_VOICE_VEL[ch], time=0)))
            raw.append((_ticks(n.onset + n.duration), 0, mido.Message(
                "note_off", channel=ch, note=n.pitch, velocity=0, time=0)))
        raw.sort(key=lambda x: (x[0], x[1]))
        track = mido.MidiTrack()
        prev = 0
        for tick, _, msg in raw:
            track.append(msg.copy(time=tick - prev))
            prev = tick
        mid.tracks.append(track)
    path.parent.mkdir(parents=True, exist_ok=True)
    mid.save(str(path))


def write_note(piece: list[Note], path: Path) -> None:
    rows = sorted(piece, key=lambda n: (n.onset, -n.pitch))
    lines = ["offset,midi,duration,track,bar,beat,pitch"]
    for n in rows:
        bar = int(n.onset) + 1
        beat = float((n.onset % _BAR) * 4) + 1.0
        name = f"{PITCH_CLASS_NAMES[n.pitch % 12]}{n.pitch // 12 - 1}"
        lines.append(f"{float(n.onset):g},{n.pitch},{float(n.duration):g},{n.voice},"
                     f"{bar},{beat:.2f},{name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


# --- CLI ----------------------------------------------------------------------

def _opt(argv: list[str], flag: str, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv: list[str]) -> int:
    src = Path(argv[0])
    out = Path(_opt(argv, "--out", "out"))
    n_bars = int(_opt(argv, "--bars", "13"))
    triple = load_triple(src)
    stem = src.stem
    for block in ((False, True) if "--block" in argv else (False,)):
        piece = weave(triple, n_bars, block=block)
        faults = faults_of(piece, triple.metre)
        tag = "block" if block else "woven"
        name = f"{stem}_{tag}"
        write_mid(piece, triple.metre, triple.key, out / f"{name}.mid")
        write_note(piece, out / f"{name}.note")
        kinds = {}
        for f in faults:
            kinds[f.kind] = kinds.get(f.kind, 0) + 1
        print(f"{name}: {len(piece)} notes, {n_bars} bars -> {out / (name + '.mid')}  "
              f"faults={len(faults)} {kinds}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
