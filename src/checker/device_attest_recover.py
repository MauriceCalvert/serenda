# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Per-device recovery for device attestation (bicinium_genre.md S4.2; deployed for the duetto),
split out of device_attest under the M008 size law.

Recovers, from the RENDERED notes, whether each scheduled grail device SURVIVES AUDIBLY -- the
delayed (inverted) follower of a self-/mirror-stretto, and the certified interval CLASS of a voice
exchange. Engine-free (A009): reads only Note primitives and the plan's spans."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import EntrySpec, EpisodeSpec, Note

# How close the follower's observed entry must land to the certified delay -- one quaver, the
# render's own onset-grid resolution (the follower is stamped at exactly start + delay).
_DELAY_TOLERANCE: Fraction = Fraction(1, 8)

# Certified DCP interval NUMBER -> the semitone CLASS (mod 12) of the vertical it produces: the
# octave a unison/octave class (0), the tenth a third class (3/4), the twelfth a fifth class (7).
_INTERVAL_CLASSES: dict[int, frozenset[int]] = {
    8: frozenset({0}), 10: frozenset({3, 4}), 12: frozenset({7}),
}


@dataclass(frozen=True)
class DeviceVerdict:
    """One scheduled device's recovery verdict: whether its signature was found in the notes."""
    device: str
    holds: bool
    reason: str


def _voice_notes(notes: list[Note], voice: int, start: Fraction, end: Fraction) -> list[Note]:
    """The notes of *voice* sounding in [start, end), ascending by onset."""
    return sorted(
        (n for n in notes if n.voice == voice and start <= n.onset < end),
        key=lambda n: n.onset,
    )


def _first_move(line: list[Note]) -> int:
    """The signed semitone of a line's first melodic move that CHANGES pitch (0 when it never does). A head
    that repeats its opening pitch shows its direction at its first change, and a melodic inversion maps a
    repeat to a repeat, so that change sits at the same note in the leader and its mirror (#0388)."""
    return next((b.pitch - a.pitch for a, b in zip(line, line[1:]) if b.pitch != a.pitch), 0)


def recover_delayed_imitation(
    *, entry: EntrySpec, notes: list[Note], bar_length: Fraction, mirror: bool,
) -> DeviceVerdict:
    """Recover a stretto / mirror-stretto entry: both voices sound, the FOLLOWER enters ~one
    certified delay after the leader, and (mirror only) the follower's first change of pitch is the
    INVERSION of the leader's (rises where the subject falls; a repeated opening pitch is passed over,
    #0388). A stretto whose follower voice is silent, or which did not offset by the delay, or (mirror)
    which copied the leader's direction, fails."""
    label: str = f"{'mirror_stretto' if mirror else 'self_stretto'}@bar{entry.bar}"
    start: Fraction = (entry.bar - 1) * bar_length
    end: Fraction = start + entry.entry_bars * bar_length
    lead: list[Note] = _voice_notes(notes, entry.lead_voice, start, end)
    follower_voice: int | None = next(
        (v for v in {n.voice for n in notes if start <= n.onset < end} if v != entry.lead_voice),
        None,
    )
    if not lead or follower_voice is None:
        return DeviceVerdict(label, False, "only one voice sounds over the entry span -- no imitation")
    foll: list[Note] = _voice_notes(notes, follower_voice, start, end)
    if not foll:
        return DeviceVerdict(label, False, "the follower voice is silent -- the second entry never sounds")
    if entry.delay is None:
        return DeviceVerdict(label, False, "the entry carries no delay -- not a stretto (StrettoIffDelay)")
    observed: Fraction = foll[0].onset - lead[0].onset
    if abs(observed - entry.delay) > _DELAY_TOLERANCE:
        return DeviceVerdict(
            label, False,
            f"the follower entered {observed} after the leader, not the certified delay {entry.delay}",
        )
    if mirror:
        lead_step, foll_step = _first_move(lead), _first_move(foll)
        if lead_step == 0 or foll_step == 0:
            return DeviceVerdict(label, False, "a voice has no melodic move to test the inversion against")
        if (lead_step > 0) == (foll_step > 0):
            return DeviceVerdict(
                label, False,
                "the follower moves the SAME direction as the leader -- a self-stretto, not a mirror",
            )
    return DeviceVerdict(label, True, f"follower enters at {entry.delay}" + (" inverted" if mirror else ""))


def _verticals(notes: list[Note], start: Fraction, end: Fraction) -> list[int]:
    """The semitone CLASSES (mod 12) of the two-voice verticals sounding in [start, end)."""
    onsets: list[Fraction] = sorted({n.onset for n in notes if start <= n.onset < end})
    out: list[int] = []
    for t in onsets:
        sounding: list[int] = [n.pitch for n in notes if n.onset <= t < n.onset + n.duration]
        if len(sounding) >= 2:
            out.append((max(sounding) - min(sounding)) % 12)
    return out


def recover_exchange(
    *, episode: EpisodeSpec, notes: list[Note], bar_length: Fraction,
) -> DeviceVerdict:
    """Recover a certified voice exchange: over the episode span both voices sound (a real two-voice
    development, not a degraded single line) AND the certified interval's own vertical CLASS appears
    (the CS sits a genuine 10th/12th above the subject)."""
    interval: int = episode.exchange_interval  # type: ignore[assignment]
    label: str = f"exchange@{interval}"
    start: Fraction = (episode.start_bar - 1) * bar_length
    end: Fraction = (episode.start_bar - 1 + episode.bars) * bar_length
    if len({n.voice for n in notes if start <= n.onset < end}) < 2:
        return DeviceVerdict(label, False, f"episode at bar {episode.start_bar} develops only one voice")
    wanted: frozenset[int] = _INTERVAL_CLASSES[interval]
    if not any(c in wanted for c in _verticals(notes, start, end)):
        return DeviceVerdict(
            label, False,
            f"the {interval}th's vertical class {sorted(wanted)} never sounds in the episode at bar "
            f"{episode.start_bar} -- the certified interval did not seat (it fell through to a swap)",
        )
    return DeviceVerdict(label, True, f"the {interval}th sounds at bar {episode.start_bar}")
