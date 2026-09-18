# lawcheck: M008 analysis tool -- the S0 texture-grammar miner's CLI: loads the pinned populations with their staged device labels and chord windows, runs every table module per population, stages the tables and the predicted-band comparison
"""mine_texture_grammar -- S0's texture grammar at N=2 and N=3, staged under data/mined/nvoice/texture_<N>v/.

    .venv\\Scripts\\python.exe tools\\mine_texture_grammar.py --db D:\\projects\\serenda\\corpus\\canonical.db --voices 2
    .venv\\Scripts\\python.exe tools\\mine_texture_grammar.py --db D:\\projects\\serenda\\corpus\\canonical.db --voices 3

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 10 S0 (the lists and the Predictions), sec 3.2,
sec 3.5, sec 4.3-4.8. Populations are `nvoice_corpus`'s pinned triples (never movement ids, #0484):
  N=2  prel2fig (the design population); motion2, inv2fig, lute, plus850 (sensitivity);
  N=3  fig13 = fig3 without BWV 846 (the design population; floor_exception by ruling Q4);
       fig13_no_0405 (#0405: the key-conditioned, i.e. device-labelled, tables once without 873.1 and 966.1);
       fig3 (all 14, the population revision 2's bands were measured on); bwv846 (its own texture, R2);
       m11 (861, 863, 868, 821, 901 read through the motion_preludes run's device labels).
Device labels are read from each staged run through that run's OWN args.json feats (`nvoice_corpus`), never
joined against live ids. The tables are measurements: a number outside its predicted band is written into
`predictions.yaml` as out of band and is a HARD STOP for interpretation, never a reason to change a definition.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path
from typing import Callable, Mapping, Sequence

import yaml

import nvoice_corpus as nc
import texture_grammar_anchor as anc
import texture_grammar_artic as ar
import texture_grammar_clock as clk
import texture_grammar_line as ln
import texture_grammar_roles as rl
import texture_grammar_stats as st

_REPO = Path(__file__).resolve().parents[1]
BASE_RECIPES = _REPO / "data" / "grammars" / "device_schedule" / "base_recipes.yaml"
PRESS_DEVICE = "D.trade"
PRESS_KEY = "swap_halves_at"
LABEL_RUNS = {"preludes": "preludes", "motion_preludes": "motion_preludes", "inventions": "inventions"}
# The member lists live in `data/selection/populations.yaml`, never here.
M11 = nc.movement_set("m11_device_labels")
FLOOR_EXCEPTION_3V = nc.FLOOR_EXCEPTION_3V
TOPIC = {2: "texture_2v", 3: "texture_3v"}
YES, NO = "yes", "no"
NO_PREDICTION = "no prediction"
BAND_SLACK = 1e-9               # a share is staged to three places; a value this close to a bound is inside it
LABEL_TOLERANCE, LABEL_STRICT = "tolerance", "strict"
SOURCE_2V, SOURCE_3V = "sec 10 S0", "sec 10 S0 (revision 2)"
SOURCE_2V_FACTS, SOURCE_3V_FACTS = "sec 3.5", "sec 3.2"
SOURCE_NEGATIVES = "sec 4.3 (negative results)"
DESIGN_NEGATIVE_ANCHOR = ("sec 4.3 carries 'runner changes not anchored to harmony' as a negative result and "
                          "records it as NOT YET MEASURED (the wf2 anchor.py port was owed); this row is that "
                          "measurement, so the design has no number to compare and the verdict is the finding")
RANK_NAMES_3V = ("top", "bass", "mid")
PALETTE_ROLES = ("C", "H", "T")
DOWNBEAT_KEYS_3V = ("top|bass|C", "top|mid|H", "bass|top|C")
QUOTE_BAND_TEXT = "near <= far window"

RESTAGED = {
    "when": "2026-09-17, the sec 10 S0 texture-grammar defect fixes",
    "changed_values": [
        "clock.yaml: the per-population `non_trading` rows are GONE. They were a SECOND non-trading test, run "
        "within each population, and it disagreed with the design's class (non_trading.yaml): lute's own "
        "near-zero rate let BWV 995/997/999 pass, and BWV 847.1 was non-trading for motion2 alone. Sec 4.3/4.4 "
        "decide the class once for all N, so the copy is deleted and `non_trading_class` names where it lives. "
        "non_trading.yaml is unchanged.",
        "articulation_*.yaml at N=3 ONLY: hold_exchange.given_previous_holders is re-counted with the "
        "exchange state reset at an OWNER CHANGE, not only at a non-lone bar -- `principal` and `secondary` "
        "name different voices once the runner changes, so 15 of fig13's 164 rows had conditioned across one. "
        "fig13, plan grain, tolerance: 164 -> 149 rows, 12 -> 10 cells (mid|both and top|both had one row "
        "each), cells_backed_off 12 -> 9 (mid|secondary now stands on its own 6 rows at tie_legal 1.0). Every "
        "other table, and every N=2 table, is byte-identical: the exchange is a three-voice table.",
        "articulation_*.yaml, EVERY population and both N: the carry table is RENAMED "
        "`after_last_live_window_start_state` (and `..._pooled`), its SECOND rename and the last. A NAME "
        "changed, no number did -- every cell key, attack count, n and share is identical under both renames. "
        "It was staged as `window_start_persistence`, which named the PREVIOUS window start although the carry "
        "does not reset when the runner changes; it was then `after_last_companion_state`, untrue twice over -- "
        "`position` claimed every strong beat, when the carry is read and written ONLY at a chord-window start "
        "(a 3/4 beat 3, a 12/8 beat 2, a 9/8 beat 2 is classed by every other table here and never enters it), "
        "and `companion` borrowed the C role name although the set read is a LIVE NON-RUNNER, C or H. The "
        "condition is that voice's state at the last chord-window-start position at which it was a live "
        "non-runner, which across a tacet bar or a return to an earlier owner can be many bars back "
        "(texture_grammar_artic module docstring, TWO CARRIES).",
    ],
    "added": [
        "harmony_anchor.yaml: sec 4.3's owed negative, the wf2 anchor.py port (texture_grammar_anchor).",
        "negative_results.yaml: every negative these tables decide, as records with method and evidence.",
        "quotes_q0.yaml `negative_results` and (N=3) presence.yaml `negative_result`: the same outcomes the "
        "numeric fields beside them already carried, written as records. No measured value moved.",
        "predictions.yaml: one reference row per design population for that owed negative's verdict, so a "
        "reader of the prediction rows meets it there. No pre-registered band was touched, added or moved.",
    ],
    "unchanged": [
        "every other table, and every pre-registered band and its in_band verdict in predictions.yaml.",
        "the after_last_live_window_start_state ROWS: only the table's name moved (see changed_values).",
    ],
    "open_for_a_ruling": [
        {"table": "after_last_live_window_start_state",
         "question": ("should the carry reset at an OWNER CHANGE, as the hold exchange's `last_holders` does? "
                      "It does NOT here: `last_holders` names a CLASS (principal/secondary), which means "
                      "another voice once the runner changes, while this carry is one state per VOICE and "
                      "stays that voice's own. Both readings are defensible -- `after_<state>` conditioned on "
                      "a window start many bars back is a weaker claim than one conditioned on the previous "
                      "window start, and this table is a reference field sec 4.3 does not list among the tables a "
                      "plan object reads."),
         "consequence_if_taken": ("rows dropped at N=2: 335 of 1715 (34 cells change); at N=3: 412 of 3218 "
                                  "(148 cells change). Measured 2026-09-17 on the populations of this run, so "
                                  "the ruling can be taken without re-measuring."),
         "status": "NOT taken: no defect finding names it, and moving 500 rows is a ruling, not a tidy-up."},
    ],
}

# --- sec 10 S0's PRE-REGISTERED bands, written before the results were read: (low, high, the band as the
# design writes it). A number outside its band is a hard stop for interpretation; a band is never moved to
# admit a number, and nothing but the design edits this table.
Band = tuple[float | None, float | None, str]
BANDS_2V: Mapping[str, Band] = {
    "pooled_change": (0.30, 0.38, ".30-.38"),
    "lone_top": (0.60, 0.67, ".60-.67"),
    "attack_given_tie_legal_bass_runner": (0.40, 0.58, ".40-.58"),
    "c_density_p50": (7.5, 8.5, "7.5-8.5"),
}
BANDS_3V: Mapping[str, Band] = {
    "lone_owner_top": (0.58, 0.68, ".58-.68"),
    "lone_owner_bass": (0.22, 0.32, ".22-.32"),
    "lone_owner_mid": (0.09, 0.14, ".09-.14"),
    "pooled_change": (0.18, 0.30, ".18-.30"),
    "palette_middle_C": (0.65, 0.80, ".65-.80"),
    "palette_middle_H": (0.12, 0.26, ".12-.26"),
    "palette_middle_T": (None, 0.02, "<= .02"),
    "downbeat_top|bass|C": (0.80, 0.93, ".80-.93"),
    "downbeat_top|mid|H": (None, 0.35, "<= .35"),
    "downbeat_bass|top|C": (0.40, 0.70, ".40-.70"),
    "co_attack_over_chance": (None, 0.9, "<= 0.9"),
}

# --- the design's own VALUES for the rows sec 10 S0 gave no band, quoted as sec 3.2 / sec 3.5 write them.
# They are citations: `in_band` reads "no prediction" for every one of them, and a difference from a staged
# number is a discrepancy to report, never a band to pass or fail.
DESIGN_2V: Mapping[str, str] = {
    "runner_set_shares": "top .425 bass .242 top+bass .229 none .105",
    "per_piece_change": ".09/.32/.65, 5.38",
    "press_change": ".346/.327",
    "tenure_mean": "2.34/1.78",
    "first_turn": "9/15",
    "top_share_per_piece": ".46/.67/.84 (sec 3.5 '.46-.84')",
    "roles_top_runs": "C .829 R' .112 H .033 T .026 (n=304)",
    "roles_bass_runs": "C .630 R' .260 H .058 T .052 (n=173)",
    "arcs_any": "fall .337 level .196 arch .185 rise .174",
}
DOWNBEAT_DESIGN_2V: tuple[tuple[str, str, str], ...] = (
    (LABEL_TOLERANCE, "top|bass|principal|ALL|downbeat", ".929 (210/226)"),
    (LABEL_TOLERANCE, "bass|top|principal|ALL|downbeat", ".789 (105/133)"),
    (LABEL_STRICT, "bass|top|principal|ALL|downbeat", ".677"),
)
TIE_LEGAL_DESIGN_2V: Mapping[tuple[str, str], str] = {("top", "bass"): ".644", ("bass", "top"): ".488"}
POOLED_CHANGE_DESIGN_2V: Mapping[str, str] = {"motion2": ".531", "inv2fig": ".337", "lute": ".007",
                                              "plus850": "0 (0/29)"}
DESIGN_3V: Mapping[str, str] = {
    "runner_set_shares": "none .386 top .350 bass .131 mid .057 top+bass .041",
    "roles_top_runs_fig3": "C/C .32 H/H .21 C/H .12 H/C .12 T/C .11 (n=179)",
    "roles_top_runs_fig13": "C/C .40 C/H .15 H/C .15 T/C .13 (n=145)",
    "press_change": ".20/.26",
    "tenure_by_third": "3.22/1.90/1.76",
    "adjacent_turns": "changes in 75/105",
    "middle_tacet": "31/511",
    "co_attack": ".438/.544 (all 14)",
    "contour_any": "fall .412 level .353 arch .071 rise .047 (85 turns)",
    "entry_offsets": "bass at 0 in 14/14; middle at 0 in 7, inside bar 1 in 5 (all 14)",
}


def press_share(path: Path = BASE_RECIPES) -> float:
    """The engine's authored press point (`D.trade.swap_halves_at`), where the late test splits a piece."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    rows = [v for v in raw.values() if isinstance(v, dict) and PRESS_DEVICE in v] if isinstance(raw, dict) else []
    assert len(rows) == 1 and isinstance(rows[0][PRESS_DEVICE], dict), (
        f"{path}: expected exactly one recipe block naming {PRESS_DEVICE}; the press point is read from it")
    value = rows[0][PRESS_DEVICE].get(PRESS_KEY)
    assert isinstance(value, float) and 0.0 < value < 1.0, f"{path}: {PRESS_DEVICE}.{PRESS_KEY} must be a share, got {value!r}"
    return value


def study(conn: sqlite3.Connection, db_path: str, pop: nc.Population,
          labels: Mapping[nc.MovementKey, Mapping[int, str]]) -> list[rl.Studied]:
    return [rl.Studied(piece=p, labels=dict(labels.get(p.key, {})), windows=nc.chord_windows(conn, db_path, p.movement_id))
            for p in nc.load_population(conn, pop)]


def _only(pop: nc.Population, keys: Sequence[nc.MovementKey], name: str) -> nc.Population:
    return nc.without(pop, [k for k in pop.members if k not in keys], name=name, design_bars=None,
                      cite=f"{pop.name} restricted to {[k.label for k in keys]}")


def sections_common(studied: Sequence[rl.Studied], voices: int, press: float) -> dict[str, object]:
    """The tables both voice counts carry."""
    plan_tol = ar.articulation(studied, voices, ar.ATTACK_TOLERANCE, runner_attack_only=False)
    return {
        "clock": clk.clock_report([s.piece for s in studied], voices, press),
        "roles": rl.companion_roles(studied, voices),
        "entries": rl.entry_offsets(studied, voices),
        "articulation_runner_attacks_tolerance": ar.articulation(studied, voices, ar.ATTACK_TOLERANCE, True),
        "articulation_runner_attacks_strict": ar.articulation(studied, voices, 0.0, True),
        "articulation_plan_grain_tolerance": plan_tol,
        "articulation_plan_grain_strict": ar.articulation(studied, voices, 0.0, False),
        "density": ar.density(studied, voices),
        "attack_totals": ar.attack_totals(studied, voices),
        "arcs": ln.arcs(studied, voices),
        "quotes_q0": ln.quotes_q0(studied, voices),
        "quality_tones": ln.quality_carriers(studied, voices),
        "strong_beat_members": ln.strong_beat_members(studied, voices),
    }


def sections_three(studied: Sequence[rl.Studied]) -> dict[str, object]:
    return {"secondary_roles": rl.secondary_roles(studied, 3), "presence": rl.presence(studied),
            "middle_given_top_runner_bass_companion": rl.middle_given_top_runner_bass_companion(studied),
            "downbeat_attack_palette_strict": ar.downbeat_attack_palette(studied, 3),
            "co_attack": ar.co_attack(studied, 3), "melodic_profile": ln.melodic_profile(studied, 3),
            "approach": ln.approach(studied, 3)}


def _staged(section: object) -> object:
    """Counts objects become their records; everything else is already plain data."""
    if isinstance(section, ar.ArticulationCounts):
        return {**ar.articulation_record(section), "hold_exchange": ar.exchange_record(section),
                "attack_given_tie_legality_backed_off": ar.attack_table_backoff(section)}
    return section


def legal_pooled(counts: ar.ArticulationCounts, seat: str, rank: str, legality: str) -> tuple[int, int]:
    hits = n = 0
    for (s, r, _klass, _role, reading, legal), (h, m) in counts.legal.items():
        if (s, r, reading, legal) == (seat, rank, ar.LEGAL_FULL, legality):
            hits, n = hits + h, n + m
    return hits, n


def _band(value: float | None, band: Band) -> str:
    """Whether a measured value lies inside its PRE-REGISTERED band (sec 10 S0). Never the other way round."""
    lo, hi, _text = band
    if value is None:
        return NO
    inside = (lo is None or value >= lo - BAND_SLACK) and (hi is None or value <= hi + BAND_SLACK)
    return YES if inside else NO


def _row(measure: str, value: float | None, band: Band, source: str) -> dict[str, object]:
    return {"measure": measure, "value": value, "predicted_band": band[2], "in_band": _band(value, band),
            "source": source}


def _reference(measure: str, value: object, design: object, source: str) -> dict[str, object]:
    return {"measure": measure, "value": value, "predicted_band": f"{NO_PREDICTION} (design value {design})",
            "in_band": NO_PREDICTION, "source": source}


def predictions_two(results: Mapping[str, Mapping[str, object]]) -> list[dict[str, object]]:
    main = results["prel2fig"]
    clock = main["clock"]
    tol = main["articulation_runner_attacks_tolerance"]
    rows = [_row("prel2fig pooled owner change", clock["owner_change"]["pooled_rate"], BANDS_2V["pooled_change"], SOURCE_2V),
            _row("prel2fig lone top share", clock["lone_owner_shares"]["top"], BANDS_2V["lone_top"], SOURCE_2V)]
    hits, n = legal_pooled(tol, "bass", "top", "tie_legal")
    rows.append(_row(f"prel2fig P(attack | tie legal, bass runner) [tolerance 1/48, full labels, runner-attack positions; "
                     f"{hits}/{n}]", st.share(hits, n), BANDS_2V["attack_given_tie_legal_bass_runner"], SOURCE_2V))
    for seat, rank in (("top", "bass"), ("bass", "top")):
        cell = main["density"].get(f"{seat}|{rank}|principal|C", {})
        q = cell.get("q10_50_90")
        rows.append(_row(f"prel2fig C density p50, {rank} companion under a {seat} runner (n={cell.get('n')})",
                         None if q is None else q[1], BANDS_2V["c_density_p50"], SOURCE_2V))
    for rank, x in main["quotes_q0"]["by_companion_rank"].items():
        rows.append({"measure": f"prel2fig Q0 {rank} C near {x['near']['hits']}/{x['near']['n']} vs far window "
                                f"{x['far_window']['hits']}/{x['far_window']['n']}",
                     "value": f"{x['near']['share']} vs {x['far_window']['share']}", "predicted_band": QUOTE_BAND_TEXT,
                     "in_band": YES if x["near_at_most_far_window"] else NO, "source": SOURCE_2V})
    return rows + references_two(results)


def references_two(results: Mapping[str, Mapping[str, object]]) -> list[dict[str, object]]:
    main = results["prel2fig"]
    clock = main["clock"]
    tol, strict = main["articulation_runner_attacks_tolerance"], main["articulation_runner_attacks_strict"]
    out = [_reference("prel2fig runner-set shares", clock["runner_set_shares"], DESIGN_2V["runner_set_shares"], SOURCE_2V_FACTS),
           _reference("prel2fig per-piece change q10/50/90, X2/df", [clock["owner_change"]["per_piece_rate_q10_50_90"],
                      clock["owner_change"]["x2_per_df"]], DESIGN_2V["per_piece_change"], SOURCE_2V_FACTS),
           _reference("prel2fig before/after press change", [clock["late_shortening"]["pooled_early"]["rate"],
                      clock["late_shortening"]["pooled_late"]["rate"]], DESIGN_2V["press_change"], SOURCE_2V_FACTS),
           _reference("prel2fig tenure mean top/bass", [clock["tenure_by_owner"]["top"].get("mean"),
                      clock["tenure_by_owner"]["bass"].get("mean")], DESIGN_2V["tenure_mean"], SOURCE_2V_FACTS),
           _reference("prel2fig first turn longer than later median", clock["late_shortening"]["first_turn_vs_later_median"],
                      DESIGN_2V["first_turn"], SOURCE_2V_FACTS),
           _reference("prel2fig top share per piece q10/50/90", clock["top_share_per_piece_q10_50_90"],
                      DESIGN_2V["top_share_per_piece"], SOURCE_2V_FACTS),
           _reference("prel2fig roles, top runs", main["roles"]["by_runner_seat"].get("top runs"),
                      DESIGN_2V["roles_top_runs"], SOURCE_2V_FACTS),
           _reference("prel2fig roles, bass runs", main["roles"]["by_runner_seat"].get("bass runs"),
                      DESIGN_2V["roles_bass_runs"], SOURCE_2V_FACTS),
           _reference("prel2fig arcs ANY|ANY|all", main["arcs"]["table"].get("ANY|ANY|all", {}).get("shares"),
                      DESIGN_2V["arcs_any"], SOURCE_2V_FACTS)]
    for label, key, design in DOWNBEAT_DESIGN_2V:
        counts = tol if label == LABEL_TOLERANCE else strict
        cell = _staged(counts)["attack_share"].get(key, {})
        out.append(_reference(f"prel2fig downbeat attack {key} ({label})", [cell.get("attacks"), cell.get("n"), cell.get("share")],
                              design, SOURCE_2V_FACTS))
    for (seat, rank), design in TIE_LEGAL_DESIGN_2V.items():
        out.append(_reference(f"prel2fig P(attack | tie legal) {rank} under a {seat} runner (tolerance, full)",
                              st.share(*legal_pooled(tol, seat, rank, "tie_legal")), design, SOURCE_2V_FACTS))
    for name, design in POOLED_CHANGE_DESIGN_2V.items():
        out.append(_reference(f"{name} pooled owner change", results[name]["clock"]["owner_change"]["pooled_rate"],
                              design, SOURCE_2V_FACTS))
    return out + [_anchor_reference("prel2fig", main)]


def _anchor_reference(name: str, result: Mapping[str, object]) -> dict[str, object]:
    """The owed negative's verdict, in the prediction rows so a reader of predictions.yaml meets it there."""
    record = result["harmony_anchor"]["negative_result"]
    return _reference(f"{name} runner-set changes anchored to harmony (sec 4.3's negative, measured here)",
                      {"verdict": record["verdict"],
                       "harmonic_anchors_that_anchor": record["evidence"]["harmonic_anchors_that_anchor"]},
                      DESIGN_NEGATIVE_ANCHOR, SOURCE_NEGATIVES)


def predictions_three(results: Mapping[str, Mapping[str, object]]) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for name in ("fig3", "fig13"):
        r = results[name]
        owners = r["clock"]["lone_owner_shares"]
        for rank in RANK_NAMES_3V:
            rows.append(_row(f"{name} lone-owner share {rank}", owners[rank], BANDS_3V[f"lone_owner_{rank}"], SOURCE_3V))
        rows.append(_row(f"{name} pooled owner change", r["clock"]["owner_change"]["pooled_rate"],
                         BANDS_3V["pooled_change"], SOURCE_3V))
        mid = r["middle_given_top_runner_bass_companion"].get(rl.PALETTE_CELL, {"n": 0, "shares": {}})
        for role in PALETTE_ROLES:
            rows.append(_row(f"{name} palette middle {role} given a top runner + C bass (n={mid['n']})",
                             mid["shares"].get(role, 0.0) if mid["n"] else None, BANDS_3V[f"palette_middle_{role}"],
                             SOURCE_3V))
        downbeat = r["downbeat_attack_palette_strict"]
        for key in DOWNBEAT_KEYS_3V:
            cell = downbeat.get(key, {})
            rows.append(_row(f"{name} downbeat attack {key} (palette, strict; {cell.get('attacks')}/{cell.get('n')})",
                             cell.get("share"), BANDS_3V[f"downbeat_{key}"], SOURCE_3V))
        ratio = r["co_attack"]["ratio_observed_to_baseline"]
        rows.append(_row(f"{name} co-attack / chance (same-configuration baseline)", ratio,
                         BANDS_3V["co_attack_over_chance"], SOURCE_3V))
    return rows + references_three(results)


def references_three(results: Mapping[str, Mapping[str, object]]) -> list[dict[str, object]]:
    fig3, fig13 = results["fig3"], results["fig13"]
    return [
        _reference("fig3 runner-set shares", fig3["clock"]["runner_set_shares"], DESIGN_3V["runner_set_shares"], SOURCE_3V_FACTS),
        _reference("fig3 roles, top runs", fig3["roles"]["by_runner_seat"].get("top runs"), DESIGN_3V["roles_top_runs_fig3"], SOURCE_3V_FACTS),
        _reference("fig13 roles, top runs", fig13["roles"]["by_runner_seat"].get("top runs"), DESIGN_3V["roles_top_runs_fig13"], SOURCE_3V_FACTS),
        _reference("fig3 before/after press change", [fig3["clock"]["late_shortening"]["pooled_early"]["rate"],
                   fig3["clock"]["late_shortening"]["pooled_late"]["rate"]], DESIGN_3V["press_change"], SOURCE_3V_FACTS),
        _reference("fig3 tenure by turn-start third (means)", [fig3["clock"]["late_shortening"]["tenure_by_turn_start_third"][k].get("mean")
                                                              for k in ("0", "1", "2")], DESIGN_3V["tenure_by_third"], SOURCE_3V_FACTS),
        _reference("fig13 adjacent turns same modal vector", fig13["roles"]["adjacent_turns_same_modal_vector"],
                   DESIGN_3V["adjacent_turns"], SOURCE_3V_FACTS),
        _reference("fig3 middle tacet bars", fig3["presence"]["middle_tacet_bars_total"], DESIGN_3V["middle_tacet"], SOURCE_3V_FACTS),
        _reference("fig13 co-attack observed / baseline", [fig13["co_attack"]["observed"],
                   fig13["co_attack"]["same_configuration_other_bar_baseline"]], DESIGN_3V["co_attack"], SOURCE_3V_FACTS),
        _reference("fig13 contour ANY|ANY|all", fig13["arcs"]["table"].get("ANY|ANY|all", {}).get("shares"),
                   DESIGN_3V["contour_any"], SOURCE_3V_FACTS),
        _reference("fig13 entry offsets per rank", fig13["entries"]["per_rank"], DESIGN_3V["entry_offsets"], SOURCE_3V_FACTS),
        _anchor_reference("fig13", fig13),
        _anchor_reference("fig3", fig3),
    ]


def non_trading_class(results: Mapping[str, Mapping[str, object]], design: str) -> dict[str, object]:
    """sec 4.3 / 4.4 / R2: THE non-trading class, decided ONCE for all N. Every piece of every population is
    tested against the DESIGN population's pooled change rate (its own pairs removed when it is a member),
    one-sided binomial p < .05. It is the only such test in S0: a per-population copy would read lute's own
    near-zero rate as the reference and let a piece that never trades pass (`texture_grammar_clock`)."""
    reference = results[design]["clock"]
    pooled = (reference["owner_change"]["changes"], reference["owner_change"]["pairs"])
    members = {row["movement"]: row for row in reference["per_piece"]}
    by_population: dict[str, list[dict[str, object]]] = {}
    for name, r in results.items():
        rows = []
        for row in r["clock"]["per_piece"]:
            own = members.get(row["movement"], {"changes": 0, "pairs": 0})
            rate = (pooled[0] - own["changes"]) / (pooled[1] - own["pairs"])
            p = st.binomial_lower(row["changes"], row["pairs"], rate) if row["pairs"] else None
            rows.append({"movement": row["movement"], "changes": row["changes"], "pairs": row["pairs"],
                         "reference_rate": round(rate, st.SHARE_PLACES),
                         "p_lower": None if p is None else round(p, st.P_PLACES),
                         "non_trading": bool(p is not None and p < st.ALPHA)})
        by_population[name] = rows
    return {"test": f"per piece, change count below the {design} pooled rate (own pairs removed) at one-sided binomial p < .05",
            "design_population": design, "reference_pooled": {"changes": pooled[0], "pairs": pooled[1]},
            "class": sorted({row["movement"] for rows in by_population.values() for row in rows if row["non_trading"]}),
            "by_population": by_population}


def _write(out_dir: Path, name: str, data: object) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.yaml").write_text(yaml.safe_dump(data, sort_keys=False, width=120, allow_unicode=False),
                                          encoding="utf-8")


def _populations(voices: int) -> dict[str, tuple[nc.Population, str]]:
    if voices == 2:
        return {"prel2fig": (nc.population("prel2fig"), "preludes"), "motion2": (nc.population("motion2"), "preludes"),
                "inv2fig": (nc.population("inv2fig"), "inventions"), "lute": (nc.population("lute"), "preludes"), "plus850": (nc.population("plus850"), "preludes")}
    return {"fig13": (nc.population("fig13"), "preludes"), "fig13_no_0405": (nc.population("fig13_no_0405"), "preludes"), "fig3": (nc.population("fig3"), "preludes"),
            "bwv846": (_only(nc.population("fig3"), nc.movement_set("own_texture_846"), "bwv846"), "preludes"),
            "m11": (_only(nc.population("fig3"), M11, "m11"), "motion_preludes")}


def label_coverage(studied: Sequence[rl.Studied]) -> dict[str, object]:
    """The staged labels come from an older corpus generation: a labelled bar past the live piece's last bar would say
    the bar grids disagree. Recorded per piece, never silently trusted."""
    rows = {s.piece.key.label: {"bars": s.piece.n_bars, "labelled_bars": len(s.labels),
                                "last_labelled_bar_index": max(s.labels) if s.labels else None} for s in studied}
    overflow = [k for k, v in rows.items() if v["last_labelled_bar_index"] is not None and v["last_labelled_bar_index"] >= v["bars"]]
    return {"pieces": rows, "labels_past_the_last_live_bar": overflow}


def harmony_anchor(conn: sqlite3.Connection, db_path: str, studied: Sequence[rl.Studied]) -> dict[str, object]:
    """sec 4.3's owed negative, over one population: the wf2 `anchor.py` port (`texture_grammar_anchor`)."""
    seams = {s.piece.key: anc.seam_rows(conn, db_path, s.piece.movement_id) for s in studied}
    return anc.anchor_report([s.piece for s in studied], seams)


def negative_results(results: Mapping[str, Mapping[str, object]]) -> dict[str, object]:
    """Every negative result these tables measured, gathered as RECORDS (sec 4.3: no negative is dropped, and
    none is staged as a bare numeric field). A population whose table does not exist at this N is absent."""
    out: dict[str, object] = {}
    for name, r in results.items():
        rows = [r["clock"]["late_shortening"]["negative_result"], r["harmony_anchor"]["negative_result"]]
        rows += list(r["quotes_q0"]["negative_results"])
        rows += [r["presence"]["negative_result"]] if "presence" in r else []
        out[name] = rows
    return {"note": ("the sec 4.3 negatives these tables decide, each with its method, its evidence and its "
                     "verdict. The three the TABLES carry rather than decide -- no per-device secondary role "
                     "table at this n (the backoff chain in secondary_roles), no reversal veto (the arcs "
                     "table's reversal_against_net) and no late halving at N=2 (the clock's quintiles) -- stay "
                     "in their own tables, where their counts are."),
            "by_population": out}


def run(conn: sqlite3.Connection, db_path: str, voices: int) -> tuple[dict[str, dict[str, object]], dict[str, object]]:
    press = press_share()
    results: dict[str, dict[str, object]] = {}
    label_records: dict[str, object] = {}
    for name, (pop, run_name) in _populations(voices).items():
        staged = nc.device_labels(LABEL_RUNS[run_name], pop.members)
        studied = study(conn, db_path, pop, staged.labels)
        label_records[name] = {**staged.record(), "coverage": label_coverage(studied)}
        results[name] = {**sections_common(studied, voices, press), **(sections_three(studied) if voices == 3 else {}),
                         "harmony_anchor": harmony_anchor(conn, db_path, studied)}
    return results, {"press_share": press, "label_runs": label_records}


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Mine S0's texture grammar (prelude_voices.md sec 10) and stage it.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--voices", type=int, choices=(2, 3), required=True)
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    results, meta = run(conn, ns.db, ns.voices)
    out = nc.staged_dir(TOPIC[ns.voices])
    tables = sorted({t for r in results.values() for t in r})
    for table in tables:
        _write(out, table, {name: _staged(r[table]) for name, r in results.items() if table in r})
    predict: Callable = predictions_two if ns.voices == 2 else predictions_three
    rows = predict(results)
    _write(out, "non_trading", non_trading_class(results, "prel2fig" if ns.voices == 2 else "fig13"))
    _write(out, "negative_results", negative_results(results))
    _write(out, "predictions", {"hard_stop_rule": "a number outside its band is a hard stop for interpretation: report it, "
                                                  "never tune a definition to move it", "rows": rows})
    pops = _populations(ns.voices)
    extra = {"voices": ns.voices, "tables": tables + ["non_trading", "negative_results", "predictions"],
             "restaged": RESTAGED, **meta,
             "population_notes": {name: pop.cite for name, (pop, _) in pops.items()},
             "definitions": {"runner": "R1: 16th time-coverage >= half the bar (nvoice_corpus)",
                             "rank": "piece-median rank, 0 = top; melodic profile reads the per-bar rank",
                             "attack_tolerance_whole_notes": ar.ATTACK_TOLERANCE,
                             "backoff": ("texture_grammar_stats module docstring (sec 4.3); applied to every CATEGORICAL conditioned table ""(roles by device, secondary roles, attack given tie legality, hold exchange, arc shapes, melodic profile, ""quality-tone carriers, strong-beat members); quantile tables (density, attack totals, approach) record n per ""cell and are not backed off")}}
    if ns.voices == 3:
        extra["floor_exception"] = FLOOR_EXCEPTION_3V
        extra["exclusions_0405_sensitivity"] = [k.as_triple() for k in nc.movement_set("catalogue_key_wrong_0405")]
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/mine_texture_grammar.py",
                        populations={name: pop.members for name, (pop, _) in pops.items()}, extra=extra)
    for row in rows:
        print(f"{row['in_band']:>13}  {row['measure']}: {row['value']}  [{row['predicted_band']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
