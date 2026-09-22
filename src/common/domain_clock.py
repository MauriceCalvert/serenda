# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The BASS CLOCK of a model piece: WHEN the lower strand sounds (see common.domain facade).

`common.domain_bass` plans WHICH pitch each bar stands on and `common.domain_top` the roof it reaches;
this says when the bass is struck (`docs/Tier3_Design/cello_prelude.md` S14, its count S14.7). The strike
RATE was already Bach's at S3e and the texture was still heard as one voice: what was missing was the
MOMENT. Blind Bob named it twice unprompted -- "the bass needs a clock, a fixed register and a fixed beat
it sounds on, every bar, without exception" -- and the operator then reported two strands for the first
time in this Form's life.

Split out of `domain_model_parts` at the M008 cap.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanClock:
    """The model's BASS CLOCK (S3f, cello_prelude.md S14): how many of a bar's figure windows sound its
    anchor, and how often a window that does sounds it on its FIRST onset -- `opens_window`, the share
    CONDITIONAL on carrying, because the clock only ever pins a carrying window (#0491).

    `strikes_free` and `strikes_pedal` are the model's own histogram of how many times a bar sounds the
    ANCHOR, split by context because the two are different habits (S14.7.3): 1009 strikes it once in 33 of
    52 free bars and in all three windows of 18 of 36 pedal bars. That is the clock's own quantity, because
    a bar plans ONE anchor. `strands.yaml`'s 0.95-1.00 share of figure windows that sound a bass measures a
    DIFFERENT pitch -- each window's own bass, which moves inside a free bar -- and is not a rate this
    model can draw: a bass that moves inside the bar is the inner strand, and that is not built (S13.6).

    The model files still carry the SUPERSEDED `restated` share, gated as promoted data and recorded in
    S14.7, but nothing reads it: its denominator is the figure windows inside longer chord windows, not
    "every window after the first", and it carries no free/pedal split at all.

    The PERIOD itself is the model's `figure.window` -- 1007's half bar of 8 sixteenths is the modal strike
    period of every one of its pedal runs but the two bariolage ones. A bass struck the right number of
    times at arbitrary moments is not a voice: the ear segregates a stream it can predict, and measured on
    S3e's output the gaps between strikes inside a bar took eleven different values where Bach's runs take
    one."""
    opens_window:  float
    strikes_free:  tuple[tuple[int, int], ...]
    strikes_pedal: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        assert 0.0 <= self.opens_window <= 1.0, (
            f"a clock's opens_window is a proportion, got {self.opens_window!r}")
        for name, found in (("strikes_free", self.strikes_free),
                            ("strikes_pedal", self.strikes_pedal)):
            assert found and all(strikes >= 1 and bars >= 1 for strikes, bars in found), (
                f"a clock's {name} {found!r} must count at least one bar at at least one strike; a bar "
                f"that never sounds its own anchor is not a bar this Form writes")

    def strikes(self, *, pedal: bool) -> tuple[tuple[int, int], ...]:
        """The histogram for a bar of that context: a pedal bar and a free bar are different habits."""
        return self.strikes_pedal if pedal else self.strikes_free
