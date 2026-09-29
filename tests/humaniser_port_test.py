"""Isolation + contract tests for the Humaniser shell port (Phase 2).

The performance pass is injected so the `.mid` render path is testable without
performance modelling: an `IdentityHumaniser` returns every note at its base
velocity with no articulation records -- the render path's identity element. The port only
touches the `.mid`; the engraved `.note` is humanisation-independent, so this
cut cannot move an engraved byte (verified by the byte-identity guard).

Falsifiability (CLAUDE.md): the "all base velocity" assertion that certifies the
identity element MUST reject a humaniser that ignores base_velocity -- else the
identity check is inert and the port is not the velocity authority.
"""
from fractions import Fraction

from common.testing.dto_builders import a_note
from common.testing.service_builders import a_profile
from humanisation.analysis import PhraseSpan
from humanisation.engine import (
    HumanisedNote,
    IdentityHumaniser,
    REAL_HUMANISER,
    SourceNote,
)

_NOTES: list[SourceNote] = [
    a_note(pitch=60, onset=Fraction(0), duration=Fraction(1, 2), voice=0),
    a_note(pitch=48, onset=Fraction(0), duration=Fraction(1, 2), voice=1),
    a_note(pitch=64, onset=Fraction(1, 2), duration=Fraction(1, 2), voice=0),
]
_BASE: dict[int, int] = {0: 84, 1: 72}
_PHRASES: list[PhraseSpan] = [PhraseSpan(start=0.0, end=1.0, is_cadential=True)]


def _run(humaniser: object, intensity: float = 0.8) -> tuple[list[HumanisedNote], dict]:
    return humaniser.humanise_with_articulation(
        notes=_NOTES, base_velocity=_BASE, profile=a_profile(), metre=(4, 4),
        tempo_bpm=100, bar_length=Fraction(1), phrases=_PHRASES,
        intensity=intensity, melody=0,
    )


def _all_at_base(humaniser: object) -> bool:
    performed, _articulation = _run(humaniser)
    return all(n.velocity == _BASE[n.voice] for n in performed)


def check_identity_returns_base_velocity_and_no_articulation() -> None:
    performed, articulation = _run(IdentityHumaniser())
    assert articulation == {}
    assert all(n.velocity == _BASE[n.voice] for n in performed)


def check_identity_preserves_notes() -> None:
    performed, _articulation = _run(IdentityHumaniser())
    assert len(performed) == len(_NOTES)
    assert {(n.pitch, n.voice) for n in performed} == {(60, 0), (48, 1), (64, 0)}


def check_identity_is_intensity_independent() -> None:
    a, _ = _run(IdentityHumaniser(), intensity=0.0)
    b, _ = _run(IdentityHumaniser(), intensity=0.8)
    assert a == b


def check_real_humaniser_runs_and_preserves_count() -> None:
    performed, _articulation = _run(REAL_HUMANISER)
    assert len(performed) == len(_NOTES)


class _MisWiredHumaniser:
    """A humaniser that IGNORES base_velocity (hard-codes 127). The rejecting
    fixture: the identity element's "all base velocity" check must fail for it,
    proving the check is load-bearing and the port really is the velocity
    authority."""

    def humanise_with_articulation(
        self, notes, base_velocity, profile, metre, tempo_bpm, bar_length,
        phrases, thematic_spans=(), intensity=0.5, *, melody,
    ) -> tuple[list[HumanisedNote], dict]:
        performed: list[HumanisedNote] = [
            HumanisedNote(
                pitch=n.pitch, onset=Fraction(n.onset),
                duration=Fraction(n.duration), voice=n.voice, velocity=127,
            )
            for n in notes
        ]
        return performed, {}


def check_base_velocity_check_is_falsifiable() -> None:
    """The identity element satisfies 'all base velocity'; a base-ignoring
    humaniser does NOT -- so the certifying assertion is real, not vacuous."""
    assert _all_at_base(IdentityHumaniser())
    assert not _all_at_base(_MisWiredHumaniser())


def check_compose_identity_humaniser_yields_base_velocity_mid(tmp_path) -> None:
    """End-to-end: an injected IdentityHumaniser makes the rendered .mid
    mechanical -- every note_on sounds at a per-voice base velocity, proving the
    port fully governs the .mid shaping. (The .note is untouched regardless.)"""
    from common.testing.fakes import BufferMidiWriter
    from driver import compose
    from midi.subject_writer import VOICE_VELOCITIES
    from tests.genre_fixture import a_composable_genre

    buf: BufferMidiWriter = BufferMidiWriter()
    compose(
        brief_dict={"genre": a_composable_genre(), "affect": "Freude", "home_key": "C",
                    "tension_curve": "arch", "seed": 42},
        output_dir=tmp_path, trace=False,
        humaniser=IdentityHumaniser(), mid_writer=buf,
    )
    base_values: set[int] = set(VOICE_VELOCITIES)
    note_ons: list[int] = [
        msg.velocity
        for track in buf.last.tracks
        for msg in track
        if msg.type == "note_on"
    ]
    assert note_ons, "no note_on messages in the rendered .mid"
    assert all(v in base_values for v in note_ons), sorted(set(note_ons))


def _covers_every_note(humaniser: object) -> bool:
    """The coverage predicate the render leans on: a record for every performed note, keyed by its voice
    and humanised onset tick (the writer's `VoiceCurves.note_at` refuses a miss)."""
    performed, articulation = _run(humaniser)
    keys: set[tuple[int, int]] = {(v, tick) for v, records in articulation.items() for tick in records}
    return keys == {(n.voice, int(n.onset * 1920)) for n in performed}


class _DroppingHumaniser:
    """The real humaniser with one note's record dropped: the rejecting fixture for the coverage check."""

    def humanise_with_articulation(self, **kwargs) -> tuple[list[HumanisedNote], dict]:
        performed, articulation = REAL_HUMANISER.humanise_with_articulation(**kwargs)
        voice: int = performed[-1].voice
        dropped = dict(articulation[voice])
        dropped.pop(int(performed[-1].onset * 1920))
        return performed, {**articulation, voice: dropped}


def check_articulation_coverage_is_falsifiable() -> None:
    """The real humaniser records every note it plays; a humaniser that drops one fails the predicate,
    so the coverage the writer depends on is a checked property, not an assumption."""
    assert _covers_every_note(REAL_HUMANISER)
    assert not _covers_every_note(_DroppingHumaniser())
