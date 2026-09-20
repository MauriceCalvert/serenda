"""A `.brief`'s RECORDED fields are verified against the resolution, never obeyed (#0506).

`brief_dump` writes every ResolvedBrief field, because the file is the piece's provenance record as
well as its input (D003/#0377). Most of those fields are the SEED's own derivations -- the drawn
tempo, the drawn mode, the resolved key path, the genre's deploy schedule -- and a brief that could
SET them would be a brief that contradicts its own seed, which is a far larger change than making
the file loadable.

So they are legal input and non-authoritative: whatever the file records, the resolution derives its
own value, and a disagreement is a REFUSAL naming the field. That makes the round trip meaningful in
both directions -- a `.brief` re-composes to the piece it describes, and it says so loudly when the
engine has drifted underneath it, which before #0506 only a note-identity check could catch.
"""
from __future__ import annotations

from brief.brief_dump import brief_mapping
from brief.brief_keys import RECORDED_KEYS


def assert_recorded_agree(*, brief: dict, resolved: object) -> None:
    """Refuse a brief whose RECORDED values disagree with what this resolution derived.

    Compared through `brief_mapping`, the same projection the dumper writes, so YAML's own
    round trip (Fraction -> str, tuple -> list) cannot read as a disagreement. A key the mapping
    does not carry is skipped: `drawn_subject` is the dumper's provenance and names a row the
    resolver has not drawn yet."""
    derived: dict = brief_mapping(resolved)
    wrong: list[str] = sorted(
        key for key in RECORDED_KEYS & set(brief)
        if key in derived and brief[key] != derived[key]
    )
    assert not wrong, (
        "the brief RECORDS values this resolution does not derive: "
        + "; ".join(f"`{k}` says {brief[k]!r}, resolved {derived[k]!r}" for k in wrong)
        + ". These fields are the seed's own derivations, written into every `.brief` as its "
        "provenance record -- a brief may carry them but may not overrule them (#0506). Either the "
        "brief was hand-edited on a derived field, in which case remove it and state an input "
        "instead, or the engine has changed since this brief was written and the piece it names no "
        "longer reproduces."
    )
