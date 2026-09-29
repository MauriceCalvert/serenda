"""A span start's companion SEED reaches its family (prelude_voices.md S10 S1.5a): `render_spun_span(seed_pos=...)` is the
second voice's `prev_pos` in the span's FIRST chord window, and each family reads it as it reads the threaded
position in-span. Behaviour, never a golden render (E008), on hand-built two-bar spans in C major (dto_builders; no
compose), soprano-led over a C3 walk seat, every expected value by hand:

- the LEAPING BASS ranks its first strike by the move from the previous strike (`spun_leapbass._strike_order`), so
  seeded on C3 (MIDI 48) its first strike LEAPS from C3 within the octave (move class 0), where the unseeded
  first strike, having no previous strike, sits on the seat C3 itself (a repeat of the seed's pitch: class 3);
- the SUSPENSION leans only at a window start with a carried pitch (`spun_suspension.spin_bar_suspension`): seeded
  on D3 (MIDI 50) -- a dissonance against the figure's downbeat that resolves a step down to C3, the tonic's root,
  clear of the figure and in compass -- its first bar re-strikes D3 and resolves to C3 at the first strike's
  midpoint; unseeded, the first bar holds a plain strike on each strong beat and leans nowhere.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, Note, Scoring
from common.domain_lane import WindowLane
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_figuration_spec, a_grid, a_slot, a_variant
from common.testing.scoring_builders import a_keyboard_scoring
from common.voice_layout import from_scoring
from planner.root_pin import stamp_root_pins
from realizer.seam_carry import empty_carry
from realizer.spun_leapbass import _move_class, _render_spun_leapbass_span
from realizer.spun_request import SpunSpanRender
from realizer.spun_suspension import _render_spun_suspension_span
from register.skeleton import key_midi_pos
from register.span_frame import span_roles

_BAR: Fraction = Fraction(1)
_CELL: GestureCell = GestureCell(intervals=(1, 1, -1), durations=(Fraction(1, 8),) * 4)
_GRID = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)), a_slot(start=Fraction(1), end=Fraction(2))))
_C3, _D3 = 48, 50
_WALK: int = 1       # soprano-led at N=2: the figure v0 over the walk v1
# The two-part keyboard (the default binding, RH 53-89 over LH 29-65): a rendered spun span names its figure's
# part by the formation its scoring carries.
_SCORING: Scoring = a_keyboard_scoring()


def _span(*, family: str) -> FigurationSpec:
    """A two-bar soprano-led spun span of *family* over two tonic bars: the figure's root planned at C5, the walk
    laned on C3 in a window as wide as both hands' compass, root-pinned and seated as the planner stamps them."""
    variant = a_variant(register_targets=(72, 72))
    spec = replace(a_figuration_spec(bars=2, gait_variant=variant), figure_family=family, spun_cell=_CELL)
    roles = span_roles(spec=spec, layout=from_scoring(scoring=_SCORING))
    lanes = {roles.walk_voice: {(bar, 0): WindowLane(target=_C3, lo=29, hi=89, derived=False) for bar in (1, 2)}}
    (pinned,) = stamp_root_pins(figurations=[replace(spec, gait_variant=replace(variant, lanes=lanes))],
                                scoring=_SCORING)
    return replace(pinned, texture=seated_texture(runner_voice=roles.fig_voice, principal_voice=roles.walk_voice,
                                                  family=family, cause="spin", principal_tacet=False))


def _walk_bar_one(render: SpunSpanRender) -> list[Note]:
    return sorted((n for n in render.notes if n.voice == _WALK and n.onset < _BAR), key=lambda n: n.onset)


def check_a_seeded_leaping_bass_first_strike_leaps_from_the_seed() -> None:
    spec = _span(family="spun_leapbass")
    render = dict(spec=spec, scoring=_SCORING, bar_length=_BAR, metre=(4, 4), harmonic_grid=_GRID,
                  carry=empty_carry(voice_count=2))
    seeded = _walk_bar_one(_render_spun_leapbass_span(**render, seed_pos=key_midi_pos(key="C")(_C3)))[0]
    unseeded = _walk_bar_one(_render_spun_leapbass_span(**render, seed_pos=None))[0]
    assert _move_class(abs(seeded.pitch - _C3)) == 0, f"the seeded first strike {seeded.pitch} does not leap from C3"
    assert unseeded.pitch == _C3 and _move_class(abs(unseeded.pitch - _C3)) != 0, (
        f"the unseeded first strike {unseeded.pitch} should sit on its C3 seat -- else the seeded check is vacuous")


def check_a_seeded_suspension_leans_where_its_filters_pass_and_an_unseeded_one_does_not() -> None:
    spec = _span(family="spun_suspension")
    render = dict(spec=spec, scoring=_SCORING, bar_length=_BAR, metre=(4, 4), harmonic_grid=_GRID,
                  carry=empty_carry(voice_count=2))
    seeded = _walk_bar_one(_render_spun_suspension_span(**render, seed_pos=key_midi_pos(key="C")(_D3)))
    unseeded = _walk_bar_one(_render_spun_suspension_span(**render, seed_pos=None))
    quarter, half = Fraction(1, 4), Fraction(1, 2)
    assert [(n.onset, n.pitch) for n in seeded[:2]] == [(0, _D3), (quarter, _C3)], (
        f"the seeded first bar does not re-strike D3 and resolve to C3 at the strike's midpoint: {seeded}")
    assert [n.onset for n in unseeded] == [0, half], f"the unseeded first bar leans: {unseeded}"
