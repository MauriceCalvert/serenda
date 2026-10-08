"""The block path's stretto record reaches the compose (nvoice_parts.md S10.6 item 164, the parts core's WS2).

`driver._render_body_stages` realises a non-woven body through the block realizer, the shared cadences and the
adaptive episodes, and returns its plan through `entry_renderer.rendered_strettos`: each planned stretto entry
carries the lead and companion it sounded on (read only by the mix); a plan with no stretto comes back as the same
object. The stages themselves are stubbed -- only the returned plan is under test.
"""
from dataclasses import dataclass
from fractions import Fraction

import pytest

import driver
from common.domain import EntrySpec, FormalPlan, Note
from common.testing.dto_builders import a_plan
from entry.entry_renderer import rendered_strettos

_FREE_TAIL: tuple[tuple[Fraction, Fraction], ...] = ((Fraction(3), Fraction(4)),)


def _plan(entries: list[EntrySpec]) -> FormalPlan:
    """A 2-part plan holding *entries* and no cadence (`dto_builders.a_plan`)."""
    return a_plan(cadences=[], total_bars=12, voice_count=2, entries=entries)


@dataclass(frozen=True)
class _Brief:
    """What `is_woven` reads; with no pair the body is never woven."""
    composition_model: str = "imitative"


class _BlockModel:
    """A block realizer that renders no body notes."""

    def render_body(self, *, brief: _Brief, plan: FormalPlan, pair: None, scoring: None,
                    bar_length: Fraction, tracer: None) -> list[Note]:
        return []


def _entry(bar: int, treatment: str, lead: int, companion: int) -> EntrySpec:
    return EntrySpec(bar=bar, local_key="C", lead_voice=lead, treatment=treatment, register={},
                     delay=Fraction(1, 4) if treatment == "stretto" else None, entry_bars=1,
                     octaves={lead: [5], companion: [4]})



def _block_stages(monkeypatch: pytest.MonkeyPatch, plan: FormalPlan) -> FormalPlan:
    """Run the block branch over *plan* with the stamp and episode stages stubbed; return the plan it hands on."""
    monkeypatch.setattr(driver, "stamp_notes", lambda **_kw: [])
    monkeypatch.setattr(driver, "_render_episodes", lambda **_kw: _FREE_TAIL)
    free_tail, played, out, record = driver._render_body_stages(
        brief=_Brief(), plan=plan, first=0, replan=None, pair=None, scoring=None, model=_BlockModel(), bl=Fraction(1),
        spans=[], all_notes=[], tracer=None, walk_workers=1)   # first / replan / walk_workers: the woven loop's (R17), never read off the woven path
    assert free_tail == _FREE_TAIL and played is None and record is None, (free_tail, played, record)
    return out


def check_the_block_branch_returns_each_stretto_with_its_sounding_parts(monkeypatch: pytest.MonkeyPatch) -> None:
    # The stretto at bar 5, led by part 1 and answered by part 0, comes back carrying (1, 0); the statement
    # before it is the plan's own object -- exactly `rendered_strettos(plan)`.
    plan: FormalPlan = _plan([_entry(1, "statement", lead=0, companion=1), _entry(5, "stretto", lead=1, companion=0)])
    out: FormalPlan = _block_stages(monkeypatch, plan)
    assert out.entries[1].sounding_parts == (1, 0), out.entries[1]
    assert out.entries[0] is plan.entries[0]
    assert out == rendered_strettos(plan)
    assert plan.entries[1].sounding_parts is None, "the plan handed in is not mutated"


def check_the_block_branch_returns_a_plan_without_a_stretto_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    plan: FormalPlan = _plan([_entry(1, "statement", lead=0, companion=1), _entry(5, "inversion", lead=1, companion=0)])
    assert _block_stages(monkeypatch, plan) is plan
