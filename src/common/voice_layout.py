"""The canonical voice-index -> REGISTER source (finding #0156).

"Which voice INDEX plays which ROLE" used to be re-derived in every subsystem, and
the SAME expression meant different things: the register bass was ``voice_count - 1``
in the scorer (the SEAT truth), ``1 - lead_voice`` in periodic and the gait (really
register-bass), ``1 - figure_voice`` in the figuration checker (really the WALK),
``max(spec.octaves)`` in cadence, and a hardcoded ``1`` in fortspinnung (an EMIT
slot). Design + migration plan: docs/Tier3_Design/voice_layout_unify.md.

This module owns ONE layer -- REGISTER. It deliberately does NOT know about roles
(figure/walk, lead/follower): conflating register with role IS the defect, so the
ROLE layer is built FROM a layout by the subsystem that owns it
(``register.span_frame.SpanRoles``), and "the non-lead outer voice" is
``other_outer``, never "the bass".

A layout is a SEAT, not the sounding truth: index 0 is the highest-seated voice and
index n-1 the lowest, which is exactly what ``driver_scoring.scoring_from_formation``
assigns (a keyboard formation's foundation part is the last, on the left hand). The
OUTPUT register authorities (score_source, staff_assign, stem_assign) decide by actual
median pitch and must never be routed through this module. The one
planned exception is a texture preset's HOME staff (``output.staff_home_planned``,
prelude_voices.md S4.10): a PLAN fact -- the register frame's home centre (never this
layout's rank, which seated a frameless texture genre until S1.1a) -- handed to
staff_assign, which still decides every excursion, stem and number by pitch.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from common.domain import Scoring

# The scorer's per-voice register preference (driver_scoring, single-sourced here):
# the top voice sings high, the bottom low, anything between mid.
_PREFERENCE_TOP: str = "high"
_PREFERENCE_INNER: str = "mid"
_PREFERENCE_BASS: str = "low"
# LAYER 3 (EMIT). The fortspinnung tower emits a two-voice spin -- soprano first,
# then bass -- and appends its inner fills AFTER them, so an emit index is not a
# register rank: emit 1 is the sounding bass while the highest emit index is a
# tenor fill. These name that convention instead of pretending it is register.
_SPIN_TOP: int = 0
_SPIN_BASS: int = 1


@dataclass(frozen=True)
class SpinFrame:
    """LAYER 3 -- the fortspinnung EMIT frame: which emit slot carries the spun
    soprano, which the bass, and which are inner fills. ``fill_slots`` sit BETWEEN
    top and bass in register despite their higher indices; the output re-registers
    by pitch, which is why the tower renders at all."""
    top:         int
    bass:        int
    fill_slots:  tuple[int, ...]


@dataclass(frozen=True)
class VoiceLayout:
    """LAYER 1 -- REGISTER. ``present`` is the seated voice indices in ascending
    register order (index 0 = highest seat), so ``top`` is the soprano seat and
    ``bass`` the lowest. Dense for a keyboard scoring; sparse where a renderer
    holds only the voices it was given keys for (cadence octaves, episode
    opening octaves)."""
    present: tuple[int, ...]

    def __post_init__(self) -> None:
        assert self.present, (
            "a VoiceLayout seats at least one voice, got none; build it with "
            "dense/from_present/from_scoring rather than an empty tuple"
        )
        assert list(self.present) == sorted(set(self.present)), (
            f"VoiceLayout.present must be the seated voice indices ASCENDING with "
            f"no duplicates (index 0 = the highest seat), got {self.present!r}"
        )

    @property
    def voice_count(self) -> int:
        """How many voices this layout seats."""
        return len(self.present)

    @property
    def top(self) -> int:
        """The highest-seated voice index -- the soprano seat."""
        return self.present[0]

    @property
    def bass(self) -> int:
        """The lowest-seated voice index (``voice_count - 1`` when dense) -- the
        REGISTER bass, never "the voice that is not the lead"."""
        return self.present[-1]

    @property
    def inner(self) -> tuple[int, ...]:
        """The seats strictly between top and bass, ascending; empty for a duet."""
        return self.present[1:-1]

    def other_outer(self, *, voice: int) -> int:
        """The OTHER member of the outer pair -- episode's ``pair_other`` and the
        imitation follower-of-a-lead. It never collapses to ``bass``: a bass-led
        span's non-lead outer voice is the TOP."""
        assert voice in (self.top, self.bass), (
            f"other_outer is the outer-PAIR complement, but voice {voice} is not "
            f"an outer voice of {self.present!r} (outer = {self.top}, {self.bass}). "
            f"An inner voice has no outer partner -- ask for top or bass directly"
        )
        return self.top + self.bass - voice

    def preferences(self) -> dict[int, str]:
        """The scorer's per-voice register preference: high on top, low at the
        bass, mid between (the single source for driver_scoring)."""
        return {v: _preference_of(voice=v, layout=self) for v in self.present}

    def spin_frame(self) -> SpinFrame:
        """This layout read in fortspinnung's EMIT convention (LAYER 3)."""
        assert self.voice_count > _SPIN_BASS, (
            f"a spin frame emits a soprano AND a bass, so it needs at least "
            f"{_SPIN_BASS + 1} voices; this layout seats {self.present!r}"
        )
        return SpinFrame(top=_SPIN_TOP, bass=_SPIN_BASS,
                         fill_slots=tuple(self.present[_SPIN_BASS + 1:]))


def _preference_of(*, voice: int, layout: VoiceLayout) -> str:
    """One voice's register preference. Top wins over bass, so a single-voice
    layout prefers "high" (the one part of a solo formation)."""
    if voice == layout.top:
        return _PREFERENCE_TOP
    if voice == layout.bass:
        return _PREFERENCE_BASS
    return _PREFERENCE_INNER


def dense(*, voice_count: int) -> VoiceLayout:
    """The layout of a contiguous scoring: voices 0..voice_count-1 all present."""
    assert voice_count >= 1, (
        f"a layout seats at least one voice, got voice_count={voice_count}"
    )
    return VoiceLayout(present=tuple(range(voice_count)))


def from_present(*, indices: Iterable[int]) -> VoiceLayout:
    """The layout of whichever voice indices a renderer actually holds (the keys
    of spec.octaves / spec.opening_octave), sorted into register order."""
    return VoiceLayout(present=tuple(sorted(indices)))


def from_scoring(*, scoring: Scoring) -> VoiceLayout:
    """The layout the scorer seated -- the SEAT truth (driver_scoring)."""
    return from_present(indices=scoring.assignments)


def body_compasses(*, scoring: Scoring) -> tuple[tuple[int, int], ...]:
    """The voices' compasses TOP TO BOTTOM, as the CHECKER gates on them.

    `Scoring.voice_compass()` is the per-BODY range -- a keyboard's two hands union into the one
    instrument they share -- which is the bound a `range` fault is measured against; the per-hand
    `sounding_low`/`sounding_high` is the narrower MUSICAL seat. Ordering is this module's own job,
    so the one place that pairs the two lives here (L017): the retrieved final's lines run top to
    bottom, and its seat filter (`cadence.final_seat`), its renderer and the coverage guarantee all
    need them in that order."""
    compass: dict[int, tuple[int, int]] = scoring.voice_compass()
    return tuple(compass[voice] for voice in from_scoring(scoring=scoring).present)
