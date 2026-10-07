# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""H2, the plan-fidelity SPELLING check (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, row [27]): the raises the
plan's grid warrants (``HarmonicSlot.raised_natural_pcs``) sound on the final notes.

It lives in ``weave/`` because L017 makes its survival half reuse the engine's own spelling function:

- **The re-run (SURVIVAL).** Each recorded ``BlockSpelling`` holds an accepted block's woven notes as DRAWN, before
  its slots' raises. They are spelled again by ``weave_alteration.sounded`` -- the engine's own call, on the same
  notes and the same grid -- and every recomputed note still sounding on the final surface must sound the
  recomputed pitch, an octave above it only where the record names a LIFT at that (voice, onset). A note the record
  says was deleted (a presence rest's drop, a wind breath's delete) is not owed. Any other difference is a note
  re-spelled after the weave: UNRECORDED.
- **The slot rule (CONTENT).** The survival half proves only that the engine's spelling stands, and that spelling
  may itself leave a slot's raise unsounded: OD-3's cross-voice suppression (RAISE_SUPPRESSED, lawful one note at a
  time) and the melodic minor's natural in descent both write the NATURAL. So, per raising slot, over the final
  notes attacking inside it: a raised natural pc attacked as the natural and NEVER as the raised pc is one breach per
  (slot, pc) -- LEADING_TONE_DROPPED where it is a minor D slot's leading tone (UNLAWFUL, his R23: the weave's
  window gate refuses it, ``weave_leading_tone``), SLOT_RAISE_DROPPED for every other raise (pending R15, the grid
  tier). A slot that also sounds the raised pc passes, however many naturals sound beside it.
"""
from collections.abc import Sequence
from fractions import Fraction

from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.domain import HarmonicSlot, Note
from common.domain_deviation import Deviation
from common.domain_realisation import BodyNote, EditKind
from weave.weave_alteration import sounded
from weave.weave_leading_tone import minor_dominant_natural
from weave.weave_note import Placed

_FACT: str = "H2"
_PCS: int = 12
_OCTAVE: int = 12
# The edits that DELETE a note: a recomputed note they name owes no sound.
_DELETES: frozenset[EditKind] = frozenset({EditKind.SILENCE_DROP, EditKind.BREATH_DELETE})


def _placed(b: BodyNote) -> Placed:
    """A drawn note back in the engine's own form, for its own spelling call (provenance is not read by it)."""
    return Placed(pitch=b.pitch, onset=b.onset, duration=b.duration, voice=b.voice, degree=b.degree, role=b.role,
                  prov="", local_key=b.local_key, ficta=b.ficta, owner=b.owner)


def _bar(onset: Fraction, bar: Fraction) -> int:
    return int(onset // bar) + 1


def _at(onset: Fraction, bar: Fraction) -> str:
    """*onset* as the 1-based bar and the offset into it, e.g. ``b22+1/2``."""
    return f"b{_bar(onset, bar)}+{onset % bar}"


def survival_breaches(inp: FidelityInput) -> list[FidelityBreach | None]:
    """The re-run (module docstring): each recorded block spelled again by the engine against the final notes."""
    final: dict[tuple[int, Fraction], Note] = {(n.voice, n.onset): n for n in inp.notes}
    deleted: set[tuple[int, Fraction]] = {(e.voice, e.onset) for e in inp.edits if e.kind in _DELETES}
    out: list[FidelityBreach | None] = []
    for block in inp.record.spellings:
        for p in sounded(block=[_placed(b) for b in block.pre], grid=inp.plan.harmonic_grid):
            key: tuple[int, Fraction] = (p.voice, p.onset)
            now: Note | None = final.get(key)
            if key in deleted or now is None:
                continue
            owed: int = p.pitch + (_OCTAVE if key in inp.reading.lifts else 0)
            if now.pitch == owed:
                continue
            out.append(classify(fact=_FACT, bar=_bar(p.onset, inp.bar), part=p.voice, member=None, detail=(
                f"v{p.voice} {_at(p.onset, inp.bar)}: sounds {now.pitch}, the engine's spelling of the drawn block gives {owed} "
                f"-- re-spelled after the weave")))
    return out


def _dropped_pcs(slot: HarmonicSlot, attacks: Sequence[Note]) -> list[int]:
    """The slot's raised natural pcs attacked as the natural and never as the raised pc."""
    heard: set[int] = {n.pitch % _PCS for n in attacks}  # lawcheck: L028 midi -> pitch class
    return sorted(pc for pc in slot.raised_natural_pcs if pc in heard and (pc + 1) % _PCS not in heard)  # lawcheck: L028 pitch-class wrap


def slot_breaches(inp: FidelityInput) -> list[FidelityBreach | None]:
    """The slot rule (module docstring): per raising slot, each raised pc that sounds only natural."""
    grid = inp.plan.harmonic_grid
    if grid is None:
        return []
    out: list[FidelityBreach | None] = []
    for slot in grid.slots:
        attacks: list[Note] = [n for n in inp.notes if slot.start <= n.onset < slot.end]
        for pc in _dropped_pcs(slot, attacks):
            naturals: list[str] = [f"v{n.voice} {_at(n.onset, inp.bar)}" for n in attacks if n.pitch % _PCS == pc]  # lawcheck: L028 midi -> pitch class
            member: Deviation = (Deviation.LEADING_TONE_DROPPED if pc == minor_dominant_natural(slot)
                                 else Deviation.SLOT_RAISE_DROPPED)
            out.append(classify(fact=_FACT, bar=_bar(slot.start, inp.bar), part=None, member=member,
                                detail=(f"{slot.local_key} {slot.numeral} slot at {_at(slot.start, inp.bar)} raises pc {pc}: "
                                        f"natural x{len(naturals)} ({', '.join(naturals)}), pc {(pc + 1) % _PCS} never")))  # lawcheck: L028 pitch-class wrap
    return out


def spelling_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """Every H2 breach of *inp*: the re-run's, then the slot rule's (module docstring)."""
    found: list[FidelityBreach | None] = survival_breaches(inp) + slot_breaches(inp)
    return [b for b in found if b is not None]
