"""Piece classification -- form-type / idiom / texture (spec T6 tPieceClass). Pure +
deterministic authored heuristics over the Tier-1..T5 feature record.

- texture: imitative (balanced voices carrying the theme) / fortspinnung (a running,
  non-cadencing surface) / homophonic (residual). The theme detector over-segments, so
  imitation is gated on voice-activity BALANCE, not answer-presence alone (T6 corpus study).
- form-type: occasion-prior + structural corroboration -- every precomputed structural
  signal is too weak to stand alone (subject detector promiscuous, binary's medial cadence
  suppressed in T4, grounds unrepresentable), so occasion (an authored clean-time bundle)
  leads and structure adjusts confidence. Deep form scans deferred (finding 0191).
- idiom: the soprano surface-figure profile (tFigureShape) -> arpeggiated / scalar / walking
  / running_figuration / cantabile_melodic, else the low-confidence mixed/low_data tail.
"""
from __future__ import annotations

from dataclasses import dataclass

_FUGUE = frozenset({"fugue", "fughetta", "ricercar", "canzona"})
_IMIT2 = frozenset({"invention", "canon", "duetto"})
_DANCE = frozenset({"gigue", "allemande", "courante", "sarabande", "minuet", "gavotte",
                    "bourree", "passepied", "loure", "rondeau", "entree", "partite",
                    "variation"})
_RITORN = frozenset({"concerto", "allegro"})


@dataclass(frozen=True)
class Features:
    occasion: str | None
    n_voices: int
    bal_act: float          # voice-activity balance (min/max note count across voices)
    bal_v: int              # voices holding >= 15% of the thematic entries
    ans_v: int              # voices carrying an imitative answer
    dur_dom: float          # busiest voice's dominant note-value fraction (running surface)
    ndens: float            # note density
    icad: int               # interior cadences
    home_return: bool       # conclusion key letter == exordium key letter
    entries_all: bool       # subject stated in every voice
    has_answer: bool
    arp: float              # soprano figure-shape shares
    scale: float
    walk: float
    leap: float
    n_fig: int              # soprano figure-window count


def classify_texture(f: Features) -> tuple[str, float]:
    if f.bal_act >= 0.60 and f.bal_v >= 2 and f.ans_v >= 1:
        return "imitative", round(min(0.95, 0.55 + (f.bal_act - 0.55)), 3)
    if f.icad == 0 and f.dur_dom >= 0.55 and f.ndens >= 18:
        return "fortspinnung", round(min(0.90, 0.55 + 0.2 * (f.dur_dom >= 0.60)), 3)
    return "homophonic", 0.70 if f.icad >= 1 else 0.50


def classify_form(f: Features) -> tuple[str, float]:
    if f.occasion in _FUGUE:
        return "fugue", 0.9
    if f.occasion in _IMIT2 and f.entries_all:
        return "fugue", 0.75
    if f.occasion in _DANCE:
        return "binary", 0.85 if f.home_return else 0.70
    if f.occasion in _RITORN:
        return "ritornello", 0.55
    if f.entries_all and f.has_answer and f.ans_v >= 2:
        return "fugue", 0.5                          # structural-only: verify tail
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
