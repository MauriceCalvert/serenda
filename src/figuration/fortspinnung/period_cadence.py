"""The period's closes: the held-tonic placeholder (``close_tonic``), the
planner's perfect arrival (``close_pac``), and the figure-breaking ta-da-DAAH
flourish (``cadential_close``). Split out of period.py to keep that module under
the M008 size cap; period.py re-exports the public names so callers resolve
unchanged.
"""

from fractions import Fraction

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.figure import chord_tone_ladder, seat_on_pc
from figuration.fortspinnung.scale import degree_pc, triad

CLOSE_DURATION: Fraction = Fraction(1, 2)   # S1 placeholder tonic / the planner's PAC hold


def close_tonic(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """A single held tonic in both voices at ``t``: the period's S1 placeholder
    close, and the planner's PAC arrival after the doorstep lock (the lock's
    final V7 resolves onto this -- prelude_planner_design.md section 4f)."""
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = min(ladder, key=lambda m: abs(m - reg.soprano_anchor))
    return [PeriodEvent(t, CLOSE_DURATION, top, 0),
            PeriodEvent(t, CLOSE_DURATION, root + reg.bass_base, 1)]


def close_pac(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """The planner's PERFECT arrival (prelude_planner_design.md section 4f):
    the held tonic chord with the soprano ON THE TONIC pitch class (the rung
    nearest the anchor). ``close_tonic``'s nearest-anchor rung may land on the
    fifth -- an imperfect arrival; it stays as-is because the S1 golden pins
    it. The lock's final V7 resolving onto this is the piece's single PAC."""
    pcs, root = triad(key_pc, mode, 1)
    ladder = chord_tone_ladder(pcs, reg.soprano_anchor, reg.ladder_half)
    top: int = ladder[seat_on_pc(ladder, key_pc, reg.soprano_anchor)]
    return [PeriodEvent(t, CLOSE_DURATION, top, 0),
            PeriodEvent(t, CLOSE_DURATION, root + reg.bass_base, 1)]


_CADENCE_ATTACK: Fraction = Fraction(1, 8)   # the two short pre-cadential chords (ta-da)
_CADENCE_ARRIVAL: Fraction = Fraction(1)     # the long, weighty tonic (DAAH)


def close_end(*, t: Fraction, cadence: bool) -> Fraction:
    """The offset just past a close beginning at ``t``: the ta-da-DAAH cadential
    flourish (``cadence`` True, ``cadential_close``) or the half-note held-tonic PAC
    (``close_pac``). The ONE source of the close's total span, so the planner can
    size the piece from the plan alone (no note render) and ``render_full_prelude``
    can assert its executed close matches -- the two branches ``render_prelude``
    returns, kept here beside the closes they mirror."""
    return t + (2 * _CADENCE_ATTACK + _CADENCE_ARRIVAL) if cadence else t + CLOSE_DURATION


def _octave_near(pc: int, anchor: int) -> int:
    """The pitch of pitch-class ``pc`` in the octave nearest ``anchor``."""
    base: int = anchor - anchor % 12 + pc
    return min((base - 12, base, base + 12), key=lambda m: abs(m - anchor))


def cadential_close(*, reg: RegisterProfile, key_pc: int, mode: str, t: Fraction) -> list[PeriodEvent]:
    """The figure-breaking cadence flourish (plan fix D, the BWV 939/846 close;
    operator 2026-07-04 'we need a ta-da-DAAH'). The perpetual figure STOPS and
    the piece cadences in block chords: a cadential six-four (TA) and a dominant
    seventh with its leading tone (DA), both over the still-held low dominant,
    resolving onto a FULL, long tonic spread (DAAH) where the pedal bass finally
    drops from 5 to 1. The soprano falls 3-2-1 over it. Replaces the bare
    two-note ``close_pac`` after a dominant-pedal build."""
    a: int = reg.soprano_anchor
    dom_bass: int = degree_pc(key_pc, mode, 5) + reg.bass_base   # the held dominant, low (the pedal)
    ta_t: Fraction = t
    da_t: Fraction = t + _CADENCE_ATTACK
    daah_t: Fraction = da_t + _CADENCE_ATTACK
    return [
        # TA -- cadential six-four over the dominant bass, soprano on 3
        PeriodEvent(ta_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 3), a), 0),
        PeriodEvent(ta_t, _CADENCE_ATTACK, dom_bass, 1),
        PeriodEvent(ta_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 1), a - 12), 1),
        # DA -- dominant seventh, the leading tone leaning in, soprano on 2
        PeriodEvent(da_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 2), a), 0),
        PeriodEvent(da_t, _CADENCE_ATTACK, dom_bass, 1),
        PeriodEvent(da_t, _CADENCE_ATTACK, _octave_near(degree_pc(key_pc, mode, 7), a - 12), 1),
        # DAAH -- the full tonic spread, held long, bass resolved to the tonic
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(key_pc, a), 0),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, key_pc + reg.bass_base, 1),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(degree_pc(key_pc, mode, 3), a - 12), 1),
        PeriodEvent(daah_t, _CADENCE_ARRIVAL, _octave_near(degree_pc(key_pc, mode, 5), a - 12), 1),
    ]
