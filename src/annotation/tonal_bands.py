"""The tonal BANDS -- the journey and the harmonic grid as piece-anchored ranges
(annotation.md S5a).

A `Mark` states where the key CHANGES and a `Span` labels one voice's role;
neither can show that a key HOLDS from bar 5 to bar 12, and neither can carry the
per-bar chord at all. The `HarmonicGrid` -- the whole of what the planner decided
about harmony -- reached the annotation builder on the plan and was read by
nothing. These two bands are that third shape.

Both are folded from the GRID rather than from the key-area timeline, because the
grid is what sounds: `harmonic_planner` deliberately harmonises a straddling entry
in the entry's own key rather than the journey's, so a band read off the timeline
would claim a key the harmony does not hold there.
"""

from dataclasses import replace

from annotation import vocab
from annotation.model import Band
from common.domain import HarmonicGrid


def key_bands(*, grid: HarmonicGrid) -> tuple[Band, ...]:
    """One band per RUN of consecutive slots sharing a `local_key`: the journey
    with its extent, as the grid actually sounds it.

    The label is the key in WORDS (`G major`, `A minor`) -- this band is read by
    someone following where the piece has got to, not by someone spelling a chord.
    """
    assert grid.slots, "harmonic grid is empty -- no journey to band"
    bands: list[Band] = []
    for slot in grid.slots:
        label: str = vocab.key_words(slot.local_key)
        if bands and bands[-1].text == label:
            bands[-1] = replace(bands[-1], end=slot.end)
            continue
        bands.append(Band(start=slot.start, end=slot.end, text=label))
    return tuple(bands)


def chord_bands(*, grid: HarmonicGrid) -> tuple[Band, ...]:
    """One band per grid slot: the chord the PLANNER PLANNED for that window.

    The label is an absolute chord name (`C`, `G7`, `F#m7b5`), never a Roman
    numeral: the band is checked against what is sounding, and only an absolute
    name can be checked by ear.

    Adjacent identical chords are NOT merged. A repeated chord is a real thing to
    see -- #0290 measured our doubled-run rate against Bach's and it is the top of
    his range -- and merging would hide exactly that.

    This reports the PLAN. Where the renderer does not realise a planned quality
    (#0291: the broken-chord figure rebuilds a triad from scale position and never
    reads `slot.chord_pcs`) the band and the notes will disagree, and the band is
    the honest witness to it.
    """
    assert grid.slots, "harmonic grid is empty -- no chords to band"
    return tuple(
        Band(
            start=slot.start,
            end=slot.end,
            text=vocab.chord_name(root_pc=slot.root_pc, pcs=slot.chord_pcs),
        )
        for slot in grid.slots
    )
