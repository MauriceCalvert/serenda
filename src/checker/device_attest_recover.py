# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Per-device recovery for device attestation (duetto_genre.md S4.2; deployed for the duetto),
split out of device_attest under the M008 size law.

Recovers, from the RENDERED notes, whether each scheduled grail device SURVIVES AUDIBLY -- the
delayed (inverted) follower of a self-/mirror-stretto, and the certified interval CLASS of a voice
exchange. Engine-free (A009): reads only Note primitives and the plan's spans."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import EntrySpec, EpisodeSpec, Note
from common.episode_transposition import rep_transposition
from common.imitative_parts import entry_parts
from theory.harmony import wrap_degree
from theory.statement_span import statement_span

# How close the follower's observed entry must land to the certified delay -- one quaver, the
# render's own onset-grid resolution (the follower is stamped at exactly start + delay).
_DELAY_TOLERANCE: Fraction = Fraction(1, 8)

# Certified DCP interval NUMBER -> the semitone CLASS (mod 12) of the vertical the LIFT produces:
# the tenth a third class (3/4), the twelfth a fifth class (7). Finding that class is finding the
# lift, because the CS can only sit a third or a fifth above the subject by being lifted there.
#
# **The OCTAVE is deliberately absent, and that is the 2026-09-22 repair.** It used to map to class
# 0 and the test asked whether any vertical octave sounds in the episode. Inverting at the octave
# does NOT move the voices apart, so there is no lift to find: a vertical octave there is a
# coincidence, and in two-voice writing usually an unwanted one. `invention C/1001` seats its
# exchange on all four repetitions, sounds it, is error-clean -- and has no class-0 vertical, so
# `--publish` refused it. The octave's signature is the TRADE of MATERIAL, recovered by
# `_leader_line_traded`: at an exchange repetition the OTHER voice opens the leader's line.
_INTERVAL_CLASSES: dict[int, frozenset[int]] = {
    10: frozenset({3, 4}), 12: frozenset({7}),
}
# The certified interval whose signature is the trade rather than a vertical class.
_OCTAVE_INTERVAL: int = 8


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
    # A woven entry records its deployed pair. Other entries use the parts seated by the plan.
    # nvoice_parts.md S10.6 items 122, 164), when it sounds over the entry span.
    follower_voice: int | None = next(
        (v for v in (entry.sounding_parts or entry_parts(entry))[1:]
         if v is not None and any(n.voice == v and start <= n.onset < end for n in notes)),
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


def _opens_line(*, line: list[Note], onset: Fraction, degree: int, rise: int) -> bool:
    """Does *line* ATTACK *degree* at *onset* and leave it the way the skeleton does (*rise*: the
    sign of the skeleton's first move, 0 when the fragment never moves)? The first CHANGE of pitch
    is read, so a figure that repeats its opening note is passed over, as `_first_move` does."""
    head: list[Note] = [n for n in line if n.onset >= onset]
    if not head or head[0].onset != onset or head[0].degree != degree:
        return False
    step: int = _first_move(head)
    return rise == 0 or (step != 0 and (step > 0) == (rise > 0))


def _leader_line_traded(
    *, episode: EpisodeSpec, notes: list[Note], bar_length: Fraction, metre: tuple[int, int],
) -> bool:
    """Did the OTHER voice take the leader's line at an exchange repetition? The signature of an
    exchange at the OCTAVE, where there is no lift to find.

    The renderer hands the skeleton's upper line to the episode's planned follower
    (`EpisodeSpec.follower_voice`, the render context's `pair_other(lead_voice)`) at every repetition
    from `exchange_at` (`render_repetition_frame._build_rep_frame`) and keeps both voices in their
    OWN registers, a crossing ranked last (`crossing_faults`, a cost) -- so the top voice does not change, and a test
    of WHICH voice is on top (the first repair, 2026-09-22) can never pass. What does change is who
    sounds the line: the new leader attacks the line's opening degree (the skeleton's first, moved
    by the repetition's transposition) at the repetition's onset and leaves it in the skeleton's
    direction. An exchange repetition realised by another carrier -- the broken-chord arpeggio, which
    the cascade reaches when the certified seat declines -- trades nothing, and fails.

    Repetition windows are recovered from the plan: each opens one `statement_span` after the last,
    except that a generic repetition under an `augment` transform may advance two, so each earlier
    augment widens the candidate onsets by one span. Held when ANY exchange repetition trades, as
    the lifted intervals are held when their class sounds anywhere in the episode."""
    follower: int = episode.follower_voice
    if episode.exchange_at is None:
        return False
    line: list[Note] = sorted((n for n in notes if n.voice == follower), key=lambda n: n.onset)
    span: Fraction = statement_span(total_duration=episode.skeleton.total_duration, metre=metre)
    opening: Fraction = (episode.start_bar - 1) * bar_length + episode.start_offset
    end: Fraction = (episode.start_bar - 1 + episode.bars) * bar_length
    pls: tuple[int, ...] = episode.skeleton.upper_pitch_levels
    for r in range(episode.exchange_at, episode.repetition_count):
        frag: tuple[int, ...] = pls[:episode.fragmentation_schedule[r]]
        rise: int = next((b - a for a, b in zip(frag, frag[1:]) if b != a), 0)  # 0: never moves
        slack: int = sum(1 for name in episode.transform_schedule[:r] if "augment" in name)
        # The rep's opening degree at each candidate onset: a sequence panel's transposition is
        # its UNIT's, so it is read at the onset (common.episode_transposition).
        if any(opening + k * span < end
               and _opens_line(line=line, onset=opening + k * span, rise=rise, degree=wrap_degree(
                   d=episode.skeleton.upper_degrees[0] + rep_transposition(
                       spec=episode, rep=r, onset=opening + k * span, statement_span=span,
                       bar_length=bar_length)))
               for k in range(r, r + slack + 1)):
            return True
    return False


def recover_exchange(
    *, episode: EpisodeSpec, notes: list[Note], bar_length: Fraction, metre: tuple[int, int],
) -> DeviceVerdict:
    """Recover a certified voice exchange over the episode span: both voices sound (a real
    two-voice development, not a degraded single line), and the certified interval's own signature
    is present.

    **The signature depends on the interval, and that is the 2026-09-22 repair.** A 10th or a 12th
    LIFTS the countersubject, so its vertical CLASS appearing (a third, a fifth) IS the lift and
    finding it is finding the device. **The OCTAVE lifts nothing** -- inverting at the octave leaves
    the voices exactly as far apart -- so there is no class to find and the old test asked for a
    vertical octave, which is a coincidence rather than a signature. What an octave exchange
    actually does is TRADE the material between the voices, so that is what is recovered
    (`_leader_line_traded`).

    Found because it refused a piece that was right: `invention C/1001` seats its exchange on all
    four repetitions, sounds it, and is error-clean, and `--publish` refused it for want of a
    class-0 vertical. One seed in six of the invention batch, the moment the operator's 2026-09-22
    ruling let the invention deploy exchange at all.

    **The first repair was wrong, and refused more than it fixed.** It read the trade as a change
    of which voice is ON TOP between the span's ends. The certified exchange never crosses its
    voices, so the top voice never changes: composed at `4680697a4`, it still refused `invention
    C/1001` and newly refused the octave exchange of `duetto C/1000` and `duetto G/1005` -- every
    duetto that deploys the 8th, which is every duetto."""
    interval: int = episode.exchange_interval  # type: ignore[assignment]
    label: str = f"exchange@{interval}"
    start: Fraction = (episode.start_bar - 1) * bar_length
    end: Fraction = (episode.start_bar - 1 + episode.bars) * bar_length
    if len({n.voice for n in notes if start <= n.onset < end}) < 2:
        return DeviceVerdict(label, False, f"episode at bar {episode.start_bar} develops only one voice")
    if interval == _OCTAVE_INTERVAL:
        if not _leader_line_traded(episode=episode, notes=notes, bar_length=bar_length, metre=metre):
            return DeviceVerdict(
                label, False,
                f"the episode at bar {episode.start_bar} never trades its material -- at no exchange "
                f"repetition (from rep {episode.exchange_at}) does the voice other than "
                f"{episode.lead_voice} open the leader's line; an exchange at the octave lifts "
                f"nothing, so the TRADE is its whole signature (the rep fell to another carrier)",
            )
        return DeviceVerdict(label, True, f"the leader's line trades voices at bar {episode.start_bar}")
    wanted: frozenset[int] = _INTERVAL_CLASSES[interval]
    if not any(c in wanted for c in _verticals(notes, start, end)):
        return DeviceVerdict(
            label, False,
            f"the {interval}th's vertical class {sorted(wanted)} never sounds in the episode at bar "
            f"{episode.start_bar} -- the certified interval did not seat (it fell through to a swap)",
        )
    return DeviceVerdict(label, True, f"the {interval}th sounds at bar {episode.start_bar}")
