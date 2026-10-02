"""A sequence model is drawn only from cells its parts can seat (stage O, 2026-10-02: the organ pedal's C..d').

`sequence_models` once asserted inside `seat_octave_for` on a half-bar cell wider than the bottom part's band at
every octave (organ trio seed 4: `no seat for S[4:9]@+0 in band (36, 62)`). A cell that fits its part at no octave is
no model for that part. REJECT half: on a band too narrow for some cells those cells' models are DROPPED -- fewer
models than the full band offers, and every one kept seats.
"""
from dataclasses import replace

from weave.weave_complex import example_a
from weave.weave_episode import sequence_models
from weave.weave_place import seatable

_NARROW: int = 7          # a fifth: narrower than Example A's widest half-bar cells


def check_a_narrow_bottom_band_drops_the_cells_it_cannot_seat() -> None:
    cx = example_a()
    bottom = cx.parts.order[-1]
    low = cx.bands[bottom][0]
    narrow = replace(cx, bands={**cx.bands, bottom: (low, low + _NARROW)})
    full = sequence_models(cx, copies=3)
    kept = sequence_models(narrow, copies=3)
    assert len(kept) < len(full), f"a {_NARROW}-semitone bass band kept every model ({len(kept)} of {len(full)})"
    assert all(seatable(line=bot, key=narrow.key, level=0, band=narrow.bands[bottom]) for _top, bot, _d in kept), (
        "a kept model's bottom cell cannot seat in the bottom part's band")
