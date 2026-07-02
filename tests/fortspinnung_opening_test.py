"""Guard for the production INVENTION solo-and-answer opening (operator ruling
2026-07-02, docs/Tier3_Design/bach_prelude_grammar.md "opening" ruling).

The shipped production default opens with the soprano stating the head ALONE for
``PRODUCTION_SOLO_CHORDS`` chords; the low voice then enters as the voice-led
answer (the carrier-swap dialogue). This guard proves the shipped default
actually renders that opening -- the low voice must enter strictly AFTER the
soprano -- and is falsifiable: the no-solo render (``solo_chords=0``) is the
fixture it must reject (both voices launch together, the pre-ruling defect).

Kept out of ``fortspinnung_reproduction_test.py`` so that module stays under the
M008 statement cap (the port-fidelity guard and the opening guard are separate
concerns).
"""

from fractions import Fraction

from figuration.fortspinnung.audition import (
    production_batch_bytes,
    production_batch_events,
)


def _first_onset(events: list, voice: int) -> Fraction | None:
    """The earliest onset in ``voice`` across the batch (None if it never sounds)."""
    return min((e.onset for e in events if e.voice == voice), default=None)


def check_production_default_opens_with_invention_solo() -> None:
    """The soprano (voice 0) opens ALONE; the low voice (voice 1) enters strictly
    later as the answer. Falsifiable: the no-solo fixture (solo_chords=0) launches
    both voices together at the same onset, so an inert ``solo_chords`` -- or a
    shipped default of 0 -- trips every assertion below."""
    solo = production_batch_events()                # the shipped default (solo_chords=3)
    nosolo = production_batch_events(solo_chords=0)  # the no-solo fixture it must reject
    hi = _first_onset(solo, 0)
    lo_solo = _first_onset(solo, 1)
    lo_nosolo = _first_onset(nosolo, 1)
    assert hi is not None and lo_solo is not None and lo_nosolo is not None, (
        "the production batch must sound in both voices"
    )
    assert lo_nosolo == hi, (
        f"the no-solo fixture must launch both voices together (the immediate-bass "
        f"defect): high@{hi} low@{lo_nosolo}"
    )
    assert lo_solo > hi, (
        f"the production default must open with the soprano ALONE: the low voice "
        f"enters at {lo_solo}, not after the soprano's {hi}"
    )
    assert lo_solo > lo_nosolo, (
        "solo_chords is inert -- the low voice enters at the same offset with or "
        "without the solo opening"
    )
    assert production_batch_bytes() != production_batch_bytes(solo_chords=0), (
        "the solo opening produced byte-identical output to no solo -- the shipped "
        "opening is not actually rendered"
    )
