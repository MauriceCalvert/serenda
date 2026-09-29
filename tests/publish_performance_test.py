"""Falsifiable tests for the PERFORMANCE on the publish path (#0488).

`--publish` used to refuse `--target` outright and to hardcode the humanisation profile, so a
sustained consort's bundle shipped a velocity-only render -- a different performance from the
one the operator auditioned through `--render --target vpo`. #0488 threaded an operator-chosen
`target` through; since 2026-09-29 (the Philharmonia cello landing, phase B) there is none to
thread: each voice's MIDI dialect is its consort mix's, so compose is handed no target and the
render never lifts reaper_render's gate. That REVERSES the rule #0488's resolution kept -- "no
target lifts the guard" -- which these tests used to pin. They now pin its absence, and the
humanise style still reaching compose.

Nothing here invokes REAPER, LilyPond or a real compose: the compose and the FLAC render are
stubbed, and each stub raises a sentinel the moment it has recorded what it was handed, so the
assertions are about the arguments that crossed the seam, never about audio.
"""

import argparse
import dataclasses
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

from compose_run import _run_publish  # noqa: E402
from publisher import publish  # noqa: E402
from tests.genre_fixture import a_composable_genre  # noqa: E402


class _Reached(Exception):
    """Raised by a stub once it has recorded its call: the test needs the arguments, not the
    artifact, so the publish stops here rather than rendering audio."""


# --------------------------------------------------------------------------- #
# publish_piece threads the style into the compose (#0488), and no target
# --------------------------------------------------------------------------- #
def _composed_kwargs(monkeypatch: pytest.MonkeyPatch, **published: object) -> dict:
    """Run publish_piece far enough to record what it handed `compose`."""
    seen: dict = {}

    def _stub_compose(**kwargs: object) -> None:
        seen.update(kwargs)
        raise _Reached
    monkeypatch.setattr(publish, "compose", _stub_compose)
    with pytest.raises(_Reached):
        publish.publish_piece(
            brief_dict={"genre": a_composable_genre(), "home_key": "C"}, seed=42, **published)
    return seen


def check_publish_hands_compose_no_target(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: compose is handed no dialect -- each voice's is its consort mix's -- and the
    default style; `publish_piece` no longer takes a target at all."""
    seen: dict = _composed_kwargs(monkeypatch)
    assert "target" not in seen
    assert seen["humanise_profile"] == publish.HUMANISATION_DEFAULT_STYLE
    with pytest.raises(TypeError, match="target"):
        publish.publish_piece(brief_dict={}, seed=42, target="vpo_ks")


def check_publish_composes_through_the_named_humanise_profile(
        monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict = _composed_kwargs(monkeypatch, humanise_profile="cello/cantabile")
    assert seen["humanise_profile"] == "cello/cantabile"


# --------------------------------------------------------------------------- #
# ... and the FLAC render never lifts the render gate
# --------------------------------------------------------------------------- #
def _rendered_kwargs(monkeypatch: pytest.MonkeyPatch) -> dict:
    """Run publish_piece to the FLAC render and record what it handed `render_flac`. The
    compose is stubbed to a clean, consort-bound result so the E010 gate passes."""
    from brief.brief_resolver import resolve
    from driver import ComposeResult
    from driver_scoring import AFFECTS_DIR, GENRES_DIR

    resolved = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                       brief={"genre": a_composable_genre(), "home_key": "C", "seed": 42})
    brief = dataclasses.replace(resolved, consort="harpsichord")
    assert not (brief.deploy_exchange or brief.deploy_mirror_stretto), (
        "the fixture genre schedules a duetto device, whose attestation needs a real surface; "
        "this test needs a genre that schedules none")

    def _stub_compose(**_kwargs: object) -> ComposeResult:
        return ComposeResult(
            plan=None, notes=[], faults=[], scores=None, note_path=None, mid_path=None,
            trace_path=None, pair=None, brief=brief)

    seen: dict = {}

    def _stub_render(**kwargs: object) -> Path:
        seen.update(kwargs)
        raise _Reached
    monkeypatch.setattr(publish, "compose", _stub_compose)
    monkeypatch.setattr(publish.render, "render_flac", _stub_render)
    with pytest.raises(_Reached):
        publish.publish_piece(brief_dict={}, seed=42)
    return seen


def check_publish_render_never_lifts_the_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: the render is handed no waiver -- the gate judges each voice by its own dialect,
    so a cc voice whose curve never reached the MIDI is refused instead of shipped flat."""
    seen: dict = _rendered_kwargs(monkeypatch)
    assert "allow_flat_dynamics" not in seen and seen["consort"] == "harpsichord"


# --------------------------------------------------------------------------- #
# The CLI refusal a bundle's performance needs
# --------------------------------------------------------------------------- #
def _publish_args(**over: object) -> argparse.Namespace:
    """The flags `_run_publish` reads, with `over` replacing any of them."""
    flags: dict = {
        "mechanical": False, "index": None, "tempo": None, "bars": None,
        "reverb": True, "pdf": True, "annotate": False, "humanise": "harpsichord/baroque",
    }
    assert set(over) <= set(flags), f"unknown publish flag(s): {sorted(set(over) - set(flags))}"
    return argparse.Namespace(**{**flags, **over})


def check_publish_refuses_a_mechanical_run() -> None:
    """FALSIFIABLE: --mechanical writes no performance at all, so a bundle built from it would
    ship the dead-flat reading; it is refused by name, before anything is composed."""
    with pytest.raises(AssertionError, match="--mechanical"):
        _run_publish(brief_dict={}, seeds=[1000], args=_publish_args(mechanical=True))


def check_publish_refuses_many_seeds_into_one_index() -> None:
    with pytest.raises(AssertionError, match="--index"):
        _run_publish(brief_dict={}, seeds=[1000, 1001], args=_publish_args(index=7))
