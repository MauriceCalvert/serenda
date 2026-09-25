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

PLAN OPTIONS (sec 4.6; re-staged 2026-09-25 for S2, prelude_voices.md sec 10 S0). A plan's secondary has two
options at a position, attack or tie, and a tie only where it is legal; at an illegal position it attacks and
nothing is drawn. So the tables a plan draws from are re-read at LEGAL positions only (full labels), over
{attack, tie}: `tie` is tie_legal or held_into_new_chord_member (a held pc that is a member of the new chord),
and rest, suspension_legal and neither are no option -- EXCLUDED and counted, never folded into tie
(`texture_grammar_stats`, the plan vocabulary). A plan seats a companion as C or H, never R' (sec 8 item 4), so a
row whose COUNTED voice is R' is excluded and counted too, never pooled into a parent a C or H cell backs off to --
as the density and all-voice downbeat readings exclude it. The hold exchange is re-read on the same rows (the
secondary's own legality and role), its conditions left as measured, and its backoff chain is ROOTED at the
plan-option table's root, the tie_legal level, so the two tables share one root (`plan_options_record`). The
measured exchange, which mixes legal and illegal positions, is staged beside it unchanged.
"""
from __future__ import annotations

import bisect
import collections
import statistics
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Mapping, Sequence

import nvoice_corpus as nc
import texture_grammar_stats as st
from texture_grammar_clock import RANK_NAMES
from nvoice_rank import CLASS_PRINCIPAL, CLASS_SECONDARY   # the companion class has ONE home
from texture_grammar_roles import EXCLUDED_ROLES, PALETTE_METRES, PLAN_ROLES, Studied, klass_of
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
LEGALITY_LEGAL = "tie_legal"
LEGALITY_ILLEGAL = "tie_illegal"
LEGALITY_READINGS = ((LEGAL_FULL, False), (LEGAL_TRIAD, True))    # (reading, triad only)
OPTION_ATTACK = STATE_ATTACK
OPTION_TIE = "tie"
PLAN_OPTIONS = (OPTION_ATTACK, OPTION_TIE)                         # sec 4.6: a secondary attacks or ties
TIE_STATES = (STATE_TIE, STATE_INTO_MEMBER)                        # the plan's tie: a held pc of the new chord
EXCLUDED_STATES = (STATE_REST, STATE_SUSPENSION, STATE_NEITHER)    # no plan option holds them
EXCHANGE_TABLES = ("given_principal_state", "given_previous_holders")
EXCHANGE_VARIABLES = ("runner_seat", "condition")
PLAN_OPTION_VARIABLES = ("runner_seat", "rank", "role")
PLAN_OPTION_POSITIONS = ("LEGAL tie positions only (full labels, the voice's own legality): at an illegal position "
                         "a plan's secondary attacks and nothing is drawn, so it is not read")
PLAN_OPTION_VOICES = ("the counted voice's own role is in the plan vocabulary (C or H); a row whose counted voice is "
                      "R' is excluded and counted (`excluded_voice_rows`), never pooled into a parent a C or H cell "
                      "backs off to (sec 8 item 4)")
SHARED_ROOT_NAME = "plan_options.attack_given_tie_legal (all): the tie_legal level"
# The roles module's excluded roles less T: R' (sec 8 item 4), the one excluded role a SOUNDING non-runner holds.
# T is silent, so every reading here, which reads live voices alone, never meets it; a T reaching one would be
# refused by name (`st.keeps`), never dropped.
SOUNDING_EXCLUDED_ROLES = tuple(r for r in EXCLUDED_ROLES if r != nc.ROLE_TACET)
DENSITY_BANDED_ROLE = nc.ROLE_COMPANION     # the density plan vocabulary bands C alone (H's attacks are its rule's)
DENSITY_POPULATION = ("sounding non-runner voice-bars of lone-runner bars, the last bar left out; a T voice-bar is "
                      "silent, so it is outside the population, not excluded")
ALL_METRES = "all_metres"
BAR_SOLO = "solo_no_live_non_runner"
BAR_OUTSIDE_VOCABULARY = "non_runner_outside_plan_vocabulary"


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
    """The seven tallies one `articulation` pass fills: five measured, and the two plan-option re-reads. A share cell
    is [hits, n]; a distribution cell is a Counter over its category. Each key tuple is written out beside its
    field."""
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
    # PLAN OPTIONS (module docstring), read at LEGAL positions only, so every key opens with the legality token
    # `plan_options_record` refuses anything but LEGALITY_LEGAL in:
    # (legality, runner seat, live non-runner rank, role) -> that voice's state counts
    legal_states: dict[tuple[str, ...], collections.Counter] = field(
        default_factory=lambda: collections.defaultdict(collections.Counter))
    # (legality, table name, runner seat, condition, the secondary's role) -> the secondary's state counts at ITS
    # legal positions
    exchange_legal: dict[tuple[str, ...], collections.Counter] = field(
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
            roles = {c: p.bars[b][c].role for c in live}
            for off, pos in positions:
                t = b * p.bar_len + off
                if runner_attack_only and not p.attack_at(runner, t, tolerance):
                    continue
                states, legal = _position_states(out, s=s, b=b, t=t, pos=pos, runner=runner, live=live, voices=voices,
                                                 tolerance=tolerance, last_state=last_state)
                last_holders = (_exchange(out, seat=seat, runner=runner, voices=voices, states=states, legal=legal,
                                          roles=roles, last_holders=last_holders) if voices >= 3 else None)
    return out


def _position_states(out: ArticulationCounts, *, s: Studied, b: int, t: float, pos: str, runner: int,
                     live: Sequence[int], voices: int, tolerance: float,
                     last_state: dict[int, str]) -> tuple[dict[int, str], dict[int, bool]]:
    """Every live non-runner's state at one position, and whether a tie is legal for it there (full labels)."""
    p = s.piece
    names = RANK_NAMES[voices]
    before, at = nc.chord_at(s.windows, t - CHORD_BEFORE), nc.chord_at(s.windows, t)
    states: dict[int, str] = {}
    legal_full: dict[int, bool] = {}
    for c in live:
        role, klass = p.bars[b][c].role, klass_of(c, runner, voices)
        hit = p.attack_at(c, t, tolerance)
        for r in (role, ALL_ROLES):
            cell = out.attack[(names[runner], names[c], klass, r, pos)]
            cell[0] += hit
            cell[1] += 1
        if before is None or at is None:
            continue
        legal = {reading: _tie_legal(p.voices[c], t, before, at, triad) for reading, triad in LEGALITY_READINGS}
        for reading, _triad in LEGALITY_READINGS:
            cell = out.legal[(names[runner], names[c], klass, role, reading, _legality(legal[reading]))]
            cell[0] += hit
            cell[1] += 1
        state = STATE_ATTACK if hit else classify_non_attack(p.voices[c], t, before, at, s.windows)
        states[c] = state
        legal_full[c] = legal[LEGAL_FULL]
        if legal[LEGAL_FULL]:
            out.legal_states[(LEGALITY_LEGAL, names[runner], names[c], role)][state] += 1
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
    return states, legal_full


def _legality(legal: bool) -> str:
    return LEGALITY_LEGAL if legal else LEGALITY_ILLEGAL


def _holders(states: dict[int, str], principal: int, secondary: int) -> str:
    held = [r for r in (principal, secondary) if states[r] in HOLD_STATES]
    return "both" if len(held) == 2 else "neither" if not held else (CLASS_PRINCIPAL if held[0] == principal
                                                                      else CLASS_SECONDARY)


def _exchange(out: ArticulationCounts, *, seat: str, runner: int, voices: int, states: Mapping[int, str],
              legal: Mapping[int, bool], roles: Mapping[int, str], last_holders: str | None) -> str | None:
    """The hold exchange at N=3: the secondary's state given the principal's, and given who held at the previous
    position -- every position, and again at the secondary's LEGAL positions alone, keyed by its role (the
    plan-option re-read, which excludes an R' secondary by that role)."""
    ranks = [r for r in range(voices) if r != runner]
    principal = next(r for r in ranks if klass_of(r, runner, voices) == CLASS_PRINCIPAL)
    secondaries = [r for r in ranks if klass_of(r, runner, voices) == CLASS_SECONDARY]
    if len(secondaries) != 1 or principal not in states or secondaries[0] not in states:
        return None
    secondary = secondaries[0]
    given_principal, given_previous = EXCHANGE_TABLES
    conditions = [(given_principal, states[principal])]
    conditions += [] if last_holders is None else [(given_previous, last_holders)]
    for table, condition in conditions:
        out.exchange[(table, seat, condition)][states[secondary]] += 1
    for table, condition in conditions if legal[secondary] else []:
        out.exchange_legal[(LEGALITY_LEGAL, table, seat, condition, roles[secondary])][states[secondary]] += 1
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
    for table in EXCHANGE_TABLES:
        cells = {(seat, cond): dict(v) for (name, seat, cond), v in counts.exchange.items() if name == table}
        out[table] = st.backoff_table(cells, EXCHANGE_VARIABLES)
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


def _legal_rows(counts: Mapping[tuple[str, ...], Mapping[str, int]], *,
                what: str) -> dict[tuple[str, ...], dict[str, int]]:
    """Rows recorded at a LEGAL position, the legality token stripped. Any other token is refused: an illegal
    position has no plan option to draw, so it never enters a plan-option table."""
    illegal = sorted(st.key_text(k) for k in counts if k[0] != LEGALITY_LEGAL)
    assert not illegal, (f"{what}: rows {illegal} are not at a legal tie position; the plan-option tables read "
                         f"legal positions only (an illegal position is an attack, with no draw)")
    return {k[1:]: _as_options(v) for k, v in counts.items()}


def _voice_rows(rows: Mapping[tuple[str, ...], Mapping[str, int]], *,
                what: str) -> tuple[dict[tuple[str, ...], dict[str, int]], dict[str, int]]:
    """PLAN_OPTION_VOICES: the rows whose LAST key value -- the counted voice's own role -- is in the plan vocabulary,
    and the rows of an excluded role, counted by that role."""
    kept: dict[tuple[str, ...], dict[str, int]] = {}
    excluded: collections.Counter = collections.Counter()
    for key, cell in rows.items():
        if st.keeps(key[-1], vocabulary=PLAN_ROLES, excluded=SOUNDING_EXCLUDED_ROLES, where=f"{what} voice role"):
            kept[key] = dict(cell)
            continue
        excluded[key[-1]] += sum(cell.values())
    return kept, dict(sorted(excluded.items()))


def _as_options(states: Mapping[str, int]) -> dict[str, int]:
    """A position's states in the plan's option names: attack, tie (either tie state), the excluded states as they
    are. An unknown state stays itself, for `vocabulary_split` to refuse by name."""
    out: collections.Counter = collections.Counter()
    for state, n in states.items():
        out[OPTION_TIE if state in TIE_STATES else state] += n
    return dict(out)


def plan_options_record(counts: ArticulationCounts) -> dict[str, object]:
    """sec 4.6's options at LEGAL positions (module docstring, PLAN OPTIONS): P(attack | tie legal, runner seat,
    rank, role) over {attack, tie}, a C or H voice's rows alone, and the hold exchange re-read on a C or H
    secondary's legal rows, its chain rooted at that table's root -- the tie_legal level -- so the two share one
    root."""
    what = "plan_options.attack_given_tie_legal"
    legal, excluded_voices = _voice_rows(_legal_rows(counts.legal_states, what=what), what=what)
    shared = st.shared_root(legal, name=SHARED_ROOT_NAME, vocabulary=PLAN_OPTIONS, excluded=EXCLUDED_STATES)
    exchange = _legal_rows(counts.exchange_legal, what="plan_options.hold_exchange")
    return {
        "positions": PLAN_OPTION_POSITIONS, "voices": PLAN_OPTION_VOICES,
        "options": {OPTION_ATTACK: [STATE_ATTACK], OPTION_TIE: list(TIE_STATES)},
        "attack_given_tie_legal": {"excluded_voice_rows": excluded_voices,
                                   **st.vocabulary_table(legal, PLAN_OPTION_VARIABLES, vocabulary=PLAN_OPTIONS,
                                                         excluded=EXCLUDED_STATES)},
        "hold_exchange": {name: _hold_exchange({k[1:]: v for k, v in exchange.items() if k[0] == name},
                                               name=name, shared=shared)
                          for name in EXCHANGE_TABLES},
    }


def _hold_exchange(rows: Mapping[tuple[str, ...], Mapping[str, int]], *, name: str,
                   shared: st.SharedRoot) -> dict[str, object]:
    """One legal-only exchange table: (runner seat, condition, the secondary's role) rows, an R' secondary's
    excluded and counted, the role then dropped from the key (the exchange conditions on seat and condition)."""
    kept, excluded_voices = _voice_rows(rows, what=f"plan_options.hold_exchange.{name}")
    cells: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    for key, cell in kept.items():
        cells[key[:-1]].update(cell)
    return {"excluded_voice_rows": excluded_voices,
            **st.vocabulary_table({k: dict(v) for k, v in cells.items()}, EXCHANGE_VARIABLES,
                                  vocabulary=PLAN_OPTIONS, excluded=EXCLUDED_STATES, root=shared)}


def _density_rows(studied: Sequence[Studied], voices: int) -> list[tuple[tuple[str, str, str, str], float]]:
    """((runner seat, rank, klass, role), attacks per whole note) for every sounding non-runner of a lone-runner bar,
    the last bar left out."""
    names = RANK_NAMES[voices]
    rows: list[tuple[tuple[str, str, str, str], float]] = []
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
                rows.append(((names[runner], names[c], klass_of(c, runner, voices), cell.role),
                             len(cell.onsets) / p.bar_len))
    return rows


def density(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf3 m3_artic: sounding non-runner attacks per whole note in lone-runner bars (the last bar left out)."""
    rates: dict[tuple[str, ...], list[float]] = collections.defaultdict(list)
    for key, rate in _density_rows(studied, voices):
        rates[key].append(rate)
    return {st.key_text(k): {"n": len(v), "q10_50_90": st.quantiles(v)} for k, v in sorted(rates.items())}


def density_plan_vocabulary(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """The density table read over the plan vocabulary (module docstring, PLAN OPTIONS; `texture_grammar_stats`),
    staged as its own table beside `density`: C-only bands, by (runner seat, class) and by class, the
    attacks-per-bar referent a planned voice is compared with (in a 4/4 bar, attacks per whole note ARE attacks per
    bar). H is in the vocabulary but has no band -- its attacks are its strike rule's -- and R' is excluded (sec 8
    item 4), never folded into C; both are counted."""
    by_seat: dict[str, list[float]] = collections.defaultdict(list)
    by_class: dict[str, list[float]] = collections.defaultdict(list)
    unbanded: dict[bool, collections.Counter] = {True: collections.Counter(), False: collections.Counter()}
    for (seat, _rank, klass, role), rate in _density_rows(studied, voices):
        kept = st.keeps(role, vocabulary=PLAN_ROLES, excluded=SOUNDING_EXCLUDED_ROLES, where="density_plan_vocabulary")
        if role != DENSITY_BANDED_ROLE:
            unbanded[kept][role] += 1
            continue
        by_seat[st.key_text((seat, klass))].append(rate)
        by_class[klass].append(rate)
    return {"unit": "attacks per whole note (a 4/4 bar: attacks per bar)", "population": DENSITY_POPULATION,
            "banded_role": DENSITY_BANDED_ROLE, "vocabulary": list(PLAN_ROLES),
            "excluded": list(SOUNDING_EXCLUDED_ROLES),
            "by_runner_seat_and_class": {k: {"n": len(v), "q10_50_90": st.quantiles(v)}
                                         for k, v in sorted(by_seat.items())},
            "by_class": {k: {"n": len(v), "q10_50_90": st.quantiles(v)} for k, v in sorted(by_class.items())},
            "voice_bars_not_banded": {"in_vocabulary": dict(sorted(unbanded[True].items())),
                                      "excluded": dict(sorted(unbanded[False].items()))}}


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


def downbeat_attack_all_voice(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """The DENSITY-WALL referent (sec 11 risk 2; sec 10 S2, "planned all-voice downbeat attack share <= Bach + 2
    SE"): at the downbeat of a lone-runner body bar (the last bar, the close, is left out), which sounding voices
    strike it, POOLED over voices, the runner included. Strictly aligned, as `downbeat_attack_palette` is -- which
    is a different reading, not a split of this one: per (runner seat, rank, role) over C/H non-runners, palette
    metres only, the last bar and R'-bars kept, the runner never counted. A bar is read only when it has a live
    non-runner and every live non-runner is in the plan vocabulary (C or H): a solo bar (no companion strikes with
    the runner) and a bar with an R' non-runner are excluded and counted. Three readings per metre: every sounding
    voice, the runner included (`all_voices`, the referent sec 10 S2's "all-voice downbeat attack share" names);
    the non-runners alone (`non_runners`); and the bars in which every sounding voice strikes (`every_voice_bars`),
    both staged beside it."""
    cells: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    excluded: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        p = s.piece
        metre = f"{p.time_num}/{p.time_den}"
        for b in range(p.n_bars - 1):
            runner = p.lone_runner(b)
            if runner is None:
                continue
            live = [c for c in range(voices) if c != runner and p.bars[b][c].role != nc.ROLE_TACET]
            kept = [st.keeps(p.bars[b][c].role, vocabulary=PLAN_ROLES, excluded=SOUNDING_EXCLUDED_ROLES,
                             where=f"downbeat_attack_all_voice {p.key.label} bar {b + 1}") for c in live]
            reason = BAR_SOLO if not live else BAR_OUTSIDE_VOCABULARY if not all(kept) else None
            if reason is not None:
                excluded[metre][reason] += 1
                continue
            hits = [p.attack_at(c, b * p.bar_len) for c in live]
            lead = p.attack_at(runner, b * p.bar_len)
            for key in (metre, ALL_METRES):
                cells[key].update({"voice_attacks": lead + sum(hits), "voices": 1 + len(hits),
                                   "non_runner_attacks": sum(hits), "non_runners": len(hits),
                                   "wall_bars": int(lead and all(hits)), "bars": 1})
    keys = set(cells) | set(excluded) | ({ALL_METRES} if cells or excluded else set())
    return {key: {"all_voices": {"attacks": v["voice_attacks"], "n": v["voices"],
                                 "share": st.share(v["voice_attacks"], v["voices"])},
                  "non_runners": {"attacks": v["non_runner_attacks"], "n": v["non_runners"],
                                  "share": st.share(v["non_runner_attacks"], v["non_runners"])},
                  "every_voice_bars": {"bars": v["wall_bars"], "n": v["bars"],
                                       "share": st.share(v["wall_bars"], v["bars"])},
                  "bars_excluded": dict(sorted(_excluded_for(excluded, key).items()))}
            for key, v in ((k, cells.get(k, collections.Counter())) for k in sorted(keys))}


def _excluded_for(excluded: Mapping[str, collections.Counter], key: str) -> collections.Counter:
    """One metre's excluded bars, or every metre's pooled under ALL_METRES."""
    if key != ALL_METRES:
        return excluded.get(key, collections.Counter())
    total: collections.Counter = collections.Counter()
    for counter in excluded.values():
        total.update(counter)
    return total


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
