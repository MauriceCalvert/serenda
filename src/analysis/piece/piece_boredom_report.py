"""Rendering the boredom dashboard to text (T0b).

A010 puts entry points under `tools/` and library code under `src/`; formatting a report is
library work, so it lives here and `boredom_cli` only parses argv and prints.

The one rule this module enforces in its own right: **a refusal is printed as UNCHECKED with
its reason, never as a blank or a zero.** A dashboard whose refusals look like healthy nulls
would defeat the point of S3.1 at the last step.
"""
from __future__ import annotations

from analysis.piece.piece_boredom import Profile, profile
from analysis.piece.piece_boredom_types import Unchecked
from analysis.piece.piece_dashboard import SCORED, Band, verdict
from analysis.piece.piece_mutants import BAR_LEN as MUTANT_BAR_LEN, MUTANTS
from analysis.piece.piece_profile import grid_unit


def profile_rows(rows: list, bar_len: float) -> "Profile | Unchecked":
    """Profile one piece, deriving its onset lattice from itself."""
    if len(rows) < 2:
        return Unchecked("profile", f"{len(rows)} note(s) -- no lattice to derive")
    return profile(rows, bar_len=bar_len, grid=grid_unit(rows))


def _fmt(value: object) -> str:
    return f"{value:.4g}" if isinstance(value, float) else str(value)


def profile_lines(name: str, got: "Profile | Unchecked") -> list[str]:
    if isinstance(got, Unchecked):
        return [f"{name}: UNCHECKED -- {got.reason}"]
    out = [f"{name}: {got.bars} bars, {got.notes} notes"]
    out += [f"    {m:<18} {_fmt(getattr(got, m))}" for m in SCORED]
    out.append(f"    {'recurrence':<18} {got.recurrence}")
    out.append(f"    {'figure_mix':<18} UNCHECKED -- {got.figure_mix.reason}")
    return out


def band_lines(reference: dict[str, "Band | Unchecked"]) -> list[str]:
    out = ["Bach band (p10 .. median .. p90):"]
    for measure, ref in reference.items():
        out.append(f"    {measure:<18} UNCHECKED -- {ref.reason}" if isinstance(ref, Unchecked)
                   else f"    {measure:<18} {ref.lo:.4g} .. {ref.median:.4g} .. {ref.hi:.4g}"
                        f"   (n={ref.n})")
    return out


def mutant_lines(reference: dict[str, "Band | Unchecked"]) -> list[str]:
    out = ["", "Mutants -- a SURVIVOR is a hole in the instrument, and is the finding:"]
    for name, build in MUTANTS.items():
        got = profile_rows(build(), MUTANT_BAR_LEN)
        if isinstance(got, Unchecked):
            out.append(f"    {name:<12} UNCHECKED -- {got.reason}")
            continue
        call = verdict(got, reference)
        if isinstance(call, Unchecked):
            out.append(f"    {name:<12} UNCHECKED -- {call.reason}")
            continue
        label = "REJECTED" if call.rejected else "SURVIVED"
        out.append(f"    {name:<12} {label:<9} out-of-band: "
                   f"{', '.join(call.out) if call.out else '(none)'}")
    return out


