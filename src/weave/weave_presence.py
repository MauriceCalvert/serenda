# Duration convention: whole-note units.

"""The weave's PRODUCER of planned presence rests (T1d.2e; nvoice_parts.md S4.7: "read by the producer, which leaves
the window silent"). `weaver_search._try` passes every drawn block through `silenced` after it is sounded and before it
is gated, so the gate judges what will sound.

In each rest's part: a note STARTING inside the window is dropped; a note sounding INTO it is cut at the window's
start (its duration stays positive, so the part stays monophonic). A FULL SUBJECT note (role `S`) is never touched --
a stretto follower's tail can reach the next entry's window, and the deployed stretto record says that subject
sounded -- so its rest is left partial there; an episode's subject CELL (`S[a:b]`) is episode material and is
silenced like any other (the line `weave.weave_complex.pace_for` draws too). No other part moves, and a block with
no note in any window is returned unchanged (the same object), so a plan without rests weaves exactly as before.
"""
from dataclasses import replace

from common.domain_presence import PresenceRest
from weave.weave_note import Placed

_SUBJECT_ROLE: str = "S"


def _subject(note: Placed) -> bool:
    return note.role == _SUBJECT_ROLE


def silenced(*, block: list[Placed], rests: tuple[PresenceRest, ...]) -> list[Placed]:
    """*block* with every rest's window silent in its part (module docstring)."""
    hit = [r for r in rests if any(n.voice == r.part and n.onset < r.end and r.start < n.onset + n.duration
                                   for n in block)]
    if not hit:
        return block
    out: list[Placed] = []
    for n in block:
        rest = next((r for r in hit if n.voice == r.part and n.onset < r.end and r.start < n.onset + n.duration), None)
        if rest is None or _subject(n):
            out.append(n)
        elif n.onset < rest.start:
            out.append(replace(n, duration=rest.start - n.onset))
    return out
