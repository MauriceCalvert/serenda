"""Shared entry-planning fixtures: the argument set, and the plan it produces.

NOT collected (no `_test` suffix), so it holds the builders two test modules need without either
importing the other. The planning helper mirrors `imitative.build_spans`'s own order -- the
exhibition ledger first (the pile's size reads its floor), then the development, then the entries
-- because that order is the contract, not an implementation detail (fingerprints W1/W2).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import CadenceSpec
from planner import arc_planner, cadence_planner, entry_planner
from planner.development_placer import plan_development
from planner.entry_planner_spans import _entry_bars, _recap_bar
from planner.exhibition_ledger import build_ledger
from tests.genre_fixture import pile_entries_max
from planner.pile_waves import pile_waves
from tests.formal_planner_fixtures import TEMPLATES, make_brief, make_pair, make_scoring


def entry_args(*, block_the_recap: bool = False) -> dict:
    """A plan_entries argument set: total_bars 20, entry_bars 2, a final PAC at 20 ([19, 20]).

    The peroration's recap slot is 19 - 2 - 2 = bar 15. `block_the_recap` puts an interior
    cadence on it ([14, 15]) -- the shape that used to drive the one-bar-prep FALLBACK, and which
    W1's journey reservation now makes unreachable: the last key area holds the return statement,
    its link, the peroration and the preparation, so a blocked recap is a plan whose journey those
    bounds did not cover, and the peroration ASSERTS rather than sliding (fingerprints W2 S4.4)."""
    scoring = make_scoring()
    total_bars: int = 20
    arc = arc_planner.plan_arc(
        total_bars=total_bars, curve_name="arch", scoring=scoring,
    )

    def _cad(bar: int, is_final: bool) -> CadenceSpec:
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        # This fixture only needs a valid 2-bar PAC; the composta is the
        # ungated default realisation (the peroration logic under test is
        # independent of which PAC template is stamped).
        template_name: str = "cadenza_composta"
        return CadenceSpec(
            bar=bar, cadence_type="PAC", local_key="C",
            suspension=cadence_planner.suspension_for(
                tension=tension, inversion_interval=7,
            ),
            bars=2,
            octaves=cadence_planner._octaves_for(
                template_name=template_name, local_key="C",
                start_bar=bar - 1, arc=arc, scoring=scoring,
                total_bars=total_bars, metre=(4, 4), templates_path=TEMPLATES,
                is_final=is_final,
            ),
            template=template_name,
        )

    cadences = (
        [_cad(bar=15, is_final=False), _cad(bar=20, is_final=True)] if block_the_recap
        else [_cad(bar=20, is_final=True)])
    return dict(
        key_journey=[(1, "C")],
        cadences=cadences,
        arc=arc,
        pair=make_pair(),
        voice_count=2,
        total_bars=total_bars,
        scoring=scoring,
    )


def planned(args: dict, **over) -> list:
    """`plan_entries` over a fixture arg dict, with its development plan and exhibition ledger.

    Both are built the way `imitative.build_spans` builds them (fingerprints W1/W2): the ledger
    first (the pile's size reads its floor), then the development, then the entries. Returns the
    entries alone -- the tests here assert about entries; the ledger's own invariants live in
    `plan_invariants_exhibition_test`."""
    merged: dict = {**args, **over}
    pair = merged["pair"]
    brief = make_brief(
        seed=merged.pop("seed", 42),
        voice_count=merged["voice_count"],
        subject_length_bars=_entry_bars(pair),
    )
    ledger = build_ledger(pair=pair, schedule=None, stretto=brief.stretto,
        pile_entries_max=pile_entries_max())
    development = plan_development(
        brief=brief,
        entry_bars=_entry_bars(pair),
        key_journey=merged["key_journey"],
        dev_start=1 + merged["voice_count"] * _entry_bars(pair),
        recap_bar=_recap_bar(
            cadences=merged["cadences"], key_journey=merged["key_journey"],
            entry_bars=_entry_bars(pair)),
        ledger=ledger,
        waves=pile_waves(ledger=ledger, pair=pair, entry_bars=_entry_bars(pair)),
    )
    entries, _ledger = entry_planner.plan_entries(
        development=development, ledger=ledger, **merged)
    return entries


