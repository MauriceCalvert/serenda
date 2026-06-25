"""Performance-render audition driver (perf-render P2 evaluation).

Composes the wind sinfonia and a keyboard invention through several render
targets and prints a per-voice dynamic-CC analysis, so Bob can judge the
sustained render's aliveness (bloom/taper, balance, wah-wah) and confirm the
keyboard is unchanged. This is the composition pipeline run as evaluation, not a
test (CLAUDE.md Pipeline and Evaluation).

    python tools/perf_render_audition.py [--seed 42] [--key C]

Outputs one subdir per (genre, target) under output/perf_render/.
"""
import argparse
import logging
import sys
from dataclasses import dataclass
from pathlib import Path

import mido

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from common.constants import _ROOT  # noqa: E402
from driver import compose  # noqa: E402
from humanisation.target import RenderTarget, load_target  # noqa: E402

logger: logging.Logger = logging.getLogger(__name__)

OUTPUT_DIR: Path = _ROOT / "output" / "perf_render"


@dataclass(frozen=True)
class AuditionCase:
    genre: str
    target_name: str
    note: str


CASES: tuple[AuditionCase, ...] = (
    AuditionCase("sinfonia", "sine_baroque",
                 "winds, CC1 dynamic (for the eventual SINE render)"),
    AuditionCase("sinfonia", "gm_soundfont",
                 "winds, CC11 amplitude (the fluidsynth-audible bloom)"),
    AuditionCase("invention", "pianoteq_harpsichord",
                 "keyboard, velocity mode -- MUST be byte-identical (no CC)"),
    AuditionCase("invention", "gm_soundfont",
                 "keyboard material through the cc path (CC11)"),
)


def _brief(genre: str, key: str, seed: int) -> dict:
    return {"genre": genre, "affect": "Freude", "home_key": key,
            "tension_curve": "arch", "seed": seed}


def _abs_events(path: Path) -> dict[int, list[tuple[int, mido.Message]]]:
    """Per-channel absolute-tick message lists."""
    mid = mido.MidiFile(str(path))
    out: dict[int, list[tuple[int, mido.Message]]] = {}
    for track in mid.tracks:
        tick: int = 0
        for m in track:
            tick += m.time
            channel: object = getattr(m, "channel", None)
            if isinstance(channel, int):
                out.setdefault(channel, []).append((tick, m))
    return out


def _describe(path: Path, target: RenderTarget) -> list[str]:
    by_chan: dict[int, list[tuple[int, mido.Message]]] = _abs_events(path)
    lines: list[str] = []
    dyn_cc: int | None = target.dynamic_cc
    for ch in sorted(by_chan):
        msgs: list[tuple[int, mido.Message]] = by_chan[ch]
        notes: int = sum(1 for _t, m in msgs if m.type == "note_on")
        cc_values: list[int] = [
            m.value for _t, m in msgs
            if m.type == "control_change" and dyn_cc is not None
            and m.control == dyn_cc
        ]
        held = max(
            ((m.note, t) for t, m in msgs if m.type == "note_on"),
            default=None, key=lambda _x: 0,
        )
        if cc_values:
            distinct: int = len(set(cc_values))
            lines.append(
                f"    ch{ch}: {notes:3d} notes  CC{dyn_cc}: {len(cc_values):4d} "
                f"events, {distinct:3d} distinct, range {min(cc_values)}-"
                f"{max(cc_values)}"
            )
        else:
            lines.append(f"    ch{ch}: {notes:3d} notes  (no dynamic CC)")
    return lines


def _held_note_cc_shape(path: Path, target: RenderTarget) -> str:
    """For the longest note in the piece, report the CC trajectory shape
    (rises-then-falls = a bloom; monotone = a ramp; flat = dead)."""
    if target.dynamic_cc is None:
        return "    (velocity mode -- no within-note CC; shape carried by attack)"
    mid = mido.MidiFile(str(path))
    by_chan: dict[int, list[tuple[int, mido.Message]]] = _abs_events(path)
    # find the longest sounding note across channels
    best: tuple[int, int, int, int] | None = None   # (dur, ch, on_tick, off_tick)
    for ch, msgs in by_chan.items():
        open_on: dict[int, int] = {}
        for t, m in msgs:
            if m.type == "note_on" and m.velocity > 1:
                open_on[m.note] = t
            elif m.type in ("note_off",) or (m.type == "note_on" and m.velocity == 0):
                start: int | None = open_on.pop(m.note, None)
                if start is not None:
                    dur: int = t - start
                    if best is None or dur > best[0]:
                        best = (dur, ch, start, t)
    if best is None:
        return "    (no notes)"
    _dur, ch, on_tick, off_tick = best
    series: list[int] = [
        m.value for t, m in by_chan[ch]
        if m.type == "control_change" and m.control == target.dynamic_cc
        and on_tick <= t <= off_tick
    ]
    if len(series) < 2:
        return f"    longest note ch{ch}: CC stream {series} (flat/too short)"
    peak_idx: int = series.index(max(series))
    rises: bool = peak_idx > 0
    falls: bool = peak_idx < len(series) - 1 and series[-1] < max(series)
    shape: str = (
        "bloom (rises then falls)" if rises and falls
        else "ramp up" if rises else "ramp down" if falls else "flat"
    )
    return (f"    longest note ch{ch}: {len(series)} CC pts "
            f"{series[0]}..{max(series)}..{series[-1]}  => {shape}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Performance-render audition")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--key", type=str, default="C")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s")
    args.out.mkdir(parents=True, exist_ok=True)

    report: list[str] = []
    for case in CASES:
        target: RenderTarget = load_target(case.target_name)
        out_dir: Path = args.out / f"{case.genre}_{case.target_name}"
        result = compose(
            brief_dict=_brief(case.genre, args.key, args.seed),
            output_dir=out_dir,
            trace=False,
            target=target,
        )
        mid: Path | None = result.mid_path
        report.append(f"\n=== {case.genre} / {case.target_name} ===")
        report.append(f"    {case.note}")
        report.append(f"    -> {mid}")
        if mid is not None:
            report.extend(_describe(mid, target))
            report.append(_held_note_cc_shape(mid, target))
    print("\n".join(report))


if __name__ == "__main__":
    main()
