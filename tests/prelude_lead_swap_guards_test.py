"""Falsifiable guards on the prelude's lead-swapped (bass-led) spans.

The device_schedule prelude hands the running figure between the hands (the `D.trade` carrier
swap), so some spans run the figure LOW under a slow line above. These tests pin what must hold
whichever voice leads:

  (a) NO VOICE-CROSSING -- voice 0 stays strictly above voice 1 at every accompanied
      figuration bar, whichever register holds the figure (L004);
  (b) PARALLEL-CLEAN -- the composed prelude logs zero hard faults, parallel perfects
      included, whichever voice leads (D013).

Until 2026-09-15 this file was `figuration_trading_test.py` and composed with the brief knob
`figure_trading: true` (#0072). That knob had been inert since the figuration Form was excised
(T10) -- nothing passed it to the span tiler, and the swaps these guards see come from the
device_schedule `D.trade` device -- so it was deleted. Its two checks that asserted the trade
itself (both registers lead; the tiler's lead_role alternates) went with it: they tested the
device schedule under the knob's name and held only because of what these seeds happen to draw.
"""

from fractions import Fraction

from common.constants_texture import OWNER_CAUSE_SOLO
from driver import compose
from register.span_frame import texture_of


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _prelude(seed: int = 3331):
    """A composed device_schedule prelude."""
    return compose(
        brief_dict={"genre": "prelude", "seed": seed, "home_key": "C"},
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )


def _figuration_bars(result) -> set[int]:
    bars: set[int] = set()
    for fg in result.plan.figurations:
        bars.update(range(fg.start_bar, fg.start_bar + fg.bars))
    return bars


# ---------------------------------------------------------------------------
# (a) No voice-crossing whichever voice leads
# ---------------------------------------------------------------------------


def check_no_voice_crossing_in_any_accompanied_figuration_bar() -> None:
    """Voice 0 stays strictly above voice 1 at every ACCOMPANIED figuration bar,
    including the BASS-led spans where the figure runs LOW under a slow soprano
    line (L004). Falsifiable: routing the low figure to voice 0 (a naive
    lead-voice swap) would put the figure's top above the slow line and cross.

    A `D.solo` block is exempt BY DEFINITION, not by tolerance: the device is a
    single unaccompanied line, so there is no vertical pair to compare. The
    exemption is drawn from the plan's owner schedule (its `solo` turns) and is
    itself asserted -- a solo bar MUST sound EXACTLY ONE voice, and it must be
    the FIGURE's (the span's rank-role figure voice) -- so a renderer that silently lost a
    voice, or that kept the WALK and dropped the figure, cannot hide behind it.
    A non-solo bar keeps the original both-voices-sound precondition unweakened.

    Until 2026-09-05 this asserted the surviving voice was 0. That was the
    retired literal, not the law: which register carries an unaccompanied line
    is drawn per piece (#0359), so the test now pins it to the span's role the
    same way the renderer does, and a bass-led solo is a pass rather than a
    failure.

    Until 2026-08-16 this asserted `up and dn` on EVERY figuration bar. Both
    prelude schedules have always carried `D.solo` in their transition tables,
    so the assertion was wrong from the start; it only ever passed because the
    seed-3331 walk had not landed on a solo block."""
    r = _prelude()
    assert r.brief is not None, "compose must surface the resolved brief"
    assert r.plan.owner_schedule is not None, "a device-schedule plan carries its owner schedule"
    solo: set[int] = {b for t in r.plan.owner_schedule.turns if t.cause == OWNER_CAUSE_SOLO
                      for b in range(t.start, t.start + t.bars)}
    bl: Fraction = r.plan.bar_length
    accompanied: int = 0
    for bar in _figuration_bars(r):
        lo, hi = (bar - 1) * bl, bar * bl
        up = [n.pitch for n in r.notes if n.voice == 0 and lo <= n.onset < hi]
        dn = [n.pitch for n in r.notes if n.voice == 1 and lo <= n.onset < hi]
        if bar in solo:
            fg = next(f for f in r.plan.figurations
                      if f.start_bar <= bar < f.start_bar + f.bars)
            assert r.scoring is not None, "compose must surface the resolved scoring"
            kept: int = texture_of(spec=fg).runner      # the planned texture's runner (K5)
            sounding = {0: up, 1: dn}
            assert sounding[kept] and not sounding[1 - kept], (
                f"bar {bar} is a D.solo bar on a span led by part {fg.lead_part}, so the FIGURE's "
                f"voice {kept} must sound alone; got {len(up)} v0 / {len(dn)} v1 -- keeping "
                f"the other voice would strand the walk (#0359)"
            )
            continue
        assert up and dn, f"bar {bar}: a voice is empty in an accompanied figuration bar"
        assert min(up) > max(dn), (
            f"bar {bar}: voice 0 ({min(up)}) crosses below voice 1 ({max(dn)}) "
            f"on a {'swapped' if dn else 'plain'} span -- L004 violated"
        )
        accompanied += 1
    assert accompanied, (
        "every figuration bar was a solo bar, so no vertical pair was compared -- "
        "this fixture no longer exercises the crossing guard at all"
    )


# ---------------------------------------------------------------------------
# (b) Parallel-clean whichever voice leads
# ---------------------------------------------------------------------------


def check_prelude_is_parallel_clean_whichever_voice_leads() -> None:
    """The prelude logs NO hard faults -- in particular no parallel-perfect at
    the bar seams and beat verticals, regardless of which voice holds the figure
    (D013, the imperfect-endpoint invariant generalised). Falsifiable: a guard
    that only reasoned about 'figure on top' would let a bass-led span seam land
    a parallel octave/fifth, which check_piece would log as an error.

    `chord_not_stated` EXCEPTED (operator ruling 2026-08-23, as canon_invariant_test does):
    a two-voice lead-swapping texture cannot voice a full triad.

    Was xfail(strict) for finding 0315 (`unrooted_arrival`) until finding 0330 Stage 2 sourced the
    figure pool corpus-wide: these three seeds now draw a different 16th cell whose bass roots its
    arrival, so `unrooted_arrival` no longer occurs here. Finding 0315 stays open (its own file) --
    this test simply no longer reproduces it -- so the stale xfail was removed."""
    for seed in (3331, 42, 13):
        r = _prelude(seed=seed)
        errors = [f for f in r.faults
                  if f.severity == "error" and f.kind != "chord_not_stated"]
        parallels = [f for f in errors if f.kind == "parallel_perfect"]
        assert not parallels, (
            f"seed {seed}: prelude logged parallel-perfect faults -- the "
            f"generalised seam/walk guard missed a lead-swapped parallel: "
            f"{[f.detail for f in parallels]}"
        )
        assert not errors, (
            f"seed {seed}: prelude has hard faults: "
            f"{[(f.kind, f.detail) for f in errors]}"
        )
