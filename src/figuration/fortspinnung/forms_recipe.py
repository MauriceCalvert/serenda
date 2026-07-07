"""The ``PreludeForm`` recipe dataclass and the ``Station`` type (A003: the
prelude's front-door recipe is DATA in ``forms.yaml``, not Python constants in
full_prelude.py).

A ``PreludeForm`` names the engine (the default harmonic motor), the register
profile, the major/minor grand tours (the key journey the piece travels,
ending on the dominant), and the per-leg texture map -- everything
``compose_full_prelude`` used to hardcode. The parsers build these forms
(forms_parse) and the loaders serve them from disk (forms_load); this module
holds only the value type they exchange.
"""

from dataclasses import dataclass

from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.scale import degree_pc
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture

Station = tuple[int, str]   # (scale degree 1-7, mode) -- one grand-tour station


@dataclass(frozen=True)
class PreludeForm:
    """One complete prelude recipe (forms.yaml ``forms.<name>``): the default
    engine, the register, the major/minor grand tours, and the per-leg texture
    map. ``leg_engines`` are the per-leg engine overrides (the form ``engine``
    where a texture leg names none, that leg's own ``engine:`` where it does),
    one per texture entry -- the lock included; the compiler reads the journey
    legs' entries and ignores the lock's."""

    name: str
    register: str
    engine: str
    major_tour: tuple[Station, ...]
    minor_tour: tuple[Station, ...]
    textures: tuple[LegTexture, ...]
    leg_engines: tuple[str, ...]
    pedal: int | None = None   # V7<->I6/4 swings of the doorstep dominant pedal (846 climax); None = the base lock
    # The tessitura band (operator ruling: targets the engine composes toward):
    # a gate-passing head's bar-1 walk must TOP OUT between these offsets over
    # the register's soprano_anchor, in every key, under the widest rider -- so
    # every seed's climax lands where the form aims (anchor + pedal rise + top
    # offset), never an octave high (the 2026-07-05 "harsh" verdict / finding
    # 0130) or a climax-less octave low. None = no band (the shipped forms).
    head_top_band: tuple[int, int] | None = None
    # The density band (the 2026-07-06 "best we've done" calm verdict): a
    # candidate's per-key distinct-pitch count must reach ``lo`` (replacing
    # the GLOBAL distinct floor -- the banded form owns its calibration) and
    # its busiest key must not exceed ``hi``. Real BWV 846's bar 1 paints 5
    # distinct pitches; the global floor of 10 forced every head to twice the
    # reference's busy-ness, which the ear read as harsh. None = the global
    # floor (unbanded forms unchanged, to the byte).
    head_distinct_band: tuple[int, int] | None = None

    def tour(self, mode: str) -> tuple[Station, ...]:
        """The grand-tour stations for a home of ``mode`` (major_tour /
        minor_tour); both are the same length so one texture map serves both."""
        assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
        return self.major_tour if mode == "major" else self.minor_tour

    def journey(self, home: Key) -> tuple[Key, ...]:
        """The full journey for ``home``: home, then this form's tour stations
        (degree/mode resolved against home), ending on the dominant -- the ONE
        derivation the composer (full_prelude.grand_journey) and the legality
        validator (forms_legality) share."""
        return (home, *(Key(degree_pc(home.pc, home.mode, d), m)
                        for d, m in self.tour(home.mode)))

    @property
    def is_head_driven(self) -> bool:
        """True iff some leg renders the mined HEAD -- a dialogue leg (its
        carrier-swap answer rides the classic head surface) or a static leg
        whose figure rides the head (a classic/magnitude rider, NOT a fixed
        ``moves`` cell that replaces the head). A form with no head-driven leg
        (every static leg a fixed ``moves`` cell, no dialogue -- the 846
        ``arpeggio`` form) fixes its figure entirely, so its head is a
        gate-bypass token, not musical material: ``head_riders`` (and thus
        ``gated_head``) has nothing to judge, and the composer supplies an
        explicit head instead."""
        for tx in self.textures:
            if tx.chords_per_lead is not None:
                return True
            for f in (tx.figure, tx.accel_to):
                if f is not None and f.moves is None:
                    return True
        return False

    def head_riders(self) -> tuple[StepFigure, ...]:
        """The distinct riders the legs render the HEAD under -- every rider the
        head-gate must judge a candidate through, so score = render per leg
        (finding #0125). A DIALOGUE leg renders the classic surface (the
        carrier-swap answer machinery rides it by construction); a STATIC leg
        renders its own figure (and its ``accel_to``) when that figure rides the
        head -- a contour-family override (``moves`` set) replaces the head, so
        it does not constrain the head. Slot riders are keyed by ``(slots, gain)``
        (grain/notes change length, not contour); the returned figure is the
        canonical full-head rider for that key. The gate draws its SPACE from the
        widest of these (leaping iff any is a slot rider) and requires a candidate
        to SING under that widest rider and at least MOVE under the narrower
        ones -- the reason a mixed form (wide static legs + narrow dialogue legs)
        cannot pick a head that collapses to a one-pitch tremolo on the classic
        surface."""
        riders: list[StepFigure] = []
        seen: set[tuple[bool, int]] = set()

        def add(slots: bool, gain: int) -> None:
            if (slots, gain) not in seen:
                seen.add((slots, gain))
                riders.append(StepFigure(slots=True, gain=gain) if slots else CLASSIC)

        for tx in self.textures:
            if tx.chords_per_lead is not None:
                add(False, 1)   # a dialogue leg renders the classic surface
                continue
            for f in (tx.figure, tx.accel_to):
                if f is not None and f.moves is None:
                    add(f.slots, f.gain)
        assert riders, f"form {self.name!r}: no leg renders the head -- the gate has nothing to judge"
        return tuple(riders)
