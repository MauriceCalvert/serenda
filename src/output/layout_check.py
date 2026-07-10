"""check_layout -- the falsifiable REJECT validator (S11.1, E007).

Asserts the (notes, tags) stream is well-formed. Every rule here ships with
a fixture it rejects (notation_layout_test.py); a validator that has never
failed proves nothing. Beam/structure rules live here; voice/glyph rules in
layout_check_rules (M008 split).
"""

from output.bar_geometry import BarGeometry
from output.beam_units import level_step, primary_span
from output.layout_check_rules import (
    check_accidental_rules,
    check_anacrusis_shape,
    check_chord_grouping,
    check_no_courtesy,
    check_staff_and_stem_rules,
)
from output.layout_types import LayoutConfig, LayoutTag
from output.rhythm_split import FLAGS, symbol_for
from output.score_types import NotatedNote, ScoreHeader

from common.constants import NOTATION_SLOPE_CAP


def _members(notes, tags) -> dict[int, list[int]]:
    groups: dict[int, list[int]] = {}
    for i, t in enumerate(tags):
        if t.beam_group is not None and not notes[i].is_rest and not t.chord_member:
            groups.setdefault(t.beam_group, []).append(i)
    return groups


def _check_beam_groups(notes, tags, geometry) -> None:
    for g, members in _members(notes, tags).items():
        assert len(members) >= 2, (
            f"REJECT one-note beam: group {g} at onset {notes[members[0]].onset}"
        )
        spans = {
            (notes[i].bar, primary_span(geometry.metre, geometry.offset_in_bar(notes[i].onset)))
            for i in members
        }
        assert len(spans) == 1, (
            f"REJECT beat-straddling primary beam: group {g} crosses the "
            f"sacred boundary (spans {sorted(spans)})"
        )
        staves = {tags[i].staff_index for i in members}
        assert len(staves) == 1 or all(tags[i].cross_staff for i in members), (
            f"REJECT unflagged cross-staff group {g}"
        )
        for p, n in zip(members, members[1:]):
            if FLAGS[symbol_for(notes[p].duration)[0]] < 2:
                continue
            if FLAGS[symbol_for(notes[n].duration)[0]] < 2:
                continue
            if notes[p].onset + notes[p].duration != notes[n].onset:
                continue
            step = level_step(geometry.metre, 2)
            if (geometry.offset_in_bar(notes[p].onset) // step
                    == geometry.offset_in_bar(notes[n].onset) // step):
                continue
            p_roles = {bl.role for bl in tags[p].beam_levels if bl.level == 2}
            n_roles = {bl.role for bl in tags[n].beam_levels if bl.level == 2}
            assert p_roles and n_roles and "continue" not in (p_roles | n_roles), (
                f"REJECT missing secondary-beam break at onset "
                f"{notes[n].onset}: the sixteenth beam must break at the beat"
            )


def _check_no_overbeaming(notes, tags, geometry) -> None:
    groups = _members(notes, tags)
    ordered = sorted(groups.values(), key=lambda m: notes[m[0]].onset)
    for a, b in zip(ordered, ordered[1:]):
        pa, nb = notes[a[-1]], notes[b[0]]
        if pa.voice != nb.voice or pa.bar != nb.bar:
            continue
        if pa.onset + pa.duration != nb.onset:
            continue
        same_span = primary_span(
            geometry.metre, geometry.offset_in_bar(pa.onset),
        ) == primary_span(geometry.metre, geometry.offset_in_bar(nb.onset))
        assert not same_span, (
            f"REJECT per-beat over-beaming at onset {nb.onset}: two contiguous "
            f"groups inside one primary span must be one group with a "
            f"secondary break (the MuseScore-default tell)"
        )


def _check_slopes(tags: tuple[LayoutTag, ...], config: LayoutConfig) -> None:
    for t in tags:
        if t.beam_positions is None:
            continue
        assert t.cross_staff, "beam_positions on a non-cross-staff note"
        left, right = t.beam_positions
        assert abs(right - left) <= NOTATION_SLOPE_CAP, (
            f"REJECT beam slope {right - left} exceeds the cap"
        )
        for v in (left, right):
            assert (v / config.slope_quantum).denominator == 1, (
                f"REJECT unquantised beam position {v}"
            )


def check_layout(
    *,
    notes: tuple[NotatedNote, ...],
    tags: tuple[LayoutTag, ...],
    header: ScoreHeader,
    config: LayoutConfig,
) -> None:
    assert len(tags) == len(notes), (
        f"REJECT length mismatch: {len(tags)} tags for {len(notes)} notes"
    )
    assert all(
        notes[i].onset <= notes[i + 1].onset for i in range(len(notes) - 1)
    ), "REJECT out-of-order stream: notes must be onset-sorted"
    geometry = BarGeometry(
        metre=header.metre, total_bars=header.total_bars,
        anacrusis=header.anacrusis,
    )
    _check_beam_groups(notes, tags, geometry)
    _check_no_overbeaming(notes, tags, geometry)
    _check_slopes(tags, config)
    check_staff_and_stem_rules(notes=notes, tags=tags, config=config)
    check_chord_grouping(notes=notes, tags=tags)
    check_accidental_rules(notes=notes, tags=tags, header=header)
    check_no_courtesy(tags=tags)
    check_anacrusis_shape(notes=notes, header=header, geometry=geometry)
