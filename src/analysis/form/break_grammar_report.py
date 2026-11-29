"""Hand-rolled YAML rendering of the mined prelude BREAK GRAMMAR (S10.2 -- never yaml.dump).

Split out of tools/research/mine_prelude_break.py (M008): the tool reads and aggregates, this renders.
The per-piece rows are written beside the pooled rates on purpose -- a pooled mean is a piece
nobody wrote (prelude_break_plan.md S5.2) -- so a reader can re-bin any column.
"""
from __future__ import annotations

from analysis.form.break_contract import CONTRACTS
from analysis.form.break_events import EVENT_KINDS

OUT_NAME: str = "break_grammar.yaml"
_BUSY_KEYS: tuple[str, ...] = ("upper", "lower", "equal")


def render(*, result: dict, agg: dict) -> str:
    """The whole YAML document from the mined `result` and its per-population aggregates."""
    lines = _head(result=result) + _rates(agg=agg) + _pieces(pieces=result["pieces"])
    return "\n".join(lines) + "\n"


def _head(*, result: dict) -> list[str]:
    stamp = result["stamp"]
    head: list[str] = [
        # REPO-RELATIVE, never the writing checkout's absolute path: a pointer into
        # someone else's filesystem points nowhere (analysis.io.mined_report).
        f"# data/mined/{result['slice_name']}/{OUT_NAME}",
        "# The BREAK GRAMMAR of the Bach prelude slice: per piece, the two-voice CONTRACT, the",
        "# harmonic CLOCK and the form EVENTS with their crest window and its relation to the",
        "# tonal far point (docs/Tier3_Design/prelude_break_plan.md S5.2). Regenerable:",
        f"#   python tools/research/mine_prelude_break.py --db <canonical.db> --slice {result['slice_name']}",
        "# 'crest_fraction' is where each event kind crests as a fraction of the span (its",
        "# window's centre bar / bars): the corpus places events by POSITION, not by key --",
        "# 'crest_at_far_point' records how few crest at the far point (the S5.2 falsifier).",
        "# Definitions: analysis/form/break_windows.py (windows, currency classes),",
        "# break_events.py (the five events), break_contract.py (contracts, busy share, X2/df).",
        "# Windows are 4 bars from bar 1; the closing window is dropped; 'far_point' is the key",
        "# area farthest from the first area on the circle of fifths (ties -> latest), the",
        "# engine's own climax_placement.fifths_distance.",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "population:",
        f"  slice:            {result['slice_name']}",
        f"  works_in_slice:   {result['n_works']}",
        f"  mined:            {len(result['pieces'])}",
        f"  skipped:          {len(result['skipped'])}",
        "skipped_movements:" + (" []" if not result["skipped"] else ""),
    ]
    head += [f"  - {{work: \"{work}\", reason: \"{reason}\"}}" for work, reason in result["skipped"]]
    return head


def _rates(*, agg: dict) -> list[str]:
    out: list[str] = ["# pooled rates per population; 'motion_only' drops the flagged members.",
                      "rates:"]
    for name, r in agg.items():
        out += [f"  {name}:", f"    pieces:            {r['pieces']}",
                f"    too_short:         {r['too_short']}",
                "    events_per_piece:  {" + ", ".join(
                    f"{k}: {r['events_per_piece'][k]}" for k in sorted(r["events_per_piece"])) + "}",
                "    event_pieces:      {" + ", ".join(
                    f"{k}: {r['event_pieces'][k]}" for k in EVENT_KINDS) + f", flat: {r['flat']}}}",
                f"    crest_at_far_point: {{with_event: {r['with_event']}, "
                f"at_far_point: {r['at_far_point']}}}",
                "    crest_fraction:    {" + ", ".join(
                    f"{k}: {{p10: {c['p10']:.2f}, median: {c['median']:.2f}, p90: {c['p90']:.2f}, "
                    f"n: {c['n']}}}" for k, c in r["crest_fraction"].items() if k in EVENT_KINDS) + "}",
                "    contract:          {" + ", ".join(
                    f"{c}: {r['contract'][c]}" for c in CONTRACTS) + "}",
                f"    clock:             {{bar: {r['clock']['bar']}, half_bar: {r['clock']['half_bar']}}}",
                "    contract_x_clock:  {" + ", ".join(
                    f'"{k}": {v}' for k, v in sorted(r["contract_x_clock"].items())) + "}",
                "    busy_share:"]
        b = r["busy"]
        out.append("      pooled:          {" + ", ".join(
            f"{k}: {b['pooled'][k]:.4f}" for k in _BUSY_KEYS) + "}")
        out.append(f"      lower_per_piece: {{p10: {b['lower_p10']:.4f}, median: {b['lower_median']:.4f}, "
                   f"p90: {b['lower_p90']:.4f}}}")
        out.append(f"      overdispersion:  {{lower: {b['chi2_lower']}, equal: {b['chi2_equal']}}}")
    return out


def _pieces(*, pieces: list[dict]) -> list[str]:
    out: list[str] = ["# every mined prelude, in its own numbers.", "preludes:"]
    for p in sorted(pieces, key=lambda r: r["work"]):
        o, up, lo, eq = p["opening"], *p["busy"]
        far = p["far"]
        out += [f"  \"{p['work']}\":",
                f"    movement: {p['movement']}   # home \"{p['home']}\", {p['metre']}, "
                f"{p['bars']} bars, {p['voices']} streams",
                f"    flag:     {p['flag']}",
                f"    bars:     {p['bars']}",
                f"    contract: {p['contract']}",
                f"    opening:  {{treble: {o['treble']}, bass: {o['bass']}, bass_leap: {o['bass_leap']}, "
                f"bass_running: {o['bass_running']}}}",
                f"    busy:     {{upper: {up}, lower: {lo}, equal: {eq}}}",
                f"    clock:    {{rows_per_bar: {p['clock']['rows_per_bar']}, class: {p['clock']['class']}}}",
                "    far_point: " + ("none" if far is None else
                                     f"{{key: \"{far['key']}\", bars: [{far['lo']}, {far['hi']}], "
                                     f"distance: {far['distance']}}}"),
                "    windows:  [" + ", ".join(
                    f"[{w.lo}, {w.hi}, {w.notes_per_bar}, {w.treble}, {w.bass}, {w.homorhythm}, {w.currency}]"
                    for w in p["windows"]) + "]",
                "    events:   " + ("too_short" if p["events"] is None else "[" + ", ".join(
                    f"{{kind: {e.kind}, bars: [{e.lo}, {e.hi}], at_far_point: {str(e.at_far_point).lower()}}}"
                    for e in p["events"]) + "]")]
    return out
