"""Tests for the cadence renderer (v1 order-of-work item 3)."""

from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import _ROOT
from common.domain import CadenceSpec, Note
from cadence.cadence_renderer import (
    CadenceTemplate,
    load_cadence_template,
    render_cadence,
    _cadential_raise,
    _voice_raw,
)
from checker.piece_checker import PieceSpan

from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults


TEMPLATES: Path = _ROOT / "data" / "cadences" / "templates.yaml"
METRE: tuple[int, int] = (4, 4)
METRE_3_4: tuple[int, int] = (3, 4)
_METRE_FOR_KEY: dict[str, tuple[int, int]] = {"4/4": (4, 4), "3/4": (3, 4)}


def _spec(
    cadence_type: str = "PAC",
    bar: int = 10,
    bars: int = 2,
    local_key: str = "C",
    suspension: str | None = None,
    octaves: dict[int, list[int]] | None = None,
) -> CadenceSpec:
    if octaves is None:
        if cadence_type == "HC":
            octaves = {0: [4, 4], 1: [3, 3]}
        else:
            # deg-7 sits one octave below (the leading tone just under the
            # tonic), as assign_octaves places it by nearest-octave. NB these
            # oct-4 soprano octaves put the soprano tonic (C4) an octave below
            # where a clean two-voice close needs it: they collide with the bass
            # tonic on a unison, so a test that RUNS THE CHECKER must pass its own
            # clean octaves (see check_render_suspension_is_checker_clean). The
            # pitch/degree tests below do not check verticality and read these
            # as-is.
            octaves = {0: [4, 4, 3, 4], 1: [3, 3, 3, 3, 4]}
    return CadenceSpec(
        bar=bar,
        cadence_type=cadence_type,
        local_key=local_key,
        suspension=suspension,
        bars=bars,
        octaves=octaves,
    )


# ---------------------------------------------------------------------------
# Template loading
# ---------------------------------------------------------------------------


def check_load_template_pac() -> None:
    t: CadenceTemplate = load_cadence_template(
        templates_path=TEMPLATES,
        name="cadenza_composta",
        metre=METRE,
    )
    assert t.bars == 2
    assert t.soprano.degrees == (4, 2, 7, 1)
    assert t.bass.degrees == (4, 2, 5, 5, 1)
    assert sum(t.soprano.durations) == Fraction(2)
    assert sum(t.bass.durations) == Fraction(2)


def check_load_template_unknown_metre_asserts() -> None:
    with pytest.raises(AssertionError, match="no 7/8 variant"):
        load_cadence_template(
            templates_path=TEMPLATES,
            name="cadenza_composta",
            metre=(7, 8),
        )


# ---------------------------------------------------------------------------
# PAC
# ---------------------------------------------------------------------------


def check_render_pac_window_and_pitches() -> None:
    """PAC at bar 10 occupies bars 9-10 = offsets [8, 10); explicit
    octaves give exact MIDI (C major: F4 D4 B3 C4 over F3 D3 G3 G3 C4).
    The soprano voices the cantizans: degree 7 (B3) over the dominant
    resolves up to the tonic (#0045)."""
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    assert len(notes) == 9
    assert all(Fraction(8) <= n.onset < Fraction(10) for n in notes)
    assert all(n.onset + n.duration <= Fraction(10) for n in notes)
    soprano: list[Note] = [n for n in notes if n.voice == 0]
    bass: list[Note] = [n for n in notes if n.voice == 1]
    assert [n.pitch for n in soprano] == [65, 62, 59, 60]   # F4 D4 B3 C4
    assert [n.pitch for n in bass] == [53, 50, 55, 55, 60]  # F3 D3 G3 G3 C4
    assert [n.degree for n in soprano] == [4, 2, 7, 1]


def check_render_pac_passes_piece_checker() -> None:
    """The PAC stamp itself is hard-fault-free."""
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    faults = _check_piece(
        notes=notes,
        metre=METRE,
        spans=[PieceSpan(name="cadence", start=Fraction(8), end=Fraction(10))],
    )
    assert faults == [], f"PAC stamp must be clean, got {faults}"


def check_render_reads_the_close_s_lines_in_the_order_the_octaves_are_keyed() -> None:
    """The template close reads `spec.octaves` in INSERTION order (nvoice_parts.md S10.6 item 155): the first key is
    the soprano line, the second the bass, whatever their indices. Keyed BASS-FIRST (voice 1, then voice 0), the
    notes on voice 1 carry the template's soprano degrees and those on voice 0 its bass degrees; a min/max reader
    would seat the soprano on voice 0."""
    name: str = "cadenza_composta"
    template: CadenceTemplate = load_cadence_template(templates_path=TEMPLATES, name=name, metre=METRE)
    spec: CadenceSpec = CadenceSpec(
        bar=template.bars, cadence_type="PAC", local_key="C", suspension=None, bars=template.bars,
        octaves={1: [5] * len(template.soprano.degrees), 0: [3] * len(template.bass.degrees)}, template=name,
    )
    assert list(spec.octaves) == [1, 0], "fixture: the octaves must be keyed bass-first (voice 1 before voice 0)"
    notes: list[Note] = render_cadence(spec=spec, metre=METRE, templates_path=TEMPLATES)
    on_1: list[int] = [n.degree for n in sorted((n for n in notes if n.voice == 1), key=lambda n: n.onset)]
    on_0: list[int] = [n.degree for n in sorted((n for n in notes if n.voice == 0), key=lambda n: n.onset)]
    assert on_1 == list(template.soprano.degrees), (
        f"the first key (voice 1) carries the soprano line {list(template.soprano.degrees)}, got {on_1}")
    assert on_0 == list(template.bass.degrees), (
        f"the second key (voice 0) carries the bass line {list(template.bass.degrees)}, got {on_0}")


# ---------------------------------------------------------------------------
# HC / IAC / DC
# ---------------------------------------------------------------------------


def check_render_hc_one_bar() -> None:
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="HC", bar=6, bars=1),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    assert len(notes) == 4
    assert all(Fraction(5) <= n.onset < Fraction(6) for n in notes)
    soprano: list[Note] = [n for n in notes if n.voice == 0]
    assert [n.degree for n in soprano] == [3, 2]


def check_render_phrygian_minor_half_close() -> None:
    """The Phrygian half (#0071): minor iv6 -> V in one bar. Bass falls a
    semitone (b)6 -> 5, soprano steps up 4 -> 5; the outer voices converge to
    the octave on the dominant, and the stamp is checker-clean (no parallels)."""
    spec: CadenceSpec = CadenceSpec(
        bar=6, cadence_type="PHRYGIAN", local_key="Am", suspension=None, bars=1,
        octaves={0: [4, 4], 1: [3, 3]}, template="phrygian_cadence",
        slot="span-end", strength=4, tells=(),
    )
    notes: list[Note] = render_cadence(spec=spec, metre=METRE, templates_path=TEMPLATES)
    assert len(notes) == 4
    assert all(Fraction(5) <= n.onset < Fraction(6) for n in notes)
    soprano: list[Note] = sorted((n for n in notes if n.voice == 0), key=lambda n: n.onset)
    bass: list[Note] = sorted((n for n in notes if n.voice == 1), key=lambda n: n.onset)
    assert [n.degree for n in soprano] == [4, 5]
    assert [n.degree for n in bass] == [6, 5]
    # Bass (b)6 -> 5 is a descending semitone; outer voices reach an octave on V.
    assert bass[0].pitch - bass[1].pitch == 1
    assert soprano[1].pitch - bass[1].pitch == 12
    assert not _check_piece(notes=notes, metre=METRE), "phrygian stamp has faults"


def check_render_iac_soprano_ends_on_mediant() -> None:
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="IAC"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    soprano: list[Note] = [n for n in notes if n.voice == 0]
    assert soprano[-1].degree == 3
    assert soprano[-1].pitch == 64  # E4 in the planned octave


def check_render_dc_bass_steps_to_submediant() -> None:
    """Deceptive: bass final is degree 6 a step above the dominant,
    in the dominant's octave, not the planned tonic octave."""
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="DC"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    bass: list[Note] = [n for n in notes if n.voice == 1]
    assert bass[-1].degree == 6
    assert bass[-2].pitch == 55          # G3 dominant
    assert bass[-1].pitch == 57          # A3 -- step up, same octave


# ---------------------------------------------------------------------------
# Suspension insertion
# ---------------------------------------------------------------------------


def check_render_pac_suspension_splits_soprano() -> None:
    """Suspension splits the soprano note over the last dominant into
    preparation (+1 step) and resolution halves; total length unchanged."""
    plain: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC", suspension=None),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    susp: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC", suspension="7-6"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    sop_plain: list[Note] = [n for n in plain if n.voice == 0]
    sop_susp: list[Note] = [n for n in susp if n.voice == 0]
    assert len(sop_susp) == len(sop_plain) + 1
    assert sum(n.duration for n in sop_susp) == sum(n.duration for n in sop_plain)
    # The last dominant bass onset is offset 9 (bar 10 beat 1); the
    # soprano cantizans degree-7 there splits into 1 (prep, the 4th above
    # the dominant) + 7 (resolution, the leading tone) -- a 4-3 suspension
    # landing on the leading tone (#0045).
    split_pair: list[Note] = [n for n in sop_susp if Fraction(9) <= n.onset < Fraction(19, 2)]
    assert [n.degree for n in split_pair] == [1, 7]
    assert all(n.duration == Fraction(1, 4) for n in split_pair)


def check_render_suspension_is_checker_clean() -> None:
    # A CLEAN two-voice cadence: soprano an octave above the bass so the close
    # lands on an octave, not a unison, and the bass's dominant rises the near
    # fourth G3->C4 (no masked resolution). This is what production's
    # _bass_octave_seating yields (bass seated below the fitted soprano); the
    # _spec default's oct-4 soprano is too low and collapses the two voices.
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC", suspension="4-3",
                   octaves={0: [5, 5, 4, 5], 1: [3, 3, 3, 3, 4]}),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    faults = _check_piece(notes=notes, metre=METRE)
    assert faults == [], f"Suspended PAC must be clean, got {faults}"


# ---------------------------------------------------------------------------
# Minor mode
# ---------------------------------------------------------------------------


def check_render_pac_minor_voices_leading_tone() -> None:
    """PAC in Am: the cantizans soprano voices degree 7 over the
    dominant, so the leading tone G# fires and resolves up to the tonic
    (#0045 -- previously this template sounded a hollow aeolian dominant
    with no leading tone in either voice)."""
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC", local_key="Am"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    soprano: list[Note] = [n for n in notes if n.voice == 0]
    # A minor, cantizans: D5 B4 G#4 A4 -- degree 7 (G, midi 67) raised to
    # the leading tone G# (68) because it resolves up to the tonic A.
    assert [n.degree for n in soprano] == [4, 2, 7, 1]
    assert [n.pitch for n in soprano] == [74, 71, 68, 69]
    assert 68 in [n.pitch for n in soprano], "leading tone G# must sound"


def check_emit_voice_raises_leading_tone_before_tonic() -> None:
    """7 -> 1 in minor is raised one semitone (the pre-grid cadential
    rule for isolated stamps); 7 moving anywhere else stays natural."""
    rising_positions: list[tuple[int, int, Fraction]] = [
        (4 * 7 + 6, 7, Fraction(1, 2)), (5 * 7 + 0, 1, Fraction(1, 2)),
    ]
    rising_raw = _voice_raw(
        positions=rising_positions, start_offset=Fraction(0),
        root_pc=9, mode="minor",  # A minor
    )
    rising = _cadential_raise(
        positions=rising_positions,
        midis=[m for _o, m, _g, _d in rising_raw],
        mode="minor",
        third_quality=None,
    )
    # Octave convention: pos 34 (7@4) in Am sounds G5 = 79 natural.
    assert rising[0] == 79 + 1, "G natural must be raised to G# before the tonic"
    assert rising[1] == 81  # A5
    falling_positions: list[tuple[int, int, Fraction]] = [
        (4 * 7 + 6, 7, Fraction(1, 2)), (4 * 7 + 4, 5, Fraction(1, 2)),
    ]
    falling_raw = _voice_raw(
        positions=falling_positions, start_offset=Fraction(0),
        root_pc=9, mode="minor",
    )
    falling = _cadential_raise(
        positions=falling_positions,
        midis=[m for _o, m, _g, _d in falling_raw],
        mode="minor",
        third_quality=None,
    )
    assert falling[0] == 79, "G stays natural when not resolving to 1"


# ---------------------------------------------------------------------------
# Template-data validator (finding #0022)
# ---------------------------------------------------------------------------


def _stamp_parallel_faults(
    templates_path: Path,
    name: str,
    local_key: str,
    suspension: str | None,
    metre: tuple[int, int] = METRE,
) -> list:
    """parallel_perfect faults of one rendered template stamp.

    Interval class is octave-invariant, so flat per-voice octaves
    expose every degree-level parallel the template data carries."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path, name=name, metre=metre,
    )
    spec: CadenceSpec = CadenceSpec(
        bar=template.bars,
        cadence_type="PAC",  # no degree substitution; template explicit
        local_key=local_key,
        suspension=suspension,
        bars=template.bars,
        octaves={
            0: [5] * len(template.soprano.degrees),
            1: [3] * len(template.bass.degrees),
        },
        template=name,
    )
    notes: list[Note] = render_cadence(
        spec=spec, metre=metre, templates_path=templates_path,
    )
    faults = _check_piece(notes=notes, metre=metre)
    return [f for f in faults if f.kind == "parallel_perfect"]


def check_no_template_carries_internal_parallels() -> None:
    """Every live template, in EVERY metre it declares, with and without
    a suspension where the template supports one, in major and minor, renders free of D013 parallels
    (finding #0022: the old trillata bass walked a fourth sixteenth under
    the soprano's tonic, making 1/4 -> 2/5 -- parallel fifths no octave
    choice can fix). Sweeps the 3/4 variants (the minuet's triple-time
    gait, M2 Probe 2a) alongside the 4/4 ones."""
    import yaml

    with TEMPLATES.open(encoding="ascii") as fh:
        data: dict = yaml.safe_load(fh)
    for name, metres in data.items():
        for metre_key, metre in _METRE_FOR_KEY.items():
            if metre_key not in metres:
                continue
            # A downbeat arrival has already left its approach behind.
            suspensions = (None,) if name.startswith("arrivo_") else (None, "7-6")
            for key in ("C", "Am"):
                for susp in suspensions:
                    faults = _stamp_parallel_faults(
                        templates_path=TEMPLATES, name=name,
                        local_key=key, suspension=susp, metre=metre,
                    )
                    assert faults == [], (
                        f"{name} ({metre_key}, {key}, suspension={susp}) "
                        f"carries internal parallels: {faults}"
                    )


def check_template_validator_rejects_old_trillata(tmp_path: Path) -> None:
    """Falsifiability: the pre-#0022 trillata bass (walking degree-4
    sixteenth under the soprano's degree-1) must be flagged by the
    same walk -- a validator that has never failed proves nothing."""
    old: str = (
        "cadenza_trillata:\n"
        '  "4/4":\n'
        "    bars: 2\n"
        "    soprano:\n"
        "      degrees: [3, 2, 7, 1, 2, 7, 1]\n"
        '      durations: ["1/8", "1/8", "1/8", "1/8", "1/2", "1/4", "3/4"]\n'
        "    bass:\n"
        "      degrees: [1, 7, 5, 4, 5, 5, 1]\n"
        '      durations: ["1/8", "1/8", "1/8", "1/8", "1/2", "1/4", "3/4"]\n'
    )
    path: Path = tmp_path / "old_trillata.yaml"
    path.write_text(old, encoding="ascii")
    faults = _stamp_parallel_faults(
        templates_path=path, name="cadenza_trillata",
        local_key="C", suspension=None,
    )
    assert len(faults) == 1, f"old trillata must show its parallel, got {faults}"
    assert "fifth" in faults[0].detail


def check_template_validator_rejects_bad_3_4(tmp_path: Path) -> None:
    """Falsifiability for the 3/4 sweep: a 3/4 doppia whose bass doubles
    the soprano's degree line (parallel octaves by construction) must be
    flagged by the same walk, so the 3/4 coverage in
    check_no_template_carries_internal_parallels is not vacuous."""
    bad: str = (
        "cadenza_doppia:\n"
        '  "3/4":\n'
        "    bars: 2\n"
        "    soprano:\n"
        "      degrees: [4, 3, 2, 7, 1]\n"
        '      durations: ["1/4", "1/4", "1/4", "1/4", "1/2"]\n'
        "    bass:\n"
        "      degrees: [4, 3, 2, 7, 1]\n"
        '      durations: ["1/4", "1/4", "1/4", "1/4", "1/2"]\n'
    )
    path: Path = tmp_path / "bad_doppia_3_4.yaml"
    path.write_text(bad, encoding="ascii")
    faults = _stamp_parallel_faults(
        templates_path=path, name="cadenza_doppia",
        local_key="C", suspension=None, metre=METRE_3_4,
    )
    assert faults, "bad 3/4 doppia (bass doubles soprano) must show parallels"


def check_trillata_strong_beats_consonant_and_clean() -> None:
    """The repaired trillata is fully checker-clean as a stamp (the
    passing fourth sits on a weak sixteenth over the held dominant)."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=TEMPLATES, name="cadenza_trillata", metre=METRE,
    )
    assert template.bass.degrees == (1, 7, 5, 5, 5, 1)
    spec: CadenceSpec = CadenceSpec(
        bar=2, cadence_type="PAC", local_key="C", suspension="7-6",
        bars=2,
        octaves={0: [5] * 7, 1: [3] * 6},
        template="cadenza_trillata",
    )
    notes: list[Note] = render_cadence(
        spec=spec, metre=METRE, templates_path=TEMPLATES,
    )
    faults = _check_piece(notes=notes, metre=METRE)
    assert faults == [], f"repaired trillata must be clean, got {faults}"


# ---------------------------------------------------------------------------
# cadenza_finale: the grounded, downbeat-landing final (catalogue build P1.2)
# ---------------------------------------------------------------------------


def check_cadenza_finale_lands_tonic_on_downbeat() -> None:
    """P1.2 + P2.1: EVERY final close (both the cadenza_finale trill-turn and the
    cadenza_piana plain descent) lands the tonic on the resolution-bar downbeat
    for a full bar, in BOTH metres -- the property that makes the final outweigh
    every interior joint (the interior stamps deliberately do not; e.g.
    cadenza_doppia lands the tonic off the downbeat)."""
    from theory.metre import bar_length
    for name in ("cadenza_finale", "cadenza_piana", "cadenza_grande"):
        for metre in (METRE, METRE_3_4):
            template = load_cadence_template(
                templates_path=TEMPLATES, name=name, metre=metre,
            )
            bl = bar_length(metre=metre)
            spec = CadenceSpec(
                bar=template.bars, cadence_type="PAC", local_key="C",
                suspension=None, bars=template.bars,
                octaves={0: [5] * len(template.soprano.degrees),
                         1: [3] * len(template.bass.degrees)},
                template=name,
            )
            notes = render_cadence(spec=spec, metre=metre, templates_path=TEMPLATES)
            downbeat = bl * (template.bars - 1)  # resolution-bar downbeat (start_offset 0)
            for voice in (0, 1):
                tonic = [n for n in notes if n.voice == voice][-1]
                assert tonic.degree == 1, (
                    f"{name} {metre}: voice {voice} final note degree "
                    f"{tonic.degree}, not tonic"
                )
                assert tonic.onset == downbeat, (
                    f"{name} {metre}: tonic onset {tonic.onset} != downbeat {downbeat}"
                )
                assert tonic.duration == bl, (
                    f"{name} {metre}: tonic duration {tonic.duration} != full bar {bl}"
                )


def check_cadenza_piana_clean_with_suspension() -> None:
    """P2.1: the plain descent finale renders checker-clean WITH the auto-inserted
    suspension, in BOTH metres and BOTH modes. The suspension splits the degree-3
    note over the dominant into a 4(7th)->3(6th) wiggle on the WEAK beat 2 -- never
    a strong-beat dissonance (the 727ea56 trap that bit the 4/4 finale). A flat
    soprano octave keeps the descent inside one register so the stamp is a faithful
    check of the template's own verticals."""
    for metre in (METRE, METRE_3_4):
        template = load_cadence_template(
            templates_path=TEMPLATES, name="cadenza_piana", metre=metre,
        )
        for local_key, susp in (("C", "4-3"), ("Am", "7-6"), ("C", None)):
            spec = CadenceSpec(
                bar=template.bars, cadence_type="PAC", local_key=local_key,
                suspension=susp, bars=template.bars,
                octaves={0: [5] * len(template.soprano.degrees),
                         1: [3] * len(template.bass.degrees)},
                template="cadenza_piana",
            )
            notes = render_cadence(spec=spec, metre=metre, templates_path=TEMPLATES)
            faults = _check_piece(notes=notes, metre=metre)
            assert faults == [], (
                f"cadenza_piana ({metre}, {local_key}, suspension={susp}) "
                f"must render clean, got {faults}"
            )


def check_cadenza_grande_clean_and_lands_downbeat() -> None:
    """P3: the 3-bar grand descent renders checker-clean in BOTH metres (the
    parallel-thirds bass keeps every strong beat consonant), and its tonic lands
    full-bar on the resolution-bar downbeat. Rendered with suspension=None -- the
    planner suppresses the suspension for the grande (a 4-3 over the degree-3 on
    the dominant would land a strong-beat 7th). A flat soprano octave keeps the
    six-note descent in one register so the stamp checks the template's own
    verticals."""
    from theory.metre import bar_length
    for metre in (METRE, METRE_3_4):
        template = load_cadence_template(
            templates_path=TEMPLATES, name="cadenza_grande", metre=metre,
        )
        assert template.bars == 3, "grande must span 3 bars"
        bl = bar_length(metre=metre)
        spec = CadenceSpec(
            bar=template.bars, cadence_type="PAC", local_key="C",
            suspension=None, bars=template.bars,
            octaves={0: [5] * len(template.soprano.degrees),
                     1: [3] * len(template.bass.degrees)},
            template="cadenza_grande",
        )
        notes = render_cadence(spec=spec, metre=metre, templates_path=TEMPLATES)
        faults = _check_piece(notes=notes, metre=metre)
        assert faults == [], f"cadenza_grande ({metre}) must render clean, got {faults}"
        tonic = [n for n in notes if n.voice == 0][-1]
        assert tonic.degree == 1 and tonic.onset == bl * 2 and tonic.duration == bl, (
            f"grande ({metre}) tonic must land full-bar on the bar-3 downbeat; "
            f"got degree {tonic.degree} onset {tonic.onset} dur {tonic.duration}"
        )


def check_final_landing_property_rejects_offbeat_tonic(tmp_path: Path) -> None:
    """Falsifiability: a finale-shaped template whose tonic lands off the
    downbeat (a half-note on beat 3, like the interior doppia) must NOT satisfy
    downbeat+full-bar -- proving the landing property bites."""
    from theory.metre import bar_length
    offbeat = (
        "bad_finale:\n"
        '  "4/4":\n'
        "    bars: 2\n"
        "    soprano:\n"
        "      degrees: [4, 3, 2, 7, 1]\n"
        '      durations: ["1/2", "1/2", "1/4", "1/4", "1/2"]\n'
        "    bass:\n"
        "      degrees: [4, 5, 5, 1]\n"
        '      durations: ["1/2", "1/2", "1/2", "1/2"]\n'
    )
    path = tmp_path / "bad_finale.yaml"
    path.write_text(offbeat, encoding="ascii")
    bl = bar_length(metre=METRE)
    spec = CadenceSpec(
        bar=2, cadence_type="PAC", local_key="C", suspension=None, bars=2,
        octaves={0: [5] * 5, 1: [3] * 4}, template="bad_finale",
    )
    notes = render_cadence(spec=spec, metre=METRE, templates_path=path)
    tonic = [n for n in notes if n.voice == 0][-1]
    assert not (tonic.onset == bl and tonic.duration == bl), (
        "the off-beat-tonic fixture must NOT land on the downbeat for a full bar"
    )


def check_predominant_opening_templates_are_self_prepared() -> None:
    """Every template whose bass opens on the pre-dominant (degree 4) must be
    in CADENCE_TEMPLATES_SELF_PREPARED, or _apply_dominant_prep stamps a V->IV
    retrogression in front of it (#0053). Auto-covers cadenza_finale."""
    import yaml
    from common.constants import CADENCE_TEMPLATES_SELF_PREPARED
    with TEMPLATES.open(encoding="ascii") as fh:
        data = yaml.safe_load(fh)
    for name, metres in data.items():
        for metre_key, entry in metres.items():
            bass_degrees = entry["bass"]["degrees"]
            if bass_degrees and int(bass_degrees[0]) == 4:
                assert name in CADENCE_TEMPLATES_SELF_PREPARED, (
                    f"{name} ({metre_key}) opens on the pre-dominant (bass "
                    f"degree 4) but is absent from CADENCE_TEMPLATES_SELF_PREPARED "
                    f"(#0053)"
                )


def check_self_prepared_registration_is_falsifiable() -> None:
    """Falsifiability: a pre-dominant-opening template name absent from the
    registry is exactly what the membership predicate flags."""
    from common.constants import CADENCE_TEMPLATES_SELF_PREPARED
    fake_bass_degrees = [4, 5, 1]
    name = "unregistered_predominant_opener"
    assert fake_bass_degrees[0] == 4
    assert name not in CADENCE_TEMPLATES_SELF_PREPARED, (
        "the predicate (bass[0]==4 and name not registered) is the rejection "
        "condition the self-prepared checker asserts against"
    )


# ---------------------------------------------------------------------------
# Contract violations assert loudly
# ---------------------------------------------------------------------------


def check_render_rejects_bars_mismatch() -> None:
    with pytest.raises(AssertionError, match="planner and template disagree"):
        render_cadence(
            spec=_spec(cadence_type="PAC", bars=1),
            metre=METRE,
            templates_path=TEMPLATES,
        )


def check_render_rejects_octave_count_mismatch() -> None:
    with pytest.raises(AssertionError, match="entries for"):
        render_cadence(
            spec=_spec(cadence_type="PAC", octaves={0: [4, 4], 1: [3, 3, 3, 3, 4]}),
            metre=METRE,
            templates_path=TEMPLATES,
        )


# ---------------------------------------------------------------------------
# Suspension tie (#0361): the preparation is HELD into its dissonance
# ---------------------------------------------------------------------------


def _final_ninth(metre: tuple[int, int], suspension: str | None) -> list[Note]:
    """The 9-8 close stamped in C on one flat octave per voice (soprano 5, bass 3): the
    soprano reads A5 G5 E5 over F3 G3 C3, so the lean is a compound ninth over the dominant."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=TEMPLATES, name="final_ninth", metre=metre,
    )
    spec: CadenceSpec = CadenceSpec(
        bar=template.bars, cadence_type="PAC", local_key="C", suspension=suspension,
        bars=template.bars,
        octaves={0: [5] * len(template.soprano.degrees),
                 1: [3] * len(template.bass.degrees)},
        template="final_ninth",
    )
    return render_cadence(spec=spec, metre=metre, templates_path=TEMPLATES)


def _line(notes: list[Note], voice: int) -> list[tuple[int, Fraction, Fraction]]:
    """(pitch, onset, duration) of one voice, in time order."""
    return [
        (n.pitch, n.onset, n.duration)
        for n in sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)
    ]


def check_strong_beat_suspension_is_held_into_the_dissonance() -> None:
    """4/4: the preparation A5 (a consonant third over the subdominant) is HELD from beat 1
    through the bass's move to the dominant on beat 3 -- one attack, not two -- and resolves
    down by step. The ninth is then credited as a SUSPENSION: the soprano note sounding at the
    dissonance was attacked before it, and no unprepared dissonance is reported."""
    notes: list[Note] = _final_ninth(metre=METRE, suspension="9-8")
    assert _line(notes, 0) == [
        (81, Fraction(0), Fraction(3, 4)),
        (79, Fraction(3, 4), Fraction(1, 4)),
        (76, Fraction(1), Fraction(1)),
    ]
    faults = _check_piece(notes=notes, metre=METRE)
    assert not [f for f in faults if f.kind == "unprepared_dissonance"], faults


def check_weak_beat_suspension_stays_struck() -> None:
    """Must-reject for the metre gate: in 3/4 the same close leans on beat 2, which the metre
    model does not accent, so the shared tie leaves the preparation RE-STRUCK (two A5s)."""
    notes: list[Note] = _final_ninth(metre=METRE_3_4, suspension="9-8")
    assert _line(notes, 0) == [
        (81, Fraction(0), Fraction(1, 4)),
        (81, Fraction(1, 4), Fraction(1, 4)),
        (79, Fraction(1, 2), Fraction(1, 4)),
        (76, Fraction(3, 4), Fraction(3, 4)),
    ]


def check_suspension_tie_leaves_the_bass_restrike() -> None:
    """Must-reject for the voice scope: cadenza_composta's bass re-strikes its dominant on the
    strong beat (G3 G3) by design. The tie belongs to the soprano line the suspension splice
    writes, so a SUSPENDED composta keeps both bass attacks; an all-voice tie would merge them."""
    notes: list[Note] = render_cadence(
        spec=_spec(cadence_type="PAC", suspension="4-3"),
        metre=METRE,
        templates_path=TEMPLATES,
    )
    assert [pitch for pitch, _o, _d in _line(notes, 1)] == [53, 50, 55, 55, 60]


def check_unsuspended_cadence_is_never_tied(tmp_path: Path) -> None:
    """Must-reject for the suspension guard: a template whose soprano repeats a pitch INTO a
    strong beat, stamped with NO suspension, keeps both attacks -- the tie is the suspension's,
    never a template's own repeated note."""
    path: Path = tmp_path / "repeat_close.yaml"
    path.write_text(
        "repeat_close:\n"
        '  "4/4":\n'
        "    bars: 1\n"
        "    soprano:\n"
        "      degrees: [3, 3]\n"
        '      durations: ["1/2", "1/2"]\n'
        "    bass:\n"
        "      degrees: [1, 5]\n"
        '      durations: ["1/2", "1/2"]\n',
        encoding="ascii",
    )
    spec: CadenceSpec = CadenceSpec(
        bar=1, cadence_type="PAC", local_key="C", suspension=None, bars=1,
        octaves={0: [5, 5], 1: [3, 3]}, template="repeat_close",
    )
    notes: list[Note] = render_cadence(spec=spec, metre=METRE, templates_path=path)
    assert _line(notes, 0) == [
        (76, Fraction(0), Fraction(1, 2)),
        (76, Fraction(1, 2), Fraction(1, 2)),
    ]

