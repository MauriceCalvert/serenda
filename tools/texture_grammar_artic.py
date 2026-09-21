# lawcheck: M008 analysis tool -- the S0 texture grammar's ARTICULATION and RHYTHM tables (attack by position and tie legality, the hold exchange, density, co-attack, per-configuration attack totals): one function per table
"""texture_grammar_artic -- WHEN the non-runners strike, and what a non-strike is.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 3.2 (Strong-beat articulation, Rhythm), sec 3.5
(Articulation, Density), sec 4.6 (the plan grain: strong beats + chord-window starts; tie legality; the hold
exchange; co-attack; totals) and sec 10 S0. Ratifies wf3 `m3_artic.py`, wf2 `reviser/press_artic.py` and
wf1 `texture_extra.py` / `texture.py` (C) on the shared geometry, with HEAD's own metre functions
(`theory.metre.is_strong_beat_onset`, `has_half_bar`) naming the positions.

POSITIONS per bar: every notated beat unit HEAD calls strong, and every chord-window start of the engine's
half-bar clock (the bar start, plus the half bar where `has_half_bar`); each is classed downbeat / strong /
window / strong+window.

TWO GRAINS. `runner_attack_only` keeps a position only where the lone runner attacks there (wf3 m3's premise,
the N=2 table of sec 3.5); the PLAN grain keeps every position (sec 4.6: positions are plan data,
independent of the runner). Only lone-runner bars are read, never a piece's last bar (wf3 m3).

TWO ALIGNMENTS. An attack is an onset at the position or at most `tolerance` whole notes after it: 1/48
(sec 3.5: BWV 882 enters 1/96 late at 15+ downbeats) or 0 (strict).

TWO CARRIES ACROSS POSITIONS, with different reset rules, because they condition on different things.
`last_holders` (the hold exchange's `given_previous_holders`) names WHICH CLASS held -- principal or
secondary -- and those classes are relative to the runner, so an OWNER CHANGE makes the label name another
voice: it resets at an owner change as well as at a non-lone bar. `last_state` is one state per VOICE, and it
survives an owner change: it resets only at a non-lone bar.

WHAT `last_state` IS READ AT, exactly, because two earlier names overstated it. It is read and written ONLY
at a position whose class is in `WINDOW_START_CLASSES` -- the bar start and the half-bar window start -- so a
strong beat that is NOT a chord-window start (3/4's beat 3, 9/8's beats 2 and 3, 12/8's beats 2 and 4) is
classed and counted by every other table here and never enters the carry. And a voice is read only while it
is LIVE: a non-runner whose bar role is not T, which is C or H in `nvoice_corpus`'s role vocabulary, not C
alone. So the condition is that voice's state at the LAST CHORD-WINDOW-START POSITION AT WHICH IT WAS A LIVE
NON-RUNNER -- across a tacet bar, or a return to an earlier owner, many bars back. The table is named
`after_last_live_window_start_state` for that reading. It was staged first as `window_start_persistence`
(untrue: that names the PREVIOUS window start, and the carry does not reset with the owner) and then as
`after_last_companion_state` (untrue twice over: "position" claims every strong beat, and "companion"
borrows the C role name for a set that holds H as well). The data is unchanged under both renames -- only
the name is, since the reading was always this one.

The RESET ALTERNATIVE is a separate question, and a ruling rather than a tidy-up: resetting the carry at an
owner change too, as `last_holders` does, would drop 335 of 1715 rows at N=2 (34 cells change) and 412 of
3218 at N=3 (148 cells). It is NOT taken here -- no defect finding names it, and sec 4.3 does not list this
table among the ones a plan object reads -- and the counts are staged beside the tables
(`mine_texture_grammar.RESTAGED`) so a later ruling can take it without re-measuring.

LEGALITY (tHarmony beat-window labels, which label sevenths generously; the triad reading is beside it):
a tie is LEGAL when the pitch sounding 1/256 before the position has a pitch class in both the chord 1/64
before and the chord at the position. A non-attack is classed: rest (nothing sounds just before);
tie_legal; suspension_legal (the held pc is not in the new chord and the voice's next onset falls 1-2
semitones onto a member of the chord there); held_into_new_chord_member; neither.
"""
from __future__ import annotations

import bisect
import collections
import statistics
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Sequence

import nvoice_corpus as nc
import texture_grammar_stats as st
from texture_grammar_clock import RANK_NAMES
from nvoice_rank import CLASS_PRINCIPAL, CLASS_SECONDARY   # the companion class has ONE home
from texture_grammar_roles import PALETTE_METRES, Studied, klass_of
from theory.metre import has_half_bar, is_strong_beat_onset

POS_DOWNBEAT = "downbeat"
POS_STRONG = "strong"
POS_WINDOW = "window"
POS_STRONG_WINDOW = "strong+window"
WINDOW_START_CLASSES = (POS_DOWNBEAT, POS_STRONG_WINDOW, POS_WINDOW)
ATTACK_TOLERANCE = 1 / 48       # sec 3.5
CHORD_BEFORE = 1 / 64           # wf3 m3_artic: the chord a tie comes FROM is read this far before the position
PITCH_BEFORE = 1 / 256          # wf3 m3_artic: the carried pitch is read this far before the position
SUSPENSION_STEPS = (1, 2)       # a step-down resolution falls one or two semitones
SIXTEENTHS_PER_WHOLE = 16
ALL_ROLES = "ALL"
LEGAL_FULL = "full"
LEGAL_TRIAD = "triad"
STATE_ATTACK = "attack"
STATE_REST = "rest"
STATE_TIE = "tie_legal"
STATE_SUSPENSION = "suspension_legal"
STATE_INTO_MEMBER = "held_into_new_chord_member"
STATE_NEITHER = "neither"
HOLD_STATES = (STATE_TIE, STATE_SUSPENSION, STATE_INTO_MEMBER, STATE_NEITHER)


def bar_positions(time_num: int, time_den: int) -> tuple[tuple[float, str], ...]:
    """(offset from the bar start in whole notes, class) for every strong beat and window start, in order."""
    metre = (time_num, time_den)
    bar = Fraction(time_num, time_den)
    strong = {Fraction(k, time_den) for k in range(time_num) if is_strong_beat_onset(Fraction(k, time_den), metre)}
    windows = {Fraction(0)} | ({bar / 2} if has_half_bar(metre) else set())
    out = []
    for t in sorted(strong | windows):
        klass = (POS_DOWNBEAT if t == 0 else POS_STRONG_WINDOW if t in strong and t in windows
                 else POS_STRONG if t in strong else POS_WINDOW)
        out.append((float(t), klass))
    return tuple(out)


def next_note_after(stream: nc.Stream, t: float) -> nc.Note | None:
    """The highest note of the first onset strictly after t."""
    i = bisect.bisect_right(stream.notes, t + nc.EPS, key=lambda n: n.off)
    return stream.notes[i] if i < len(stream.notes) else None


def classify_non_attack(stream: nc.Stream, t: float, before: nc.ChordWindow, at: nc.ChordWindow,
                        windows: Sequence[nc.ChordWindow]) -> str:
    """wf3 m3_artic's non-attack classes (module docstring)."""
    held = nc.sounding(stream, t - nc.EPS)
    if held is None:
        return STATE_REST
    pc = held.pitch % nc.PITCH_CLASSES
    if pc in before.members & at.members:
        return STATE_TIE
    following = next_note_after(stream, t)
    landing = nc.chord_at(windows, following.off) if following is not None else None
    if (pc not in at.members and following is not None and landing is not None
            and held.pitch - following.pitch in SUSPENSION_STEPS and following.pitch % nc.PITCH_CLASSES in landing.members):
        return STATE_SUSPENSION
    return STATE_INTO_MEMBER if pc in at.members else STATE_NEITHER


@dataclass(frozen=True)
class ArticulationCounts:
    """The five tallies one `articulation` pass fills. A share cell is [hits, n]; a distribution cell is a
    Counter over its category. The key tuples are written out beside each table in `articulation_record`."""
    # (runner seat, LIVE NON-RUNNER rank (C or H, never only C), klass, role, position) -> [attacks, positions]
    attack: dict[tuple[str, ...], list[int]] = field(default_factory=lambda: collections.defaultdict(lambda: [0, 0]))
    # (runner seat, live non-runner rank, klass, role, legality reading, tie legality) -> [attacks, positions]
    legal: dict[tuple[str, ...], list[int]] = field(default_factory=lambda: collections.defaultdict(lambda: [0, 0]))
    # (runner seat, live non-runner rank, klass, position) -> non-attack class counts
    non_attack: dict[tuple[str, ...], collections.Counter] = field(
        default_factory=lambda: collections.defaultdict(collections.Counter))
    # (runner seat, live non-runner rank, after_<that voice's state at the last CHORD-WINDOW-START position
    # at which it was a live non-runner>) -> [attacks, positions]. Not the previous window start (it survives
    # an owner change and a tacet bar), and not every strong beat (docstring, TWO CARRIES).
    after_last_live_window_start_state: dict[tuple[str, ...], list[int]] = field(
        default_factory=lambda: collections.defaultdict(lambda: [0, 0]))
    # (table name, runner seat, condition) -> the secondary's state counts
    exchange: dict[tuple[str, ...], collections.Counter] = field(
        default_factory=lambda: collections.defaultdict(collections.Counter))


def _tie_legal(stream: nc.Stream, t: float, before: nc.ChordWindow, at: nc.ChordWindow, triad: bool) -> bool:
    carried = nc.sounding(stream, t - PITCH_BEFORE)
    members = (before.triad & at.triad) if triad else (before.members & at.members)
    return carried is not None and carried.pitch % nc.PITCH_CLASSES in members


def articulation(studied: Sequence[Studied], voices: int, tolerance: float, runner_attack_only: bool) -> ArticulationCounts:
    """Count attacks, legality, non-attack classes, the last-companion-state carry and (N >= 3) the hold exchange."""
    names = RANK_NAMES[voices]
    out = ArticulationCounts()
    for s in studied:
        p = s.piece
        positions = bar_positions(p.time_num, p.time_den)
        last_state: dict[int, str] = {}
        last_holders: str | None = None
        last_owner: int | None = None
        for b in range(p.n_bars - 1):
            runner = p.lone_runner(b)
            if runner is None:
                last_state, last_holders, last_owner = {}, None, None
                continue
            last_holders = last_holders if runner == last_owner else None
            last_owner = runner
            seat = names[runner]
            live = [r for r in range(voices) if r != runner and p.bars[b][r].role != nc.ROLE_TACET]
            for off, pos in positions:
                t = b * p.bar_len + off
                if runner_attack_only and not p.attack_at(runner, t, tolerance):
                    continue
                states = _position_states(out, s, b, t, pos, runner, live, voices, tolerance, last_state)
                last_holders = _exchange(out, seat, runner, voices, states, last_holders) if voices >= 3 else None
    return out


def _position_states(out: ArticulationCounts, s: Studied, b: int, t: float, pos: str, runner: int, live: Sequence[int],
                     voices: int, tolerance: float, last_state: dict[int, str]) -> dict[int, str]:
    p = s.piece
    names = RANK_NAMES[voices]
    before, at = nc.chord_at(s.windows, t - CHORD_BEFORE), nc.chord_at(s.windows, t)
    states: dict[int, str] = {}
    for c in live:
        role, klass = p.bars[b][c].role, klass_of(c, runner, voices)
        hit = p.attack_at(c, t, tolerance)
        for r in (role, ALL_ROLES):
            cell = out.attack[(names[runner], names[c], klass, r, pos)]
            cell[0] += hit
            cell[1] += 1
        if before is None or at is None:
            continue
        for reading, triad in ((LEGAL_FULL, False), (LEGAL_TRIAD, True)):
            legal = _tie_legal(p.voices[c], t, before, at, triad)
            cell = out.legal[(names[runner], names[c], klass, role, reading, "tie_legal" if legal else "tie_illegal")]
            cell[0] += hit
            cell[1] += 1
        state = STATE_ATTACK if hit else classify_non_attack(p.voices[c], t, before, at, s.windows)
        states[c] = state
        if not hit:
            out.non_attack[(names[runner], names[c], klass, pos)][state] += 1
        if pos not in WINDOW_START_CLASSES:
            continue
        previous = last_state.get(c)
        if previous in (STATE_TIE, STATE_ATTACK):
            cell = out.after_last_live_window_start_state[(names[runner], names[c], f"after_{previous}")]
            cell[0] += hit
            cell[1] += 1
        last_state[c] = state if state in (STATE_ATTACK, STATE_REST, STATE_TIE) else "hold_other"
    return states


def _holders(states: dict[int, str], principal: int, secondary: int) -> str:
    held = [r for r in (principal, secondary) if states[r] in HOLD_STATES]
    return "both" if len(held) == 2 else "neither" if not held else (CLASS_PRINCIPAL if held[0] == principal
                                                                      else CLASS_SECONDARY)


def _exchange(out: ArticulationCounts, seat: str, runner: int, voices: int, states: dict[int, str],
              last_holders: str | None) -> str | None:
    """The hold exchange at N=3: the secondary's state given the principal's, and given who held at the previous position."""
    ranks = [r for r in range(voices) if r != runner]
    principal = next(r for r in ranks if klass_of(r, runner, voices) == CLASS_PRINCIPAL)
    secondaries = [r for r in ranks if klass_of(r, runner, voices) == CLASS_SECONDARY]
    if len(secondaries) != 1 or principal not in states or secondaries[0] not in states:
        return None
    secondary = secondaries[0]
    out.exchange[("given_principal_state", seat, states[principal])][states[secondary]] += 1
    if last_holders is not None:
        out.exchange[("given_previous_holders", seat, last_holders)][states[secondary]] += 1
    return _holders(states, principal, secondary)


def articulation_record(counts: ArticulationCounts) -> dict[str, object]:
    pooled: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for (_seat, _rank, after), (hits, n) in counts.after_last_live_window_start_state.items():
        pooled[after][0] += hits
        pooled[after][1] += n
    return {
        "after_last_live_window_start_state_pooled": {k: {"attacks": v[0], "n": v[1], "share": st.share(*v)}
                                                     for k, v in sorted(pooled.items())},
        "attack_share": {st.key_text(k): {"attacks": v[0], "n": v[1], "share": st.share(*v)}
                         for k, v in sorted(counts.attack.items())},
        "attack_given_tie_legality": {st.key_text(k): {"attacks": v[0], "n": v[1], "share": st.share(*v)}
                                      for k, v in sorted(counts.legal.items())},
        "non_attack_classes": {st.key_text(k): {"n": sum(v.values()), "shares": {c: st.share(x, sum(v.values()))
                                                                               for c, x in v.most_common()}}
                               for k, v in sorted(counts.non_attack.items())},
        "after_last_live_window_start_state": {st.key_text(k): {"attacks": v[0], "n": v[1], "share": st.share(*v)}
                                              for k, v in sorted(counts.after_last_live_window_start_state.items())},
    }


def exchange_record(counts: ArticulationCounts) -> dict[str, object]:
    """The hold exchange tables, each backed off to its runner seat and to the pooled table."""
    out: dict[str, object] = {}
    for table in ("given_principal_state", "given_previous_holders"):
        cells = {(seat, cond): dict(v) for (name, seat, cond), v in counts.exchange.items() if name == table}
        out[table] = st.backoff_table(cells, ("runner_seat", "condition"))
    return out


def attack_table_backoff(counts: ArticulationCounts) -> dict[str, object]:
    """sec 4.6: P(attack | tie legal, runner seat, rank, role), full labels, every position, backed off."""
    cells: dict[tuple[str, ...], dict[str, int]] = collections.defaultdict(lambda: {"attack": 0, "no_attack": 0})
    for (seat, rank, _klass, role, reading, legality), (hits, n) in counts.legal.items():
        if reading != LEGAL_FULL:
            continue
        cell = cells[(legality, seat, rank, role)]
        cell["attack"] += hits
        cell["no_attack"] += n - hits
    kept = {k: v for k, v in cells.items() if sum(v.values())}
    return st.backoff_table(kept, ("tie_legality", "runner_seat", "rank", "role"))


def density(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf3 m3_artic: sounding non-runner attacks per whole note in lone-runner bars (the last bar left out)."""
    names = RANK_NAMES[voices]
    rates: dict[tuple[str, ...], list[float]] = collections.defaultdict(list)
    for s in studied:
        p = s.piece
        for b in range(p.n_bars - 1):
            runner = p.lone_runner(b)
            if runner is None:
                continue
            for c in range(voices):
                cell = p.bars[b][c]
                if c == runner or cell.role == nc.ROLE_TACET:
                    continue
                rates[(names[runner], names[c], klass_of(c, runner, voices), cell.role)].append(len(cell.onsets) / p.bar_len)
    return {st.key_text(k): {"n": len(v), "q10_50_90": st.quantiles(v)} for k, v in sorted(rates.items())}


def downbeat_attack_palette(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf2 reviser/press_artic: palette metres, downbeats of lone-runner bars, C/H non-runners, strictly aligned."""
    names = RANK_NAMES[voices]
    cells: dict[tuple[str, ...], list[int]] = collections.defaultdict(lambda: [0, 0])
    for s in studied:
        p = s.piece
        if (p.time_num, p.time_den) not in PALETTE_METRES:
            continue
        for b in range(p.n_bars):
            runner = p.lone_runner(b)
            if runner is None:
                continue
            for c in range(voices):
                role = p.bars[b][c].role
                if c == runner or role not in (nc.ROLE_COMPANION, nc.ROLE_HELD):
                    continue
                cell = cells[(names[runner], names[c], role)]
                cell[0] += p.attack_at(c, b * p.bar_len)
                cell[1] += 1
    return {st.key_text(k): {"attacks": v[0], "n": v[1], "share": st.share(*v)} for k, v in sorted(cells.items())}


def _in_bar(onsets: Sequence[float], start: float) -> list[float]:
    """Onsets as offsets from `start`, on S0's onset grid so two voices' offsets compare exactly."""
    return [round(o - start, st.ONSET_PLACES) for o in onsets]


def co_attack(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf1 texture_extra: lone-runner bars whose two non-runners are both C. P(lower C attacks with the upper C)
    against the same piece's other bars of the same configuration, and against uniform chance."""
    assert voices == 3, "co_attack: the companion pair is read at three voices"
    names = RANK_NAMES[voices]
    obs, base, uniform = [0, 0], [0.0, 0], 0.0
    union: list[float] = []
    by_seat: dict[str, list[float]] = collections.defaultdict(lambda: [0, 0, 0.0, 0])
    for s in studied:
        p = s.piece
        bars = []
        for b in range(p.n_bars):
            runner = p.lone_runner(b)
            pair = [r for r in range(voices) if r != runner]
            if runner is not None and all(p.bars[b][r].role == nc.ROLE_COMPANION for r in pair):
                bars.append((b, runner, tuple(pair)))
        for b, runner, (upper, lower) in bars:
            a = _in_bar(p.bars[b][upper].onsets, b * p.bar_len)
            partner = set(_in_bar(p.bars[b][lower].onsets, b * p.bar_len))
            hits = sum(1 for o in a if o in partner)
            obs[0] += hits
            obs[1] += len(a)
            uniform += len(a) * min(1.0, len(partner) / (p.bar_len * SIXTEENTHS_PER_WHOLE))
            union.append(len(set(a) | partner) / (len(a) + len(partner)))
            cell = by_seat[names[runner]]
            cell[0] += hits
            cell[1] += len(a)
            others = [bb for bb, rr, _ in bars if bb != b and rr == runner]
            if not others:
                continue
            chance = statistics.mean(sum(1 for o in a if o in set(_in_bar(p.bars[bb][lower].onsets, bb * p.bar_len)))
                                     for bb in others)
            base[0] += chance
            base[1] += len(a)
            cell[2] += chance
            cell[3] += len(a)
    observed = obs[0] / obs[1] if obs[1] else None
    baseline = base[0] / base[1] if base[1] else None
    return {
        "bars": len(union), "observed": None if observed is None else round(observed, st.SHARE_PLACES),
        "same_configuration_other_bar_baseline": (None if baseline is None
                                                  else round(baseline, st.SHARE_PLACES)),
        "ratio_observed_to_baseline": (round(observed / baseline, st.SHARE_PLACES)
                                       if observed is not None and baseline else None),
        "uniform_chance": round(uniform / obs[1], st.SHARE_PLACES) if obs[1] else None,
        "union_over_sum_median": round(statistics.median(union), st.SHARE_PLACES) if union else None,
        "by_runner_seat": {k: {"observed": st.share(v[0], v[1]),
                               "baseline": round(v[2] / v[3], st.SHARE_PLACES) if v[3] else None,
                               "attacks_upper": v[1]} for k, v in sorted(by_seat.items())},
    }


def attack_totals(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """sec 4.6 Totals: per lone-runner bar, attacks per whole note by configuration (roles top->bass)."""
    names = RANK_NAMES[voices]
    totals: dict[tuple[str, ...], dict[str, list[float]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    by_role: dict[str, list[float]] = collections.defaultdict(list)
    for s in studied:
        p = s.piece
        for b in range(p.n_bars):
            for r in range(voices):
                if p.bars[b][r].role != nc.ROLE_TACET:
                    by_role[p.bars[b][r].role].append(len(p.bars[b][r].onsets) / p.bar_len)
            runner = p.lone_runner(b)
            if runner is None:
                continue
            config = "-".join(p.bars[b][r].role for r in range(voices))
            per_rank = [len(p.bars[b][r].onsets) / p.bar_len for r in range(voices)]
            for key in ((names[runner], config), (names[runner], ALL_ROLES)):
                cell = totals[key]
                cell["all_voices"].append(sum(per_rank))
                cell["non_runners"].append(sum(x for r, x in enumerate(per_rank) if r != runner))
                for r in range(voices):
                    cell[names[r]].append(per_rank[r])
    return {
        "unit": "attacks per whole note (a 4/4-bar equivalent)",
        "by_configuration": {st.key_text(k): {"bars": len(v["all_voices"]),
                                              **{name: {"mean": round(statistics.mean(xs), st.QUANTILE_PLACES),
                                                        "q10_50_90": st.quantiles(xs)}
                                                 for name, xs in v.items()}}
                             for k, v in sorted(totals.items())},
        "by_role_every_sounding_bar": {k: {"n": len(v), "q10_50_90": st.quantiles(v)} for k, v in sorted(by_role.items())},
    }
