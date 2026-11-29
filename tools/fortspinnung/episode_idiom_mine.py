# lawcheck: M008 a measurement/assembly script: one function per idiom field (analysis tool, operator ruling 2026-08-18)
"""Write the FRAGEN episode IDIOM, one block per Bach population (design_fortspinnung.md S8.5.2):
data/mined/nvoice/episode_idiom/episode_idiom.yaml.

Each block carries the values the engine reads, and beside each the measurement it rests on (`*_measured`), so a
reader sees the ruling and the data together:

- `imitations`: the answers FRAGEN offers, in order -- the approved half-bar answer first, then the one-beat answer
  where the population's idiom has it (S8.5.2's table: organ trios and trio sonatas; the sinfonias and WTC 4v answer at
  the half bar); within a delay the 4th/5th, the octave, the 3rd/6th, then the 2nd/7th (S8.5.5), each direction in
  Bach's measured order for that class, direct before inverted (the contrary canon Bob praised, S7.4). Measured:
  `episode_texture_reads.imitations`.
- `rest`: how the next entry's part rests before its entry -- RULED: organ trios `bar` (his Q4, v4), trio sonatas
  `bar`, sinfonias `beat`, WTC 4v `episode` (an upper part, as built). Measured: `episode_texture_reads.rests`.
- `seat_table`, `seat_reach`, `bass_borrows`: the walk's seats and borrowing (S8.5.4; `episode_bass_mine`), the
  borrowing read off the transform reader's bass row (`episode_transforms.bass_borrowed`, one measurement).
- `tiers`: each transform verb's tier (S8.5.6; `episode_transforms.transform_tiers`; his Q2: below chance is kept at
  the bottom tier, never dropped). I's tier 0 where the plan's entries exhibit an inversion is the engine's call.
- `return_share`: the share of episodes that RETURN an earlier episode's model (S8.5.7, new-or-return;
  `episode_texture_reads.recall`).

The pooled connector order (`figures`, W3) is shared by every block, at the top.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_idiom_mine.py
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blas_caps import cap_blas_threads  # noqa: E402

cap_blas_threads()
sys.path.insert(0, str(Path(__file__).resolve().parent))
import yaml  # noqa: E402

import episode_bass_mine as BASS  # noqa: E402
import episode_texture_reads as TEX  # noqa: E402
import episode_transforms as TRF  # noqa: E402

OUT: Path = Path(__file__).resolve().parents[2] / "data" / "mined" / "nvoice" / "episode_idiom" / "episode_idiom.yaml"
POPULATIONS: tuple[str, ...] = ("organ_trios", "trio_sonatas", "sinfonias", "wtc4")
HALF_BAR_BEATS: Fraction = Fraction(2)
ONE_BEAT: Fraction = Fraction(1)
DELAYS: dict[str, tuple[Fraction, ...]] = {"organ_trios": (HALF_BAR_BEATS, ONE_BEAT), "trio_sonatas": (HALF_BAR_BEATS, ONE_BEAT),
                                           "sinfonias": (HALF_BAR_BEATS,), "wtc4": (HALF_BAR_BEATS,)}
CLASSES: tuple[str, ...] = ("4th/5th", "unison/octave", "3rd/6th", "2nd/7th")
RESTS: dict[str, str] = {"organ_trios": "beat", "trio_sonatas": "bar", "sinfonias": "beat", "wtc4": "episode"}
RULED_REST: str = "organ trios: his Q-W1 (2026-10-06: the last beat, superseding Q4 bar); the rest as S8.5.2's table states"


def _directions(measured: dict, cls: str) -> list[str]:
    """*cls*'s directions in Bach's measured order (most answers first; a tie: below before above)."""
    counts: dict[str, int] = {"below": 0, "above": 0}
    for row in measured["ranked"]:
        if row["class"] == cls and row["direction"] in counts:
            counts[row["direction"]] += row["n"]
    return sorted(counts, key=lambda d: (-counts[d], d != "below"))


def imitations(pop: str, measured: dict) -> list[dict]:
    """The answers FRAGEN offers for *pop*, in order (module docstring)."""
    out: list[dict] = []
    for delay in DELAYS[pop]:
        for cls in CLASSES:
            ways: list[str] = ["same"] if cls == "unison/octave" else _directions(measured, cls)
            out += [{"class": cls, "delay_beats": str(delay), "direction": way, "inverted": inv}
                    for way in ways for inv in (False, True)]
    return out


def seats(pop: str, table: dict) -> dict:
    """W1: per motion class into the seat, the member Bach prefers and his counts."""
    return {cls: {"preferred": row["preferred"], "root": row["members"]["root"], "third": row["members"]["third"],
                  "n": row["n"]} for cls, row in table[pop]["classes"].items()}


def tiers(pop: str, measured: dict) -> dict:
    return {verb: rec["tier"] for verb, rec in measured[pop].items()}


def _plain(value: object) -> object:
    """*value* with every Fraction, tuple and non-str key made YAML-plain."""
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, float):
        return round(value, 4)
    return value


def block(pop: str, reads: dict) -> dict:
    """The idiom block of *pop* (module docstring)."""
    borrow: dict = reads["borrows"][pop]
    return {
        "imitations": imitations(pop, reads["imitations"][pop]),
        "rest": RESTS[pop], "rest_ruled_by": RULED_REST,
        "seat_table": seats(pop, reads["seat_table"]),
        "seat_reach": reads["seat_reach"][pop]["p10"],
        "bass_borrows": borrow["borrows"],
        "tiers": tiers(pop, reads["tiers"]),
        "return_share": round(reads["recall"][pop]["return_share"], 3),
        "measured": {"imitations": reads["imitations"][pop], "rests": reads["rests"][pop],
                     "seat_reach": reads["seat_reach"][pop], "bass_borrows": borrow,
                     "tiers": reads["tiers"][pop], "recall": reads["recall"][pop]},
    }


def mine() -> dict:
    """Every read, once (the transform reader's measurement shared by the tiers and the bass's borrowing)."""
    measured = TRF.measure()
    bass_rows = {pop: {"notes": row["n"], "own": row["observed"], "shuffle": row["shuffle"], "foreign": row["foreign"]}
                 for pop, row in TRF.bass_borrowed(measured).items()}
    return {"imitations": TEX.imitations(), "rests": TEX.rests(), "recall": TEX.recall(),
            "seat_table": BASS.seat_table(), "seat_reach": BASS.seat_reach(), "figures": BASS.figures(),
            "borrows": BASS.bass_borrows(bass_rows), "tiers": TRF.transform_tiers(measured)}


def main() -> int:
    reads: dict = mine()
    data: dict = {"generated_by": "tools/fortspinnung/episode_idiom_mine.py (design_fortspinnung.md S8.5.2)",
                  "figures": reads["figures"], "populations": {pop: block(pop, reads) for pop in POPULATIONS}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(yaml.safe_dump(_plain(data), sort_keys=False, width=120, allow_unicode=False), encoding="utf-8")
    print(f"wrote {OUT}")
    for pop in POPULATIONS:
        b = data["populations"][pop]
        print(pop, "rest", b["rest"], "reach", b["seat_reach"], "borrows", b["bass_borrows"], "return",
              b["return_share"], "tiers", b["tiers"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
