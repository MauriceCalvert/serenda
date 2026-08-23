"""`_arpeggio_mode` gates the division-of-labour arpeggio path (finding 0314).

It must admit a MODULATING two-voice episode -- the Am->C descending-sequence case
whose half-bar thirds go unstated on the joint net (chord_not_stated), and whose
descending sequenced-support fonte is the idiomatic line -- and not only a static one.
It must still EXCLUDE a >2-voice texture, which states the chord via its own middle
voice and is not this path's business.

Falsifiable: if the retired `transposition_interval == 0` guard were reinstated, the
modulating two-voice case below would go False and its assert would fail. The
>2-voice case guards the other side (the predicate must not admit a thick texture).
"""
from types import SimpleNamespace

from episode.render_repetition import _arpeggio_mode


def _ctx(*, n_voices: int, transposition: int) -> object:
    """A stand-in episode context exposing the two attributes `_arpeggio_mode` reads:
    the voice count (`scoring.assignments`) and the per-rep transposition. The
    transposition is present so a reinstated `transposition_interval == 0` guard would
    read it and falsify the modulating case, not silently pass."""
    return SimpleNamespace(
        scoring=SimpleNamespace(assignments=tuple(range(n_voices))),
        spec=SimpleNamespace(transposition_interval=transposition),
    )


def check_modulating_two_voice_episode_is_arpeggio_eligible() -> None:
    """The change under test: a modulating (transposition != 0) two-voice episode tries
    the arpeggio -- the Am->C descending sequence that most needs its thirds stated."""
    assert _arpeggio_mode(_ctx(n_voices=2, transposition=-2))


def check_static_two_voice_episode_is_arpeggio_eligible() -> None:
    """The original finding-0314 case stays eligible."""
    assert _arpeggio_mode(_ctx(n_voices=2, transposition=0))


def check_three_voice_episode_is_not_arpeggio_eligible() -> None:
    """A >2-voice texture states the chord through its middle voice -- excluded."""
    assert not _arpeggio_mode(_ctx(n_voices=3, transposition=0))
    assert not _arpeggio_mode(_ctx(n_voices=3, transposition=-2))
