# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Marching a certified sequence model into notes: the copies, the seats and WHO supports.

`weave_episode` builds the sequence-model TABLE -- which pairs of half-bar cells stay
counterpoint-clean when marched by step. This module DEPLOYS one: it realises the copies against a
complex's real seats and gives each copy its supporting voice.

Two loops share one copy realisation (``copy_notes``), and the difference between them is who holds. A copy has
one supporting part at three parts and TWO at four (the N=4 fold: two weave, two hold, `weave_dwell.dwell_pair`
drawing the pair so it fills the chord, both held CLEAR of the moving cells -- W-4's rule -- the second resting where
no clear tone exists); the weaving pair is always the two parts the supports leave.

- ``episode_notes`` -- roles GIVEN. The certification tables' and the demonstrations' path
  (`weave_plan`), where the caller names the weaving pair and the dwell voice.
- ``march_notes`` -- roles ROTATED. The compose path, where each copy offers the support role down
  the mined preference order (`weave_support`, finding #0411) and takes the first voice that can
  hold it, so the hold passes between the three voices at Bach's own rate instead of the middle
  voice holding every copy of every episode.

It is its own module rather than more of `weave_episode` because the table and the deployment are
two things (the design's module map already lists `weave_episode` under *tables*), and because the
combined module stood at 83 statements against an M008 cap of 80.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_dwell import Band, dwell_lane, dwell_note, dwell_pair, support_side
from weave.weave_episode import Model
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, last_pitches
from weave.weave_parts import tessitura_roles
from weave.weave_place import realize_line, seat_octave_for, seatable

_MAX_SUPPORTS: int = 2   # four parts: two weave, two hold (weave_example_b)


def cell_seat(cx: WeaveComplex, cell: WeaveLine, voice: int) -> int:
    return seat_octave_for(line=cell, key=cx.key, level=0, band=cx.bands[voice],
                           centre=cx.centres[voice])


def copy_cells(*, top: WeaveLine, bot: WeaveLine, c: int, exchange: bool, v_hi: int,
               runner: int | None) -> tuple[WeaveLine, WeaveLine]:
    """(upper part's cell, lower part's cell) for copy *c*: a *runner* (a rotation plan's owner, T1d.2f) takes the
    RUNNING cell -- the one with more notes, the top on a tie -- whichever part it is; without one the cells exchange on
    odd copies."""
    if runner is not None:
        running, other = (bot, top) if len(bot.degrees) > len(top.degrees) else (top, bot)
        return (running, other) if runner == v_hi else (other, running)
    return (bot, top) if (exchange and c % 2 == 1) else (top, bot)  # lawcheck: L028 copy-index parity, a plain count not a musical unit


def _lane(cx: WeaveComplex, v_sup: int, hi: Placed, lo: Placed, weave: tuple[int, int]) -> Band:
    """The supporting part's dwell lane on its own side of the copy's attacking pair (weave_dwell)."""
    return dwell_lane(band=cx.bands[v_sup], apex=None if cx.apex is None else cx.apex[v_sup],
                      upper=hi.pitch, lower=lo.pitch,
                      side=support_side(support=v_sup, weave_voices=weave, parts=cx.parts))


def copy_notes(*, cx: WeaveComplex, model: Model, roles: tuple[int, ...], c: int,
               onset: Fraction, exchange: bool, prevs: tuple[int | None, ...], surface: list[Placed],
               prov: str, runner: int | None = None, levels: tuple[int, ...] | None = None,
               busy: int | None = None) -> list[Placed] | None:
    """One copy of the marching ``model`` at copy index ``c``: ``roles`` is (upper weaving voice,
    lower weaving voice, *supporting voices top first*); the pair carries the cells at the copy's level, each
    support holds a lawful dwell in the lane on its own side of them (weave_dwell; two supports by
    ``dwell_pair``, the pair filling the chord). ``prevs`` is each support's previous pitch, in ``roles`` order.
    ``surface`` is the material already laid, which the dwells are gated against. None when no lawful dwell exists
    here -- the copy's REFUSAL, never a copy emitted without its support. A *runner* (a rotation plan's owner,
    T1d.2f) takes the RUNNING cell -- the one with more notes, the top on a tie -- on every copy, so the figure stays in
    its part; without one the cells exchange on odd copies as before. A *busy* support (a planned stretto's whole
    follower still sounding its subject over this copy, plan_fidelity_spec.md S25) holds NOTHING: its own subject
    tail is the copy's held voice, and a four-part copy draws only its other support."""
    top, bot, direction = model
    v_hi, v_lo, *sups = roles
    assert 1 <= len(sups) <= _MAX_SUPPORTS and len(prevs) == len(sups), (
        f"{prov}: a copy holds one or two supports with one previous pitch each, got roles {roles}, prevs {prevs}")
    level: int = direction * c if levels is None else levels[c]   # the plan's copy levels (weave_march_plan)
    base: Fraction = onset + c * top.total
    hi_cell, lo_cell = copy_cells(top=top, bot=bot, c=c, exchange=exchange, v_hi=v_hi, runner=runner)
    if not all(seatable(line=cell, key=cx.key, level=0, band=cx.bands[v])
               for cell, v in ((hi_cell, v_hi), (lo_cell, v_lo))):
        return None   # this pairing cannot carry these cells; ``march_notes`` offers the next
    hi = realize_line(line=hi_cell, key=cx.key, seat_octave=cell_seat(cx, hi_cell, v_hi), level=level,
                      voice=v_hi, pace=cx.pace_for(v_hi, hi_cell.name), onset=base, role=hi_cell.name, prov=f"{prov}.c{c}.hi")
    lo = realize_line(line=lo_cell, key=cx.key, seat_octave=cell_seat(cx, lo_cell, v_lo), level=level,
                      voice=v_lo, pace=cx.pace_for(v_lo, lo_cell.name), onset=base, role=lo_cell.name, prov=f"{prov}.c{c}.lo")
    if busy is not None:
        assert busy in sups, f"{prov}: the busy part {busy} must be one of the copy's supports {sups}"
        if len(sups) == 1:
            return hi + lo
        other: int = next(s for s in sups if s != busy)
        alone: Placed | None = dwell_note(
            key=cx.key, metre=cx.metre, surface=surface + hi + lo, harmony=[hi[0].pitch, lo[0].pitch],
            prev=prevs[sups.index(other)], lane=_lane(cx, other, hi[0], lo[0], (v_hi, v_lo)), onset=base,
            duration=top.total, voice=other, prov=f"{prov}.c{c}.dwell", fourths="over_bass",
            home=cx.home_windows.get(other))
        return None if alone is None else hi + lo + [alone]
    if len(sups) == 1:
        dwell: Placed | None = dwell_note(
            key=cx.key, metre=cx.metre, surface=surface + hi + lo,
            harmony=[hi[0].pitch, lo[0].pitch], prev=prevs[0],
            lane=_lane(cx, sups[0], hi[0], lo[0], (v_hi, v_lo)),
            onset=base, duration=top.total, voice=sups[0], prov=f"{prov}.c{c}.dwell",
            home=cx.home_windows.get(sups[0]))
        return None if dwell is None else hi + lo + [dwell]
    held: list[Placed] | None = dwell_pair(
        key=cx.key, metre=cx.metre, surface=surface + hi + lo,
        lanes=(_lane(cx, sups[0], hi[0], lo[0], (v_hi, v_lo)), _lane(cx, sups[1], hi[0], lo[0], (v_hi, v_lo))),
        harmony=[hi[0].pitch, lo[0].pitch], prevs=(prevs[0], prevs[1]), onset=base, duration=top.total,
        voices=(sups[0], sups[1]), prov=f"{prov}.c{c}.dwell", fourths="over_bass", clear=True,
        homes=(cx.home_windows.get(sups[0]), cx.home_windows.get(sups[1])))
    return None if held is None else hi + lo + held


def episode_notes(
    *, cx: WeaveComplex, model: Model, weave_voices: tuple[int, int], dwell_voice: int,
    onset: Fraction, copies: int, prov: str, exchange: bool = False, prev: int | None = None,
) -> list[Placed] | None:
    """Realise ``copies`` of the sequence ``model`` with FIXED roles: the two ``weave_voices`` carry
    the marching cells (higher voice on top), ``dwell_voice`` holds a lawful dwell per copy -- in the
    lane between the copy's attacking pair, under its planned apex, within an octave of the previous
    dwell (weave_dwell). ``prev`` is the dwell voice's last sounding pitch BEFORE this episode, so
    the FIRST copy's dwell is drawn nearest the voice's own line and within an octave of it too,
    instead of at the lane's floor next to the lower voice (#0430); None where no surface precedes
    it. With ``exchange`` the two voices trade the top and bottom cells on alternate
    copies (voice-exchange -- roles rotate continuously) while each part keeps its place in the
    vertical order (``cx.parts``).
    None when any copy holds no lawful dwell: the model is not certified at this chunk.

    This is the certification-table and demonstration path, where the roles are given. The COMPOSE
    path is ``march_notes``, which rotates the support role over the mined shares (#0411)."""
    v_hi, v_lo = weave_voices
    # The fixed-role path OWNS its seats: every cell the loop can hand either weaving voice must
    # seat in that voice's band, and a band too narrow for the material is a configuration fault to
    # be NAMED here (``cell_seat`` asserts), never an honest refuse to be swallowed. The rotating path
    # has no such contract -- there an unseatable pairing is simply one the copy does not offer.
    seats: dict[tuple[str, int], int] = {
        (cell.name, voice): cell_seat(cx, cell, voice)
        for cell in (model[0], model[1]) for voice in weave_voices}
    assert len(seats) == 4, f"{prov}: two cells over two weaving voices, got {sorted(seats)}"
    out: list[Placed] = []
    for c in range(copies):
        got: list[Placed] | None = copy_notes(
            cx=cx, model=model, roles=(v_hi, v_lo, dwell_voice), c=c, onset=onset,
            exchange=exchange, prevs=(prev,), surface=out, prov=prov)
        if got is None:
            return None
        out += got
        prev = got[-1].pitch
    return out


def march_notes(
    *, cx: WeaveComplex, model: Model, orders: tuple[tuple[tuple[int, ...], ...], ...], onset: Fraction,
    prov: str, last: dict[int, int], runners: tuple[int | None, ...] | None = None,
    levels: tuple[int, ...] | None = None, busy: tuple[int | None, ...] | None = None,
) -> list[Placed] | None:
    """Realise ``len(orders)`` copies of ``model`` with the SUPPORT ROLE ROTATING (#0411): at copy
    ``c`` the first support SET in ``orders[c]`` -- the mined preference order from
    ``weave_support.support_order``, its tessitura roles mapped onto the parts that take them
    (``WeaveParts.tessitura``): one part at three parts, two at four -- whose dwells are lawful and gate-clean
    supports, and the other two parts weave, the higher part (``cx.parts``) on top. The cells are always voice-exchanged on
    alternate copies, so each voice cycles through the top cell, the bottom cell and the hold
    instead of one voice holding for the whole piece.

    ``last`` is each voice's last sounding pitch on the surface in front of this chunk
    (``weave_note.last_pitches``): the dwell law's reach is measured from the SUPPORTING voice's own
    previous note (#0430), which under rotation differs per copy, so the map is carried forward
    across the copies rather than one scalar.

    None when some copy admits no lawful dwell in ANY voice -- a strictly rarer refusal than the
    fixed-role path's, since a copy the middle voice cannot hold may still be held by an outer one.
    Walking the order is a candidate walk like ``dwell_candidates``' own, not a sec 9.10 fallback:
    the mined premise is that one voice supports while two weave, and the shares RANK which."""
    holding: int = len(tessitura_roles(len(cx.parts.order))) - 2   # the mined grammar's parts, less the weaving pair
    prev: dict[int, int] = dict(last)
    out: list[Placed] = []
    for c, order in enumerate(orders):
        got: list[Placed] | None = None
        for sups in order:
            assert len(sups) == holding, (
                f"{prov}: a {len(cx.parts.order)}-part copy holds {holding} supports, offered {sups}")
            v_hi, v_lo = (p for p in cx.parts.order if p not in sups)
            got = copy_notes(cx=cx, model=model, roles=(v_hi, v_lo, *sups), c=c, onset=onset,
                        exchange=True, prevs=tuple(prev.get(v) for v in sups), surface=out, prov=prov,
                        runner=None if runners is None else runners[c], levels=levels,
                        busy=None if busy is None else busy[c])
            if got is not None:
                break
        if got is None:
            return None
        out += got
        prev.update(last_pitches(got))
    return out
