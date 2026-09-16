"""Why an episode rep or directed free tail was REFUSED, as data on the refusal (D003, #0377).

A rep tries its realisation paths in a fixed order -- the certified exchange (an exchange episode),
the compound two-band carrier (a Device E episode), the plain certified arpeggio (a two-voice
texture), then per rhythm-transform pair the leader's strict solo solve and the joint pair solve --
and a rep none of them realises cleanly is REJECTED (L030). The directed free tail has one path, the
joint pair solve. The rejection used to say only that it happened, so the property that refused a
piece could not be named without a debugger. Each path now records its decline as a
`CarrierDecline` or a `SolveDecline`, and the rejection's assertion message carries them in the order
tried: a carrier's candidate count and the gates that refused its candidates; a solve's pinned knots
and, per attempt, the column where the solver's search emptied and the hard constraints that emptied
it (`solver_infeasibility`). `driver_refusal` writes that message into the refused compose's .trace.
Nothing here decides anything: the paths, their order and the music they realise are unchanged.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import NoReturn

from checker.piece_checker_render import at
from episode.solver_infeasibility import SolveDeath, VoiceAtDeath
from episode.solver_types import EpisodeKnot

# One level of nesting in the refusal text: a path's facts sit one level under its heading.
_INDENT: str = "  "

# The two positions of the transform back-off, in the order `_build_rep_slice` builds them
# (render_repetition_frame): the pair the PLANNER scheduled for this rep, then original/original.
_ATTEMPT_POSITIONS: tuple[str, str] = ("scheduled", "back-off")


def transform_attempt_label(*, leader: str, follower: str, attempt: int) -> str:
    """One back-off attempt's name: its transform pair and its POSITION in the back-off.

    The position is not decoration. When the planner already schedules `original` for a rep the
    two pairs are IDENTICAL, so both attempts carried the same transform names, the same knots and
    the same veto text, and the refusal listed two lines a reader could not tell apart -- reading as
    one entry written twice rather than two genuine attempts (#0377). The position also carries the
    fact that decided that rep: the SCHEDULED pair was `original`, which subdivides nothing at any
    duration or index, so no diminish ever ran there. Label text only -- nothing reads it back."""
    assert attempt < len(_ATTEMPT_POSITIONS), (
        f"transform attempt {attempt} has no name: the back-off grew past the "
        f"{len(_ATTEMPT_POSITIONS)} positions {_ATTEMPT_POSITIONS} it is built with. Name the new "
        f"position here, so a refusal never lists two attempts a reader cannot tell apart."
    )
    return f"{leader}/{follower} ({_ATTEMPT_POSITIONS[attempt]})"


@dataclass(frozen=True)
class CarrierDecline:
    """A certified path that seated nothing. `candidates` is how many candidate pairs it built, or
    None when the path does not tally its gates; `refusals` names each gate that refused candidates,
    with its count, most first (each seat-certifier fault kind is its own gate, and a candidate counts
    once per kind it carries); `unspellable` marks a rep whose chords the path cannot spell in the
    frame key, so it built none."""
    path: str
    candidates: int | None
    refusals: tuple[tuple[str, int], ...] = ()
    unspellable: bool = False


@dataclass(frozen=True)
class SolveDecline:
    """A solver path with no clean realisation: each voice role's pinned knots, and per attempt (the
    strict solo solve, or each follower soft-knot window of a pair solve) the emptied column the
    solver reported -- none when the injected solver reports none."""
    path: str
    knots: tuple[tuple[str, tuple[EpisodeKnot, ...]], ...]
    attempts: tuple[tuple[str, tuple[SolveDeath, ...]], ...]


# The certified exchange declines by returning None and does not tally its gates, so the refusal
# records that it was tried and declined, and no more.
EXCHANGE_DECLINED: CarrierDecline = CarrierDecline(path="certified exchange", candidates=None)


def leader_solo_decline(
    *, path: str, knots: Sequence[EpisodeKnot], deaths: Sequence[SolveDeath],
) -> SolveDecline:
    """The leader's strict solo solve found no path; *deaths* is what the solver reported."""
    return SolveDecline(
        path=path, knots=(("leader", tuple(knots)),), attempts=(("strict solve", tuple(deaths)),))


def joint_decline(
    *, path: str, leader_knots: Sequence[EpisodeKnot], follower_knots: Sequence[EpisodeKnot],
    attempts: Sequence[tuple[int, Sequence[SolveDeath]]],
) -> SolveDecline:
    """The joint pair solve found no path at any follower soft-knot window; *attempts* holds each
    window tried, in order, with the deaths the solver reported at it."""
    return SolveDecline(
        path=path,
        knots=(("leader", tuple(leader_knots)), ("follower", tuple(follower_knots))),
        attempts=tuple((f"follower knot window {w}", tuple(deaths)) for w, deaths in attempts),
    )


def refusal_detail(
    *, declines: Sequence[CarrierDecline | SolveDecline], metre: tuple[int, int],
) -> str:
    """The refusal's explanation: a heading, then each declined path's lines, in the order tried."""
    lines: list[str] = [line for d in declines for line in _decline_lines(decline=d, metre=metre)]
    return "\nWhy each path declined, in the order tried:" + "".join(
        f"\n{_INDENT}{line}" for line in lines)


def reject_infeasible_rep(
    *, bar: int, r: int, metre: tuple[int, int],
    declines: Sequence[CarrierDecline | SolveDecline],
) -> NoReturn:
    """Reject a rep no path could realise cleanly (L030, no degrade-and-continue), naming why each
    path declined. A common leader-solo cause -- an extended grid whose fabricated tail REPEATED the
    last skeleton pitch (a forbidden cantus repeat, the reject long misattributed to a register-blind
    seat) -- was fixed at source 2026-08-22 (`chord_resolving_tail`); a reject that survives it is a
    genuine infeasibility of the developed configuration (fragment x transform x transposition x
    register). Fixed at source, never in the render."""
    assert False, (
        f"Episode bar {bar} (rep {r}): no rhythm transform yields a clean two-voice texture -- no "
        f"certified path seated, and for every transform the leader solo solve was infeasible or "
        f"the joint pair solve failed at every soft-knot window (the follower free to move a full "
        f"diatonic octave). The developed subject is not two-voice-developable at this seated "
        f"configuration. It is NOT rendered as a degraded organum shadow: a degrade-and-continue "
        f"is forbidden (L030), so the piece is REJECTED. Fix at source: draw a two-voice-"
        f"developable subject (the S12 intricacy ladder), or re-examine the developed "
        f"configuration (fragment x transform x transposition x register) -- and re-audition."
        f"{refusal_detail(declines=declines, metre=metre)}"
    )


def _decline_lines(
    *, decline: CarrierDecline | SolveDecline, metre: tuple[int, int],
) -> list[str]:
    """One path's decline: a carrier's single line, or a solve's heading, knots and attempts."""
    if isinstance(decline, CarrierDecline):
        return [_carrier_line(decline=decline)]
    roles: tuple[str, ...] = tuple(role for role, _ in decline.knots)
    knots: list[str] = [
        f"{_INDENT}{role} knots: {_knots_text(knots=ks, metre=metre)}" for role, ks in decline.knots]
    attempts: list[str] = [
        f"{_INDENT}{label}: {_deaths_text(deaths=ds, roles=roles, metre=metre)}"
        for label, ds in decline.attempts]
    return [f"{decline.path}: infeasible"] + knots + attempts


def _carrier_line(*, decline: CarrierDecline) -> str:
    """A certified path's decline: nothing spellable, untallied, or its refusing gates."""
    if decline.unspellable:
        return f"{decline.path}: declined -- a slot's chord is not spellable in the frame key"
    if decline.candidates is None:
        return f"{decline.path}: declined (its gates are not tallied)"
    gates: str = ", ".join(f"{gate} {count}" for gate, count in decline.refusals)
    return (f"{decline.path}: declined -- {decline.candidates} candidate pair(s), none seated; "
            f"refused by {gates if gates else 'no gate'}")


def _knots_text(*, knots: Sequence[EpisodeKnot], metre: tuple[int, int]) -> str:
    """Pinned knots as `pl P (deg D) at <moment>`."""
    return ", ".join(
        f"pl {k.pitch_level} (deg {k.degree}) at {at(onset=k.onset, metre=metre)}" for k in knots)


def _deaths_text(
    *, deaths: Sequence[SolveDeath], roles: tuple[str, ...], metre: tuple[int, int],
) -> str:
    """Each emptied column one attempt reported, or that the solver reported none."""
    if not deaths:
        return "the solver reported no emptied column"
    return " / ".join(_death_text(death=d, roles=roles, metre=metre) for d in deaths)


def _death_text(*, death: SolveDeath, roles: tuple[str, ...], metre: tuple[int, int]) -> str:
    """Where one search emptied, what each voice could do there, and which constraints vetoed it."""
    voices: str = ", ".join(
        _voice_text(role=role, voice=voice) for role, voice in zip(roles, death.voices))
    vetoes: str = ", ".join(f"{name} {count}" for name, count in death.vetoes)
    return (f"search emptied at {at(onset=death.onset, metre=metre)} ({death.beat} beat) with "
            f"{death.states} surviving state(s): {voices}; "
            f"vetoed by {vetoes if vetoes else 'nothing (no legal candidate)'}")


def _voice_text(*, role: str, voice: VoiceAtDeath) -> str:
    """One voice at the emptied column: its candidates, or that it sustains, after what it sounded."""
    move: str = f"attacks pl {_levels(voice.candidates)}" if voice.attacks else "sustains"
    return f"{role} {move} after sounding pl {_levels(voice.sounding)}"


def _levels(levels: tuple[int, ...]) -> str:
    """Pitch levels as `{7}`, `{-2,0,3}`, a contiguous run as `{-7..14}`, or `{}` for none."""
    contiguous: bool = len(levels) > 2 and levels == tuple(range(levels[0], levels[-1] + 1))
    body: str = f"{levels[0]}..{levels[-1]}" if contiguous else ",".join(str(pl) for pl in levels)
    return "{" + body + "}"
