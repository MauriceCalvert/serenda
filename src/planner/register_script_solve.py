"""The register DP: place every span's octave to minimise total register cost, globally
(register_authority_specs.md S4.4).

State is the per-span placement VECTOR (one seat per sounding voice); a Viterbi over the span
chain finds the minimum-cost placement. Costs are CO-EQUAL unit costs in semitones (no weights,
D016): node = sum |seat - home_seat| (+ event target, + whatever the window sounds ABOVE the
frame's apex ceiling), edge = seam displacement between spans sharing a voice PLUS the change in
their SEPARATION.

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
continuation (design S4.3). The assembly fills each span's bars with the seated window; voices
and bars no span covers stay None (TACET, never forward-filled).
"""
import itertools
from fractions import Fraction

from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           HarmonicGrid, Scoring)
from common.domain_register import BarWindow, RegisterEvent, RegisterFrame, RegisterScript
from planner.register_script_costs import DPSpan, build_dp_spans


def _seats(span: DPSpan, state: tuple[int, ...]) -> dict[int, int]:
    return {v: span.candidates[v][state[i]] for i, v in enumerate(span.voices)}


def _span_value(span: DPSpan, state: tuple[int, ...],
                seats: dict[int, int]) -> tuple[int, int, int]:
    node = sum(abs(seats[v] - span.home_seat[v]) for v in span.voices)
    node += sum(abs(seats[v] - span.event_target[v])
                for v in span.voices if v in span.event_target)
    node += sum(max(0, span.window[v][seats[v]][1] - span.ceiling[v])
                for v in span.voices if v in span.ceiling)
    return (node, sum(seats.values()), sum(state))


def _edge_cost(seats_a: dict[int, int], seats_b: dict[int, int]) -> int:
    return sum(abs(seats_a[v] - seats_b[v]) for v in seats_a if v in seats_b)


def _states(span: DPSpan) -> list[tuple[int, ...]]:
    return list(itertools.product(*(range(len(span.candidates[v])) for v in span.voices)))


def solve_placements(spans: tuple[DPSpan, ...]) -> tuple[dict[int, int], ...]:
    """The min-cost placement chain: per span, {voice: seat}. Viterbi over the vector state."""
    if not spans:
        return ()
    tables: list[dict] = []
    first = {state: (_span_value(spans[0], state, _seats(spans[0], state)),
                     _seats(spans[0], state), None)
             for state in _states(spans[0])}
    tables.append(first)
    for span in spans[1:]:
        prior = tables[-1]
        cur: dict = {}
        for state in _states(span):
            seats = _seats(span, state)
            sv = _span_value(span, state, seats)
            best: tuple | None = None
            for pstate, (pval, pseats, _b) in prior.items():
                total = (pval[0] + _edge_cost(pseats, seats) + sv[0],
                         pval[1] + sv[1], pval[2] + sv[2])
                if best is None or (total, pstate) < (best[0], best[1]):
                    best = (total, pstate)
            cur[state] = (best[0], seats, best[1])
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
    """Solve the whole-piece per-bar per-voice register script over the span chain.

    The solved WINDOWS depend on the span chain and the frame alone -- `events` is carried onto
    the script for the ledger and the window() guard, and no cost reads it -- which is why the
    entry seat can solve this before the harmonic grid the gather event is read from exists."""
    spans = build_dp_spans(frame=frame, figurations=figurations, entries=entries,
                           episodes=episodes, grid=grid, scoring=scoring, bar_length=bar_length,
                           pair=pair)
    chosen = solve_placements(spans)
    return assemble_script(spans=spans, chosen=chosen, events=events, scoring=scoring,
                           total_bars=total_bars)


def assemble_script(*, spans: tuple[DPSpan, ...], chosen: tuple[dict[int, int], ...],
                    events: tuple[RegisterEvent, ...], scoring: Scoring,
                    total_bars: int) -> RegisterScript:
    """Fill each span's bars with its seated window; uncovered voice/bars stay None (TACET)."""
    bars: dict[int, list] = {v: [None] * total_bars for v in scoring.assignments}
    for span, seats in zip(spans, chosen):
        for voice in span.voices:
            lo, hi = span.window[voice][seats[voice]]
            window = BarWindow(target=seats[voice], lo=lo, hi=hi)
            for bar in span.bars:
                if 1 <= bar <= total_bars:
                    bars[voice][bar - 1] = window
    return RegisterScript(bars={v: tuple(w) for v, w in bars.items()}, events=events)
