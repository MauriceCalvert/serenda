# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Functional-harmony grid dataclasses (see common.domain facade)."""

from dataclasses import dataclass
from fractions import Fraction

@dataclass(frozen=True)
class HarmonicSlot:
    """One cell of the HarmonicGrid (v1_2_plan Phase H item 1).

    Chord content is chromatic pitch classes, not degrees, so consumers
    in any degree frame (episode from_key, cadence local_key) read the
    same harmony. raised_natural_pcs lists NATURAL scale pcs of
    local_key that sound one semitone higher in this slot (the OD-1/B2
    chromatic warrant: leading tones under dominant function, including
    tonicised degrees of secondary dominants)."""
    start:              Fraction        # absolute onset, whole-note units
    end:                Fraction        # exclusive
    local_key:          str             # journey key active in the slot
    function:           str             # "T" | "PD" | "D"
    numeral:            str             # Roman numeral in local_key; "V/V" = secondary dominant
    root_pc:            int             # chromatic pitch class of the chord root
    chord_pcs:          frozenset[int]  # chromatic pitch classes of the slot chord
    raised_natural_pcs: frozenset[int]  # natural pcs sounding raised (+1 semitone)
    is_dominant_prep:   bool            # pre-cadential dominant prolongation
    # Natural pcs of local_key sounding one semitone LOWER in this slot -- the mirror of
    # raised_natural_pcs, and the channel modal mixture arrives through
    # (planner_authority.md S10.3). A separate field rather than one signed map, because the
    # two are NOT symmetric downstream: a raise is suppressed on a stepwise descent ("a
    # falling leading tone is no leading tone") and a LOWERING never is -- lowered-7 and
    # lowered-6 are descending gestures by nature, so inheriting that exception would delete
    # the commonest chromatic content Bach has.
    #
    # Defaults EMPTY, so every slot built before the flat side has a producer is unchanged.
    # An empty set is an ordinary slot and there is no "absent" state to tell apart --
    # unlike FigurationSpec.relief_bars, where None IS a fault, because there a schedule
    # must have been drawn and here nothing need have been altered.
    lowered_natural_pcs: frozenset[int] = frozenset()

    def __post_init__(self) -> None:
        both: frozenset[int] = self.raised_natural_pcs & self.lowered_natural_pcs
        assert not both, (
            f"slot at {self.start} names pc(s) {sorted(both)} as BOTH raised and lowered in "
            f"{self.local_key!r} -- one natural pc cannot sound two ways at once in one slot. "
            f"The caller declared an alteration twice; fix the planner that built it."
        )

@dataclass(frozen=True)
class HarmonicGrid:
    """Contiguous functional-harmony slots covering the whole piece."""
    slots: tuple[HarmonicSlot, ...]     # ascending, contiguous, cover [0, piece_end)


@dataclass(frozen=True)
class RootPin:
    """One slot's planned ROOT-STATEMENT commitment (docs/Tier3_Design/root_pin.md).

    A slot's ``root_pc`` is a pitch CLASS alone -- the plan never committed to a pitch
    at an onset, so the realizer was free to state the root or not, and ``chord_not_stated``
    is the tax on that freedom. The RootPin closes the seam: it names the VOICE that must
    sound the root, the ONSET it anchors on, and the ROOT pitch-class it sounds. The planner
    emits one per slot and proves it placeable; the realizer honours it; ``check_chord_stated``
    asserts it held.

    Corpus warrant: over 504 strict-2-voice movements / 23,470 harmony windows Bach omits
    the root 0.00% (the third 17.6%), so "always state the root" is fact, not preference. The
    default carrier is the register-LOW voice, which is bare-octave-safe -- a bass root never
    doubles an upper chord tone at the octave."""
    voice:   int        # the seated voice index that states the root (VoiceLayout.bass by default)
    onset:   Fraction   # absolute whole-note units; the anchor within the slot's window
    root_pc: int        # the chromatic pitch class the voice must sound at onset

    def __post_init__(self) -> None:
        assert 0 <= self.root_pc < 12, (
            f"a RootPin's root_pc is a chromatic pitch class in [0, 12), got {self.root_pc} -- "
            f"the caller passed a MIDI note or a degree where a pitch class was wanted"
        )
        assert self.voice >= 0, (
            f"a RootPin names a seated voice index (>= 0), got {self.voice}"
        )
        assert self.onset >= 0, (
            f"a RootPin's onset is an absolute position in whole-note units (>= 0), got "
            f"{self.onset}"
        )
