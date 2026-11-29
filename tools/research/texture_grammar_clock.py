# lawcheck: M008 analysis tool -- the S0 texture grammar's runner CLOCK: one function per statistic (runner sets, turns, owner change, tenure, the late-shortening test), read into one report
"""texture_grammar_clock -- WHO runs, and how long, over a population of selected N-voice pieces.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 3.2 (Owner change), sec 3.5 (Clock), sec 4.4
(the turn ratio, halving) and sec 10 S0. It ratifies wf3 `m1_clock.py` on the shared geometry
(`nvoice_corpus`): R1 runners per bar, rank = the voice's piece-median rank (0 = top).

The NON-TRADING CLASS is NOT here. Sec 4.3/4.4 decide it once for all N, from the DESIGN population's
pooled rate, so it cannot be a per-population statistic: `mine_texture_grammar.non_trading_class` is the
one definition and `non_trading.yaml` the one artefact. A within-population copy of the test used to be
staged inside `clock.yaml` and DISAGREED with it (it read lute's own near-zero rate as the reference, so
BWV 995/997/999 were not in its class, and it put BWV 847.1 in for motion2 alone); it is deleted. The
per-piece counts this report stages (`per_piece`) are what that class is computed from.

Definitions (wf3 m1_clock, unchanged):
  * a LONE-runner bar has exactly one R1 runner;
  * an OWNER CHANGE is counted over adjacent lone-runner bar pairs, the chain reset by any non-lone bar;
    a pair is EARLY when its second bar index is below `press` x the piece's bars (the engine's authored
    `swap_halves_at`), else LATE; its position quintile is int(5 x bar / bars);
  * a TURN is a maximal run of one lone owner, broken by any non-lone bar; its third is int(3 x start / bars).

THE CLOCK POPULATION (sec 4.4, N=3; re-staged 2026-09-25 for S2, sec 10 S0). A plan draws one per-piece rate
from the population's TRADING pieces, so each population's clock also stages `trading_rates` -- its per-piece
rates less the non-trading class and less every piece with no pair, the reading sec 9 owed -- and
`trading_rates_outer`, the same over the OUTER pair definition: an adjacent bar pair counts only when both bars
are a lone TOP or a lone BASS runner, the pair prelude3's owner schedule can realise (it seats the runner top or
bass, never the middle). At N=2 every lone owner is outer, so the two readings are one. The class is not decided
here (above): `trading_readings` takes it from `non_trading.yaml`'s one decision.

Pre-stated tests (written before their results were read):
  * LATE SHORTENING: a per-piece sign test over pieces with >= 3 adjacent pairs on each side of the press
    point; shortening is SUPPORTED only when late > early in more pieces than a fair coin gives at one-sided
    p < .05 (ties dropped). The pooled one-sided Fisher test and the quintiles are reported, not decisive:
    per-piece rates are overdispersed (sec 3.5), so a pooled test would read one piece as many. Its outcome
    is staged as sec 4.3's explicit negative record ("no late shortening"), not as a bare boolean.
"""
from __future__ import annotations

import collections
import statistics
from dataclasses import dataclass
from typing import Collection, Mapping, Sequence

import nvoice_corpus as nc
from nvoice_rank import RANK_NAMES
import texture_grammar_stats as st

# A007: the rank vocabulary has ONE home, `nvoice_rank`.
QUINTILES = 5
THIRDS = 3
SIGN_TEST_MIN_PAIRS = 3     # wf3 m1_clock: a piece joins the late-vs-early comparison with >= 3 pairs each side
FAIR_COIN = 0.5
NO_RUNNER = "none"
NEGATIVE_LATE_SHORTENING = "runner turns do not shorten late in the piece"
LATE_SHORTENING_METHOD = ("per-piece sign test on the adjacent lone-pair change rate before vs after the press "
                          "point, pieces with >= 3 pairs each side, one-sided p < .05 (ties dropped)")
NEGATIVE_SOURCE = "prelude_voices.md sec 4.3 (negative results), sec 3.5, sec 10 S0"
NON_TRADING_ELSEWHERE = ("decided once for all N from the DESIGN population's pooled rate: "
                         "mine_texture_grammar.non_trading_class -> non_trading.yaml (sec 4.3/4.4). "
                         "This report's per_piece counts are its input; it is not a per-population verdict.")
WHOLE_CHAIN_PAIRS = ("adjacent lone-runner bar pairs, the chain reset by any non-lone bar (sec 3.5's clock); a "
                     "change is a pair whose two lone owners differ")
OUTER_PAIRS = ("adjacent bar pairs whose two bars are each a lone TOP or a lone BASS runner; a pair with a lone "
               "MIDDLE owner or a non-lone bar is no pair; a change is a pair whose two owners differ. The pair "
               "prelude3's owner schedule can realise: it seats the runner top or bass, never the middle (sec 4.4)")
TRADING_POPULATION = ("the population's pieces less the non-trading class (non_trading.yaml `class`, decided once "
                      "for all N) and less every piece with no pair; one rate per piece, unweighted (the clock "
                      "draws a per-piece rate, never a pooled one)")


def runner_states(piece: nc.NVoicePiece) -> list[tuple[int, ...]]:
    return [piece.runners(b) for b in range(piece.n_bars)]


def state_name(state: Sequence[int], voices: int) -> str:
    return "+".join(RANK_NAMES[voices][r] for r in state) or NO_RUNNER


@dataclass(frozen=True)
class Turn:
    owner: int
    start: int
    length: int


def turns_of(states: Sequence[Sequence[int]]) -> list[Turn]:
    out: list[Turn] = []
    owner, start, length = None, 0, 0
    for b, state in enumerate(states):
        lone = state[0] if len(state) == 1 else None
        if lone is not None and lone == owner:
            length += 1
            continue
        if owner is not None:
            out.append(Turn(owner, start, length))
        owner, start, length = lone, b, 1
    if owner is not None:
        out.append(Turn(owner, start, length))
    return out


@dataclass(frozen=True)
class PieceClock:
    label: str
    metre: str
    n_bars: int
    lone: tuple[int, ...]                    # the owner rank of every lone-runner bar, in order
    pairs: int
    changes: int
    early: tuple[int, int]                   # (changes, pairs)
    late: tuple[int, int]
    quintiles: tuple[tuple[int, int], ...]
    turns: tuple[Turn, ...]


def piece_clock(piece: nc.NVoicePiece, press: float) -> PieceClock:
    assert 0.0 < press < 1.0, f"piece_clock: the press point is a share of the piece, got {press}"
    states = runner_states(piece)
    early, late = [0, 0], [0, 0]
    quint = [[0, 0] for _ in range(QUINTILES)]
    previous: int | None = None
    for b, state in enumerate(states):
        if len(state) != 1:
            previous = None
            continue
        if previous is not None:
            changed = int(state[0] != previous)
            side = early if b < press * piece.n_bars else late
            side[0] += changed
            side[1] += 1
            cell = quint[min(QUINTILES - 1, QUINTILES * b // piece.n_bars)]
            cell[0] += changed
            cell[1] += 1
        previous = state[0]
    return PieceClock(label=piece.key.label, metre=f"{piece.time_num}/{piece.time_den}", n_bars=piece.n_bars,
                      lone=tuple(s[0] for s in states if len(s) == 1), pairs=early[1] + late[1],
                      changes=early[0] + late[0], early=(early[0], early[1]), late=(late[0], late[1]),
                      quintiles=tuple((c, n) for c, n in quint), turns=tuple(turns_of(states)))


def _tenure(lengths: Sequence[int]) -> dict[str, object]:
    if not lengths:
        return {"n": 0}
    return {"n": len(lengths), "mean": round(statistics.mean(lengths), st.QUANTILE_PLACES),
            "median": statistics.median(lengths), "q10_50_90": st.quantiles(lengths), "max": max(lengths)}


def late_shortening(clocks: Sequence[PieceClock]) -> dict[str, object]:
    """The pre-stated late-shortening test (module docstring)."""
    signs: collections.Counter = collections.Counter()
    for c in clocks:
        if c.early[1] < SIGN_TEST_MIN_PAIRS or c.late[1] < SIGN_TEST_MIN_PAIRS:
            continue
        rate_early, rate_late = c.early[0] / c.early[1], c.late[0] / c.late[1]
        signs["late>early" if rate_late > rate_early else "late<early" if rate_late < rate_early else "equal"] += 1
    decided = signs["late>early"] + signs["late<early"]
    p_sign = st.binomial_upper(signs["late>early"], decided, FAIR_COIN) if decided else 1.0
    early = (sum(c.early[0] for c in clocks), sum(c.early[1] for c in clocks))
    late = (sum(c.late[0] for c in clocks), sum(c.late[1] for c in clocks))
    firsts = [(c.turns[0].length, statistics.median(t.length for t in c.turns[1:])) for c in clocks if len(c.turns) >= 2]
    by_third_all: dict[int, list[int]] = collections.defaultdict(list)
    by_third_later: dict[int, list[int]] = collections.defaultdict(list)
    for c in clocks:
        for i, t in enumerate(c.turns):
            third = min(THIRDS - 1, THIRDS * t.start // c.n_bars)
            by_third_all[third].append(t.length)
            if i:
                by_third_later[third].append(t.length)
    quint = [(sum(c.quintiles[k][0] for c in clocks), sum(c.quintiles[k][1] for c in clocks)) for k in range(QUINTILES)]
    supported = bool(decided and p_sign < st.ALPHA)
    return {
        "test": ("per-piece sign test, pieces with >= 3 adjacent lone pairs before AND after the press point; "
                 "shortening supported iff late > early in more pieces than a fair coin at one-sided p < .05"),
        "per_piece_signs": dict(signs), "sign_test_p": round(p_sign, st.P_PLACES),
        "supported": supported,
        "negative_result": st.negative_result(
            NEGATIVE_LATE_SHORTENING, method=LATE_SHORTENING_METHOD,
            evidence={"per_piece_signs": dict(signs), "pieces_decided": decided, "sign_test_p": round(p_sign, st.P_PLACES),
                      "pooled_early_rate": st.share(*early), "pooled_late_rate": st.share(*late)},
            holds=not supported, source=NEGATIVE_SOURCE),
        "pooled_early": {"changes": early[0], "pairs": early[1], "rate": st.share(*early)},
        "pooled_late": {"changes": late[0], "pairs": late[1], "rate": st.share(*late)},
        "pooled_fisher_late_greater_p": round(st.fisher_greater(late[0], late[1], early[0], early[1]), st.P_PLACES),
        "position_quintile_rates": [{"rate": st.share(c, n), "pairs": n} for c, n in quint],
        "tenure_by_turn_start_third": {str(k): _tenure(by_third_all[k]) for k in range(THIRDS)},
        "tenure_by_turn_start_third_first_turn_excluded": {str(k): _tenure(by_third_later[k]) for k in range(THIRDS)},
        "first_turn_vs_later_median": {
            "pieces": len(firsts), "first_longer": sum(1 for a, b in firsts if a > b),
            "first_shorter": sum(1 for a, b in firsts if a < b), "equal": sum(1 for a, b in firsts if a == b),
            "first_q10_50_90": st.quantiles([a for a, _ in firsts]),
            "later_median_q10_50_90": st.quantiles([b for _, b in firsts])},
    }


def turn_ratio(clocks: Sequence[PieceClock], voices: int) -> dict[str, object]:
    """sec 4.4: the top:bass lone tenure ratio that sets b(P), pooled and per piece."""
    bass = voices - 1
    tops = [t.length for c in clocks for t in c.turns if t.owner == 0]
    basses = [t.length for c in clocks for t in c.turns if t.owner == bass]
    per_piece = []
    for c in clocks:
        top = [t.length for t in c.turns if t.owner == 0]
        low = [t.length for t in c.turns if t.owner == bass]
        if top and low:
            per_piece.append(round(statistics.mean(top) / statistics.mean(low), st.QUANTILE_PLACES))
    return {"definition": "mean top lone-turn length / mean bass lone-turn length",
            "pooled_mean_ratio": (round(statistics.mean(tops) / statistics.mean(basses), st.QUANTILE_PLACES)
                                  if tops and basses else None),
            "pooled_median_ratio": (round(statistics.median(tops) / statistics.median(basses), st.QUANTILE_PLACES)
                                    if tops and basses else None),
            "per_piece_mean_ratio_q10_50_90": st.quantiles(per_piece), "pieces_with_both": len(per_piece),
            "engine_constant_2v": "TWO_VOICE_UPPER_LOWER_RATIO 2.27 measures onset counts, a different quantity (sec 3.5)"}


def outer_changes(piece: nc.NVoicePiece) -> tuple[int, int]:
    """(changes, pairs) over OUTER pairs (module docstring, THE CLOCK POPULATION): adjacent bars that are each a
    lone top or a lone bass runner."""
    outer = (0, len(piece.voices) - 1)
    states = runner_states(piece)
    pairs = [(a[0], z[0]) for a, z in zip(states, states[1:])
             if len(a) == 1 and len(z) == 1 and a[0] in outer and z[0] in outer]
    return sum(1 for a, z in pairs if a != z), len(pairs)


def trading_reading(rows: Sequence[Mapping[str, object]], *, non_trading: Collection[str],
                    pair_definition: str) -> dict[str, object]:
    """One pair definition's clock population (module docstring): per-piece (movement, changes, pairs) rows less the
    non-trading class and less every piece with no pair, with the quantiles of the per-piece rates."""
    assert all(0 <= row["changes"] <= row["pairs"] for row in rows), (
        f"trading_reading: a row counts more changes than pairs: {[r for r in rows if r['changes'] > r['pairs']]}")
    trading = [row for row in rows if row["movement"] not in non_trading]
    kept = [row for row in trading if row["pairs"]]
    changes, pairs = sum(row["changes"] for row in kept), sum(row["pairs"] for row in kept)
    return {"pair_definition": pair_definition, "population": TRADING_POPULATION,
            "excluded_non_trading": sorted(row["movement"] for row in rows if row["movement"] in non_trading),
            "excluded_no_pairs": sorted(row["movement"] for row in trading if not row["pairs"]),
            "pieces": len(kept),
            "rows": [{"movement": row["movement"], "changes": row["changes"], "pairs": row["pairs"],
                      "rate": st.share(row["changes"], row["pairs"])} for row in kept],
            "q10_50_90": st.quantiles([row["changes"] / row["pairs"] for row in kept]),
            "pooled": {"changes": changes, "pairs": pairs, "rate": st.share(changes, pairs)}}


def trading_readings(clock: Mapping[str, object], *, non_trading: Collection[str]) -> dict[str, object]:
    """A population's two clock-population readings, from the per-piece counts `clock_report` staged: the whole
    lone-runner chain (`trading_rates`) and the outer pairs (`trading_rates_outer`)."""
    return {"trading_rates": trading_reading(clock["per_piece"], non_trading=non_trading,
                                             pair_definition=WHOLE_CHAIN_PAIRS),
            "trading_rates_outer": trading_reading(clock["outer_owner_change"]["per_piece"], non_trading=non_trading,
                                                   pair_definition=OUTER_PAIRS)}


def clock_report(pieces: Sequence[nc.NVoicePiece], voices: int, press: float) -> dict[str, object]:
    names = RANK_NAMES[voices]
    clocks = [piece_clock(p, press) for p in pieces]
    outer = [(p.key.label, *outer_changes(p)) for p in pieces]
    sets: collections.Counter = collections.Counter(state_name(s, voices) for p in pieces for s in runner_states(p))
    owners: collections.Counter = collections.Counter(names[r] for c in clocks for r in c.lone)
    rates = [c.changes / c.pairs for c in clocks if c.pairs]
    top_share = [sum(1 for r in c.lone if r == 0) / len(c.lone) for c in clocks if c.lone]
    tenures = {names[r]: _tenure([t.length for c in clocks for t in c.turns if t.owner == r]) for r in range(voices)}
    return {
        "pieces": len(pieces), "bars": sum(p.n_bars for p in pieces), "press_share": press,
        "runner_set_shares": {k: st.share(v, sum(sets.values())) for k, v in sets.most_common()},
        "lone_owner_shares": {k: st.share(owners[k], sum(owners.values())) for k in names},
        "lone_bars": sum(owners.values()),
        "owner_change": {"changes": sum(c.changes for c in clocks), "pairs": sum(c.pairs for c in clocks),
                         "pooled_rate": st.share(sum(c.changes for c in clocks), sum(c.pairs for c in clocks)),
                         "per_piece_rate_q10_50_90": st.quantiles(rates),
                         "per_piece_rate_min_max": ([round(min(rates), st.QUANTILE_PLACES),
                                                     round(max(rates), st.QUANTILE_PLACES)] if rates else None),
                         "x2_per_df": st.overdispersion([(c.changes, c.pairs) for c in clocks])},
        "top_share_per_piece_q10_50_90": st.quantiles(top_share),
        "tenure_by_owner": tenures,
        "turn_ratio": turn_ratio(clocks, voices),
        "late_shortening": late_shortening(clocks),
        "non_trading_class": NON_TRADING_ELSEWHERE,
        "per_piece": [{"movement": c.label, "metre": c.metre, "bars": c.n_bars, "lone": len(c.lone),
                       "top_share": st.share(sum(1 for r in c.lone if r == 0), len(c.lone)),
                       "changes": c.changes, "pairs": c.pairs, "rate": st.share(c.changes, c.pairs),
                       "early": list(c.early), "late": list(c.late), "turns": len(c.turns),
                       "mean_tenure": (round(statistics.mean(t.length for t in c.turns), st.QUANTILE_PLACES)
                                       if c.turns else None)}
                      for c in clocks],
        "outer_owner_change": {"pair_definition": OUTER_PAIRS, "changes": sum(c for _, c, _ in outer),
                               "pairs": sum(n for _, _, n in outer),
                               "pooled_rate": st.share(sum(c for _, c, _ in outer), sum(n for _, _, n in outer)),
                               "per_piece": [{"movement": label, "changes": c, "pairs": n} for label, c, n in outer]},
    }
