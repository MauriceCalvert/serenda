"""The operations a commit-table row may carry, and the fields each must name (solo-string commit).

Part of `tools/corpus/solo_strings_commit.py`. Every operation is keyed on the PLAYED source -- its
(track, channel) stream and file ticks -- and names the note(s) it expects to find there, so the
operation that applies it can refuse when the source does not hold them (`solo_strings_commit_repair`,
`solo_strings_commit_ornament`). This module only checks the shape: the op is known, its fields are
present and are integers where they must be, and it carries its evidence.

- `delete_note`      one note: stream, tick, pitch.
- `delete_span`      every note of a stream with onset in span [lo, hi); `count` must match.
- `replace_pitch`    one note's pitch: stream, tick, from, to.
- `add_note`         a note the source dropped, sounding with the pitches it names.
- `retime`           one note's [onset, release] from -> to.
- `restrike`         one held note split at `at` into two strikes (a tie the text does not write).
- `reduce_ornament`  a played-out ornament in span [lo, hi) of a stream, back to its written notes.
- `mark`             an ornament the text writes over a principal note the source holds.
"""
from __future__ import annotations

_KEYS: dict[str, tuple[str, ...]] = {
    "delete_note": ("stream", "tick", "pitch"),
    "delete_span": ("stream", "span", "count"),
    "replace_pitch": ("stream", "tick", "from", "to"),
    "add_note": ("stream", "tick", "release", "pitch", "velocity", "sounding_with"),
    "retime": ("stream", "pitch", "from", "to"),
    "restrike": ("stream", "pitch", "tick", "at"),
    "reduce_ornament": ("stream", "span", "written"),
    "mark": ("tick", "pitch", "kind"),
}
_INTS: tuple[str, ...] = ("tick", "pitch", "count", "release", "velocity", "at")
_PAIRS: tuple[str, ...] = ("stream", "span")
_PAIRED_FROM: tuple[str, ...] = ("retime",)          # from/to are [onset, release]; elsewhere pitches


def _is_pair(value: object) -> bool:
    return isinstance(value, list) and len(value) == 2 and all(isinstance(v, int) for v in value)


def _checked(op: object, where: str) -> dict:
    assert isinstance(op, dict) and op.get("op") in _KEYS, (
        f"{where}: an operation must be a mapping whose op is one of {sorted(_KEYS)}, got {op!r}")
    label = f"{where} {op.get('id', '?')} ({op['op']})"
    missing = [k for k in ("id", "evidence") + _KEYS[op["op"]] if k not in op]
    assert not missing, f"{label}: missing {missing}"
    bad = [k for k in _INTS if k in op and not isinstance(op[k], int)]
    bad += [k for k in _PAIRS if k in op and not _is_pair(op[k])]
    paired = op["op"] in _PAIRED_FROM
    bad += [k for k in ("from", "to") if k in op and not (_is_pair(op[k]) if paired else isinstance(op[k], int))]
    assert not bad, f"{label}: {bad} must be integers ([a, b] pairs for {list(_PAIRS)} and a retime's from/to)"
    assert str(op["evidence"]).strip(), f"{label}: empty evidence -- say why the source is wrong"
    return op


def parse_ops(raw: object, where: str) -> tuple[dict, ...]:
    assert isinstance(raw, list), f"{where}: operations must be a list, got {raw!r}"
    ops = tuple(_checked(op, where) for op in raw)
    ids = [op["id"] for op in ops]
    assert len(set(ids)) == len(ids), f"{where}: operation ids repeat: {ids}"
    return ops


def stream_of(op: dict) -> tuple[int, int]:
    return int(op["stream"][0]), int(op["stream"][1])
