"""Falsifiable tests for figure-trading (finding #0072, the BWV 856 model).

The running figure must TRADE between the soprano and bass registers: the lead
voice runs the fast figure while the other plays a slow MELODIC walking line, and
the roles trade between spans. These tests pin the three properties the finding
demands and ship the fixtures the generalised guards must reject:

  (a) THE TRADE HAPPENED both directions -- the running figure (the denser voice)
      is voice 1 (the bass register) in at least one span and voice 0 (the
      soprano register) in another;
  (b) NO VOICE-CROSSING -- voice 0 stays strictly above voice 1 at every shared
      figuration offset, whichever register holds the figure (L004);
  (c) PARALLEL-CLEAN SEAMS -- the engraved prelude logs zero parallel-perfect
      faults regardless of which voice leads (D013);

plus a unit fixture that would FAIL if the generalised walking-line guard missed
a lead-SWAPPED parallel -- the walk sitting ABOVE the figure (the bass-led case),
where the pre-#0072 guard only ever reasoned about a walk below the figure.

The default (trading OFF) keeps the corpus unchanged; these tests exercise
trading ON.
"""

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from composition_model.device_schedule_geometry import solo_bars
from composition_model.device_schedule_solo import solo_figure_voice
from driver import compose
from gait.gait_walk_line import _first_legal_bass


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _trading_prelude(seed: int = 3331):
    """A composed prelude with figure-trading ENABLED."""
    return compose(
        brief_dict={
            "genre": "prelude", "seed": seed, "home_key": "C",
            "figure_trading": True,
        },
        output_dir=None, total_bars=34, trace=False, humanise_profile=None,
    )


def _figuration_bars(result) -> set[int]:
    bars: set[int] = set()
    for fg in result.plan.figurations:
        bars.update(range(fg.start_bar, fg.start_bar + fg.bars))
    return bars


def _voice_attack_counts(result, fg) -> tuple[int, int]:
    """(voice-0 attacks, voice-1 attacks) inside span *fg*."""
    bl: Fraction = result.plan.bar_length
    v0: int = 0
    v1: int = 0
    for n in result.notes:
        bar: int = int(n.onset / bl) + 1
        if not (fg.start_bar <= bar < fg.start_bar + fg.bars):
            continue
        if n.voice == 0:
            v0 += 1
        else:
            v1 += 1
    return v0, v1


# ---------------------------------------------------------------------------
# (a) The trade happened -- both directions
# ---------------------------------------------------------------------------


def check_trading_runs_the_figure_in_both_registers() -> None:
    """With trading ON the denser (running-figure) voice is the BASS (voice 1)
    in at least one span and the SOPRANO (voice 0) in another -- the figure
    genuinely passes between the hands (finding #0072). Falsifiable: the
    pre-trade engine always ran the figure in voice 0, so voice 1 was never the
    denser voice in any span and this assertion would fail."""
    r = _trading_prelude()
    soprano_led: list[tuple[int, int]] = []
    bass_led: list[tuple[int, int]] = []
    for fg in r.plan.figurations:
        v0, v1 = _voice_attack_counts(result=r, fg=fg)
        if v0 > v1:
            soprano_led.append((fg.start_bar, fg.bars))
        elif v1 > v0:
            bass_led.append((fg.start_bar, fg.bars))
    assert soprano_led, (
        "no span runs the figure in the soprano (voice 0) -- the trade is "
        "one-sided"
    )
    assert bass_led, (
        "no span runs the figure in the BASS (voice 1) -- the figure never "
        "passed to the lower hand, so no trade happened (#0072)"
    )


def check_lead_role_alternates_across_spans() -> None:
    """The planner alternates the register lead role across the trading spans
    (the figure trades between spans, not a single fixed register).
    Falsifiable: a non-trading prelude has every span 'soprano'."""
    r = _trading_prelude()
    roles: list[str] = [fg.lead_role for fg in
                        sorted(r.plan.figurations, key=lambda f: f.start_bar)]
    assert "bass" in roles and "soprano" in roles, (
        f"the lead role did not trade across spans: {roles}"
    )
    # The opening span leads from the bright soprano register (the historical
    # opening), and the role flips at least once.
    assert roles[0] == "soprano", f"the prelude should open soprano-led: {roles}"
    assert any(a != b for a, b in zip(roles, roles[1:])), (
        f"the role never flipped between adjacent spans: {roles}"
    )


# ---------------------------------------------------------------------------
# (b) No voice-crossing whichever voice leads
# ---------------------------------------------------------------------------


def check_no_voice_crossing_in_any_trading_bar() -> None:
    """Voice 0 stays strictly above voice 1 at every ACCOMPANIED figuration bar,
    including the BASS-led spans where the figure runs LOW under a slow soprano
    line (L004). Falsifiable: routing the low figure to voice 0 (a naive
    lead-voice swap) would put the figure's top above the slow line and cross.

    A `D.solo` block is exempt BY DEFINITION, not by tolerance: the device is a
    single unaccompanied line, so there is no vertical pair to compare. The
    exemption is drawn from the plan's own re-derivation (`solo_bars`) and is
    itself asserted -- a solo bar MUST sound EXACTLY ONE voice, and it must be
    the FIGURE's (`solo_figure_voice`) -- so a renderer that silently lost a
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
    r = _trading_prelude()
    assert r.brief is not None, "compose must surface the resolved brief"
    solo: set[int] = solo_bars(brief=r.brief, plan=r.plan)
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
            kept: int = solo_figure_voice(spec=fg, scoring=r.scoring)
            sounding = {0: up, 1: dn}
            assert sounding[kept] and not sounding[1 - kept], (
                f"bar {bar} is a D.solo bar on a {fg.lead_role}-led span, so the FIGURE's "
                f"voice {kept} must sound alone; got {len(up)} v0 / {len(dn)} v1 -- keeping "
                f"the other voice would strand the walk (#0359)"
            )
            continue
        assert up and dn, f"bar {bar}: a voice is empty under trading"
        assert min(up) > max(dn), (
            f"bar {bar}: voice 0 ({min(up)}) crosses below voice 1 ({max(dn)}) "
            f"under figure-trading -- L004 violated"
        )
        accompanied += 1
    assert accompanied, (
        "every figuration bar was a solo bar, so no vertical pair was compared -- "
        "this fixture no longer exercises the crossing guard at all"
    )


# ---------------------------------------------------------------------------
# (c) Parallel-clean seams whichever voice leads
# ---------------------------------------------------------------------------


def check_trading_prelude_is_parallel_clean() -> None:
    """The trading prelude logs NO hard faults -- in particular no
    parallel-perfect at the bar seams and beat verticals, regardless of which
    voice holds the figure (D013, the imperfect-endpoint invariant generalised).
    Falsifiable: a guard that only reasoned about 'figure on top' would let a
    bass-led span seam land a parallel octave/fifth, which check_piece would log
    as an error.

    `chord_not_stated` EXCEPTED (operator ruling 2026-08-23, as canon_invariant_test does):
    a two-voice figure-trading texture cannot voice a full triad.

    Was xfail(strict) for finding 0315 (`unrooted_arrival`) until finding 0330 Stage 2 sourced the
    figure pool corpus-wide: these three seeds now draw a different 16th cell whose bass roots its
    arrival, so `unrooted_arrival` no longer occurs here. Finding 0315 stays open (its own file) --
    this test simply no longer reproduces it -- so the stale xfail was removed."""
    for seed in (3331, 42, 13):
        r = _trading_prelude(seed=seed)
        errors = [f for f in r.faults
                  if f.severity == "error" and f.kind != "chord_not_stated"]
        parallels = [f for f in errors if f.kind == "parallel_perfect"]
        assert not parallels, (
            f"seed {seed}: trading prelude logged parallel-perfect faults -- the "
            f"generalised seam/walk guard missed a lead-swapped parallel: "
            f"{[f.detail for f in parallels]}"
        )
        assert not errors, (
            f"seed {seed}: trading prelude has hard faults: "
            f"{[(f.kind, f.detail) for f in errors]}"
        )


# ---------------------------------------------------------------------------
# Falsifiable unit fixture: the generalised walk guard refuses a lead-SWAPPED
# parallel (the walk ABOVE the figure -- the bass-led case the pre-#0072 guard
# never reasoned about). A guard that still assumed 'walk below figure' would
# accept this candidate; the generalised one must reject it.
# ---------------------------------------------------------------------------


def check_first_legal_bass_refuses_a_walk_above_figure_parallel() -> None:
    """`_first_legal_bass` must refuse a walk-line candidate that forms a
    parallel perfect with the figure even when the walk sits ABOVE the figure
    (the bass-led register role, finding #0072).

    Setup: the figure (lower voice) rises G3(55) -> A3(57); the walk's previous
    note is D4(62), a fifth above G3. A walk candidate E4(64) is a fifth above
    A3 and rises the same step -- a PARALLEL fifth. A second candidate F4(65) is a
    sixth above A3 (imperfect) and forms no parallel. The identity-mapped
    pos_midi makes positions = MIDI.

    Falsifiable control: the parallel candidate IS a genuine parallel by the
    authority (so the test is not vacuous), and the function returns the CLEAN
    alternative instead -- proving the generalised guard fires for a walk above
    the figure, not only below it."""
    def pos_midi(p: int) -> int:
        return p

    prev_fig: int = 55   # figure G3
    this_fig: int = 57   # figure A3 (the figure rose a step)
    prev_walk: int = 62  # the walk's previous note, D4 -- a fifth above G3

    parallel_cand: int = 64   # E4: a fifth above A3, same-direction step -> parallel
    clean_cand: int = 65      # F4: a sixth above A3 -> imperfect, no parallel

    # Sanity: the rejected candidate really is a parallel perfect by the
    # authority, and the clean one is not -- so the guard has something to catch.
    assert is_parallel_perfect_pair(
        a1=prev_fig, b1=prev_walk, a2=this_fig, b2=parallel_cand,
    ), "the fixture's 'parallel' candidate is not actually a parallel perfect"
    assert not is_parallel_perfect_pair(
        a1=prev_fig, b1=prev_walk, a2=this_fig, b2=clean_cand,
    ), "the fixture's 'clean' candidate is itself a parallel perfect"

    # The walk sits ABOVE the figure (bass-led): its window is everything above
    # the figure's top (this_fig). Offer the parallel candidate FIRST.
    chosen = _first_legal_bass(
        cands=[parallel_cand, clean_cand],
        prev_m=prev_walk, pf=prev_fig, tf=this_fig, last=False,
        close_midi=this_fig,
        walk_low_midi=this_fig + 1,          # strictly above the figure
        walk_high_midi=this_fig + 30,        # within the spacing ceiling
        inst_low=29, inst_high=89,
        allow_repeat=False, pos_midi=pos_midi,
    )
    assert chosen == clean_cand, (
        f"_first_legal_bass returned {chosen}, but the parallel candidate "
        f"{parallel_cand} (a fifth above the figure) must be refused even when "
        f"the walk is ABOVE the figure -- the generalised guard missed a "
        f"lead-swapped parallel (#0072)"
    )
