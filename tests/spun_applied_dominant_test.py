"""Falsifiable tests for the elaboration-continuation thread (2026-07-20):
  item 1  applied-dominant V/V bloom on the descending-fifths sequence,
  item 2  the strong-beat figure snaps to a chord tone (no unprepared dissonance),
  item 3  the sequence spans lean into suspensions (support resolves down),
  item 4  finding 0175: the spun figure is register-threaded across span seams,
plus the cross-relation the V/V raised third would make against a natural-third drone.

The pure helpers (_thread_bar_octave, _snap_to_chord_tone) are unit-tested directly (fast);
the piece-level invariants go through compose (the real gate, as the elaboration tests do)."""
from fractions import Fraction
from types import SimpleNamespace

from driver import compose
from figuration.figuration_spun_cell import _snap_to_chord_tone
from figuration.figuration_spun_bar import _thread_bar_octave

_S: Fraction = Fraction(1, 16)


# --- item 4: the octave-clamp helper (pure, deterministic) --------------------------------

def check_thread_octave_clamps_a_high_reopen_toward_the_previous_note():
    """A bar re-opening 19 st above the previous bar's last note is octave-shifted toward it so the
    seam is at most an octave, by a RIGID whole-octave transposition (shape-preserving). Falsifiable:
    the un-threaded figure (prev None) leaves the 19 st leap; a non-octave shift would change intervals."""
    bar = [(Fraction(0), _S, 79, 1), (_S, _S, 76, 6), (2 * _S, _S, 72, 3)]   # opens on 79 (G5)
    shifted = _thread_bar_octave(fig_notes=bar, prev_last_midi=60, inst_low=36, inst_high=96)
    assert abs(shifted[0][2] - 60) <= 12, f"seam {abs(shifted[0][2] - 60)} st > octave"
    shifts = {m - o for (_o1, _d1, o, _g1), (_o2, _d2, m, _g2) in zip(bar, shifted)}
    assert len(shifts) == 1 and next(iter(shifts)) % 12 == 0, f"not a rigid octave shift: {shifts}"
    assert [g for _o, _d, _m, g in shifted] == [1, 6, 3], "degrees (shape) preserved"


def check_thread_octave_is_a_noop_without_a_previous_note():
    """A span's first bar (prev None) keeps its natural seat -- the opening reference."""
    bar = [(Fraction(0), _S, 79, 1)]
    assert _thread_bar_octave(fig_notes=bar, prev_last_midi=None, inst_low=36, inst_high=96) == bar


def check_thread_octave_respects_the_compass():
    """The clamp never shifts a note out of the instrument compass: a bar that cannot drop an octave
    without falling below inst_low is left where it is (born-in-compass beats seam-continuity)."""
    bar = [(Fraction(0), _S, 60, 1), (_S, _S, 55, 6)]   # lo 55; a -12 shift -> 43 < inst_low 48
    shifted = _thread_bar_octave(fig_notes=bar, prev_last_midi=36, inst_low=48, inst_high=96)
    assert [m for _o, _d, m, _g in shifted] == [60, 55], "compass forbids the down-shift -> unchanged"


# --- item 2: the strong-beat chord-tone snap (pure) ---------------------------------------

def check_snap_moves_a_nonchord_tone_to_the_nearest_chord_tone():
    """A degree a step off a chord tone snaps to it; a chord tone is unchanged. base_pos is a chord
    root, chord tones at offsets {0,2,4}. Falsifiable: no snap leaves a strong-beat non-chord tone."""
    assert _snap_to_chord_tone(pos=1, base_pos=0) in (0, 2)     # 1 is between root(0) and third(2)
    assert _snap_to_chord_tone(pos=0, base_pos=0) == 0          # root: already a chord tone
    assert _snap_to_chord_tone(pos=2, base_pos=0) == 2          # third: already a chord tone
    assert _snap_to_chord_tone(pos=3, base_pos=0) in (2, 4)     # between third and fifth


# --- piece-level gates (compose) ----------------------------------------------------------

def _piece():
    return compose(brief_dict={"genre": "prelude_fortspinnung", "seed": 1007, "home_key": "C"},
                   output_dir=None, total_bars=30, trace=False, humanise_profile=None)


def check_applied_dominant_blooms_a_vv_on_the_sequence():
    """The descending-fifths supertonic->dominant step (degree 2 -> 5) is stamped a secondary
    dominant V/V: a function-D slot with a raised leading tone. Falsifiable: a plain diatonic
    sequence has no V/V and no raised natural pcs on that step."""
    r = _piece()
    vv = [s for s in r.plan.harmonic_grid.slots if s.numeral == "V/V"]
    assert vv, "no V/V bloom -- the applied-dominant pass did not fire"
    for s in vv:
        assert s.function == "D", f"V/V must be a functioning dominant, got {s.function}"
        assert s.raised_natural_pcs, "V/V must raise the leading tone the figure spins"


def check_no_unprepared_strong_beat_dissonance():
    """The elaborate figure snaps its strong-beat long notes to chord tones, so the held support
    never falls back to a dissonant chord tone. Falsifiable: the un-snapped relief bars warn."""
    r = _piece()
    bad = [f for f in r.faults if f.kind == "unprepared_dissonance"]
    assert not bad, f"unprepared strong-beat dissonance(s): {[str(f.onset) for f in bad]}"


def check_no_false_relation_from_the_applied_dominant():
    """The held support avoids the applied-dominant leading tone, so the drone's natural third never
    clashes with the figure's raised third. Falsifiable: a support on the raised degree cross-relates
    (R014), as the naive V/V did before the support exclusion."""
    r = _piece()
    bad = [f for f in r.faults if f.kind == "cross_relation"]
    assert not bad, f"cross relation(s): {[str(f.onset) for f in bad]}"


def check_figure_has_no_gross_register_leap():
    """The RUNNING FIGURE never leaps more than the hand can (24 st) -- the 25-27 st leaps
    finding 0175 reports on the un-threaded figure. A CARRIER SWAP is exempt, because there the
    figure is handed to the other voice: the interval is not played by one hand at all, so
    `max_leap` -- a playability bound on ONE hand's motion -- does not govern it.

    Repointed at #0247 on the #0230 pattern, giving the check the predicate its own name
    implies. It used to bound every consecutive pair at 24 and went red on 1007/C's single
    27-st seam -- a piece the operator auditioned and APPROVED, accepting its `physical_leap`
    errors on the stated ground that they are a playability bound and not an audible one. The
    old assertion therefore asserted something the ear had already overruled, and raising the
    constant to 27 would have been the tuning that finding forbids.

    Measured over the three seeds: the widest WITHIN-FIGURE seam is 23 st, and 1007/C's 27 st
    is the only one at a hand-over (1/8 into 1/16 -- voice 0 leaving support and re-entering as
    the runner). So the bound still bites everywhere it should.
    """
    for seed, key in [(1007, "C"), (3331, "Em"), (1005, "Am")]:
        r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": key},
                    output_dir=None, total_bars=30, trace=False, humanise_profile=None)
        v0 = sorted((n for n in r.notes if n.voice == 0), key=lambda n: (n.onset, -n.pitch))
        # The running unit is what the figure is made of; a LONGER note is this voice holding
        # support while the other voice carries the figure.
        unit = min(n.duration for n in v0)
        for a, b in zip(v0, v0[1:]):
            leap = abs(b.pitch - a.pitch)
            assert leap <= 24 or _is_hand_over(a=a, b=b, unit=unit), (
                f"seed {seed}/{key}: the running figure leaps {leap} st at {b.onset} "
                f"({a.pitch}->{b.pitch}) -- inside the figure, not at a carrier swap")


def _is_hand_over(*, a, b, unit) -> bool:
    """True when this seam is a carrier swap rather than a leap inside the running figure.

    Hoisted out of the check above so the exemption is TESTED rather than merely applied. It
    was first written with a closing "at least one seam must have been exempted" assertion, to
    stop it decaying into the plain bound -- and that guard was wrong in a way worth recording:
    it made the test fail when the ENGINE IMPROVED. Regenerating the device-schedule grammars
    (#0204) removed the 27-st seam altogether, and a check that demands a defect keep existing
    is worse than one that might go vacuous. The vacuity is covered by
    `check_the_hand_over_exemption_is_not_a_blanket_pass` instead, which is where it belongs.
    """
    return a.duration != unit or b.duration != unit


def check_the_hand_over_exemption_is_not_a_blanket_pass():
    """The exemption must recognise a hand-over and NOTHING else, or the 24-st bound above is
    decoration. Pinned on constructed seams so it holds whatever the grammar currently emits."""
    from fractions import Fraction

    unit = Fraction(1, 16)
    running = SimpleNamespace(duration=unit)
    held = SimpleNamespace(duration=Fraction(1, 8))
    assert not _is_hand_over(a=running, b=running, unit=unit), (
        "two running-figure notes are inside the figure; exempting them would let the "
        "figure leap as far as it likes")
    assert _is_hand_over(a=held, b=running, unit=unit)      # support -> figure re-entry
    assert _is_hand_over(a=running, b=held, unit=unit)      # figure -> support hand-off


def check_sequence_texture_auto_selects_by_applied_dominant():
    """Both descending-fifths idioms are used, chosen per span: a sequence span keeps PARALLEL 6THS
    unless it carries a V/V, where it upgrades to a held-support SUSPENSION (only a held support can
    spin the raised leading tone without a false relation). Falsifiable: a single hard-coded family
    would show only one idiom; and a V/V sitting on a locked parallel-sixth (or dialogue) span would
    cross-relate."""
    r = _piece()
    bl = r.plan.bar_length
    spun = [f for f in r.plan.figurations if f.spun_cell is not None]
    fams = {f.figure_family for f in spun}
    assert {"spun_parallel", "spun_suspension"} <= fams, \
        f"both idioms must appear (parallel default + per-span suspension upgrade), got {fams}"
    vv_bars = {int(s.start // bl) + 1 for s in r.plan.harmonic_grid.slots if s.numeral == "V/V"}
    for f in spun:
        if vv_bars & set(range(f.start_bar, f.start_bar + f.bars)):
            assert f.figure_family not in ("spun_parallel", "spun_dialogue"), (
                f"a V/V span (bars {f.start_bar}-{f.start_bar + f.bars - 1}) must use a held support "
                f"(got {f.figure_family}): the locked shadow / moving peer cannot keep off the leading tone"
            )
