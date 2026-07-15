"""Round-trip device-recovery: recover the device chain from a GENERATED .note (operator
2026-07-14). The objective acceptance gate the whole device-schedule design rests on:
executor -> notes -> RECOVER the devices -> compare to the planned chain. Each device must leave
a signature in the notes, or it is not really in the piece (the "only 2 devices" defect).

Given the planned section spans (the executor knows where its sections are), each section's
DEVICE is detected PURELY from the notes -- never from the plan's labels:

  solo      : the bass voice is absent (one unaccompanied line)
  pedal     : the bass holds ONE pitch-class across the section
  trade     : the dense (running) voice MIGRATES between the voices (carrier swap)
  modulate  : the section's implied key differs from the previous section's
  sequence  : the bass roots move by a fixed interior interval (the fifths spin) -- the default
  close     : the final cadence section

  python -m analysis.device.device_recover <out.note>        # prints the recovered chain
"""
from __future__ import annotations

import collections
import sys

_MAJOR: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)

# A note row reduced to what detection needs.
Note = tuple[float, int, int, int]     # (offset, midi, track, bar)


def read_note(path: str) -> list[Note]:
    """Read a .note format-agnostically: skip a `##` header block, resolve columns by NAME."""
    raw = [ln for ln in open(path, encoding="utf-8").read().splitlines() if ln and not ln.startswith("##")]
    assert raw, f"empty .note: {path}"
    idx = {name: i for i, name in enumerate(raw[0].split(","))}
    assert {"offset", "midi", "track", "bar"} <= set(idx), f"{path}: header missing columns: {raw[0]}"
    o, m, t, b = idx["offset"], idx["midi"], idx["track"], idx["bar"]
    out: list[Note] = []
    for ln in raw[1:]:
        f = ln.split(",")
        out.append((float(f[o]), int(f[m]), int(f[t]), int(f[b])))
    return out


def _bass_track(notes: list[Note]) -> int:
    """The track with the lowest mean pitch (register-based, not a literal id)."""
    by: dict[int, list[int]] = collections.defaultdict(list)
    for _o, midi, tr, _b in notes:
        by[tr].append(midi)
    means = {tr: sum(v) / len(v) for tr, v in by.items()}
    return min(means, key=means.get)


def _implied_tonic(pcs: list[int]) -> int:
    """Best-fit major-scale tonic pc (distinguishes C from G by the F/F# a fifth introduces)."""
    return max(range(12), key=lambda t: sum(1 for p in pcs if p in {(t + i) % 12 for i in _MAJOR}))


def recover(notes: list[Note], sections: list[tuple[int, int]]) -> list[str]:
    """Recover the device per section (each a (start_bar, end_bar) inclusive span)."""
    bass = _bass_track(notes)
    grid: dict[int, dict[int, list[tuple[float, int]]]] = collections.defaultdict(
        lambda: collections.defaultdict(list))
    for off, midi, tr, bar in notes:
        grid[bar][tr].append((off, midi))
    out: list[str] = []
    prev_key: int | None = None
    for i, (a, z) in enumerate(sections):
        bars = range(a, z + 1)
        present = {tr for b in bars for tr in grid[b]}
        density = [(sum(len(v) for tr, v in grid[b].items() if tr != bass),
                    len(grid[b].get(bass, []))) for b in bars]
        roots = [min(m for _o, m in grid[b][bass]) % 12 for b in bars if grid[b].get(bass)]
        pcs = [m % 12 for b in bars for tr in grid[b] for _o, m in grid[b][tr]]
        key = _implied_tonic(pcs) if pcs else prev_key
        out.append(_detect(is_last=i == len(sections) - 1, present=present, bass=bass,
                           density=density, roots=roots, key=key, prev_key=prev_key))
        prev_key = key
    return out


def _detect(*, is_last: bool, present: set[int], bass: int, density: list[tuple[int, int]],
            roots: list[int], key: int | None, prev_key: int | None) -> str:
    """Priority detection -- the signatures are mutually exclusive on this feature vector."""
    if is_last:
        return "D.close"
    if bass not in present or len(present) <= 1:
        return "D.solo"                              # the bass is tacet
    if roots and len(set(roots)) <= 1:
        return "D.pedal"                             # the bass holds one pitch-class
    if any(bass_n > treble_n for treble_n, bass_n in density):
        return "D.trade"                             # the running voice migrated to the bass
    if prev_key is not None and key != prev_key:
        return "D.modulate"                          # the key moved
    return "D.sequence.down"                          # a spun descending-fifths sequence


def _normalise(dev: str) -> str:
    """sequence.up realises as a spun sequence (same surface) -- fold it for comparison."""
    return "D.sequence.down" if dev == "D.sequence.up" else dev


def matches(planned: list[str], recovered: list[str]) -> bool:
    return [_normalise(d) for d in planned] == [_normalise(d) for d in recovered]


if __name__ == "__main__":
    notes = read_note(sys.argv[1])
    last = max(b for _o, _m, _t, b in notes)
    print("recovered:", recover(notes, [(1, last)]))
