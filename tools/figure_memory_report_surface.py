"""figure_memory_report_surface -- the dark reporter's SURFACE columns (docs/Tier3_Design/figure_memory.md S7.4 items
4-6, S7.2; A.0 R28, R29), each read by the module that already owns its definition (L017):

  weak      the slower voice's weak attacks, held and not resolved: M1.0 F4's OWN statistic
            (`figure_memory_f4_attacks.weak_tallies`) on our `.note` read as F4's `Surface` (R29: the same module, its
            "ours" side). Our parts are their own voices: v0 is the upper, asserted by F4's own mean-pitch convention,
            and each note sounds its written length (the `.note` duration, never an inter-onset guess).
  root      the downbeat-root rate, `probe_bar_repeats` statistic 3 (#0415's guard is .82);
  replays   the literal replay pairs, both voices, `probe_bar_repeats` statistic 1 (the arch included);
  barline   the figure's barline move on the surface, `probe_bar_repeats` statistic 4 (same voice both sides).
"""
from __future__ import annotations

from figure_memory_f4_attacks import weak_tallies
from figure_memory_f4_surface import Row, Surface, Voice, per_100_bars
from figure_memory_report_read import Composed
from probe_bar_repeats import bass_on_root, barline_counts, barline_moves, literal_pairs


def weak_attacks(c: Composed) -> dict[str, object]:
    """F4's tallies on our surface, and the held-and-unresolved count per 100 bars."""
    upper, lower = (Voice([Row(n.onset, n.duration, n.pitch) for n in c.voices[v]], label=f"{c.stem} v{v}")
                    for v in (0, 1))
    assert upper.mean_midi > lower.mean_midi, (
        f"{c.stem}: v0 averages {upper.mean_midi}, v1 {lower.mean_midi}; F4 reads the higher mean as the upper voice, "
        f"so v0 must be it")
    end = max(r.end for v in (upper, lower) for r in v.rows)
    surface = Surface(metre=c.metre, upper=upper, lower=lower, bars=end / c.bar_len)
    tallies = weak_tallies(surface)
    return {**tallies["all"], "held_unresolved_at_weak_beat": tallies["at_weak_beat"]["held_unresolved"],
            "bars": float(surface.bars),
            "held_unresolved_per_100_bars": round(per_100_bars(tallies["all"]["held_unresolved"], surface.bars), 2)}


def probe_columns(c: Composed) -> dict[str, object]:
    """Statistics 1, 3 and 4 of `probe_bar_repeats`, on the piece it already read."""
    pairs = literal_pairs(c.probe)
    hit, read = bass_on_root(c.probe)
    moves, le2, ge8 = barline_counts(barline_moves(c.probe))
    return {"replays": {"pairs": len(pairs), "v0": sum(1 for v, _a, _b in pairs if v == 0),
                        "v1": sum(1 for v, _a, _b in pairs if v == 1),
                        "sites": [f"v{v} bars {a}/{b}" for v, a, b in pairs]},
            "root": {"hit": hit, "read": read, "rate": round(hit / read, 3) if read else None},
            "surface_barline": {"read": moves, "le2": le2, "ge8": ge8}}
