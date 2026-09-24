"""The pre-cadence dominant-pedal GATHER: deployment, the deployable-device draw, the backward
widen, and the compass-headroom mark (#0207 arc).

The gather replaces the walk's pre-cadence device with a ``D.pedal`` so the arpeggio can state a
chromatic 4 -> #4 -> 5 apex over a held dominant. These check WHERE it deploys and refuses, that it
is a DEPLOYABLE (not mandatory) device, and that the widen keeps the re-derived tilings valid. The
reject cases -- a non-prelude slice, a walk with no terminal close, an unreplaceable pre-cadence
device, a seed the draw does not select -- must leave the chain UNCHANGED, or a dance/invention (or
every prelude) would grow a gather it should not.
"""
import dataclasses

from common.testing.dto_builders import a_brief, a_figuration_spec
from composition_model.device_schedule_gather import (
    _GATHER_RATE,
    _GATHER_SUMMIT_HEADROOM_ST,
    deploy_pre_cadence_gather,
    gather_block_range,
    mark_gather_headroom,
    widen_gather_backward,
)

# Seeds 1000/1001 under the shipped salt: 1000 IS selected by the ~14% draw (it is the canonical
# audition seed, pinned to stay reproducible), 1001 is NOT -- so one exercises the deploy and the
# other the draw's refusal.
_FIRING_SEED: int = 1000
_QUIET_SEED: int = 1001
_PRELUDE_CHAIN: list[str] = ["D.trade", "D.sequence.up", "D.solo", "D.close"]


def _brief(*, schedule_type: str = "motion_preludes", seed: int = _FIRING_SEED):
    return dataclasses.replace(a_brief(seed=seed), schedule_type=schedule_type)


def check_deploy_replaces_the_pre_cadence_device_with_a_pedal():
    out = deploy_pre_cadence_gather(devices=_PRELUDE_CHAIN, brief=_brief())
    assert out == ["D.trade", "D.sequence.up", "D.pedal", "D.close"], (
        "the gather replaces the device before the terminal close with a D.pedal")


def check_deploy_is_a_deployable_draw_not_every_prelude():
    """A seed the ~14% draw does not select keeps the walk unchanged -- the gather is deployable,
    not mandatory (corpus incidence ~14%)."""
    out = deploy_pre_cadence_gather(devices=_PRELUDE_CHAIN, brief=_brief(seed=_QUIET_SEED))
    assert out == _PRELUDE_CHAIN, "an unselected seed must not grow a gather"


def check_deploy_declines_off_the_prelude_family():
    """A dance or invention slice realises its arc differently; the gather is prelude-scoped."""
    for slice_ in ("inventions", "minuet", "sarabande"):
        out = deploy_pre_cadence_gather(
            devices=_PRELUDE_CHAIN, brief=_brief(schedule_type=slice_))
        assert out == _PRELUDE_CHAIN, f"{slice_} is not a gather slice"


def check_deploy_declines_without_a_terminal_close():
    chain = ["D.trade", "D.sequence.up", "D.solo"]
    assert deploy_pre_cadence_gather(devices=chain, brief=_brief()) == chain


def check_deploy_declines_an_unreplaceable_pre_cadence_device():
    """A key step (D.modulate) or an already-placed pedal before the close is not overwritten."""
    for pre in ("D.modulate", "D.pedal"):
        chain = ["D.trade", pre, "D.close"]
        assert deploy_pre_cadence_gather(devices=chain, brief=_brief()) == chain


def check_the_deploy_draw_holds_the_corpus_rate():
    """Over a seed range the draw selects roughly the corpus incidence -- deployable, not every
    prelude and not none. A wide band (the point is the ORDER of magnitude, not a golden count)."""
    fired = sum(
        deploy_pre_cadence_gather(devices=_PRELUDE_CHAIN, brief=_brief(seed=s))[-2] == "D.pedal"
        for s in range(1000, 1100)
    )
    assert 4 <= fired <= 28, (
        f"{fired}/100 seeds deployed; expected ~{int(_GATHER_RATE * 100)}% (deployable device)")


def check_widen_grows_the_gather_to_three_bars_backward():
    """The gather's END is fixed (it abuts the cadence); its START moves earlier, the predecessor
    shrinks from its end and keeps >= 1 bar."""
    blocks = [(1, 15, "D.trade"), (16, 3, "D.sequence.up"), (19, 2, "D.pedal")]
    out = widen_gather_backward(blocks=blocks, brief=_brief())
    assert out == [(1, 15, "D.trade"), (16, 2, "D.sequence.up"), (18, 3, "D.pedal")]


def check_widen_refuses_a_solo_or_modulate_donor():
    """A D.modulate carries a key step and a D.solo is kept whole (the approved behaviour, kept when
    S1.0 C21 moved the solo bars onto the owner schedule) -- the widen must decline either."""
    for donor in ("D.solo", "D.modulate"):
        blocks = [(1, 15, "D.trade"), (16, 3, donor), (19, 2, "D.pedal")]
        assert widen_gather_backward(blocks=blocks, brief=_brief()) == blocks


def check_widen_leaves_a_non_gather_tiling_untouched():
    blocks = [(1, 15, "D.trade"), (16, 5, "D.sequence.up")]
    assert widen_gather_backward(blocks=blocks, brief=_brief()) == blocks


def check_gather_block_range_finds_the_last_pedal_block():
    blocks = [(1, 15, "D.trade"), (16, 2, "D.sequence.up"), (18, 3, "D.pedal")]
    assert gather_block_range(blocks=blocks, brief=_brief()) == (18, 3)
    assert gather_block_range(
        blocks=blocks, brief=_brief(schedule_type="inventions")) is None
    no_pedal = [(1, 15, "D.trade"), (16, 5, "D.sequence.up")]
    assert gather_block_range(blocks=no_pedal, brief=_brief()) is None


def check_mark_gather_headroom_marks_only_the_gather_span():
    figs = [
        dataclasses.replace(
            a_figuration_spec(start_bar=16, bars=2), figure_family="spun_dialogue"),
        dataclasses.replace(a_figuration_spec(start_bar=18, bars=3), figure_family="pedal"),
    ]
    out = mark_gather_headroom(figurations=figs, gather=(18, 3))
    assert out[0].summit_headroom == 0, "the spun span keeps no headroom"
    assert out[1].summit_headroom == _GATHER_SUMMIT_HEADROOM_ST, (
        "the gather pedal reserves the raised-#4 semitone")
    # No gather -> untouched.
    assert mark_gather_headroom(figurations=figs, gather=None) == figs
