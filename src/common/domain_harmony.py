# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""Functional-harmony grid dataclasses (see common.domain facade)."""

from dataclasses import dataclass, field
from fractions import Fraction

from common.ticks import time_ticks

from common.constants import ROOT_PIN_WINDOW_RULES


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
    # Natural pcs of local_key sounding RAISED (+1 semitone). The only alteration channel:
    # internal spelling is sharp-only, so a non-diatonic chord pc is a raised natural and
    # never a lowered one (operator ruling 2026-09-14, #0360). The flat reading of the same
    # pitch class is an ENGRAVING decision, taken downstream against context -- it is not a
    # fact about the slot, and the `lowered_natural_pcs` mirror that used to assert it here
    # is gone, with the checker licence and the spelling pass it fed.
    raised_natural_pcs: frozenset[int]
    is_dominant_prep:   bool            # pre-cadential dominant prolongation
    # The SEAM_GRADES member a W3 seam stamp wrote on this slot (fingerprints_w3_seams.md S3.2),
    # or "" for every slot no seam grade touched. Read by the annotation's seam mark and the L2h
    # trace, so the grade a seam SOUNDS is stated on the grid it sounds from.
    seam_grade:         str = ""


@dataclass(frozen=True)
class HarmonicGrid:
    """Contiguous functional-harmony slots covering the whole piece."""
    slots: tuple[HarmonicSlot, ...]     # ascending, contiguous, cover [0, piece_end)
    # Each slot's start, in order (derived, never passed), and the same starts and ends as raw ticks: the index
    # ``theory.grid_harmony.slot_at`` and the walk's ``Frame.slot`` bisect on ints, in C.
    starts: tuple[Fraction, ...] = field(init=False, repr=False, compare=False)
    start_ticks: tuple[int, ...] = field(init=False, repr=False, compare=False)
    end_ticks: tuple[int, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        for a, b in zip(self.slots, self.slots[1:]):
            assert a.start < a.end <= b.start, (
                f"harmonic grid slots must ascend without overlap: [{a.start}, {a.end}) then [{b.start}, {b.end}) "
                f"-- the grid builder emitted them out of order")
        object.__setattr__(self, "starts", tuple(s.start for s in self.slots))
        object.__setattr__(self, "start_ticks", tuple(time_ticks(s.start) for s in self.slots))
        object.__setattr__(self, "end_ticks", tuple(time_ticks(s.end) for s in self.slots))


@dataclass(frozen=True)
class RootPin:
    """One slot's planned ROOT-STATEMENT commitment (docs/Tier3_Design/root_pin.md).

    A slot's ``root_pc`` is a pitch CLASS alone -- the plan never committed to a pitch
    at an onset, so the realizer was free to state the root or not, and ``chord_not_stated``
    is the tax on that freedom. The RootPin closes the seam: it names the VOICE that must
    sound the root, the ONSET it anchors on, and the ROOT pitch-class it sounds. The design:
    the planner emits one per slot and proves it placeable, and the realizer honours it. As
    built (corrected 2026-09-21, #0381 WIRED): the spun families no longer re-derive anything --
    the planner stamps a per-span ``RootPinRule`` and ``realizer.spun_request.window_root_pin``
    resolves it into the window's pin, which is the pin the four second voices read. The
    EVERY-SLOT policy (``plan_root_pins``) never gained a production caller and was deleted at
    the parts core's K6 (nvoice_parts.md S10.6 item 65): it pinned onsets the families do not,
    so adopting it would MOVE notes and is a separate decision. And
    ``check_chord_stated`` reports a WARNING -- its Stage-5 flip to a throw was abandoned
    (root_pin.md, operator ruling 2026-08-26).

    Corpus warrant: over 504 strict-2-voice movements / 23,470 harmony windows Bach omits
    the root 0.00% (the third 17.6%), so "always state the root" is fact, not preference. The
    carrier is the formation's FOUNDATION (the parts core's K6, nvoice_parts.md S38; the
    register-low part at every formation, the loader keeping the foundation last), which is
    bare-octave-safe -- a bass root never doubles an upper chord tone at the octave."""
    voice:   int        # the part that states the root (the formation's foundation)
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


@dataclass(frozen=True)
class RootPinRule:
    """One spun span's PLANNED root-statement rule -- the per-family onset rule as planner DATA
    (#0381, operator ruling 2026-09-21; docs/Tier3_Design/root_pin.md).

    "Which voice states each chord's root, and on which onset" is ONE decision, and it had FIVE
    homes: four inline spellings in the executor (``spun_support``, ``spun_suspension`` and
    the since-deleted ``spun_leapbass`` as ``state_root=(fig_is_upper and j == 0)``, ``spun_peer`` as
    ``is_downbeat and fig_is_upper``) and a dead fifth in the planner. This object is the one home
    (L017). The planner stamps it on every spun span (``planner.root_pin.stamp_root_pins``) and
    fill 2 turns it into the window's concrete ``RootPin`` (``realizer.spun_window.window_chord``); the families
    read that pin and
    re-derive nothing. A009 forces this direction -- the executor may not import the planner -- so
    the rule travels as plain domain data on the ``FigurationSpec``, exactly like ``peer_grammar``.

    ``voice`` is the part that owes the root: the formation's FOUNDATION (``Formation.foundation()``,
    the parts core's K6, S38; the bare-octave-safe carrier, see ``RootPin``). A span's second voice
    owes the root exactly when it IS that part,
    which is what the ``fig_is_upper`` proxy used to spell. ``windows`` says WHICH of the span's
    chord windows are pinned (``ROOT_PIN_WINDOW_*``); inside a pinned window the anchor is the
    family's OWN first onset -- the window's first strike for the held families, its first beat for
    the leaping bass, its first drawn peer onset for the moving peer."""
    voice:   int   # the part that states the root (the formation's foundation)
    windows: str   # ROOT_PIN_WINDOW_*: which of the span's chord windows carry the pin

    def __post_init__(self) -> None:
        assert self.voice >= 0, (
            f"a RootPinRule names a seated voice index (>= 0), got {self.voice} -- the caller "
            f"passed something that is not a voice (a pitch class? a bar?)"
        )
        assert self.windows in ROOT_PIN_WINDOW_RULES, (
            f"a RootPinRule's windows must be one of {sorted(ROOT_PIN_WINDOW_RULES)}, got "
            f"{self.windows!r}; add the new rule to ROOT_PIN_WINDOW_RULES and teach the span "
            f"renderer (realizer.spun_request.window_root_pin) to resolve it, never widen here"
        )
