"""Movement classification -- form-type / idiom / texture (Tier 2, T6 `tMovementClass`).

Ported from the retired `analysis/interpret/piececlass.py`. Pure + deterministic authored
heuristics over the Tier-1..T5 feature record. Three changes, all forced:

  * `n_voices`/`bal_v`/`ans_v` count STREAMS, not voices (SPEC section 4a). The heuristics never used
    the voice for anything but counting and grouping, so the substitution is faithful -- but a
    stream may carry two lines, so a keyboard movement counts 2 where a voice reading would have
    counted 3 or 4. The thresholds below are BALANCE ratios and per-stream shares rather than
    absolute counts, which is why they survive the change; `entries_all` is the one that does not
    and is documented at its use.
  * the occasion sets are matched against `interpret_occasion`'s single vocabulary, and
    `allegro` is gone from the ritornello set -- a tempo is not a form (operator ruling
    2026-07-30).
  * the idiom reads the LOWEST-numbered stream's figure profile rather than voice 'S'/'A': there
    is no S/A label any more, and the melody-bearing line of a 2-stream keyboard texture is the
    upper one, which `interpret_class_features` picks by mean pitch.
"""
from __future__ import annotations

from dataclasses import dataclass

_FUGUE = frozenset({"fugue", "fughetta", "ricercar", "canzona"})
# `duet`, not `duetto`. The retired spelling table normalised `duet` -> `duetto` while
# `tMovement.genre` stored `duet` on 7 movements and `duetto` on none, so this member could
# only ever fire on the Tier-2 side of a disagreement. `genre_vocabulary.yaml` makes `duet`
# canonical -- it is what the corpus actually holds -- and `duetto` its alternate spelling,
# which MOVES the value this set must match. Same shape as #0223 below, caught at the move.
_IMIT2 = frozenset({"invention", "canon", "duet"})
# `minuet` is NOT listed: `genre_vocabulary.yaml` normalises it to `menuet`, so a member
# spelled `minuet` could never fire. It WAS listed until 2026-07-31, and carrying it is exactly
# what kept #0223 invisible -- Tier 2 matched both spellings, so nothing downstream broke while
# `occasion` quietly held two names for one dance. A set member that cannot fire is not
# harmless; it is what hides the defect it compensates for.
_DANCE = frozenset({"gigue", "allemande", "courante", "sarabande", "menuet",
                    "gavotte", "bourree", "passepied", "loure", "rondeau", "entree",
                    "polonaise", "partite", "variation", "air"})
_GROUND = frozenset({"ciacona", "passacaglia"})
_RITORN = frozenset({"concerto"})
# A ritornello RETURNS: two statements are a piece with a repeat, three are a refrain. Below this
# the head simply recurs, which every imitative movement does.
MIN_RETURNS = 3
# What the tail branches may claim. Above `through_composed`'s 0.5 so a fired scan wins, below
# `_VERIFY_TAIL` (0.6) so every one of them still lands in the tail for a human read.
_TAIL_CONF = 0.55


@dataclass(frozen=True)
class Features:
    occasion: str | None
    n_streams: int
    bal_act: float          # stream-activity balance (min/max note count across streams)
    bal_v: int              # streams holding >= 15% of the thematic entries
    ans_v: int              # streams carrying an imitative answer
    dur_dom: float          # busiest stream's dominant note-value fraction (running surface)
    ndens: float            # note density
    icad: int               # interior cadences
    home_return: bool       # conclusion key letter == exordium key letter
    entries_all: bool       # subject stated in every stream
    has_answer: bool
    arp: float              # melody-stream figure-shape shares
    scale: float
    walk: float
    leap: float
    n_fig: int              # melody-stream figure-window count
    # ---- the three structural scans that reach the ambiguous tail (finding 0191). Each is
    # WITHHELD-AS-FALSE where it cannot be measured, so they are read only after every occasion
    # branch has declined -- never as evidence against a form.
    ostinato: bool          # the lowest line repeats verbatim on a 3..8 bar period, >= 3 laps
    bipartite: bool         # a medial bass arrest at the halfway point with the head across it
    returns: int            # tTheme `ritornello` rows: head restatements at a structural seam


def classify_texture(f: Features) -> tuple[str, float]:
    if f.bal_act >= 0.60 and f.bal_v >= 2 and f.ans_v >= 1:
        return "imitative", round(min(0.95, 0.55 + (f.bal_act - 0.55)), 3)
    if f.icad == 0 and f.dur_dom >= 0.55 and f.ndens >= 18:
        return "fortspinnung", round(min(0.90, 0.55 + 0.2 * (f.dur_dom >= 0.60)), 3)
    return "homophonic", 0.70 if f.icad >= 1 else 0.50


def classify_form(f: Features) -> tuple[str, float]:
    """Occasion-prior plus structural corroboration.

    Every precomputed structural signal is too weak to stand alone (the subject detector is
    promiscuous, binary's medial cadence is suppressed in T4, grounds are unrepresentable), so
    the occasion leads and structure adjusts confidence. With no occasion the movement falls to
    the structural-only branch at 0.5 -- which is the honest answer for the 403 movements that
    carry no title and no catalogue genre, not a silent 'through_composed'.

    `entries_all` is read only ALONGSIDE an occasion or an answer, never alone: over streams
    rather than voices it is easier to satisfy (a 2-stream keyboard movement needs 2 entries,
    not 4), so leaning on it by itself would over-call fugue on the keyboard corpus.
    """
    if f.occasion in _FUGUE:
        return "fugue", 0.9
    if f.occasion in _IMIT2 and f.entries_all:
        return "fugue", 0.75
    if f.occasion in _DANCE:
        return "binary", 0.85 if f.home_return else 0.70
    if f.occasion in _GROUND:
        return "ground", 0.9 if f.ostinato else 0.8
    if f.occasion in _RITORN:
        return "ritornello", 0.75 if f.returns >= MIN_RETURNS else 0.55
    if f.entries_all and f.has_answer and f.ans_v >= 2:
        return "fugue", 0.5                          # structural-only: verify tail
    # THE AMBIGUOUS TAIL (finding 0191): no occasion named a form, so structure is all there is.
    # Ordered by how specific the evidence is -- a verbatim repeating bass is a near-certain
    # ground, three seam returns are a strong ritornello, and a medial seam is the weakest of the
    # three because any two-part shape shows one. All at 0.55: enough to beat `through_composed`,
    # not enough to escape the verify tail.
    if f.ostinato:
        return "ground", _TAIL_CONF
    if f.returns >= MIN_RETURNS:
        return "ritornello", _TAIL_CONF
    if f.bipartite:
        return "binary", _TAIL_CONF
    return "through_composed", 0.5


def classify_idiom(arp: float, scale: float, walk: float, leap: float, dur_dom: float,
                   n: int) -> tuple[str, float]:
    if n < 12:
        return "low_data", 0.2
    if arp >= 0.45 and arp >= scale and arp >= walk:
        return "arpeggiated", round(arp, 3)
    if scale >= 0.40 and scale >= arp and scale >= walk:
        return "scalar", round(scale, 3)
    if walk >= 0.40 and walk >= arp and walk >= scale:
        return "walking", round(walk, 3)
    if dur_dom >= 0.75 and (arp + scale + walk) >= 0.45:
        return "running_figuration", round(dur_dom, 3)
    if leap >= 0.45:
        return "cantabile_melodic", round(leap, 3)
    return "mixed", round(max(arp, scale, walk, leap), 3)


FORM_VOCABULARY = frozenset({"fugue", "binary", "ritornello", "through_composed", "ground"})
TEXTURE_VOCABULARY = frozenset({"imitative", "homophonic", "fortspinnung"})
IDIOM_VOCABULARY = frozenset({"arpeggiated", "scalar", "walking", "running_figuration",
                              "cantabile_melodic", "mixed", "low_data"})
