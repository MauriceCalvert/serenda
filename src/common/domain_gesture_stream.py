# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The deployed gesture-stream plan (finding #118, P3) -- see common.domain facade.

Kept in its own module (not domain_plan) so each stays under the M008 size cap. Its
FigurationSpec field is a string forward-ref, so domain_plan needs no import of it.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class GestureStreamPlan:
    """The deployed per-bar gesture stream for a gesture_stream piece, drawn in the
    planner (build_sections: the arc-derived DIRECTION + the frozen grammar's
    SUCCESSION) and consumed RNG-FREE by the realiser (A005). Primitive fields only --
    like GaitVariant, common.domain must not import the deploy/grammar modules (which
    import domain). One plan per piece; every array is indexed by absolute 1-based bar
    (index b-1 = bar b of the WHOLE piece), so a span reads its slice by absolute bar.
    The tonal/rhythm verbs are the GENERATOR alphabet (gesture_stream.grammar_verbs);
    the targets are per-bar register centres (concert MIDI) the realiser seats each
    voice's figure near (voice 0 melody above voice 1 bass, L004)."""
    melody_tonal:   tuple[str, ...]   # per-bar tonal verb, melody (voice 0)
    melody_rhythm:  tuple[str, ...]   # per-bar rhythm verb, melody
    bass_tonal:     tuple[str, ...]   # per-bar tonal verb, bass (voice 1)
    bass_rhythm:    tuple[str, ...]   # per-bar rhythm verb, bass
    melody_targets: tuple[int, ...]   # per-bar register centre (concert MIDI), melody
    bass_targets:   tuple[int, ...]   # per-bar register centre (concert MIDI), bass
    # CONVERSATION (P4, turns-taking): per bar, does the BASS carry the figure (and the
    # melody hold)? The running figure TRADES hands; the other voice holds a root, so the
    # two always move obliquely -- a real 2-voice conversation, never a parallel arpeggio.
    bass_leads:     tuple[bool, ...]  # per-bar: True = bass figures, melody holds

    def __post_init__(self) -> None:
        n: int = len(self.melody_tonal)
        assert n >= 1, "GestureStreamPlan needs >= 1 bar"
        lengths: tuple[int, ...] = (
            len(self.melody_rhythm), len(self.bass_tonal), len(self.bass_rhythm),
            len(self.melody_targets), len(self.bass_targets), len(self.bass_leads))
        assert all(length == n for length in lengths), (
            "GestureStreamPlan arrays must all be the piece's bar length; fix the "
            "gesture_stream model's build_sections, not the plan")
