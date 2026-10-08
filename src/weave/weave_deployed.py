# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The weave's record of the strettos its search DEPLOYED (docs/Tier3_Design/nvoice_parts.md S10.6
item 150).

A planned stretto station either deploys -- the subject in the stretto's lead part and, a ``delay``
later, in its follower (``weave_stretto.stretto_parts``: the foundation leads, the first part answers)
-- or yields no candidate, and the weave refuses the subject (his R1: never a plain statement in its place,
``weaver_station.entry_candidates``).
Only the search knows which: the woven notes carry no role (``weave_note.to_notes``) and the plan
names only the planned lead. So the woven body comes back with this record -- read off the entry's realisation row,
written where the search accepts the entry's candidate (``weaver_search_steps.recorded``) -- and the driver hands it to
the mix,
which leads with, and exempts from the duck, the parts that actually sounded the subject.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain_realisation import NoteEdit
from common.domain_realisation_entry import BlockSpelling, EntryRealisation, StampRealisation
from weave.weave_note import Placed


@dataclass(frozen=True)
class DeployedStretto:
    """A planned stretto that DEPLOYED: the plan ``bar`` of its entry (1-based), the ``lead`` part
    that stated the subject first, and the ``follower`` part that answered it ``delay`` (whole notes)
    later."""
    bar: int
    lead: int
    follower: int
    delay: Fraction

    def __post_init__(self) -> None:
        assert self.bar >= 1, f"a deployed stretto's entry bar is 1-based, got {self.bar}"
        assert self.lead >= 0 and self.follower >= 0, (
            f"bar {self.bar}: a deployed stretto's parts are indices >= 0, got lead {self.lead}, "
            f"follower {self.follower}")
        assert self.lead != self.follower, (
            f"bar {self.bar}: a stretto answers the subject in ANOTHER part, but lead and follower "
            f"are both part {self.lead}")
        assert self.delay > 0, f"bar {self.bar}: a stretto's follower delay must be > 0, got {self.delay}"


@dataclass(frozen=True)
class WovenBody:
    """The woven body: its ``surface`` and the REALISATION RECORD of its accepted blocks (plan_fidelity_spec.md S4;
    ``weave_record``), each written on the way back up the successful assembly: one row per placed entry (in bar order)
    and per placed interior cadence, the spelling of every accepted block as drawn, and every edit a stage made to a
    body note (presence-rest cuts and drops; the demud's lifts, added by ``weaver.weave``). The deployed strettos are
    READ from the entry rows (``strettos``), never kept beside them."""
    surface: list[Placed]
    # Each accepted MARCH chunk in time order: True where it took the plan's copy levels (`weave_march_plan`), False
    # where the parity march sounded (2026-10-03: the share the woven episodes' plan actually reaches).
    marches: tuple[bool, ...] = ()
    entries: tuple[EntryRealisation, ...] = ()
    stamps: tuple[StampRealisation, ...] = ()
    spellings: tuple[BlockSpelling, ...] = ()
    edits: tuple[NoteEdit, ...] = ()
    # One trace line per VARIED entry: what sounded there and what refused its variants
    # (`weave_search_budget.variation_report`; toccata_implement.md S4c item 0).
    variations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        bars: list[int] = [e.bar for e in self.entries]
        assert bars == sorted(set(bars)), (
            f"the entry records must be one per entry, in bar order; got bars {bars}")

    @property
    def strettos(self) -> tuple[DeployedStretto, ...]:
        """Every planned stretto the search DEPLOYED, in bar order: the entry rows whose kind sounded a follower."""
        return tuple(DeployedStretto(bar=e.bar, lead=e.lead, follower=e.follower, delay=e.delay)
                     for e in self.entries if e.follower is not None and e.delay is not None)
