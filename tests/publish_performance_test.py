"""Falsifiable tests for the PERFORMANCE pair on the publish path (#0488).

`--publish` used to refuse `--target` outright and to hardcode the humanisation profile, so a
sustained consort's bundle shipped a velocity-only render -- a different performance from the
one the operator auditioned through `--render --target vpo`. These pin the wiring at both
edges and the one rule they share.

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
from humanisation.target import (  # noqa: E402
    RenderTarget, build_target, flat_dynamics_allowed, load_target,
)
from publisher import publish  # noqa: E402
from tests.genre_fixture import a_composable_genre  # noqa: E402

_TARGETS_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "humanisation" / "targets"


class _Reached(Exception):
    """Raised by a stub once it has recorded its call: the test needs the arguments, not the
    artifact, so the publish stops here rather than rendering audio."""


def _a_cc_target_name() -> str:
    """One shipped cc-mode target, read from the roster (never a literal name)."""
    names: list[str] = [p.stem for p in sorted(_TARGETS_DIR.glob("*.yaml"))
                        if load_target(p.stem).dynamic_mode == "cc"]
    assert names, f"no cc-mode render target under {_TARGETS_DIR}"
    return names[0]


# --------------------------------------------------------------------------- #
# The rule both edges read (L017)
# --------------------------------------------------------------------------- #
def check_no_target_allows_flat_dynamics() -> None:
    """No target: the performance carries its dynamic in velocity and writes no CC, so
    reaper_render's moving-CC guard would refuse a legitimate render."""
    assert flat_dynamics_allowed(None)


def check_a_velocity_target_allows_flat_dynamics() -> None:
    velocity: RenderTarget = build_target({"dynamic": {"mode": "velocity"}}, "t_velocity")
    assert flat_dynamics_allowed(velocity)


def check_a_cc_target_keeps_the_dynamics_guard() -> None:
    """FALSIFIABLE: the cc-mode target -- the case the rule exists for -- must NOT lift the
    guard, or a cc render whose curve never reached the MIDI would publish silently flat."""
    cc: RenderTarget = build_target({"dynamic": {"mode": "cc", "dynamic_cc": 1}}, "t_cc")
    assert not flat_dynamics_allowed(cc)


def check_every_shipped_target_agrees_with_its_mode() -> None:
    """FALSIFIABLE over the DATA: every descriptor under data/humanisation/targets decides by
    its own dynamic_mode, and the roster must hold both modes or one branch of the rule is
    never exercised by a real target."""
    modes: dict[str, str] = {p.stem: load_target(p.stem).dynamic_mode
                             for p in sorted(_TARGETS_DIR.glob("*.yaml"))}
    assert {"cc", "velocity"} <= set(modes.values()), f"roster under {_TARGETS_DIR}: {modes}"
    for name, mode in modes.items():
        assert flat_dynamics_allowed(load_target(name)) == (mode == "velocity"), (name, mode)


# --------------------------------------------------------------------------- #
# publish_piece threads the pair into the compose (#0488)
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


def check_publish_composes_with_no_target_by_default(monkeypatch: pytest.MonkeyPatch) -> None:
    """The default is the pre-#0488 path unchanged: no target, the default profile."""
    seen: dict = _composed_kwargs(monkeypatch)
    assert seen["target"] is None
    assert seen["humanise_profile"] == publish.HUMANISATION_DEFAULT_PROFILE


def check_publish_composes_through_the_named_target(monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: the target the operator named reaches compose as a loaded RenderTarget --
    the step whose absence made every published .flac velocity-only."""
    name: str = _a_cc_target_name()
    seen: dict = _composed_kwargs(monkeypatch, target=name)
    assert seen["target"] == load_target(name)


def check_publish_composes_through_the_named_humanise_profile(
        monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict = _composed_kwargs(monkeypatch, humanise_profile="cello/cantabile")
    assert seen["humanise_profile"] == "cello/cantabile"


# --------------------------------------------------------------------------- #
# ... and into the FLAC render's dynamics guard
# --------------------------------------------------------------------------- #
def _rendered_kwargs(monkeypatch: pytest.MonkeyPatch, target: str | None) -> dict:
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
        publish.publish_piece(brief_dict={}, seed=42, target=target)
    return seen


def check_publish_render_lifts_the_guard_with_no_target(
        monkeypatch: pytest.MonkeyPatch) -> None:
    assert _rendered_kwargs(monkeypatch, None)["allow_flat_dynamics"]


def check_publish_render_keeps_the_guard_for_a_cc_target(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """FALSIFIABLE: publishing through a cc target keeps reaper_render's moving-CC guard, so a
    bundle whose dynamic curve never reached the MIDI is refused instead of shipped flat."""
    assert not _rendered_kwargs(monkeypatch, _a_cc_target_name())["allow_flat_dynamics"]


# --------------------------------------------------------------------------- #
# The CLI refusal a bundle's performance needs
# --------------------------------------------------------------------------- #
def _publish_args(**over: object) -> argparse.Namespace:
    """The flags `_run_publish` reads, with `over` replacing any of them."""
    flags: dict = {
        "target": None, "mechanical": False, "index": None, "tempo": None, "bars": None,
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
