"""The lockstep grip family: its candidates, its joint search and its contract (G3d
`docs/Tier3_Design/scarlatti_grips/design.md` S6.5-S6.6; `surface.surface_grip*`, `surface_contract.assert_grips`).

Fixtures are literal two-hand scenes in C major, 3/8 (a bar is three 8ths), priced by the MINED style tables
(`grip_plan.yaml`), so the worked bar is Scarlatti's own role table: in a third-class passage the line E F G over
I takes C D E below (parallel thirds, the F's third passing), and a line on the root takes the sixth below.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

import pytest

from analysis.keyboard_grips_shape import Label
from analysis.keyboard_grips_shape import line_role as miner_role
from checker.piece_checker_sonority import raised_natural
from common.domain import HarmonicGrid, HarmonicSlot, Note
from common.grip_classes import LOWER_SHAPES, chord_role
from planner.grip_plan import _style
from planner.grip_plan_load import load_grip_plan
from planner.grip_plan_lower_load import load_lower_texture
from playability.playability_reach_model import ActuatorReach
from register.melody_skeleton import MelodyFrame
from surface.surface_contract import assert_grips
from surface.surface_grip import _none_reason
from surface.surface_grip_candidates import candidates, line_role
from surface.surface_grip_context import GripScene, Planned
from surface.surface_grip_cost import verdict
from surface.surface_grip_search import search_grips
from surface.surface_grip_target import with_lower_targets
from surface.surface_types import SurfaceFrame
from theory.chord_letters import member_letters

_E: Fraction = Fraction(1, 8)
_BAR: Fraction = 3 * _E
_RH: ActuatorReach = ActuatorReach(name="right", lo=53, hi=89, method="span", max_simultaneous=3, span=12,
                                   geometry=None)
_LH: ActuatorReach = ActuatorReach(name="left", lo=29, hi=65, method="span", max_simultaneous=3, span=12,
                                   geometry=None)
_STYLE = _style(load_grip_plan(slice_name="scarlatti_binary", metre=(3, 8)),
                load_lower_texture(slice_name="scarlatti_binary", metre=(3, 8)))
_CHORDS: dict[str, tuple[int, frozenset[int]]] = {"I": (0, frozenset({0, 4, 7})), "ii": (2, frozenset({2, 5, 9})),
                                                  "vi": (9, frozenset({9, 0, 4}))}


def _grid(numeral: str = "I") -> HarmonicGrid:
    root, pcs = _CHORDS[numeral]
    return HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=2 * _BAR, local_key="C", function="T", numeral=numeral, root_pc=root, chord_pcs=pcs,
        raised_natural_pcs=frozenset(), is_dominant_prep=False),))


def _frame() -> SurfaceFrame:
    mf = MelodyFrame(start_bar=1, bar_length=_BAR, metre=(3, 8), local_keys=("C", "C"), mel_base=(35, 35),
                     bass_base=(21, 21), mel_low=53, mel_high=89, mel_highs=(89, 89))
    return SurfaceFrame(melody_frame=mf, ranges={0: (53, 89), 1: (29, 65)}, lead_voice=0, acc_voices=(1,))


def _line(voice: int, notes: list[tuple[int, Fraction]]) -> list[Note]:
    out, t = [], Fraction(0)
    for pitch, dur in notes:
        out.append(Note(pitch=pitch, onset=t, duration=dur, voice=voice, degree=1))
        t += dur
    return out


def _scene(rh: list[tuple[int, Fraction]], lh: list[tuple[int, Fraction]], planned: list[tuple[int, int]],
           numeral: str = "I", departure: int | None = None, u: float | tuple[float, ...] = 0.0,
           keep: float | tuple[float, ...] = 0.999) -> GripScene:
    """A scene whose lines are natural C major (natural == pitch); *planned* lists (voice, index), RH class third;
    the LH planned onsets carry the target uniform *u* and the keep uniform *keep* (one each, or one per LH onset in
    order; the default keep 0.999 is over every class's persistence, so the class chain never keeps)."""
    lines = {0: _line(0, rh), 1: _line(1, lh)}
    lh_order = [i for v, i in planned if v == 1]
    us = u if isinstance(u, tuple) else (u,) * len(lh_order)
    keeps = keep if isinstance(keep, tuple) else (keep,) * len(lh_order)
    plans = [Planned(voice=v, upper=v == 0, idx=i, bar=int(lines[v][i].onset / _BAR), cls="third" if v == 0 else "",
                     u=None if v == 0 else us[lh_order.index(i)], keep=None if v == 0 else keeps[lh_order.index(i)])
             for v, i in planned]
    return GripScene(
        lines=lines, naturals={v: [n.pitch for n in ns] for v, ns in lines.items()},
        attacks=[(Fraction(n.onset), n.pitch, n.pitch) for ns in lines.values() for n in ns],
        planned=tuple(sorted(plans, key=lambda p: (lines[p.voice][p.idx].onset, p.voice))), hands={0: _RH, 1: _LH},
        upper_voice=0, lower_voice=1, departure=departure, frame=_frame(), grid=_grid(numeral))


def _options(scene: GripScene):
    built = {(p.voice, p.idx): candidates(scene=scene, planned=p, style=_STYLE, stamp_key="C")[0] for p in scene.planned}
    return with_lower_targets(scene=scene, options=built, style=_STYLE)[0]


def _targets(scene: GripScene) -> dict[tuple[int, int], str]:
    """Each LH planned onset's marked target ("" when none)."""
    return {k: next((c.name for c in cs if c.target), "") for k, cs in _options(scene).items() if k[0] == 1}


def _solve(scene: GripScene) -> dict[tuple[int, int], tuple[int, ...]]:
    options = _options(scene)
    return {(p.voice, p.idx): options[(p.voice, p.idx)][k].tones if k >= 0 else ()
            for p, k, _s in search_grips(scene=scene, options=options, style=_STYLE)}


def check_the_worked_bar_parallel_thirds_and_the_root_s_sixth() -> None:
    """E F G over I in a third-class passage: C, D (the passing third under the non-member F), E below; then the root
    C5 takes the sixth E4 below (Scarlatti: root -> sixth 88 of 135)."""
    scene = _scene(rh=[(76, _E), (77, _E), (79, _E), (72, _BAR)], lh=[(48, _BAR), (43, _BAR)],
                   planned=[(0, 0), (0, 1), (0, 2), (0, 3)])
    assert _solve(scene) == {(0, 0): (72,), (0, 1): (74,), (0, 2): (76,), (0, 3): (64,)}


def check_the_left_hand_octave_out_of_compass_takes_a_member() -> None:
    """A bass of G3 (55): its octave G4 (67) is past the left hand's compass (65) -- dropped as `reach` -- and a member
    shape is struck instead."""
    scene = _scene(rh=[(79, _BAR)], lh=[(55, _BAR)], planned=[(1, 0)])
    cands, dropped = candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")
    assert dropped["reach"] >= 1 and "octave" not in {c.name for c in cands}
    chosen = _solve(scene)[(1, 0)]
    assert chosen and all(t % 12 in {0, 4, 7} and 55 < t <= 65 for t in chosen)


def check_an_unresolved_struck_second_is_never_chosen() -> None:
    """ii: the RH line A4's best grip, the third F4, strikes a 2nd against the LH's E4 attacked with it, and both leap
    away -- an ERROR, so never chosen; the octave A3 would cross the LH (a warning) and loses to none."""
    scene = _scene(rh=[(69, _E), (72, _E), (77, _E)], lh=[(64, _E), (57, 2 * _E)], planned=[(0, 0)], numeral="ii")
    assert _solve(scene) == {(0, 0): ()}
    options = {(0, 0): candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")[0]}
    assert options[(0, 0)][0].tones == (65,)                         # the third was a candidate
    reason = _none_reason(scene=scene, p=scene.planned[0], state=(None, None, frozenset()), options=options,
                          dropped=Counter(), path={})
    assert reason == "struck 2nd"


def check_the_struck_second_twin_that_steps_on_is_free() -> None:
    """The twin: the LH's E4 steps on to D4, so the 2nd F4/E4 resolves in one part and the third is struck."""
    scene = _scene(rh=[(69, _E), (72, _E), (77, _E)], lh=[(64, _E), (62, 2 * _E)], planned=[(0, 0)], numeral="ii")
    assert _solve(scene) == {(0, 0): (65,)}


def check_a_crossing_grip_loses_to_none() -> None:
    """Every candidate under the RH line E4 crosses the LH's held D4: a warning each, so "none" (no warning) wins;
    the twin with the LH low strikes the third."""
    crossing = _scene(rh=[(67, _E), (64, _E), (67, _E)], lh=[(62, _BAR)], planned=[(0, 1)])
    assert _solve(crossing) == {(0, 1): ()}
    clear = _scene(rh=[(67, _E), (64, _E), (67, _E)], lh=[(48, _BAR)], planned=[(0, 1)])
    assert _solve(clear) == {(0, 1): (60,)}


def check_none_is_traced_with_its_reason_when_every_candidate_is_illegal() -> None:
    """A bass of E4 (64): every shape above it leaves the left hand's compass or the chord -- no candidate; the none's
    reason is the commonest drop."""
    scene = _scene(rh=[(79, _BAR)], lh=[(64, _BAR)], planned=[(1, 0)])
    cands, dropped = candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")
    assert not cands
    assert _solve(scene) == {(1, 0): ()}
    assert _none_reason(scene=scene, p=scene.planned[0], state=(None, None, frozenset()), options={(1, 0): ()},
                        dropped=dropped, path={}) == dropped.most_common(1)[0][0] == "reach"


# ---- the left hand's planned target shape (ruling D2, restated by G3d.2a; design_g3d2.md S2.2) ---------------------

def _q(*, role: str, band: str, legal: tuple[str, ...], shape: str) -> float:
    """The midpoint of *shape*'s interval on the cumulative of `lower_cell(role, band)` over the measured *legal*."""
    cell = _STYLE.lower_cell(role=role, band=band)
    shapes = [(c, cell[c]) for c in LOWER_SHAPES if c in legal and cell.get(c, 0)]
    total, acc = sum(n for _c, n in shapes), 0
    for c, n in shapes:
        if c == shape:
            return (acc + n / 2) / total
        acc += n
    raise AssertionError(f"{shape} is unmeasured over {legal} in {role} x {band}")   # a fixture bug


@pytest.mark.parametrize("band", ["<48", "48-54", "55-59", ">=60"])
def check_a_sparse_role_maps_each_band_quantile_to_its_shape(band: str) -> None:
    """A seventh-role bass is sparse in every band (2 / 0 / 1 / 1 grips), so its target reads the band row: every
    measured shape of the band is the target at its own quantile over all shapes."""
    measured = [c for r, c, n in _STYLE.shape_by_band if r == band and n > 0]
    assert [_STYLE.lower_target(role="seventh", band=band, legal=LOWER_SHAPES,
                                u=_q(role="seventh", band=band, legal=LOWER_SHAPES, shape=c)) for c in measured] == measured
    assert _STYLE.lower_target(role="seventh", band=band, u=0.0, legal=LOWER_SHAPES) == measured[0]


@pytest.mark.parametrize("u", [-0.01, 1.0])
def check_a_target_uniform_outside_the_unit_interval_is_refused(u: float) -> None:
    """REJECT: the mapping takes only u in [0, 1)."""
    with pytest.raises(AssertionError, match=r"\[0, 1\)"):
        _STYLE.lower_target(role="root", band="55-59", u=u, legal=("third",))


def check_a_target_is_always_a_legal_shape() -> None:
    """REJECT the old failure (D2, 1 triad of 182): the target is drawn over the onset's legal shapes only, so a 6/3
    or 6/4 the band row would draw is never the target over a root."""
    legal = ("octave", "third", "fifth", "triad_53")
    assert {_STYLE.lower_target(role="root", band="48-54", u=k / 100, legal=legal) for k in range(100)} <= set(legal)


_VI_BASS: list[tuple[int, Fraction]] = [(57, _BAR)]      # A3 under vi (A C E): the root, band 55-59
_VI_LEGAL: tuple[str, ...] = ("third", "fifth", "triad_53")


@pytest.mark.parametrize("shape,tones", [("third", (60,)), ("fifth", (64,)), ("triad_53", (60, 64))])
def check_the_role_row_target_is_struck_when_legal(shape: str, tones: tuple[int, ...]) -> None:
    """A root A3 under vi (55-59; its octave past the compass, its sixth no member): at each legal shape's quantile of
    the ROOT's row (third 33, fifth 18, 5/3 10) its target is marked and struck, the 5/3 A C E included."""
    u = _q(role="root", band="55-59", legal=_VI_LEGAL, shape=shape)
    scene = _scene(rh=[(79, _BAR)], lh=_VI_BASS, planned=[(1, 0)], numeral="vi", u=u)
    assert tuple(c.name for c in _options(scene)[(1, 0)]) == _VI_LEGAL
    assert _targets(scene) == {(1, 0): shape} and _solve(scene) == {(1, 0): tones}


def check_a_third_role_bass_targets_its_six_three() -> None:
    """E3 under I is the chord's third at 48-54: its own row (6/3 12 of 45) puts the 6/3 E G C where it is legal."""
    legal = ("octave", "third", "sixth", "triad_63")
    scene = _scene(rh=[(79, _BAR)], lh=[(52, _BAR)], planned=[(1, 0)],
                   u=_q(role="third", band="48-54", legal=legal, shape="triad_63"))
    assert tuple(c.name for c in _options(scene)[(1, 0)]) == legal and _targets(scene) == {(1, 0): "triad_63"}


def check_the_target_pass_keeps_the_candidate_set_and_every_other_cost() -> None:
    """The candidates are built without a target: the pass marks exactly one, at style 0, and leaves the set and every
    other candidate's band cost as built (no candidate dropped, no "none" forced by a thin role cell)."""
    scene = _scene(rh=[(79, _BAR)], lh=_VI_BASS, planned=[(1, 0)], numeral="vi",
                   u=_q(role="root", band="55-59", legal=_VI_LEGAL, shape="fifth"))
    built = candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")[0]
    marked = _options(scene)[(1, 0)]
    assert not any(c.target for c in built) and [c.name for c in built] == [c.name for c in marked]
    assert [(c.style, c.target) for c in marked] == [(0.0, True) if c.name == "fifth" else (c.style, False)
                                                     for c in built]


_TWO: list[tuple[int, Fraction]] = [(79, _BAR), (79, _BAR)]
_ROOT_LEGAL: tuple[str, ...] = ("octave", "third", "fifth", "triad_53")          # C3 under I, 48-54
_THIRD_LEGAL: tuple[str, ...] = ("octave", "third", "sixth", "triad_63")         # E3 under I, 48-54


def check_the_class_chain_keeps_a_third_under_its_persistence() -> None:
    """C3 then E3 under I: the first targets a third; at E3 a third holds 6 of 45 (13%) of the cell, so a keep u
    under k_third (0.882) keeps it although the target u would draw the octave; at or over k_third it draws afresh."""
    u = (_q(role="root", band="48-54", legal=_ROOT_LEGAL, shape="third"), 0.0)
    kept = _scene(rh=_TWO, lh=[(48, _BAR), (52, _BAR)], planned=[(1, 0), (1, 1)], u=u, keep=(0.999, 0.5))
    assert _targets(kept) == {(1, 0): "third", (1, 1): "third"}
    fresh = _scene(rh=_TWO, lh=[(48, _BAR), (52, _BAR)], planned=[(1, 0), (1, 1)], u=u, keep=(0.999, 0.9))
    assert _targets(fresh) == {(1, 0): "third", (1, 1): "octave"}


def check_the_class_chain_refuses_a_shape_rare_in_the_new_cell() -> None:
    """REJECT (Major 2): a triad kept onto a root at 48-54 would be a 5/3 (1 of 71, under 5%), and a fifth kept onto
    a root below 48 an open fifth (3 of 138): both draw afresh even at keep 0."""
    triad = _scene(rh=_TWO, lh=[(52, _BAR), (48, _BAR)], planned=[(1, 0), (1, 1)], keep=0.0,
                   u=(_q(role="third", band="48-54", legal=_THIRD_LEGAL, shape="triad_63"), 0.0))
    assert _targets(triad) == {(1, 0): "triad_63", (1, 1): "octave"}
    fifth = _scene(rh=_TWO, lh=[(48, _BAR), (36, _BAR)], planned=[(1, 0), (1, 1)], keep=0.0,
                   u=(_q(role="root", band="48-54", legal=_ROOT_LEGAL, shape="fifth"), 0.0))
    assert _targets(fifth) == {(1, 0): "fifth", (1, 1): "octave"}


def check_the_class_chain_breaks_across_an_unplanned_lh_line_note() -> None:
    """C3, D3 (no grip), E3: the E3 is not the line note after the C3's, so its target is drawn afresh at keep 0."""
    scene = _scene(rh=[(79, _BAR)], lh=[(48, _E), (50, _E), (52, _E)], planned=[(1, 0), (1, 2)], keep=0.0,
                   u=(_q(role="root", band="48-54", legal=_ROOT_LEGAL, shape="third"), 0.0))
    assert _targets(scene) == {(1, 0): "third", (1, 2): "octave"}


# ---- the contract (on emitted notes) ------------------------------------------------------------------------------

def _notes(rh_line: int, rh_grips: tuple[int, ...], lh: int = 48, lh_grips: tuple[int, ...] = ()) -> list[Note]:
    out = [Note(pitch=rh_line, onset=Fraction(0), duration=_E, voice=0, degree=1),
           Note(pitch=lh, onset=Fraction(0), duration=_BAR, voice=1, degree=1)]
    out += [Note(pitch=g, onset=Fraction(0), duration=_E, voice=0, degree=1, grip=True) for g in rh_grips]
    out += [Note(pitch=g, onset=Fraction(0), duration=_BAR, voice=1, degree=1, grip=True) for g in lh_grips]
    return out


def _contract(notes: list[Note], preview: dict | None = None) -> None:
    grips = {(n.voice, 0): tuple(m.pitch for m in notes if m.grip and m.voice == n.voice) for n in notes if n.grip}
    assert_grips(notes=notes, upper_voice=0, hands={0: _RH, 1: _LH}, grid=_grid(),
                 preview=grips if preview is None else preview)


def check_the_contract_passes_a_grip_on_each_hand() -> None:
    _contract(_notes(72, (64,), lh=48, lh_grips=(55,)))


@pytest.mark.parametrize("notes,why", [
    (_notes(72, (76,)), "below the right hand"),           # an RH grip above its line
    (_notes(72, (72,)), "below the right hand"),           # a grip at its line's pitch
    (_notes(72, (64,), lh=48, lh_grips=(43,)), "above the left hand"),   # an LH grip below its bass
    (_notes(76, (63,)), "cannot hold"),                    # a span of 13
    (_notes(76, (72, 67, 64)), "cannot hold"),             # four keys in one hand
    (_notes(72, (64,), lh=64), "a key in both hands"),     # one key in both hands
])
def check_the_contract_refuses(notes: list[Note], why: str) -> None:
    """REJECT, one per contract clause."""
    with pytest.raises(AssertionError, match=why):
        _contract(notes)


def check_the_contract_refuses_a_grip_off_its_planned_onsets() -> None:
    """REJECT: a grip the search did not place -- on a 16th, or in a cadence span -- has no planned onset."""
    notes = _notes(72, (64,))
    with pytest.raises(AssertionError, match="not a planned eligible onset"):
        _contract(notes, preview={})


def check_the_contract_refuses_a_preview_mismatch() -> None:
    """REJECT: the emission sounds another pitch than the search previewed (two windows)."""
    with pytest.raises(AssertionError, match="previewed"):
        _contract(_notes(72, (64,)), preview={(0, 0): (65,)})


def check_the_contract_refuses_a_chosen_grip_the_emission_lost() -> None:
    """REJECT (review R): the contract reads both ways -- a grip the search chose (here the LH's G3 at onset 0) that
    the emission does not strike is a lost hand-off, refused by name."""
    with pytest.raises(AssertionError, match="lost between the search"):
        _contract(_notes(72, (64,)), preview={(0, 0): (64,), (1, 0): (55,)})


# ---- review R: the hard key rule, the octave's degree, the shared predicates, the one role reading ----------------

def check_a_grip_on_a_key_the_other_hand_sounds_is_never_chosen() -> None:
    """MUST REJECT (playability, hard): the RH line E4's best grip, the third C4, lands on the C4 the LH holds -- a key
    in both hands. The sixth G3 crosses the LH (a warning), the octave leaves the compass, the fifth is off I: "none"
    wins, traced `key`. With the key rule deleted the third would be struck (it makes no warning), so this fails."""
    scene = _scene(rh=[(67, _E), (64, _E), (67, _E)], lh=[(60, _BAR)], planned=[(0, 1)])
    options = {(0, 1): candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")[0]}
    assert min(options[(0, 1)], key=lambda c: c.style).tones == (60,)       # the best-styled is the shared key
    assert _solve(scene) == {(0, 1): ()}
    assert _none_reason(scene=scene, p=scene.planned[0], state=(None, None, frozenset()), options=options,
                        dropped=Counter(), path={}) == "key"
    assert verdict(scene=scene, p=scene.planned[0], tones=(60,), other_grips={}, planned=frozenset()).hard == "key"


def check_an_octave_grip_carries_its_line_note_s_degree() -> None:
    """S3.3: an OCTAVE grip takes its line note's degree. iv borrowed in C (F A-flat C, the A-flat read as a raised G):
    the RH line G#4 (natural G4, degree 5) gets the octave G#3 at degree 5 -- the line's letter. MUST REJECT the chord
    letter (A, degree 6), which would engrave A-flat under a G-sharp line."""
    grid = HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=2 * _BAR, local_key="C", function="S", numeral="iv", root_pc=5,
        chord_pcs=frozenset({5, 8, 0}), raised_natural_pcs=frozenset({7}), is_dominant_prep=False),))
    rh = [Note(pitch=68, onset=Fraction(0), duration=_E, voice=0, degree=5),
          Note(pitch=72, onset=_E, duration=2 * _E, voice=0, degree=1)]
    lh = [Note(pitch=41, onset=Fraction(0), duration=_BAR, voice=1, degree=4)]
    scene = GripScene(lines={0: rh, 1: lh}, naturals={0: [67, 72], 1: [41]},
                      attacks=[(Fraction(0), 67, 68), (_E, 72, 72), (Fraction(0), 41, 41)],
                      planned=(Planned(voice=0, upper=True, idx=0, bar=0, cls="octave"),),
                      hands={0: _RH, 1: _LH}, upper_voice=0, lower_voice=1, departure=None, frame=_frame(), grid=grid)
    octave = next(c for c in candidates(scene=scene, planned=scene.planned[0], style=_STYLE, stamp_key="C")[0]
                  if c.name == "octave")
    assert octave.tones == (56,) and octave.degrees == (5,)
    assert member_letters(slot=grid.slots[0])[8] == 5, "the chord letter is A (index 5): degree 6 -- the old reading"


def _am_scene(lh: list[tuple[int, Fraction]], lh_naturals: list[int]) -> GripScene:
    """A minor: bar 1 is i (A C E, nothing raised), bar 2 V (E G# B, G raised). The RH holds A4 then B4."""
    grid = HarmonicGrid(slots=(
        HarmonicSlot(start=Fraction(0), end=_BAR, local_key="Am", function="T", numeral="i", root_pc=9,
                     chord_pcs=frozenset({9, 0, 4}), raised_natural_pcs=frozenset(), is_dominant_prep=False),
        HarmonicSlot(start=_BAR, end=2 * _BAR, local_key="Am", function="D", numeral="V", root_pc=4,
                     chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7}), is_dominant_prep=False)))
    lines = {0: _line(0, [(69, _BAR), (71, _BAR)]), 1: _line(1, lh)}
    return GripScene(lines=lines, naturals={0: [69, 71], 1: lh_naturals}, attacks=[],
                     planned=(Planned(voice=0, upper=True, idx=0, bar=0, cls="third"),), hands={0: _RH, 1: _LH},
                     upper_voice=0, lower_voice=1, departure=None, frame=_frame(), grid=grid)


def check_a_cross_relation_reads_the_other_hand_s_ascent() -> None:
    """The cross relation is priced by the checker's own raise (`piece_checker_sonority.raised_natural`) WITH each
    note's melodic-minor ascent: the LH's F#3 steps up to G#3 into V, so its raise of F is licensed, and an RH grip F4
    sounding in that window is a cross relation -- one warning, as the checker files it. MUST REJECT the reading
    without the ascent (the slot alone licenses no F#), which counted 0; and the twin whose F# does not ascend
    counts 0 too."""
    ascent = _am_scene(lh=[(52, _E), (57, _E), (54, _E), (56, _BAR)], lh_naturals=[52, 57, 53, 55])
    p = ascent.planned[0]
    assert verdict(scene=ascent, p=p, tones=(65,), other_grips={}, planned=frozenset()).warnings == 1
    slot = ascent.grid.slots[0]
    assert raised_natural(pitch=54, slot=slot, into_slot=None) is None, "the old reading: no warrant, no relation"
    assert raised_natural(pitch=54, slot=slot, into_slot=ascent.grid.slots[1]) == 5
    falls = _am_scene(lh=[(52, _E), (57, _E), (54, _E), (52, _BAR)], lh_naturals=[52, 57, 53, 52])
    assert verdict(scene=falls, p=p, tones=(65,), other_grips={}, planned=frozenset()).warnings == 0


def check_a_cross_relation_reads_the_other_hand_s_grips() -> None:
    """The other hand's grip tones the search holds (`other_grips`) join the window beside its line: in V of A minor
    the LH line E3 carries a grip G#3, and an RH grip G4 against it is a cross relation -- one warning; MUST REJECT
    the line-only window (the pre-R reading), which counted none."""
    grid = HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=2 * _BAR, local_key="Am", function="D", numeral="V", root_pc=4,
        chord_pcs=frozenset({4, 8, 11}), raised_natural_pcs=frozenset({7}), is_dominant_prep=False),))
    lines = {0: _line(0, [(71, _BAR)]), 1: _line(1, [(52, _BAR)])}
    scene = GripScene(lines=lines, naturals={0: [71], 1: [52]}, attacks=[],
                      planned=(Planned(voice=0, upper=True, idx=0, bar=0, cls="third"),), hands={0: _RH, 1: _LH},
                      upper_voice=0, lower_voice=1, departure=None, frame=_frame(), grid=grid)
    p = scene.planned[0]
    assert verdict(scene=scene, p=p, tones=(67,), other_grips={0: (56,)}, planned=frozenset()).warnings == 1
    assert verdict(scene=scene, p=p, tones=(67,), other_grips={}, planned=frozenset()).warnings == 0


def check_the_surface_and_the_miner_read_one_role() -> None:
    """L017 (review R): the line's ROLE is `common.grip_classes.chord_role` for both readers. Over V7 of C (G B D F) the
    surface's slot reading and the miner's DCML label reading agree pitch class by pitch class; MUST REJECT a role the
    mined table does not key."""
    slot = HarmonicSlot(start=Fraction(0), end=_BAR, local_key="C", function="D", numeral="V7", root_pc=7,
                        chord_pcs=frozenset({7, 11, 2, 5}), raised_natural_pcs=frozenset(), is_dominant_prep=False)
    label = Label(at_tick=0, root_pc=7, bass_pc=7, chord_type="Mm7")
    roles = {pc: line_role(pc=pc, slot=slot) for pc in range(12)}
    assert roles == {pc: miner_role(pc=pc, label=label) for pc in range(12)}
    assert [roles[pc] for pc in (7, 11, 2, 5, 9)] == ["root", "third", "fifth", "seventh", "other"]
    with pytest.raises(AssertionError, match="outside"):
        chord_role(pc=2, reference_pc=0, members={2: "ninth"})
