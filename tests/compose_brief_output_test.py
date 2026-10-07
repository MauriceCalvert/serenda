"""Compose writes the resolved .brief itself (driver_outputs._write_brief), beside the .note, so a
batch bundle reproduces its run (SOP: full bundles carry the .brief -- runbook S2). It writes it at
the subject draw, BEFORE planning and the body can refuse the piece, so a rejected compose still
names the subject it drew (D003, #0377).

The falsifiable counter-fixtures are the two old behaviours: a plain compose that left no .brief
(only --publish wrote one), and a compose the body refused, which left nothing naming its draw
because the caller dumped the .brief only after compose returned.
"""

import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from brief.brief_resolver import resolve  # noqa: E402
from common.domain import (  # noqa: E402
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from compose_run import _SeedTask, _compose_seed  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.imitative import ImitativeModel  # noqa: E402
from driver import compose  # noqa: E402
from driver_scoring import AFFECTS_DIR, GENRES_DIR  # noqa: E402
from tests.genre_fixture import a_composable_genre, roster_genres  # noqa: E402
from tracer import NULL_TRACER, Tracer, reset_tracer, set_trace_enabled  # noqa: E402

_SEED: int = 1000
_HOME_KEY: str = "C"
# The imitative body at this voice count is the block realizer, reached through model.render_body
# (the woven 3-voice body never calls it).
_BLOCK_VOICE_COUNT: int = 2
_REFUSAL: str = "the fixture body refuses every piece"


def _draws_no_subject(resolved: ResolvedBrief) -> bool:
    """Whether the genre's seed draw states no subject. A Form that sets a GIVEN tune refuses to draw at all
    without one pinned (the cantus variation); it is not subjectless either way, so it is passed over."""
    try:  # lawcheck: L001 test code: a genre that refuses an unpinned draw is a probe result, not a failure
        return get_model(resolved.composition_model).generate_pair(brief=resolved, tracer=NULL_TRACER) is None
    except AssertionError:
        return False


def _subjectless_brief() -> dict:
    """The first roster genre whose seed draw states no subject (its model's pair is None), as a
    brief dict. Chosen by that property, never by name (M010): the check below asserts the piece
    played no library row, so the property is what it needs, not any particular genre."""
    for genre in roster_genres():
        brief_dict: dict = {"genre": genre, "home_key": _HOME_KEY, "seed": _SEED}
        resolved: ResolvedBrief = resolve(
            genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
        if _draws_no_subject(resolved):
            return brief_dict
    assert False, "no roster genre states no subject; this test needs one to compose"


def check_plain_batch_writes_the_brief_beside_the_note(tmp_path) -> None:
    brief_dict: dict = _subjectless_brief()
    task = _SeedTask(
        brief_dict=brief_dict, seed=_SEED, out=tmp_path,
        tempo=None, bars=None, humanise=None, annotate=False, pdf=False, walk_workers=1,
    )
    _compose_seed(task)
    briefs = list(tmp_path.glob("*.brief"))
    assert briefs, (
        f"the plain batch wrote no .brief to {tmp_path}: "
        f"{sorted(p.name for p in tmp_path.iterdir())}")
    assert briefs[0].with_suffix(".note").exists(), "the .brief must sit beside its .note"
    # ...and so does the piece's FORMATION line, one line (nvoice_parts.md S8.3, the parts core's K9c).
    formation: list[str] = briefs[0].with_suffix(".formation").read_text(encoding="utf-8").splitlines()
    assert len(formation) == 1 and formation[0].startswith("formation: track"), formation
    data = yaml.safe_load(briefs[0].read_text(encoding="utf-8"))
    assert isinstance(data, dict) and data.get("genre") == brief_dict["genre"], data
    # the genre states no subject, so the piece played no library row
    assert "drawn_subject" in data and data["drawn_subject"] is None, data


class _BodyRefusingModel(ImitativeModel):
    """The imitative model with a body that refuses every piece: the subject draw and the plan run
    for real, then the body raises -- the shape of the #0377 free-tail rejection, independent of
    which library row a seed happens to draw on today's library."""

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        assert False, _REFUSAL


def _library_drawing_block_brief() -> tuple[dict, str]:
    """The first roster genre whose seed draw plays a committed library row through the 2-voice
    imitative block body, as (brief dict, the stem that draw names). Chosen by those properties,
    never by name (M010). The stem is re-drawn through the same resolver and model compose uses,
    deterministic per seed (A005), so the test never hard-codes a row of a library that changes."""
    for genre in roster_genres():
        raw: dict = yaml.safe_load((GENRES_DIR / f"{genre}.yaml").read_text(encoding="utf-8"))
        if raw.get("form") != ImitativeModel.name or raw.get("voice_count") != _BLOCK_VOICE_COUNT:
            continue
        brief_dict: dict = {"genre": genre, "home_key": _HOME_KEY, "seed": _SEED}
        resolved: ResolvedBrief = resolve(
            genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=brief_dict)
        pair: GeneratedSubjectPair | None = get_model(resolved.composition_model).generate_pair(
            brief=resolved, tracer=NULL_TRACER)
        if pair is not None and pair.source_stem is not None:
            return brief_dict, pair.source_stem
    assert False, (
        "no roster genre draws a committed library subject through the 2-voice imitative block "
        "body; this test needs one to compose")


def check_a_compose_the_body_refuses_still_names_its_drawn_subject(tmp_path: Path) -> None:
    """FALSIFIABLE (#0377): the body refuses the piece after the draw, and the .brief naming that
    draw must already be on disk. Before the fix the .brief was dumped by the caller only once
    compose returned, so this compose left nothing naming the subject it drew."""
    brief_dict, drawn = _library_drawing_block_brief()
    with pytest.raises(AssertionError, match=_REFUSAL):
        compose(
            brief_dict=brief_dict, output_dir=tmp_path, humanise_profile=None,
            model=_BodyRefusingModel(),
        )
    assert not list(tmp_path.glob("*.note")), "the body refused the piece, so no .note may exist"
    assert not list(tmp_path.glob("*.formation")), "no .note, so no .formation beside it (nvoice_parts.md S8.3)"
    briefs: list[Path] = list(tmp_path.glob("*.brief"))
    assert len(briefs) == 1, (
        f"a compose the body refused must still leave one .brief naming its draw; found "
        f"{sorted(p.name for p in tmp_path.iterdir())}")
    data = yaml.safe_load(briefs[0].read_text(encoding="utf-8"))
    assert isinstance(data, dict), data
    assert data["subject_stem"] is None, f"a seed draw, not a pin: {data['subject_stem']!r}"
    assert data["drawn_subject"] == drawn, (
        f"the .brief names {data['drawn_subject']!r} but the seed drew {drawn!r}")


def check_a_compose_the_body_refuses_leaves_its_brief_and_its_trace(tmp_path: Path) -> None:
    """FALSIFIABLE (D003, #0377): a compose refused in the body leaves BOTH its .brief and its
    .trace, and the trace holds what the tracer had buffered -- the draw and the plan -- closed by
    the refusal itself. Before `driver_refusal` the raise unwound compose before `tracer.write`, so no
    .trace existed and this check failed at its first assertion."""
    brief_dict, drawn = _library_drawing_block_brief()
    with pytest.raises(AssertionError, match=_REFUSAL):
        compose(
            brief_dict=brief_dict, output_dir=tmp_path, humanise_profile=None,
            model=_BodyRefusingModel(),
        )
    traces: list[Path] = list(tmp_path.glob("*.trace"))
    briefs: list[Path] = list(tmp_path.glob("*.brief"))
    assert len(traces) == 1 and len(briefs) == 1, (
        f"a compose the body refused must leave one .brief and one .trace; found "
        f"{sorted(p.name for p in tmp_path.iterdir())}")
    assert traces[0].stem == briefs[0].stem, (traces, briefs)
    text: str = traces[0].read_text(encoding="utf-8")
    assert f"L1 Subject: library row {drawn}" in text, text
    assert "\nL1 Plan: " in text, f"the plan the tracer buffered before the body is missing:\n{text}"
    # The refusal closes the document: its heading, then only the message's indented lines, the
    # first of them the refusal's own text (pytest's assertion rewriting may append more lines).
    assert text.count("\nRefused: AssertionError\n") == 1, text
    block: list[str] = text.split("\nRefused: AssertionError\n")[1].splitlines()
    assert block and block[0] == f"  {_REFUSAL}", block
    assert all(line.startswith("  ") for line in block), block


def check_a_compose_refused_before_its_tracer_starts_writes_no_trace(tmp_path: Path) -> None:
    """FALSIFIABLE (#0377): a compose that raises before starting its own tracer has no trace to
    write -- and the process tracer is then still the PREVIOUS run's, which must not be written out
    with a refusal that is not its own. The previous run is staged as a started tracer aimed at its
    own folder; an unknown genre refuses at the brief, before the compose's tracer starts. A guard
    that wrote whatever tracer it found would put a .trace in that folder."""
    earlier: Path = tmp_path / "earlier_run"
    set_trace_enabled(True)
    prior = reset_tracer()
    prior.start(genre=a_composable_genre(), affect="Freude", key="C", output_dir=earlier,
                trace_name="earlier")
    prior.trace_decision("L1 the earlier run's own line")
    refused: Path = tmp_path / "refused_run"
    with pytest.raises(FileNotFoundError):
        compose(brief_dict={"genre": "no_such_genre_0377", "home_key": "C", "seed": _SEED},
                output_dir=refused, humanise_profile=None)
    assert not earlier.exists(), f"the earlier run's tracer was written: {list(earlier.iterdir())}"
    assert not refused.exists() or not list(refused.glob("*.trace")), list(refused.iterdir())
