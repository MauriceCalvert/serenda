# lawcheck: M008 analysis tool -- the S0 texture grammar's companion ROLE tables (by runner seat, device, metre; the secondary-role table; presence; entries): one function per table, read into one report
"""texture_grammar_roles -- WHAT the non-runners do while one voice runs.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 3.2 (Non-runner roles, Presence, Opening),
sec 3.5 (Companion roles), sec 4.3 (P(secondary role | runner seat, principal role, device label)), sec 4.4
(principal and secondaries) and sec 10 S0. Ratifies wf3 `m1_clock.roles`, wf2 `roles_persist.py`,
`reviser/rest_by_metre.py` and wf1 `texture.py` section G on the shared geometry (`nvoice_corpus`).

Vocabulary: a bar's role per voice is `VoiceBar.role` -- R (R1 runner), R' (an onset-runner that is not an
R1 runner; never R), C, H, T. Ranks are piece-median ranks (0 = top). In a lone-runner bar the PRINCIPAL is
the register bass unless it runs, else the top (sec 4.4); every other sounding non-runner is a SECONDARY
(none at N=2). A device label is the staged run's most specific label for the bar (DEVICE_PRECEDENCE);
a bar no device covers reads `none`.

The secondary-role table is staged twice (sec 10 S0, the 2026-09-25 re-stage for S2): as measured, over every
role Bach's secondaries take, and read over the PLAN VOCABULARY, C and H, the roles a plan seats a companion in
(`texture_grammar_stats` module docstring). R' and T are excluded and counted there, never folded into C.
"""
from __future__ import annotations

import collections
from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_corpus as nc
import texture_grammar_stats as st
from nvoice_rank import CLASS_PRINCIPAL, CLASS_SECONDARY, companion_class, principal_rank
from texture_grammar_clock import RANK_NAMES, runner_states

NO_DEVICE = "none"
PALETTE_METRES: tuple[tuple[int, int], ...] = ((4, 4), (3, 4))   # sec 3.2's "palette" (prelude3's candidate metres)
PALETTE_CELL = "palette_4-4_3-4"            # the pooled palette row's key, read by the sec 10 S0 band rows
ENTRY_OFFSET_PLACES = 3     # an entry offset in BARS: three places name a 32nd of a 4/4 bar exactly enough
MIDDLE_RANK_3V, BASS_RANK_3V = 1, 2   # ranks at three voices (0 is the top); these tables are 3v only
NEGATIVE_REST_ANCHOR = "a middle rest does not mark a runner-owner change"
REST_ANCHOR_METHOD = ("share of middle tacet bars from bar 2 on whose PREVIOUS and own bar are both lone-runner "
                      "bars with different owners; a count with no pre-registered baseline, so the negative is "
                      "read as holding only at a count of zero -- a non-zero count would need a baseline this "
                      "measurement does not carry")
NEGATIVE_SOURCE = "prelude_voices.md sec 4.3 (negative results), sec 3.2 (Presence)"
SECONDARY_ROLE_VARIABLES = ("runner_seat", "principal_role", "device")
PLAN_ROLES = (nc.ROLE_COMPANION, nc.ROLE_HELD)            # the roles a plan seats a sounding companion in
EXCLUDED_ROLES = (nc.ROLE_ONSET_RUNNER, nc.ROLE_TACET)    # R' (sec 8 item 4) and T: no plan option


@dataclass(frozen=True)
class Studied:
    """A selected piece with the two staged readings every table needs: device labels and chord windows."""
    piece: nc.NVoicePiece
    labels: Mapping[int, str]                  # bar index -> most specific device label
    windows: tuple[nc.ChordWindow, ...]

    def device(self, bar_index: int) -> str:
        return self.labels.get(bar_index, NO_DEVICE)


def klass_of(rank: int, runner: int, voices: int) -> str:
    """The companion class, from its ONE home (`nvoice_rank.companion_class`). Kept under this name because
    the texture modules read it here; the RULE is stated once, in sec 4.4's own vocabulary module."""
    return companion_class(rank, runner, voices)


def _shares(counter: Mapping[str, int]) -> dict[str, object]:
    n = sum(counter.values())
    return {"n": n, "shares": {k: st.share(v, n) for k, v in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))}}


def _vector(piece: nc.NVoicePiece, bar_index: int, runner: int) -> str:
    return "/".join(piece.bars[bar_index][r].role for r in range(len(piece.voices)) if r != runner)


def companion_roles(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf3 m1_clock.roles: the non-runners' role vector (top->bass) in lone-runner bars, by seat, device, metre."""
    names = RANK_NAMES[voices]
    by_seat: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    by_device: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    by_metre: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    persist = [0, 0]
    for s in studied:
        p = s.piece
        seq: list[tuple[int, str] | None] = []
        for b, state in enumerate(runner_states(p)):
            if len(state) != 1:
                seq.append(None)
                continue
            vec = _vector(p, b, state[0])
            seq.append((state[0], vec))
            by_seat[f"{names[state[0]]} runs"][vec] += 1
            by_device[(names[state[0]], s.device(b))][vec] += 1
            by_metre[f"{names[state[0]]} runs|{p.time_num}/{p.time_den}"][vec] += 1
        modal = _turn_modal_vectors(seq)
        persist[0] += sum(1 for a, z in zip(modal, modal[1:]) if a == z)
        persist[1] += max(0, len(modal) - 1)
    return {
        "by_runner_seat": {k: _shares(v) for k, v in sorted(by_seat.items())},
        "by_device": st.backoff_table({k: dict(v) for k, v in by_device.items()},
                                       ("runner_seat", "device")),
        "by_metre": {k: _shares(v) for k, v in sorted(by_metre.items())},
        "adjacent_turns_same_modal_vector": {"same": persist[0], "pairs": persist[1], "share": st.share(*persist)},
    }


def _turn_modal_vectors(seq: Sequence[tuple[int, str] | None]) -> list[str]:
    """wf2 roles_persist: per turn (maximal run of one lone owner), its most common role vector."""
    out: list[str] = []
    owner, vectors = None, []
    for item in list(seq) + [None]:
        if item is not None and item[0] == owner:
            vectors.append(item[1])
            continue
        if vectors:
            out.append(collections.Counter(vectors).most_common(1)[0][0])
        owner, vectors = (item[0], [item[1]]) if item is not None else (None, [])
    return out


def _secondary_role_counts(studied: Sequence[Studied], voices: int) -> dict[tuple[str, ...], dict[str, int]]:
    """(runner seat, principal role, device label) -> the secondaries' role counts, over lone-runner bars."""
    assert voices >= 3, "secondary_roles: there is no secondary below three voices"
    names = RANK_NAMES[voices]
    counts: dict[tuple[str, str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        for b, state in enumerate(runner_states(s.piece)):
            if len(state) != 1:
                continue
            runner = state[0]
            principal = principal_rank(runner, voices)
            for rank in range(voices):
                if klass_of(rank, runner, voices) != CLASS_SECONDARY:
                    continue
                key = (names[runner], s.piece.bars[b][principal].role, s.device(b))
                counts[key][s.piece.bars[b][rank].role] += 1
    return {k: dict(v) for k, v in counts.items()}


def secondary_roles(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """sec 4.3: P(secondary role | runner seat, principal role, device label), backed off (N >= 3)."""
    return st.backoff_table(_secondary_role_counts(studied, voices), SECONDARY_ROLE_VARIABLES)


def secondary_roles_plan_vocabulary(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """The same table read over the roles a plan's role draw can give a secondary, C and H (a T seat is a solo
    span's, drawn by nothing): R' and T are EXCLUDED and counted, never folded into C (sec 8 item 4 leaves R'
    unaddressed), and the kept counts are backed off by the same rule, so every distribution is renormalised
    over C/H."""
    return st.vocabulary_table(_secondary_role_counts(studied, voices), SECONDARY_ROLE_VARIABLES,
                               vocabulary=PLAN_ROLES, excluded=EXCLUDED_ROLES)


def middle_given_top_runner_bass_companion(studied: Sequence[Studied]) -> dict[str, object]:
    """wf2 reviser/rest_by_metre: the middle's role in bars whose only R1 runner is the top and whose bass is C."""
    by: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        p = s.piece
        assert len(p.voices) == 3, f"{p.key.label}: the middle-voice table reads three voices"
        metre = (p.time_num, p.time_den)
        for b, state in enumerate(runner_states(p)):
            if state != (0,) or p.bars[b][BASS_RANK_3V].role != nc.ROLE_COMPANION:
                continue
            role = p.bars[b][MIDDLE_RANK_3V].role
            by[f"{metre[0]}/{metre[1]}"][role] += 1
            by["all_metres"][role] += 1
            if metre in PALETTE_METRES:
                by[PALETTE_CELL][role] += 1
    return {k: _shares(v) for k, v in sorted(by.items())}


def presence(studied: Sequence[Studied]) -> dict[str, object]:
    """sec 3.2 Presence: middle T bars (onset role T) by metre, and whether a middle rest falls at an owner change."""
    by_metre: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    at_change = [0, 0]
    for s in studied:
        p = s.piece
        states = runner_states(p)
        for b in range(p.n_bars):
            cell = by_metre[f"{p.time_num}/{p.time_den}"]
            rest = p.bars[b][MIDDLE_RANK_3V].onset_role == nc.ROLE_TACET
            cell[0] += rest
            cell[1] += 1
            if not rest or b == 0:
                continue
            at_change[1] += 1
            at_change[0] += len(states[b]) == 1 and len(states[b - 1]) == 1 and states[b] != states[b - 1]
    anchored = {"at_change": at_change[0], "rests": at_change[1], "share": st.share(*at_change)}
    return {"middle_tacet_by_metre": {k: {"tacet": v[0], "bars": v[1], "share": st.share(*v)}
                                      for k, v in sorted(by_metre.items())},
            "middle_tacet_bars_total": sum(v[0] for v in by_metre.values()),
            "bars_total": sum(v[1] for v in by_metre.values()),
            "middle_rests_at_an_adjacent_lone_owner_change": {"at_change": at_change[0], "rests": at_change[1]},
            "negative_result": st.negative_result(NEGATIVE_REST_ANCHOR, method=REST_ANCHOR_METHOD,
                                                  evidence=anchored, holds=at_change[0] == 0,
                                                  source=NEGATIVE_SOURCE)}


def entry_offsets(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf1 texture.py (G): each rank's first onset after the piece's first onset, in whole notes and in bars."""
    names = RANK_NAMES[voices]
    rows, per_rank = [], collections.defaultdict(list)
    for s in studied:
        p = s.piece
        firsts = [p.voices[r].onsets[0] for r in range(voices)]
        origin = min(firsts)
        row = {"movement": p.key.label, "metre": f"{p.time_num}/{p.time_den}"}
        for r in range(voices):
            row[names[r]] = round((firsts[r] - origin) / p.bar_len, ENTRY_OFFSET_PLACES)
            per_rank[names[r]].append((firsts[r] - origin, p.bar_len))
        rows.append(row)
    summary = {}
    for name, offs in per_rank.items():
        summary[name] = {"at_zero": sum(1 for o, _ in offs if o < nc.EPS),
                         "inside_bar_1": sum(1 for o, bar in offs if nc.EPS <= o < bar - nc.EPS),
                         "bar_2_or_later": sum(1 for o, bar in offs if o >= bar - nc.EPS),
                         "whole_notes_q10_50_90": st.quantiles([o for o, _ in offs]),
                         "bars_q10_50_90": st.quantiles([o / bar for o, bar in offs])}
    return {"per_rank": summary, "per_piece": rows}


def drone_companion(studied: Sequence[Studied]) -> dict[str, object]:
    """wf3 m1_clock (N=2): a sounding companion holding ONE distinct pitch across a lone-runner bar, by device."""
    by: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for s in studied:
        p = s.piece
        for b, state in enumerate(runner_states(p)):
            if len(state) != 1:
                continue
            for rank in range(len(p.voices)):
                cell = p.bars[b][rank]
                if rank == state[0] or cell.role == nc.ROLE_TACET:
                    continue
                start, end = p.bar_span(b)
                pitches = {n.pitch for n in p.voices[rank].notes if n.end > start + nc.EPS and n.off < end - nc.EPS}
                by[s.device(b)][0] += len(pitches) == 1
                by[s.device(b)][1] += 1
    return {k: {"one_pitch": v[0], "bars": v[1], "share": st.share(*v)} for k, v in sorted(by.items())}

