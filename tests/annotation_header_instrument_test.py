"""The annotation header's Instrument row reads the actual binding, never a
mislabel (finding 0149): the consort name, else the per-voice instrumentation consort,
else the keyboard default. Falsifiable: only the binding differs across the three
cases, and it changes the identity. Tests build_header._instrument directly (the
function the retired scalar instrument_profile.name used to feed)."""

from dataclasses import replace

from annotation.build_header import _instrument
from common.testing.dto_builders import a_brief


def check_bare_keyboard_reads_harpsichord() -> None:
    assert _instrument(a_brief()) == "harpsichord"


def check_consort_reads_its_name() -> None:
    got = _instrument(replace(a_brief(), consort="florence"))
    assert got == "florence", got


def check_forces_reads_the_joined_consort() -> None:
    got = _instrument(replace(a_brief(), instrumentation=("recorder_alto", "viol_bass")))
    assert got == "recorder_alto + viol_bass", got
