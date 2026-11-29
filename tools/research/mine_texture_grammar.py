# lawcheck: M008 analysis tool -- the S0 texture-grammar miner's CLI: loads the pinned populations with their staged device labels and chord windows, runs every table module per population, stages the tables and the predicted-band comparison
"""mine_texture_grammar -- S0's texture grammar at N=2 and N=3, staged under data/mined/nvoice/texture_<N>v/.

    .venv\\Scripts\\python.exe tools\\research\\mine_texture_grammar.py --db D:\\projects\\serenda\\corpus\\canonical.db --voices 2
    .venv\\Scripts\\python.exe tools\\research\\mine_texture_grammar.py --db D:\\projects\\serenda\\corpus\\canonical.db --voices 3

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

THE PLAN READINGS (re-staged 2026-09-25 for S2, `RESTAGED_S2`): beside each table a plan draws from, the same
table read over the outcomes the plan's options hold (`texture_grammar_stats`, THE PLAN VOCABULARY), and the
clock's trading-only population, which needs the one non-trading class and is therefore added after it is decided.

THE PREDICTED BANDS ARE DATA, not code (#0524, the operator's 2026-09-18 ruling): each run reads its own
`data/mined/nvoice/texture_<N>v/preregistration.yaml` through `nvoice_preregistration`, BEFORE the corpus is
opened, and refuses a registration it does not implement. Editing sec 10 S0's predictions is no longer a code
change. What stays code is what this tool EXECUTES -- the band test, the "no prediction" reference rule, the
class tokens the staged tables are keyed by -- for the reason `nvoice_rank` states: every reader switches on
those, so a YAML re-spelling could only drift.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping, Sequence

import yaml

import nvoice_corpus as nc
import nvoice_preregistration as pre
import texture_grammar_anchor as anc
import texture_grammar_artic as ar
import texture_grammar_clock as clk
import texture_grammar_line as ln
import texture_grammar_roles as rl
import texture_grammar_stats as st

_REPO = Path(__file__).resolve().parents[2]
BASE_RECIPES = _REPO / "data" / "grammars" / "device_schedule" / "base_recipes.yaml"
PRESS_DEVICE = "D.trade"
PRESS_KEY = "swap_halves_at"
LABEL_RUNS = {"preludes": "preludes", "motion_preludes": "motion_preludes", "inventions": "inventions"}
# The member lists live in `data/selection/populations.yaml`, never here.
M11 = nc.movement_set("m11_device_labels")
FLOOR_EXCEPTION_3V = nc.FLOOR_EXCEPTION_3V
TOPIC = {2: "texture_2v", 3: "texture_3v"}
NO_PREDICTION = "no prediction"
LABEL_TOLERANCE, LABEL_STRICT = "tolerance", "strict"
# The design SECTION each row is quoted from is the registration's (`source_bands`, `source_design_values`);
# this one is not, because sec 4.3's negative is a row the design states NO number for, so it is not a
# pre-registered choice but a statement about what the design does not predict.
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

RESTAGED_S2 = {
    "when": "2026-09-25, re-staged on the live corpus with the readings S2 needs (prelude_voices.md sec 10 S0)",
    "why": ("S2 draws from these tables, and a draw can produce only its options' outcomes: R' and T are no "
            "secondary role a plan draws (sec 8 item 4), trough and other no CompanionArc shape, rest, "
            "suspension_legal and neither no articulation option; the measured hold exchange mixes legal and "
            "illegal tie positions; and the clock population is the TRADING pieces, whose quantiles sec 9 owed"),
    "added": [
        "secondary_roles.yaml (N=3): `plan_vocabulary` per population -- the table over {C, H}, R' and T "
        "excluded and counted (never folded into C), backed off by the same rule.",
        "density_plan_vocabulary.yaml (new table; density.yaml is a map of cells, so the reading sits beside it, "
        "not in it): C-only bands by (runner seat, class) and by class; H (in the vocabulary, no band) and R' "
        "(excluded) counted.",
        "arcs.yaml: `plan_vocabulary` per population -- the shape-by-(length, class) table over {rise, fall, "
        "arch, level}, trough and other excluded and counted.",
        "articulation_*.yaml: `plan_options` per population -- P(attack | tie legal, runner seat, rank, role) over "
        "{attack, tie} at LEGAL positions only (tie = tie_legal or held_into_new_chord_member; rest, "
        "suspension_legal and neither excluded and counted; a row whose counted voice is R' excluded and "
        "counted, never pooled into a parent a C or H cell backs off to), and the hold exchange re-read on a C or "
        "H secondary's legal rows over the same options, its backoff chain rooted at that table's root (the "
        "tie_legal level).",
        "downbeat_attack_all_voice_strict.yaml (N=3, new table): the downbeat strikes pooled over voices, the "
        "density-wall referent (sec 11 risk 2).",
        "clock.yaml: `outer_owner_change` (per-piece counts over outer pairs), `trading_rates` and "
        "`trading_rates_outer` per population (texture_grammar_clock module docstring, THE CLOCK POPULATION).",
    ],
    "unchanged": "every value staged before this re-stage: each addition is a new key or a new table",
}
PLAN_VOCABULARY_DEFINITION = ("texture_grammar_stats module docstring (THE PLAN VOCABULARY): a table a plan draws "
                              "from, re-read over the outcomes the plan's options hold; every other outcome excluded "
                              "and counted, never folded into a kept one; the kept counts backed off by the same rule")

# --- sec 10 S0's PRE-REGISTERED bands and quoted design values: (low, high, the band as the design writes
# it), read from `data/mined/nvoice/texture_<N>v/preregistration.yaml`. A number outside its band is a hard
# stop for interpretation; a band is never moved to admit a number. The table was PYTHON until #0524, which
# is the defect: nothing but the design edits it, and editing it must therefore not be a code change.
Band = tuple[float | None, float | None, str]
REGISTRATION_SCHEMA = "nvoice_texture_grammar_preregistration"
REGISTRATION_VERSION = 1
_REGISTRATION_KEYS = (pre.SCHEMA_KEY, pre.VERSION_KEY, "voices", "source_bands", "source_design_values",
                      "bands", "design_values", "downbeat_design", "tie_legal_design", "pooled_change_design")
_BAND_KEYS = ("low", "high", "as_written")
_DOWNBEAT_KEYS = ("labels", "key", "design")
_TIE_LEGAL_KEYS = ("seat", "rank", "design")
_POOLED_KEYS = ("population", "design")


@dataclass(frozen=True)
class Registration:
    """One voice count's pre-registration. `bands` are PREDICTIONS; every other field is a design value
    quoted with no band, whose row reads "no prediction" and whose difference from a staged number is a
    discrepancy to report."""
    voices: int
    source_bands: str
    source_design_values: str
    bands: Mapping[str, Band]
    design_values: Mapping[str, str]
    downbeat_design: tuple[tuple[str, str, str], ...]
    tie_legal_design: tuple[tuple[tuple[str, str], str], ...]
    pooled_change_design: tuple[tuple[str, str], ...]


def registration(voices: int) -> Registration:
    """sec 10 S0's registration for this run, from the topic it stages into. External data: every key,
    type and token is checked, and an unreadable registration stops the run before anything is measured."""
    where = f"{nc.staged_dir(TOPIC[voices]) / pre.REGISTRATION_FILE}"
    body = pre.read(nc.staged_dir(TOPIC[voices]), schema=REGISTRATION_SCHEMA, version=REGISTRATION_VERSION,
                    keys=_REGISTRATION_KEYS)
    assert body["voices"] == voices, (
        f"{where}: registered for {body['voices']!r} voices, run at {voices}; each topic carries its own")
    bands = pre.mapping(body, "bands", where=where)
    return Registration(
        voices=voices, source_bands=pre.text(body, "source_bands", where=where),
        source_design_values=pre.text(body, "source_design_values", where=where),
        bands={name: _read_band(row, where=f"{where}: bands.{name}") for name, row in bands.items()},
        design_values=pre.strings(body, "design_values", where=where),
        downbeat_design=tuple(
            (pre.one_of(r, "labels", allowed=(LABEL_TOLERANCE, LABEL_STRICT), where=where),
             pre.text(r, "key", where=where), pre.text(r, "design", where=where))
            for r in pre.rows(body, "downbeat_design", keys=_DOWNBEAT_KEYS, where=where)),
        tie_legal_design=tuple(
            ((pre.text(r, "seat", where=where), pre.text(r, "rank", where=where)), pre.text(r, "design", where=where))
            for r in pre.rows(body, "tie_legal_design", keys=_TIE_LEGAL_KEYS, where=where)),
        pooled_change_design=tuple(
            (pre.text(r, "population", where=where), pre.text(r, "design", where=where))
            for r in pre.rows(body, "pooled_change_design", keys=_POOLED_KEYS, where=where)))


def _read_band(row: object, *, where: str) -> Band:
    got = pre.exact(row, _BAND_KEYS, where=where)
    return (pre.bound(got, "low", where=where), pre.bound(got, "high", where=where),
            pre.text(got, "as_written", where=where))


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
        "density_plan_vocabulary": ar.density_plan_vocabulary(studied, voices),
        "attack_totals": ar.attack_totals(studied, voices),
        "arcs": ln.arcs(studied, voices),
        "quotes_q0": ln.quotes_q0(studied, voices),
        "quality_tones": ln.quality_carriers(studied, voices),
        "strong_beat_members": ln.strong_beat_members(studied, voices),
    }


def sections_three(studied: Sequence[rl.Studied]) -> dict[str, object]:
    return {"secondary_roles": {**rl.secondary_roles(studied, 3),
                                "plan_vocabulary": rl.secondary_roles_plan_vocabulary(studied, 3)},
            "presence": rl.presence(studied),
            "middle_given_top_runner_bass_companion": rl.middle_given_top_runner_bass_companion(studied),
            "downbeat_attack_palette_strict": ar.downbeat_attack_palette(studied, 3),
            "downbeat_attack_all_voice_strict": ar.downbeat_attack_all_voice(studied, 3),
            "co_attack": ar.co_attack(studied, 3), "melodic_profile": ln.melodic_profile(studied, 3),
            "approach": ln.approach(studied, 3)}


def _staged(section: object) -> object:
    """Counts objects become their records; everything else is already plain data."""
    if isinstance(section, ar.ArticulationCounts):
        return {**ar.articulation_record(section), "hold_exchange": ar.exchange_record(section),
                "attack_given_tie_legality_backed_off": ar.attack_table_backoff(section),
                "plan_options": ar.plan_options_record(section)}
    return section


def legal_pooled(counts: ar.ArticulationCounts, seat: str, rank: str, legality: str) -> tuple[int, int]:
    hits = n = 0
    for (s, r, _klass, _role, reading, legal), (h, m) in counts.legal.items():
        if (s, r, reading, legal) == (seat, rank, ar.LEGAL_FULL, legality):
            hits, n = hits + h, n + m
    return hits, n


def _band(value: float | None, band: Band) -> str:
    """Whether a measured value lies inside its PRE-REGISTERED band (sec 10 S0), by the one shared rule."""
    lo, hi, _text = band
    return pre.band_verdict(value, lo, hi)


def _row(measure: str, value: float | None, band: Band, source: str) -> dict[str, object]:
    return {"measure": measure, "value": value, "predicted_band": band[2], "in_band": _band(value, band),
            "source": source}


def _reference(measure: str, value: object, design: object, source: str) -> dict[str, object]:
    return {"measure": measure, "value": value, "predicted_band": f"{NO_PREDICTION} (design value {design})",
            "in_band": NO_PREDICTION, "source": source}


def predictions_two(results: Mapping[str, Mapping[str, object]], reg: Registration) -> list[dict[str, object]]:
    main = results["prel2fig"]
    clock = main["clock"]
    tol = main["articulation_runner_attacks_tolerance"]
    rows = [_row("prel2fig pooled owner change", clock["owner_change"]["pooled_rate"], reg.bands["pooled_change"], reg.source_bands),
            _row("prel2fig lone top share", clock["lone_owner_shares"]["top"], reg.bands["lone_top"], reg.source_bands)]
    hits, n = legal_pooled(tol, "bass", "top", "tie_legal")
    rows.append(_row(f"prel2fig P(attack | tie legal, bass runner) [tolerance 1/48, full labels, runner-attack positions; "
                     f"{hits}/{n}]", st.share(hits, n), reg.bands["attack_given_tie_legal_bass_runner"], reg.source_bands))
    for seat, rank in (("top", "bass"), ("bass", "top")):
        cell = main["density"].get(f"{seat}|{rank}|principal|C", {})
        q = cell.get("q10_50_90")
        rows.append(_row(f"prel2fig C density p50, {rank} companion under a {seat} runner (n={cell.get('n')})",
                         None if q is None else q[1], reg.bands["c_density_p50"], reg.source_bands))
    for rank, x in main["quotes_q0"]["by_companion_rank"].items():
        rows.append({"measure": f"prel2fig Q0 {rank} C near {x['near']['hits']}/{x['near']['n']} vs far window "
                                f"{x['far_window']['hits']}/{x['far_window']['n']}",
                     "value": f"{x['near']['share']} vs {x['far_window']['share']}", "predicted_band": QUOTE_BAND_TEXT,
                     "in_band": pre.IN_BAND if x["near_at_most_far_window"] else pre.OUT_OF_BAND, "source": reg.source_bands})
    return rows + references_two(results, reg)


def references_two(results: Mapping[str, Mapping[str, object]], reg: Registration) -> list[dict[str, object]]:
    main = results["prel2fig"]
    clock = main["clock"]
    tol, strict = main["articulation_runner_attacks_tolerance"], main["articulation_runner_attacks_strict"]
    out = [_reference("prel2fig runner-set shares", clock["runner_set_shares"], reg.design_values["runner_set_shares"], reg.source_design_values),
           _reference("prel2fig per-piece change q10/50/90, X2/df", [clock["owner_change"]["per_piece_rate_q10_50_90"],
                      clock["owner_change"]["x2_per_df"]], reg.design_values["per_piece_change"], reg.source_design_values),
           _reference("prel2fig before/after press change", [clock["late_shortening"]["pooled_early"]["rate"],
                      clock["late_shortening"]["pooled_late"]["rate"]], reg.design_values["press_change"], reg.source_design_values),
           _reference("prel2fig tenure mean top/bass", [clock["tenure_by_owner"]["top"].get("mean"),
                      clock["tenure_by_owner"]["bass"].get("mean")], reg.design_values["tenure_mean"], reg.source_design_values),
           _reference("prel2fig first turn longer than later median", clock["late_shortening"]["first_turn_vs_later_median"],
                      reg.design_values["first_turn"], reg.source_design_values),
           _reference("prel2fig top share per piece q10/50/90", clock["top_share_per_piece_q10_50_90"],
                      reg.design_values["top_share_per_piece"], reg.source_design_values),
           _reference("prel2fig roles, top runs", main["roles"]["by_runner_seat"].get("top runs"),
                      reg.design_values["roles_top_runs"], reg.source_design_values),
           _reference("prel2fig roles, bass runs", main["roles"]["by_runner_seat"].get("bass runs"),
                      reg.design_values["roles_bass_runs"], reg.source_design_values),
           _reference("prel2fig arcs ANY|ANY|all", main["arcs"]["table"].get("ANY|ANY|all", {}).get("shares"),
                      reg.design_values["arcs_any"], reg.source_design_values)]
    for label, key, design in reg.downbeat_design:
        counts = tol if label == LABEL_TOLERANCE else strict
        cell = _staged(counts)["attack_share"].get(key, {})
        out.append(_reference(f"prel2fig downbeat attack {key} ({label})", [cell.get("attacks"), cell.get("n"), cell.get("share")],
                              design, reg.source_design_values))
    for (seat, rank), design in reg.tie_legal_design:
        out.append(_reference(f"prel2fig P(attack | tie legal) {rank} under a {seat} runner (tolerance, full)",
                              st.share(*legal_pooled(tol, seat, rank, "tie_legal")), design, reg.source_design_values))
    for name, design in reg.pooled_change_design:
        out.append(_reference(f"{name} pooled owner change", results[name]["clock"]["owner_change"]["pooled_rate"],
                              design, reg.source_design_values))
    return out + [_anchor_reference("prel2fig", main)]


def _anchor_reference(name: str, result: Mapping[str, object]) -> dict[str, object]:
    """The owed negative's verdict, in the prediction rows so a reader of predictions.yaml meets it there."""
    record = result["harmony_anchor"]["negative_result"]
    return _reference(f"{name} runner-set changes anchored to harmony (sec 4.3's negative, measured here)",
                      {"verdict": record["verdict"],
                       "harmonic_anchors_that_anchor": record["evidence"]["harmonic_anchors_that_anchor"]},
                      DESIGN_NEGATIVE_ANCHOR, SOURCE_NEGATIVES)


def predictions_three(results: Mapping[str, Mapping[str, object]], reg: Registration) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for name in ("fig3", "fig13"):
        r = results[name]
        owners = r["clock"]["lone_owner_shares"]
        for rank in RANK_NAMES_3V:
            rows.append(_row(f"{name} lone-owner share {rank}", owners[rank], reg.bands[f"lone_owner_{rank}"], reg.source_bands))
        rows.append(_row(f"{name} pooled owner change", r["clock"]["owner_change"]["pooled_rate"],
                         reg.bands["pooled_change"], reg.source_bands))
        mid = r["middle_given_top_runner_bass_companion"].get(rl.PALETTE_CELL, {"n": 0, "shares": {}})
        for role in PALETTE_ROLES:
            rows.append(_row(f"{name} palette middle {role} given a top runner + C bass (n={mid['n']})",
                             mid["shares"].get(role, 0.0) if mid["n"] else None, reg.bands[f"palette_middle_{role}"],
                             reg.source_bands))
        downbeat = r["downbeat_attack_palette_strict"]
        for key in DOWNBEAT_KEYS_3V:
            cell = downbeat.get(key, {})
            rows.append(_row(f"{name} downbeat attack {key} (palette, strict; {cell.get('attacks')}/{cell.get('n')})",
                             cell.get("share"), reg.bands[f"downbeat_{key}"], reg.source_bands))
        ratio = r["co_attack"]["ratio_observed_to_baseline"]
        rows.append(_row(f"{name} co-attack / chance (same-configuration baseline)", ratio,
                         reg.bands["co_attack_over_chance"], reg.source_bands))
    return rows + references_three(results, reg)


def references_three(results: Mapping[str, Mapping[str, object]], reg: Registration) -> list[dict[str, object]]:
    fig3, fig13 = results["fig3"], results["fig13"]
    return [
        _reference("fig3 runner-set shares", fig3["clock"]["runner_set_shares"], reg.design_values["runner_set_shares"], reg.source_design_values),
        _reference("fig3 roles, top runs", fig3["roles"]["by_runner_seat"].get("top runs"), reg.design_values["roles_top_runs_fig3"], reg.source_design_values),
        _reference("fig13 roles, top runs", fig13["roles"]["by_runner_seat"].get("top runs"), reg.design_values["roles_top_runs_fig13"], reg.source_design_values),
        _reference("fig3 before/after press change", [fig3["clock"]["late_shortening"]["pooled_early"]["rate"],
                   fig3["clock"]["late_shortening"]["pooled_late"]["rate"]], reg.design_values["press_change"], reg.source_design_values),
        _reference("fig3 tenure by turn-start third (means)", [fig3["clock"]["late_shortening"]["tenure_by_turn_start_third"][k].get("mean")
                                                              for k in ("0", "1", "2")], reg.design_values["tenure_by_third"], reg.source_design_values),
        _reference("fig13 adjacent turns same modal vector", fig13["roles"]["adjacent_turns_same_modal_vector"],
                   reg.design_values["adjacent_turns"], reg.source_design_values),
        _reference("fig3 middle tacet bars", fig3["presence"]["middle_tacet_bars_total"], reg.design_values["middle_tacet"], reg.source_design_values),
        _reference("fig13 co-attack observed / baseline", [fig13["co_attack"]["observed"],
                   fig13["co_attack"]["same_configuration_other_bar_baseline"]], reg.design_values["co_attack"], reg.source_design_values),
        _reference("fig13 contour ANY|ANY|all", fig13["arcs"]["table"].get("ANY|ANY|all", {}).get("shares"),
                   reg.design_values["contour_any"], reg.source_design_values),
        _reference("fig13 entry offsets per rank", fig13["entries"]["per_rank"], reg.design_values["entry_offsets"], reg.source_design_values),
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
    reg = registration(ns.voices)   # the registration first, before anything is measured
    conn = nc.open_ro(ns.db)
    results, meta = run(conn, ns.db, ns.voices)
    out = nc.staged_dir(TOPIC[ns.voices])
    trading = non_trading_class(results, "prel2fig" if ns.voices == 2 else "fig13")
    for r in results.values():   # the clock population needs the ONE class, decided over every population's clock
        r["clock"].update(clk.trading_readings(r["clock"], non_trading=trading["class"]))
    tables = sorted({t for r in results.values() for t in r})
    for table in tables:
        _write(out, table, {name: _staged(r[table]) for name, r in results.items() if table in r})
    predict: Callable = predictions_two if ns.voices == 2 else predictions_three
    rows = predict(results, reg)
    _write(out, "non_trading", trading)
    _write(out, "negative_results", negative_results(results))
    _write(out, "predictions", {"hard_stop_rule": "a number outside its band is a hard stop for interpretation: report it, "
                                                  "never tune a definition to move it", "rows": rows})
    pops = _populations(ns.voices)
    extra = {"voices": ns.voices, "tables": tables + ["non_trading", "negative_results", "predictions"],
             "restaged": RESTAGED, "restaged_2026_09_25": RESTAGED_S2, **meta,
             "population_notes": {name: pop.cite for name, (pop, _) in pops.items()},
             "definitions": {"runner": "R1: 16th time-coverage >= half the bar (nvoice_corpus)",
                             "rank": "piece-median rank, 0 = top; melodic profile reads the per-bar rank",
                             "attack_tolerance_whole_notes": ar.ATTACK_TOLERANCE,
                             "backoff": ("texture_grammar_stats module docstring (sec 4.3); applied to every CATEGORICAL conditioned table ""(roles by device, secondary roles, attack given tie legality, hold exchange, arc shapes, melodic profile, ""quality-tone carriers, strong-beat members); quantile tables (density, attack totals, approach) record n per ""cell and are not backed off"),
                             "plan_vocabulary": PLAN_VOCABULARY_DEFINITION}}
    if ns.voices == 3:
        extra["floor_exception"] = FLOOR_EXCEPTION_3V
        extra["exclusions_0405_sensitivity"] = [k.as_triple() for k in nc.movement_set("catalogue_key_wrong_0405")]
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/mine_texture_grammar.py",
                        populations={name: pop.members for name, (pop, _) in pops.items()}, extra=extra)
    for row in rows:
        print(f"{row['in_band']:>13}  {row['measure']}: {row['value']}  [{row['predicted_band']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
