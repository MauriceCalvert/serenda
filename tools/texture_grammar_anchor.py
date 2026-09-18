# lawcheck: M008 analysis tool -- the S0 texture grammar's one owed NEGATIVE: is a runner-set change anchored to a harmonic seam? One reader for the seam rows, one function per anchor, read into one record
"""texture_grammar_anchor -- do Bach's runner-set changes sit on musical seams?

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 4.3 (the negative result "runner changes not
anchored to harmony", which S0 owed and did not measure), sec 3.2 and sec 3.5 (Owner change). This is the
PORT of wf2 `anchor.py`, which was written and run in the probe stage and then not carried into the staged
tools; the design records the negative as owed before S2 reads the grammar, so it is measured here and
STAGED as a record whichever way it comes out.

What changed in the port, and what did not:
  * the probe read its own bar table, its own runner rule (definition B: onsets no more than a 16th apart
    covering half the bar) and its own rank order (piece median). Those are R1 and the shared geometry
    (`nvoice_corpus`), so the READING is unchanged; it is now taken from the selected `NVoicePiece`.
  * the probe addressed movements by stored id. This selects by (catalog, number, ordinal) and takes the
    harmony rows for the movement the population resolved (#0484).
  * the probe printed; this returns a record and a negative-result verdict.

Definition (the probe's, unchanged):
  * a TRIAL is a pair of adjacent bars in which no voice is tacet; a bar with a tacet voice ends the chain
    and the next pair starts after it (a voice that is not sounding cannot be said to have stopped running);
  * the pair CHANGES when the RUNNER SET differs -- not only the lone owner: a bar gaining a second runner
    is a texture change, and this negative is about texture, not about the owner schedule;
  * each pair is tallied under every anchor's Y/N value at the SECOND bar's downbeat. The three HARMONIC
    anchors are a key-area start (`tKeyArea.bar_lo`), a local-key change (`tHarmony.local_key` at the
    downbeat against the row before it) and a dominant-to-tonic arrival (`tHarmony.function`). The two
    METRICAL anchors (an odd bar number, a bar at the start of a four-bar group) are measured beside them
    because the probe measured them; they are named as metrical in the record and decide no harmonic claim.
  * an anchor ANCHORS when P(change | Y) is greater than P(change | N) at one-sided Fisher p < .05. The
    negative "runner changes are not anchored to harmony" HOLDS when no harmonic anchor anchors.
"""
from __future__ import annotations

import bisect
import collections
import sqlite3
from dataclasses import dataclass
from typing import Mapping, Sequence

import nvoice_corpus as nc
import texture_grammar_stats as st
from analysis.io.corpus_provenance import require_current_interpret
from texture_grammar_clock import runner_states

_SEAM_SQL = "SELECT onset, local_key, function FROM tHarmony WHERE movement = ? ORDER BY onset"
_KEY_AREA_SQL = "SELECT bar_lo FROM tKeyArea WHERE movement = ? ORDER BY bar_lo"
FUNCTION_DOMINANT = "dominant"
FUNCTION_TONIC = "tonic"
ANCHOR_KEY_AREA = "keyarea_start"
ANCHOR_LOCAL_KEY = "local_key_change_at_downbeat"
ANCHOR_ARRIVAL = "arrival_dominant_to_tonic"
ANCHOR_ODD_BAR = "odd_bar_number (METRICAL)"
ANCHOR_FOUR_GROUP = "bar_starts_a_four_bar_group (METRICAL)"
HARMONIC_ANCHORS = (ANCHOR_KEY_AREA, ANCHOR_LOCAL_KEY, ANCHOR_ARRIVAL)
METRICAL_ANCHORS = (ANCHOR_ODD_BAR, ANCHOR_FOUR_GROUP)
TWO_BAR_GROUP = 2
FOUR_BAR_GROUP = 4
POOLED = "ALL"
YES, NO = "=Y", "=N"
NEGATIVE_ANCHOR = "runner-set changes are not anchored to harmony"
ANCHOR_METHOD = ("per adjacent bar pair with no tacet voice, P(runner-set change | anchor at the second bar's "
                 "downbeat) against P(change | no anchor), one-sided Fisher p < .05; the negative holds when no "
                 "HARMONIC anchor reaches it")
NEGATIVE_SOURCE = "prelude_voices.md sec 4.3 (negative results: the wf2 anchor.py port S0 owed)"
CAVEATS = (
    "the five anchors are NOT independent and no multiple-comparison correction was pre-registered (the probe "
    "reported the five rates side by side); read a single firing anchor as one test out of five.",
    "where a METRICAL anchor fires beside a harmonic one, the two are confounded: a population whose runner "
    "changes carry a bar period (the engine's own D.trade swaps on such a period) will show a harmonic anchor "
    "that lies on that period. The record states both so the confound is visible, and resolves neither.",
    "a Y group with no pairs leaves its rate None and cannot anchor; that is recorded, never read as no effect.",
)


@dataclass(frozen=True)
class SeamRows:
    """One movement's seam labels: the harmony rows in onset order, and the key-area start bar NUMBERS (1-based)."""
    onsets: tuple[float, ...]
    local_keys: tuple[str | None, ...]
    functions: tuple[str | None, ...]
    key_area_start_bars: frozenset[int]

    def __post_init__(self) -> None:
        assert len(self.onsets) == len(self.local_keys) == len(self.functions), (
            f"SeamRows: {len(self.onsets)} onsets against {len(self.local_keys)} keys and {len(self.functions)} functions")
        assert list(self.onsets) == sorted(self.onsets), "SeamRows: the harmony rows must be in onset order"


def seam_rows(conn: sqlite3.Connection, db_path: str, movement_id: int) -> SeamRows:
    """tHarmony's local key and function per window, and tKeyArea's start bars (Tier 2: refused when stale)."""
    require_current_interpret(conn, db_path)
    rows = list(conn.execute(_SEAM_SQL, (movement_id,)))
    areas = [int(b) for (b,) in conn.execute(_KEY_AREA_SQL, (movement_id,))]
    assert all(b >= 1 for b in areas), f"movement {movement_id}: tKeyArea.bar_lo is a 1-based bar number, got {areas}"
    return SeamRows(onsets=tuple(float(r[0]) for r in rows),
                    local_keys=tuple(None if r[1] is None else str(r[1]) for r in rows),
                    functions=tuple(None if r[2] is None else str(r[2]) for r in rows),
                    key_area_start_bars=frozenset(areas))


def anchors_at(seams: SeamRows, bar_index: int, bar_len: float) -> dict[str, bool]:
    """Every anchor's value at the downbeat of `bar_index` (0-based), the probe's readings unchanged."""
    assert bar_index >= 0 and bar_len > 0, f"anchors_at: bar {bar_index} of length {bar_len} is not a bar"
    start = bar_index * bar_len
    bar_number = bar_index + 1
    at = bisect.bisect_right(seams.onsets, start + nc.EPS) - 1          # the row covering the downbeat
    before = bisect.bisect_left(seams.onsets, start - nc.EPS) - 1        # the row before it
    key_now = seams.local_keys[at] if at >= 0 else None
    key_before = seams.local_keys[before] if before >= 0 else None
    function_now = seams.functions[at] if at >= 0 else None
    function_before = seams.functions[before] if before >= 0 else None
    return {
        ANCHOR_KEY_AREA: bar_number in seams.key_area_start_bars,
        ANCHOR_LOCAL_KEY: key_now is not None and key_before is not None and key_now != key_before,
        ANCHOR_ARRIVAL: function_before == FUNCTION_DOMINANT and function_now == FUNCTION_TONIC,
        # lawcheck: L028 a bar NUMBER's parity and its position in a four-bar group: the probe's two metrical
        # anchors, read as tally buckets for a measurement, never to select a musical value
        ANCHOR_ODD_BAR: bar_number % TWO_BAR_GROUP == 1,
        ANCHOR_FOUR_GROUP: bar_number % FOUR_BAR_GROUP == 1,
    }


def _tacet(piece: nc.NVoicePiece, bar_index: int) -> bool:
    return any(cell.role == nc.ROLE_TACET for cell in piece.bars[bar_index])


def piece_trials(piece: nc.NVoicePiece, seams: SeamRows) -> list[tuple[bool, dict[str, bool]]]:
    """(the pair changed, the anchors at its second bar) for every trial pair of one piece."""
    states = runner_states(piece)
    out: list[tuple[bool, dict[str, bool]]] = []
    previous: tuple[int, ...] | None = None
    for b in range(piece.n_bars):
        if _tacet(piece, b):
            previous = None
            continue
        if previous is not None:
            out.append((states[b] != previous, anchors_at(seams, b, piece.bar_len)))
        previous = states[b]
    return out


def set_tenures(piece: nc.NVoicePiece) -> list[int]:
    """The length in bars of every maximal run of ONE runner set, the run broken by a tacet-voice bar
    (wf2 anchor.py's tenure: a part-run open at the end of a chain or of the piece still counts)."""
    states = runner_states(piece)
    out: list[int] = []
    previous: tuple[int, ...] | None = None
    run = 0
    for b in range(piece.n_bars):
        if _tacet(piece, b):
            out += [run] if run else []
            previous, run = None, 0
            continue
        if previous is None:
            previous, run = states[b], 1
            continue
        broken = states[b] != previous
        out += [run] if broken else []
        run = 1 if broken else run + 1
        previous = states[b]
    return out + ([run] if run else [])


def _cell(pair: Sequence[int]) -> dict[str, object]:
    return {"changes": pair[0], "pairs": pair[1], "rate": st.share(pair[0], pair[1])}


def _verdict(yes: Sequence[int], no: Sequence[int]) -> dict[str, object]:
    p = st.fisher_greater(yes[0], yes[1], no[0], no[1])
    return {"anchor": _cell(yes), "no_anchor": _cell(no), "fisher_change_greater_at_anchor_p": round(p, st.P_PLACES),
            "anchored": bool(yes[1] and no[1] and p < st.ALPHA)}


def anchor_report(pieces: Sequence[nc.NVoicePiece], seams: Mapping[nc.MovementKey, SeamRows]) -> dict[str, object]:
    """The anchor table over a population, with sec 4.3's negative-result record (module docstring)."""
    missing = [p.key.label for p in pieces if p.key not in seams]
    assert not missing, f"anchor_report: {missing} carry no harmony rows; a missing seam row is not 'no anchor'"
    tally: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    tenure = [x for piece in pieces for x in set_tenures(piece)]
    for piece in pieces:
        for changed, anchors in piece_trials(piece, seams[piece.key]):
            tally[POOLED][0] += changed
            tally[POOLED][1] += 1
            for name, value in anchors.items():
                cell = tally[name + (YES if value else NO)]
                cell[0] += changed
                cell[1] += 1
    table = {name: _verdict(tally[name + YES], tally[name + NO])
             for name in HARMONIC_ANCHORS + METRICAL_ANCHORS}
    harmonic = {name: table[name]["anchored"] for name in HARMONIC_ANCHORS}
    return {
        "definition": ("runner SET change over adjacent bar pairs with no tacet voice; anchors read at the "
                       "second bar's downbeat (module docstring). The two METRICAL anchors are reported beside "
                       "the harmonic ones and decide no harmonic claim."),
        "caveats": list(CAVEATS),
        "pooled": _cell(tally[POOLED]),
        "runner_set_tenure_bars_q10_50_90": st.quantiles(tenure),
        "by_anchor": table,
        "negative_result": st.negative_result(
            NEGATIVE_ANCHOR, method=ANCHOR_METHOD,
            evidence={"pooled": _cell(tally[POOLED]), "harmonic_anchors_that_anchor": sorted(k for k, v in harmonic.items() if v),
                      "harmonic": {name: table[name] for name in HARMONIC_ANCHORS},
                      "metrical_reported_beside_them": {name: table[name] for name in METRICAL_ANCHORS}},
            holds=not any(harmonic.values()), source=NEGATIVE_SOURCE),
    }
