"""The companion (holder) resolution context (line_engine_socket.md S2).

`CompanionCtx` generalises the hardcoded `drone_bar` call into a HOLDER socket: one context every
companion (drone / follower / walk / tacet) reads. Its load-bearing field is `placed` -- every
voice ALREADY committed this span, keyed by voice index. One field replaces three legacy shapes
(`lead_mids/lead_durs`, the `fig_at/fig_before` closures, `mel_midi`+`existing_voice`): it is the
veto input AND the external-soloist port (basso continuo is `placed[upper] = soloist`, no new
engine). `carry` is the immutable threaded memory (S4.3); `intensity` selects the companion's
rhythmic density. Frozen (L022); pure (A008): a companion is a function of this ctx and nothing else.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping

from common.domain import HarmonicSlot

from realizer.realize_carrier import CarrierToken
from realizer.realize_context import RawNote
from realizer.realize_roles import LineRoles

# The companion rhythmic intensities (S2). `tacet` emits nothing; `drone`/`held` sustain; `sparse`
# re-strikes; `moving` tiles the window. A closed set so an unknown intensity is a loud construction
# error (never a silent default -- fallback is a sin).
COMPANION_INTENSITIES: frozenset[str] = frozenset(
    {"held", "sparse", "moving", "drone", "tacet"}
)


@dataclass(frozen=True)
class CompanionCtx:
    """One window's companion context (S2). `win_start`/`win_end` are a WINDOW (S5), not
    necessarily a whole bar; `placed` carries every committed voice for the veto + soloist port."""
    slot:      HarmonicSlot
    win_start: Fraction
    win_end:   Fraction
    roles:     LineRoles
    placed:    Mapping[int, tuple[RawNote, ...]]
    carry:     CarrierToken
    intensity: str
    # The companion's OWN-register seed (concert MIDI), used ONLY at a cold start -- when the token
    # carries neither a dialogue prev nor a physical seam, a register-agnostic companion still needs
    # somewhere to seat (the fortspinnung used RegisterProfile.foll_anchor here). None -> fall back to
    # the lead's pitch (the register-agnostic default; correct when both lines share a register band).
    seat_hint: "int | None" = None
    # The companion's register WINDOW (concert MIDI [lo, hi], inclusive) -- a line is "seated in a
    # register window" (line_engine_socket.md S0). The follower keeps its own-side ladder inside it, so
    # a keyboard voice never strays out of its hand's compass (born-in-compass, L003). None -> unbounded
    # (the register-agnostic default; the fortspinnung dialogue shares one band across the two lines).
    band: "tuple[int, int] | None" = None

    def __post_init__(self) -> None:
        assert self.intensity in COMPANION_INTENSITIES, (
            f"companion intensity {self.intensity!r} is not one of {sorted(COMPANION_INTENSITIES)} "
            f"-- extend the intensity vocabulary in a companion first, never default silently"
        )
        assert self.win_end > self.win_start, (
            f"companion window [{self.win_start}, {self.win_end}) is empty or reversed"
        )

    def partner_notes(self) -> list[RawNote]:
        """The already-committed notes of every voice this line vetoes against (`partner_voices`),
        sounding within [win_start, win_end). The follower echoes and vetoes against these."""
        out: list[RawNote] = []
        for voice in self.roles.partner_voices:
            for note in self.placed.get(voice, ()):
                onset, _dur, _midi, _deg = note
                if self.win_start <= onset < self.win_end:
                    out.append(note)
        return out
