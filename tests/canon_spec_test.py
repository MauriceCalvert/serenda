"""Stage 0 canon loader: the v1 translation, the v2 parse, and one reject fixture per
refusal clause (E007). The loader is `canon.canon_spec.spec_from_block`; the design is
`docs/Tier3_Design/canon_engine.md`, the spec `docs/Tier4_Specs/canon_engine_specs.md`
sections 1-2, 10.1.
"""

from fractions import Fraction
from pathlib import Path

import pytest

from canon.canon_spec import spec_from_block
from canon.canon_map import crossing_class, pair_crossing_class
from common.domain_canon import TransportMap

_PRESETS = Path(__file__).resolve().parents[1] / "data" / "canon" / "presets"
_KB = {0: "keyboard", 1: "keyboard"}
_DISTINCT = {0: "violin_a", 1: "violin_b"}


def _load(block, *, voice_count=2, bar_length=Fraction(1), voice_bodies=None,
          ground=(1, 4, 5, 1)):
    return spec_from_block(
        block=block, presets_dir=_PRESETS, voice_count=voice_count, bar_length=bar_length,
        voice_bodies=(_KB if voice_bodies is None else voice_bodies), ground=ground,
    )


def _image(voice, *, delay=0, level=0, scale=1, reverse=False, inversion=False, mode="tonal"):
    return {
        "voice": voice, "kind": "image", "from": "dux",
        "time": {"delay": delay, "scale": scale, "reverse": reverse},
        "pitch": {"level": level, "inversion": inversion}, "mode": mode,
    }


def _v2(voices, **top):
    # `solver.max_fast_run` is REQUIRED of every v2 block (L031: a default may not disable), so the
    # helper declares it once; the fixture that omits it is `check_a_block_omitting_the_breathing_
    # cap_refuses` below, which is the whole point of having no default.
    block = {"generators": [{"id": "dux"}], "voices": voices,
             "time_structure": {"mode": "open"}, "harmonic_grid": "inferred",
             "solver": {"max_fast_run": 0}}
    block.update(top)
    return block


def check_a_block_omitting_the_breathing_cap_refuses():
    """The rejection fixture for L031 (E007). `max_fast_run` unsaid used to mean 0, which means NO
    cap -- and that one silence disabled the draw's dense-subject filter, the candidate breathing
    filter and the vocabulary run cap together. `octave_accompanied` omitted it and its solve
    exhausted the node budget on all forty draws, which from outside was indistinguishable from a
    hang (2026-09-05). Omission must be a parse error, not a slow afternoon."""
    bare = {"generators": [{"id": "dux"}], "voices": [_image(0), _image(1, delay=2)],
            "time_structure": {"mode": "open"}, "harmonic_grid": "inferred"}
    with pytest.raises(AssertionError, match="max_fast_run"):
        _load(bare)


def check_declaring_the_cap_zero_is_accepted_and_means_off():
    """0 stays legal -- the law is that it must be SAID, not that it is forbidden."""
    spec = _load(_v2([_image(0), _image(1, delay=2)], solver={"max_fast_run": 0}),
                 voice_bodies=_DISTINCT)
    assert spec.solver.max_fast_run == 0


# --- v1 translation ---------------------------------------------------------------

def check_v1_octave_block_translates():
    spec = _load({"distance_bars": 4, "interval_semitones": -12}, bar_length=Fraction(1))
    assert [g.id for g in spec.generators] == ["dux"]
    lead, follow = spec.voices
    assert (lead.map.delay, lead.map.level, lead.map.mode) == (Fraction(4), 0, "tonal")
    assert (follow.map.delay, follow.map.level, follow.map.mode) == (Fraction(0), -7, "real")
    assert spec.harmonic_grid == "ground" and spec.close == "appended"
    assert spec.time_structure.mode == "open" and spec.key_plan == "single"


def check_v1_delay_scales_with_bar_length():
    spec = _load({"distance_bars": 2, "interval_semitones": -12}, bar_length=Fraction(3, 4))
    assert spec.voices[0].map.delay == Fraction(3, 2)


def check_v1_non_octave_interval_refused():
    with pytest.raises(AssertionError):
        _load({"distance_bars": 4, "interval_semitones": 7})


def check_octave_below_preset_equals_v1_translation():
    assert _load({"preset": "octave_below"}) == _load(
        {"distance_bars": 4, "interval_semitones": -12}, bar_length=Fraction(1))


def check_spec_is_hashable():
    hash(_load({"preset": "octave_below"}))


# --- v2 parse and its refusals ----------------------------------------------------

def check_unknown_key_refused():
    with pytest.raises(AssertionError):
        _load({"preset": "octave_below", "bogus": 1})


def check_ground_grid_without_ground_refused():
    with pytest.raises(AssertionError):
        _load({"preset": "octave_below"}, ground=None)


def check_inferred_grid_without_ground_accepted():
    _load(_v2([_image(0, delay=1, level=7), _image(1, level=0)]), ground=None)


def check_voice_count_mismatch_refused():
    with pytest.raises(AssertionError):
        _load({"preset": "octave_below"}, voice_count=3)


def check_real_at_second_refused():
    with pytest.raises(AssertionError):
        _load(_v2([_image(0, delay=1, level=7), _image(1, level=2, mode="real")]))


def check_real_at_fifth_accepted():
    _load(_v2([_image(0, delay=1, level=11), _image(1, level=4, mode="real")]))


def check_real_at_octave_accepted():
    _load(_v2([_image(0, delay=1, level=0), _image(1, level=-7, mode="real")]))


def check_real_inversion_accepted():
    # distinct bodies: the inversion here makes a structural crossing class, tested
    # elsewhere; this fixture is about mode: real being legal under inversion.
    _load(_v2([_image(0, delay=1, level=8), _image(1, level=2, inversion=True, mode="real")]),
          voice_bodies=_DISTINCT)


def check_enigma_with_appended_refused():
    with pytest.raises(AssertionError):
        _load({"preset": "octave_below", "presentation": "enigma"})


def check_coda_bars_without_free_coda_refused():
    with pytest.raises(AssertionError):
        _load(_v2([_image(0, delay=1, level=7), _image(1, level=0)], coda_bars=2))


def check_reverse_outside_open_refused():
    block = _v2([_image(0, level=0), _image(1, delay=1, reverse=True, level=7)])
    block["time_structure"] = {"mode": "periodic", "cycle_bars": 8, "cycles": 2}
    with pytest.raises(AssertionError):
        _load(block)


def check_sections_outside_open_refused():
    block = _v2([_image(0, level=0), _image(1, delay=1, level=7)], sections=2,
                exchange=[[0, 1]])
    block["time_structure"] = {"mode": "periodic", "cycle_bars": 8, "cycles": 2}
    with pytest.raises(AssertionError):
        _load(block)


def check_exchange_not_permutation_refused():
    with pytest.raises(AssertionError):
        _load(_v2([_image(0, level=0), _image(1, delay=1, level=7)], sections=2,
                  exchange=[[0, 0]]))


# --- crossing (design section 6) --------------------------------------------------

def check_structural_crossing_shared_body_refused():
    with pytest.raises(AssertionError):
        _load(_v2([_image(0, delay=1, level=0), _image(1, level=0)]))


def check_crossing_exempt_allows_shared_body_crossing():
    _load(_v2([_image(0, delay=1, level=0), _image(1, level=0)], crossing_exempt=True))


def check_structural_crossing_distinct_body_allowed():
    _load(_v2([_image(0, delay=1, level=0), _image(1, level=0)]), voice_bodies=_DISTINCT)


def check_octave_pair_shared_body_allowed():
    # the shipped canon: an octave apart is seatable, not a forced crossing.
    _load({"preset": "octave_below"})


# --- spiral time structure --------------------------------------------------------

def check_spiral_cycles_derived_from_step():
    block = _v2([_image(0, delay=1, level=4, mode="real"), _image(1, level=0, mode="real")])
    block["time_structure"] = {"mode": "spiral", "cycle_bars": 8, "step_semitones": 2}
    spec = _load(block, voice_bodies=_DISTINCT)   # level-4 pair crosses; not the point here
    assert spec.time_structure.cycles == 6   # 12 / gcd(2, 12)


def check_spiral_without_rise_refused():
    block = _v2([_image(0, delay=1, level=0), _image(1, level=0)])
    block["time_structure"] = {"mode": "spiral", "cycle_bars": 8, "step_semitones": 12}
    with pytest.raises(AssertionError):
        _load(block)


# --- map algebra: the crossing predicate (design section 6) ------------------------

def _map(level, *, scale=1, reverse=False, inversion=False):
    return TransportMap(delay=Fraction(0), scale=Fraction(scale), reverse=reverse,
                        level=level, inversion=inversion, axis=1, mode="tonal")


def check_crossing_class_octave_is_seatable():
    assert crossing_class(m=_map(7)) == "seatable"
    assert crossing_class(m=_map(0)) == "structural"
    assert crossing_class(m=_map(7, inversion=True)) == "structural"
    assert crossing_class(m=_map(7, reverse=True)) == "structural"


def check_pair_crossing_class_octave_gap_seatable():
    assert pair_crossing_class(a=_map(0), b=_map(-7)) == "seatable"
    assert pair_crossing_class(a=_map(0), b=_map(0)) == "structural"
    assert pair_crossing_class(a=_map(0), b=_map(4)) == "structural"


# --- domain invariants (the structural refusals) ----------------------------------

def check_transport_map_negative_scale_refused():
    with pytest.raises(AssertionError):
        TransportMap(delay=Fraction(0), scale=Fraction(0), reverse=False, level=0,
                     inversion=False, axis=1, mode="tonal")


def check_transport_map_bad_axis_refused():
    with pytest.raises(AssertionError):
        TransportMap(delay=Fraction(0), scale=Fraction(1), reverse=False, level=0,
                     inversion=True, axis=9, mode="tonal")


def check_image_source_names_unknown_generator_refused():
    with pytest.raises(AssertionError):
        _load(_v2([{"voice": 0, "kind": "image", "from": "ghost", "pitch": {"level": 7}},
                   _image(1, level=0)]))


def check_voice_indices_not_range_refused():
    with pytest.raises(AssertionError):
        _load(_v2([_image(0, level=7), {"voice": 2, "kind": "image", "from": "dux",
                                        "pitch": {"level": 0}}]))
