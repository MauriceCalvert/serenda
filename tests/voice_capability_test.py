"""#0111 Stage 0 -- the capability PORT (`VoiceCapability`).

Capability is modelled as a per-voice ALLOWED-PITCH SET carried by the domain:
a range is the contiguous degenerate case (`playable_pitches is None`), a
natural-brass harmonic series the general case. These fixtures pin the port's
membership test (`allows`) and the `Scoring.voice_capabilities()` builder, and
-- the falsifiable case -- that an in-compass but OFF-SERIES pitch on a valveless
brass is rejected (the Phase-2 trumpet drop-in the seam is shaped for).

Phase 1 carries NO consumer: every chromatic body and the keyboard yield
`playable_pitches is None`, so the engraved corpus is unchanged. The reject
fixture exercises the seam through `trumpet_natural.yaml` so the set path is
proven even though no genre scores brass yet.
"""

from common.domain import Instrument, Scoring, VoiceCapability
from driver import keyboard_scoring, scoring_from_instrumentation, _monophonic_instrument


def _cap(playable: frozenset[int] | None) -> VoiceCapability:
    return VoiceCapability(
        compass=(53, 76),
        planning_band=(53, 76),
        playable_pitches=playable,
        max_simultaneous=1,
    )


def check_chromatic_capability_allows_in_compass_rejects_out() -> None:
    cap = _cap(playable=None)
    assert cap.allows(53) and cap.allows(76) and cap.allows(64)
    assert not cap.allows(52)
    assert not cap.allows(77)


def check_natural_brass_capability_rejects_in_compass_off_series() -> None:
    # A harmonic-series voice: only the listed pitches are playable, even
    # those inside the compass. 64 is on the set, 63 is in compass but off it.
    cap = _cap(playable=frozenset({53, 60, 64, 67, 72, 76}))
    assert cap.allows(64)
    assert not cap.allows(63)  # in compass, off series -> rejected (the lock)
    assert not cap.allows(80)  # out of compass


def check_recorder_consort_capabilities_are_per_voice() -> None:
    sc = scoring_from_instrumentation(("recorder_alto", "recorder_tenor", "recorder_bass"))
    caps = sc.voice_capabilities()
    assert caps[0].compass == (65, 91) and caps[0].playable_pitches is None  # F4-G6 (2026-07-07)
    assert caps[1].compass == (60, 83) and caps[1].playable_pitches is None
    assert caps[2].compass == (53, 76) and caps[2].playable_pitches is None
    # The bass voice cannot play the alto's top note; the alto cannot play the
    # bass floor -- the per-voice gate, not a consort-wide union.
    assert not caps[2].allows(88)
    assert not caps[0].allows(53)


def check_keyboard_capability_is_union_and_chromatic() -> None:
    sc = keyboard_scoring("harpsichord", 2)
    caps = sc.voice_capabilities()
    # Both hands share the harpsichord body -> the same union compass, all
    # chromatic (playable_pitches None), so the keyboard corpus is unchanged.
    assert caps[0].compass == caps[1].compass
    assert caps[0].playable_pitches is None and caps[1].playable_pitches is None


def check_harmonics_fundamental_flows_into_playable_pitches() -> None:
    # The Phase-2 seam end to end: the YAML's `harmonics_fundamental` reaches
    # `Instrument` and yields a sparse pitch SET, and an in-compass off-series
    # pitch is rejected by the built capability -- a trumpet is a set-constructor
    # drop-in, no generator-interface change.
    trumpet: Instrument = _monophonic_instrument("trumpet_natural")
    assert trumpet.harmonics_fundamental == 38
    series: frozenset[int] | None = trumpet.playable_pitches()
    assert series is not None and len(series) >= 8
    off_series = [
        p for p in range(trumpet.sounding_low, trumpet.sounding_high + 1)
        if p not in series
    ]
    assert off_series, "a natural trumpet must have gaps in its compass"
    cap = Scoring(
        assignments={0: trumpet}, preferences={0: "high"}
    ).voice_capability(0)
    assert not cap.allows(off_series[0])


def check_chromatic_instrument_has_no_pitch_set() -> None:
    # Every chromatic consort body returns None (= the whole compass), so the
    # port reduces to the #0074 range gate for them.
    alto: Instrument = _monophonic_instrument("recorder_alto")
    assert alto.harmonics_fundamental is None
    assert alto.playable_pitches() is None


def check_a_bowed_bodys_open_strings_reach_the_scoring() -> None:
    """#0491: the OPEN STRINGS flow from the instrument YAML's own bow geometry to the scoring.

    The checker's repeat-run law reads them to tell a bariolage from a dead repeat, and they are the
    same `reach.strings` map the playability veto stops against -- one declaration, two readers. The
    cello's four are C2/G2/D3/A3 as concert MIDI."""
    scoring = scoring_from_instrumentation(("cello",))
    assert scoring.voice_open_strings() == {0: frozenset({36, 43, 50, 57})}, (
        f"the cello's open strings did not reach the scoring: {scoring.voice_open_strings()}")


def check_a_keyboard_declares_no_open_string() -> None:
    """MUST be EMPTY: a keyboard hand has no `reach.strings`, so the repeat-run law never reaches a
    keyboard piece. Falsifiable: a body-blind default would hand it the cello's four."""
    assert all(not found for found in keyboard_scoring("harpsichord").voice_open_strings().values())
