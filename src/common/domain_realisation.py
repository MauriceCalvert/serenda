# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The woven body's REALISATION RECORD, note level (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S4).

The OWNER of a note is the planned fact that put it there -- an entry, an episode, an interior cadence's stamp, a
four-part weave's free part under an entry, a march chunk -- minted where the note's block is accepted and carried on
it, so no check ever parses a provenance string. A ``BodyNote`` is a note of the woven body with its owner and role;
a ``NoteEdit`` is one change a later stage made to a body note, from a CLOSED set of kinds (the stages that may edit:
the demud lift, the rest pass's clip, the presence rest's cut or drop, FRAGEN's cut, the wind breath's shortening or
deletion). The matcher admits a shortening, an octave or a deleted note only where an edit names it.
"""
from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

# The material roles the record reads (``weave_note.Placed.role``): a FULL subject statement is ``S`` (prime, and a
# mirror follower, minted ``S``) or ``S<inv><axis>`` (``weave_line.inverted``); ``S[i:j]`` is a cell of it, never a
# statement. An interior cadence's own notes carry ``STAMP_ROLE``.
SUBJECT_ROLE: str = "S"
INVERSION_TAG: str = "inv"          # an inverted line's name: its source's, this tag, then the axis
INVERTED_ROLE: str = SUBJECT_ROLE + INVERSION_TAG
STAMP_ROLE: str = "stamp"


def is_full_subject(role: str) -> bool:
    """A note of a FULL subject statement, prime or inverted (module docstring): ``S`` or ``Sinv`` and its axis --
    never a cell of either (``S[i:j]``, ``Sinv3[i:j]``). The one predicate every rule a statement is exempt from reads
    (the record, the paced part's grid ``WeaveComplex.pace_for``, the presence rests, the role census)."""
    return role == SUBJECT_ROLE or (role.startswith(INVERTED_ROLE) and role[len(INVERTED_ROLE):].isdigit())


@dataclass(frozen=True)
class EntryOwner:
    """A note of the planned entry at 1-based ``bar`` (its subject, countersubjects, stretto dwell)."""
    bar: int


@dataclass(frozen=True)
class EpisodeOwner:
    """A note of the plan's episode ``index`` (0-based, plan order)."""
    index: int


@dataclass(frozen=True)
class StampOwner:
    """A note of the interior cadence resolving at 1-based ``bar`` (its stamp or its chord support)."""
    bar: int


@dataclass(frozen=True)
class FreeOwner:
    """A note of a four-part weave's FREE part, supported under the entry at 1-based ``bar``."""
    bar: int


@dataclass(frozen=True)
class MarchOwner:
    """A note of the march chunk starting at ``onset`` (the grid-free path's gap filler)."""
    onset: Fraction


Owner = EntryOwner | EpisodeOwner | StampOwner | FreeOwner | MarchOwner


class EditKind(StrEnum):
    """What a stage after the search did to a body note (spec S4)."""
    LIFT = "lift"
    CLIP = "clip"
    SILENCE_CUT = "silence_cut"
    SILENCE_DROP = "silence_drop"
    FRAGEN_CUT = "fragen_cut"
    BREATH_SHORT = "breath_short"
    BREATH_DELETE = "breath_delete"


@dataclass(frozen=True)
class NoteEdit:
    """One edit of the note of part ``voice`` at ``onset``: its (pitch, duration) ``before`` and ``after``, ``after``
    None where the note was deleted."""
    voice: int
    onset: Fraction
    kind: EditKind
    before: tuple[int, Fraction]
    after: tuple[int, Fraction] | None

    def __post_init__(self) -> None:
        assert isinstance(self.kind, EditKind), f"an edit's kind is an EditKind member, got {self.kind!r}"
        deletes: bool = self.kind in (EditKind.SILENCE_DROP, EditKind.BREATH_DELETE)
        assert (self.after is None) == deletes, (
            f"v{self.voice}@{self.onset}: a {self.kind} edit {'deletes' if deletes else 'keeps'} its note, "
            f"got after={self.after}")
        assert self.after is None or self.after != self.before, f"v{self.voice}@{self.onset}: a {self.kind} edit changes nothing"


@dataclass(frozen=True)
class BodyNote:
    """A note of the woven body as the search laid it: its sound, its minted label (``degree`` in ``local_key``), its
    material ``role``, the ``ficta`` semitones its minter added (a tonal answer's one-note repair) and its ``owner``."""
    voice: int
    onset: Fraction
    pitch: int
    duration: Fraction
    degree: int
    local_key: str
    role: str
    ficta: int
    owner: Owner | None
