"""Stamping a drawn W3 seam grade onto the EPISODE bar before an interior key arrival
(fingerprints_w3_seams.md S3.2; the draw is `planner.seam_grade_draw`).

The grade decides what the outgoing bar's two half-bar protos carry into the arrival. Every stamp
is a secondary dominant (`secondary_target`), so `_resolve_chord`'s clash-free branch builds the
chord and its leading tone while `local_key` stays the OUTGOING key -- never a re-keying, which the
deleted seam tonicisation pass did and which threw a spelling clash (2026-09-15):

- light: the last half is V/incoming -- the elided pivot as it stood before W3;
- approach: the first half is V of the incoming key's DOMINANT, the last half V/incoming, so the
  arrival is prepared by a two-chord dominant chain (V/II -> V/V -> I into a dominant key). The
  first half also declares the raises of the chord it moves into (`Proto.leads_into`; L010 as
  amended 2026-09-23, charter S5.1 item 17): V/II in C declares F# as well as C#, so a support
  voice under it spells D major, not D minor, and the second half does not reverse it;
- dwell: both halves hold V/incoming, the elided half-cadence feel;
- deceptive: every imitative arrival is an entry's tonic statement, which a deceptive landing
  cannot turn aside, so it is stamped as light and traced as `deceptive->light`.

WHICH of these a seam writes is `SeamGrade.stamp`: the drawn grade, save that deceptive stamps
light and the WOVEN sinfonia stamps every seam light (charter S5.1 item 18) -- traced as
`approach->light`.

A stamp never sets `is_dominant_prep` (the renderers read that flag as a cadence's pedal).

Split from `harmonic_planner_seam` (M008) and imported BY it: this module imports only the proto
type, the key arithmetic and the draw's record, so there is no cycle.
"""
from __future__ import annotations

from dataclasses import replace

from planner.harmonic_planner_proto import Proto
from planner.key_planner import dominant, is_major, tonic_midi_class
from planner.seam_grade_draw import SeamGrade

# The home-relative roman glyph per semitone above the outgoing tonic -- the applied-dominant
# label V/x for ANY incoming key (V/V, V/vi, V/ii, ...). Annotation only (L026 romans permitted,
# ASCII in source): the chord and its leading tone come from `secondary_target` in `_resolve_chord`.
_ROMAN_BY_SEMITONE: tuple[str, ...] = (
    "I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII",
)
_DOMINANT_FLAGS: tuple[str, ...] = ("secondary_target", "force_dominant", "is_dominant_prep")


def applied_dominant_numeral(*, from_key: str, incoming: str) -> str:
    """The secondary-dominant label `V/x`: x = the incoming key's degree in the OUTGOING key, cased
    by the incoming mode (a fifth-up arrival reads V/V, the relative minor V/vi). The outgoing
    key's own dominant -- an approach into IV/iv, whose first half is V of the outgoing tonic --
    reads plain `V`, never `V/I`."""
    if incoming == from_key:
        return "V"
    semitones: int = (tonic_midi_class(incoming) - tonic_midi_class(from_key)) % 12  # lawcheck: L028 pitch-class wrap
    glyph: str = _ROMAN_BY_SEMITONE[semitones]
    return f"V/{glyph if is_major(incoming) else glyph.lower()}"


def _first_half_target(*, grade: str, incoming: str) -> str | None:
    """The key whose dominant the FIRST half carries under *grade*, or None when it is untouched."""
    return {"light": None, "approach": dominant(key=incoming), "dwell": incoming}[grade]


def _applied(proto: Proto, *, from_key: str, target: str, grade: str) -> Proto:
    return replace(proto, secondary_target=target, seam_grade=grade,
                   numeral_override=applied_dominant_numeral(from_key=from_key, incoming=target))


def blocking_dominant(*, first: Proto, second: Proto, seam: SeamGrade) -> str:
    """Why the grade cannot be stamped -- a half it re-stamps is ALREADY a functioning dominant
    (a sequence's applied dominant, a cadence's prep) -- or "" when nothing blocks it."""
    halves: tuple[Proto, ...] = (second,) if _first_half_target(
        grade=seam.stamp, incoming=seam.incoming) is None else (first, second)
    flags: list[str] = [
        flag for proto in halves for flag in _DOMINANT_FLAGS if getattr(proto, flag) not in (None, False)]
    return f"already carries a functioning dominant ({', '.join(flags)})" if flags else ""


def stamp_episode_seam(*, first: Proto, second: Proto, seam: SeamGrade) -> tuple[Proto, Proto] | None:
    """The episode bar's two halves with *seam*'s grade stamped, or None when a half the grade
    re-stamps already carries a functioning dominant (left as is, and traced by the pass)."""
    assert first.end == second.start, (
        f"the seam halves [{first.start}, {first.end}) and [{second.start}, {second.end}) are not "
        f"adjacent: the stamp needs the outgoing bar's two half-bar protos")
    assert first.local_key == second.local_key == seam.from_key, (
        f"the seam into {seam.incoming} at bar {seam.arrival_bar} leaves {seam.from_key}, but its "
        f"halves are keyed {first.local_key} / {second.local_key}: a seam stamp never re-keys")
    if blocking_dominant(first=first, second=second, seam=seam):
        return None
    grade: str = seam.stamp
    target: str | None = _first_half_target(grade=grade, incoming=seam.incoming)
    # An approach's first half moves INTO V/incoming, and declares that chord's raises too (L010
    # as amended 2026-09-23); a dwell's first half already IS V/incoming, so it leads nowhere new.
    head: Proto = first if target is None else replace(
        _applied(first, from_key=seam.from_key, target=target, grade=grade),
        leads_into=seam.incoming if grade == "approach" else None)
    return head, _applied(second, from_key=seam.from_key, target=seam.incoming, grade=grade)


def seam_trace_line(*, seam: SeamGrade, stamped: tuple[Proto, Proto] | None, reason: str) -> str:
    """The L2h line for one drawn seam: what the stamp wrote, or -- *stamped* None -- *reason*,
    why a seam the draw graded carries no stamp (D9: every drawn seam gets a line)."""
    b: int = seam.arrival_bar
    if stamped is None:
        return (f"L2h Harmony: imitative seam bar {b - 1} into {seam.incoming} at bar {b}: {reason}; "
                f"drawn {seam.grade} ({seam.station}), not stamped")
    numerals: list[str] = [p.numeral_override or "" for p in stamped if p.seam_grade]
    chain: str = "->".join(n for i, n in enumerate(numerals) if i == 0 or n != numerals[i - 1])
    shown: str = seam.stamp if seam.stamp == seam.grade else f"{seam.grade}->{seam.stamp}"
    return (f"L2h Harmony: imitative seam bar {b - 1} elides a pivot into {seam.incoming} ({chain} -> I "
            f"at bar {b}, grade={shown}, station={seam.station}, carried by the episode figure, no cadence)")
