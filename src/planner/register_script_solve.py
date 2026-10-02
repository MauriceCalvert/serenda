"""The register DP: place every span's octave to minimise total register cost, globally
(register_authority_specs.md S4.4).

State is the per-span placement VECTOR (one seat per sounding voice); a Viterbi over the span
chain finds the minimum-cost placement. Costs are CO-EQUAL unit costs in semitones (no weights,
D016): node = sum |seat - home_seat| (+ event target, + whatever the window sounds ABOVE the
frame's apex ceiling), edge = seam displacement between spans sharing a voice (the SEPARATION term
once proposed beside it is REFUTED, below).

The ceiling term is the apex-supremacy obligation priced where the seat is CHOSEN. It used to be
checked only afterwards, by `plan_invariants_register`, and repaired by the ladder -- and the
ladder's first rung drops the top candidate from EVERY span, which was harmless while a span had
one candidate and is a demolition once it has three: invention C/1000, one apex breach of a
single semitone at bar 16, came back from rung 1 with nine seam-reach violations and refused.
A seat the plan cannot prove is not a seat to take (L030); the ladder repairs what no choice
could have avoided, not what the chooser was blind to.

REFUTED, and recorded so it is not re-proposed: an EDGE term pricing the change in the two
voices' SEPARATION -- Bob's *"nothing keeps the gap between the hands steady"* (#0466) read
literally as a cost. It was built and measured. The seats quantise to root octaves, so a gap can
only be 12 or 24; the frame's mined homes are 15.5 apart, so in a key whose roots fall either
side of them the two hands round in opposite directions and the natural gap is 12. Forcing 24
there costs the upper voice a whole octave: on invention C/1000 the G area went from (67, 55) to
(79, 55), and v0's bar-16 subject then sounded to 86 against an apex ceiling of 85 -- a plan the
ladder could not prove and, after its first rung, nine seam-reach violations and a refused seed.
The gap is an OUTCOME of where each hand lives, never an input. And the consolation that followed
-- "steadiness comes from the seat obeying the plan, which is S4's work" -- is refuted too
(#0521): measured against the mined slice's own `gap_q`, master already lands inside half a
semitone of Bach at p10 and p50 and seating the entries from this plan moves both about two
semitones WIDER, while Bach's own gap swings ~14 semitones inside one piece. There is no
steadiness for the seat to deliver, and no reading of the gap -- as a cost here, or as a target
at S4 -- is to be re-proposed off Bob's sentence alone.

The tie-break is the TOTAL lexicographic order (total_cost, seat-sum,
index-sum) -- all three additive, so Viterbi keeps optimal substructure and the result matches
brute-force exactly (E005 property test). Deterministic, integer, RNG-free (A005). A tacet gap
(a voice absent between two spans) has NO seam edge -- re-entry is an entry event, not a
continuation (design S4.3). A bar whose walk the texture seats T (a D.solo's, prelude_voices.md
S10 S1.4 B3) keeps that promise as a VOICELESS node (`register_script_costs_spans.tacet_nodes`): its one
empty state shares no voice with either neighbour, so no edge crosses it wherever it sits in the
chain. The assembly fills each span's bars with the seated window; voices and bars no span covers
stay None (TACET, never forward-filled).

At N >= 3 (KB3.8a.2) a span seating a secondary is solved as JOINT nodes, one per chord window
(`planner.register_secondary_nodes`, the harvested S2.12 shape): the state holds the principal and the secondary, a
later window carries the principal pinned to its w=0 seat, and a part that is the secondary in one span and the
principal in the next is EDGE-COUPLED across the swap (it is one voice: the ledger's reach rows judge that seam
whenever both bars are scripted), where at N=2 the walk's index changes at a swap and the edge drops.

The S1.0 hooks (prelude_voices.md S10 C11): a span's `admissible` removes nodes and its
`edge_admissible` transitions into it -- they narrow what the DP may choose -- while its
`free_voices` narrows what it PRICES, the node cost counting only the voices it names (the
tie-breaks still read every seat). All three are None at S1.0, where the solve is the unhooked
one. A span they leave with no node is an L030 refusal naming its bars, voices, candidates and
the rows its nodes failed; one with no transition from the span before it names both spans
(RQ12) -- never the TypeError or ValueError an empty span used to surface as.
"""
import itertools
from fractions import Fraction
from types import MappingProxyType

from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           HarmonicGrid, Scoring)
from common.domain_register import BarWindow, RegisterEvent, RegisterFrame, RegisterScript
from planner.register_later_windows import with_later_windows
from planner.register_script_costs import DPSpan, edge_failures
from planner.register_script_costs_spans import build_dp_spans


def _seats(span: DPSpan, state: tuple[int, ...]) -> dict[int, int]:
    return {v: span.candidates[v][state[i]] for i, v in enumerate(span.voices)}


def _span_value(span: DPSpan, state: tuple[int, ...],
                seats: dict[int, int]) -> tuple[int, int, int]:
    """(node cost over the span's FREE voices, seat-sum, index-sum): the tie-breaks read every seat."""
    free = span.voices if span.free_voices is None else span.free_voices
    node = sum(abs(seats[v] - span.home_seat[v]) for v in free)
    node += sum(abs(seats[v] - span.event_target[v])
                for v in free if v in span.event_target)
    node += sum(max(0, span.window[v][seats[v]][1] - span.ceiling[v])
                for v in free if v in span.ceiling)
    return (node, sum(seats.values()), sum(state))


def _edge_cost(seats_a: dict[int, int], seats_b: dict[int, int]) -> int:
    return sum(abs(seats_a[v] - seats_b[v]) for v in seats_a if v in seats_b)


def _failed_rows(span: DPSpan, state: tuple[int, ...]) -> tuple[str, ...]:
    """The rows *state*'s node fails, as the span's `admissible` hook names them (() with no hook)."""
    if span.admissible is None:
        return ()
    rows = span.admissible(MappingProxyType(_seats(span, state)))
    assert isinstance(rows, tuple), (
        f"DPSpan bars {span.bars}: the admissible hook returned {rows!r}; it must return the tuple of the row "
        f"names the node fails, () when it passes -- a bool would admit every node it means to refuse.")
    return rows


def _states(span: DPSpan) -> list[tuple[int, ...]]:
    """The span's ADMISSIBLE states: the candidate product, less every node its `admissible` hook refuses.
    None left is an L030 refusal naming the span and the rows its nodes failed (RQ12) -- it used to
    surface as a TypeError at the next span (`best` None) or a ValueError at the last (`min` of nothing)."""
    verdicts = [(s, _failed_rows(span, s))
                for s in itertools.product(*(range(len(span.candidates[v])) for v in span.voices))]
    states = [s for s, rows in verdicts if not rows]
    assert states, (
        f"register DP (L030): bars {span.bars} have NO admissible seat for voices {span.voices} "
        f"(chord window {span.chord_window}; candidates {span.candidates}; failing rows "
        f"{sorted({r for _s, rows in verdicts for r in rows})}) -- "
        f"a voice has no candidate or every node fails a row. The plan cannot place this span; refuse it "
        f"upstream, never seat outside the rows.")
    return states


def _edge_allowed(span: DPSpan, prev: dict[int, int], cur: dict[int, int]) -> bool:
    """The span's `edge_admissible` verdict on one transition, over read-only seats."""
    allowed = span.edge_admissible(MappingProxyType(prev), MappingProxyType(cur))
    assert isinstance(allowed, bool), (
        f"DPSpan bars {span.bars}: the edge_admissible hook returned {allowed!r}; it must return a bool.")
    return allowed


def _best_entry(*, prior: dict, span: DPSpan, seats: dict[int, int],
                value: tuple[int, int, int]) -> tuple | None:
    """The cheapest (total, predecessor state) into *seats* over the transitions `edge_admissible` allows,
    under the total lexicographic tie-break; None when it allows none (the state is unreachable)."""
    best: tuple | None = None
    for pstate, (pval, pseats, _b) in prior.items():
        if span.edge_admissible is not None and not _edge_allowed(span, pseats, seats):
            continue
        total = (pval[0] + _edge_cost(pseats, seats) + value[0],
                 pval[1] + value[1], pval[2] + value[2])
        if best is None or (total, pstate) < (best[0], best[1]):
            best = (total, pstate)
    return best


def solve_placements(spans: tuple[DPSpan, ...]) -> tuple[dict[int, int], ...]:
    """The min-cost placement chain: per span, {voice: seat}. Viterbi over the vector state."""
    if not spans:
        return ()
    tables: list[dict] = []
    first = {state: (_span_value(spans[0], state, _seats(spans[0], state)),
                     _seats(spans[0], state), None)
             for state in _states(spans[0])}
    tables.append(first)
    for prev_span, span in zip(spans, spans[1:]):
        cur: dict = {}
        for state in _states(span):
            seats = _seats(span, state)
            best = _best_entry(prior=tables[-1], span=span, seats=seats, value=_span_value(span, state, seats))
            if best is not None:
                cur[state] = (best[0], seats, best[1])
        assert cur, (
            f"register DP (L030): no admissible transition from bars {prev_span.bars} into bars {span.bars} "
            f"(windows {prev_span.chord_window} -> {span.chord_window}; voices {span.voices}; failing edge rows "
            f"{edge_failures(span=span, prevs=[v[1] for v in tables[-1].values()], curs=[_seats(span, s) for s in _states(span)])}"
            f") -- the span's edge_admissible hook refused every seat pair. The plan "
            f"cannot join these spans; refuse it upstream, never seat outside the hook.")
        tables.append(cur)
    return _backtrack(spans=spans, tables=tables)


def _backtrack(*, spans: tuple[DPSpan, ...], tables: list[dict]) -> tuple[dict[int, int], ...]:
    state, _ = min(tables[-1].items(), key=lambda kv: (kv[1][0], kv[0]))
    chain: list[dict[int, int]] = []
    for i in range(len(spans) - 1, -1, -1):
        value, seats, back = tables[i][state]
        chain.append(seats)
        state = back
    chain.reverse()
    return tuple(chain)


def solve_register_script(*, frame: RegisterFrame, events: tuple[RegisterEvent, ...],
                          figurations: list[FigurationSpec], entries: list[EntrySpec],
                          episodes: list[EpisodeSpec], grid: HarmonicGrid | None,
                          scoring: Scoring, total_bars: int, bar_length: Fraction,
                          pair: GeneratedSubjectPair | None = None) -> RegisterScript:
    """Solve the whole-piece per-bar per-voice register script over the span chain, and state each split
    spun bar's later principal windows on it (`register_later_windows`, S1.0 C12).

    The solved WINDOWS depend on the span chain and the frame alone -- `events` is carried onto
    the script for the ledger and the window() guard, and no cost reads it -- which is why the
    entry seat can solve this before the harmonic grid the gather event is read from exists."""
    spans = build_dp_spans(frame=frame, figurations=figurations, entries=entries,
                           episodes=episodes, grid=grid, scoring=scoring, bar_length=bar_length,
                           pair=pair)
    script = assemble_script(spans=spans, chosen=solve_placements(spans), events=events, scoring=scoring,
                             total_bars=total_bars)
    return with_later_windows(script=script, figurations=figurations, grid=grid, scoring=scoring,
                              bar_length=bar_length)


def assemble_script(*, spans: tuple[DPSpan, ...], chosen: tuple[dict[int, int], ...],
                    events: tuple[RegisterEvent, ...], scoring: Scoring,
                    total_bars: int) -> RegisterScript:
    """Fill each span's bars with its seated window; uncovered voice/bars stay None (TACET). A joint node's later
    chord window (KB3.8a.2) writes its FREE voices -- the secondaries -- into the script's later windows, never its
    carried principal (whose later windows are `with_later_windows`' derivation)."""
    bars: dict[int, list] = {v: [None] * total_bars for v in scoring.assignments}
    later: dict[tuple[int, int, int], BarWindow] = {}
    for span, seats in zip(spans, chosen):
        for voice in (span.voices if span.chord_window == 0 else span.secondaries):
            lo, hi = span.window[voice][seats[voice]]
            window = BarWindow(target=seats[voice], lo=lo, hi=hi)
            if span.chord_window:
                later[(voice, span.bars[0], span.chord_window)] = window
                continue
            for bar in span.bars:
                if 1 <= bar <= total_bars:
                    bars[voice][bar - 1] = window
    return RegisterScript(bars={v: tuple(w) for v, w in bars.items()}, events=events, later=later)
