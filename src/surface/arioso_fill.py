"""Cantabile pitch fill for the arioso idiom (arioso_prelude.md S4.2).

Replaces the gait/melody-core fill. Each bar anchors on its chord-root position
(frame.mel_base[i], the register-contour-seated root) and realises its planner-drawn
rhythm class:

- SUSTAIN -- a sung chord-tone pair (the anchor, then a chord tone a head-step away).
- MELISMA -- the head sprayed as passing motion (the melody core's _head_positions:
  strong onsets and skips snap to chord tones, weak 16th onsets keep passing tones).
- SIGH    -- a strong-beat APPOGGIATURA: a step ABOVE the chord-root anchor (a
  non-chord-tone over a triad) resolving DOWN by step to the anchor (R015), then a
  held chord tone. The dissonance sounds against the bar's chord (the accompaniment
  strikes it) -- the standard WTC arioso ache.

Every pitch is explicit-octave via key_pos_midi (L025, no proximity). The whole span
is asserted asymmetric (D006) -- a slow line is more prone to accidental mirror
symmetry, so the reused assert_asymmetric earns its keep here.
"""

from common.domain import AriosoPlan, FigurationSpec
from register.skeleton import PosMidi, key_pos_midi
from gait.gait_renderer import _nearest_chord_tone
from surface.melody_fill import (
    RawNote,
    _bar_onsets,
    _head_positions,
    assert_asymmetric,
)
from register.melody_skeleton import MelodyFrame
from theory.gestures import GestureSeed


# The melody sings on the chord's THIRD, not its root: build_frame seats mel_base on the
# chord ROOT, and the bass also plays the root, so a root-anchored line doubles the bass
# in parallel octaves. Anchoring a diatonic third above (a chord tone of a root triad)
# makes every melody-vs-bass motion a tenth (imperfect, legal) instead. The third is also
# the singer's "sweet" note. The appoggiatura (anchor+1) stays a non-chord-tone sigh.
_ANCHOR_CHORD_STEP: int = 2


def _head_step(head: GestureSeed) -> int:
    """The head's first signed diatonic step. `arioso_fill` asserts the head is non-empty, so there
    is no empty case to cover -- the stepwise +1 that used to stand here was a default head in
    miniature, and a default head is a fallback (#0372)."""
    return head.intervals[0]


def _land(*, anchor: int, head: GestureSeed, pos_midi: PosMidi) -> int:
    """A chord tone a diatonic THIRD in the head's direction from the anchor -- a
    real, singing melodic move. The anchor is itself a chord tone, so a third reaches
    the ADJACENT chord tone (never the anchor again): a one-step reach could snap back
    to the anchor and leave the phrase static / directionless, which D006 rightly
    forbids and which aborted some short arioso spans. A third stays bounded (still in
    the singing register), so the cantabile line moves without leaping away."""
    step: int = 2 if _head_step(head) >= 0 else -2
    return _nearest_chord_tone(
        base_pos=anchor, target_pos=anchor + step, pos_midi=pos_midi,
    )


def _class_positions(
    *, cls: str, head: GestureSeed, anchor: int, base_pos: int, onsets: list,
    metre: tuple[int, int], pos_midi: PosMidi,
) -> list[int]:
    """One bar's diatonic positions for a rhythm class (len == len(onsets)).

    MELISMA sprays the per-seed HEAD as passing motion (_head_positions, the melody
    core's head deployment) -- so the sung burst traces the subject-generator head
    (asymmetric by construction, drawn per seed), NOT a generic scalar arch. This is
    what makes the arioso line MOVE and vary with the seed (seed_must_vary_everything):
    the head is the per-piece melodic identity, and it aligns this fill with its own
    docstring's stated intent."""
    land: int = _land(anchor=anchor, head=head, pos_midi=pos_midi)
    if cls == "sustain":
        return [anchor, land]
    if cls == "sigh":
        return [anchor + 1, anchor, land]     # appoggiatura -> step-down resolution -> held
    return _head_positions(
        head=head, anchor_pos=anchor, onsets=onsets, metre=metre,
        base_pos=base_pos, pos_midi=pos_midi,
    )


def arioso_fill(
    *, head: GestureSeed, span: FigurationSpec, rhythm: list[list], frame: MelodyFrame,
    plan: AriosoPlan,
) -> list[RawNote]:
    """The span's singing line, emitted as pre-spelling RawNotes (degree = (pos%7)+1,
    the family convention). Deterministic: a pure function of head/frame/rhythm/plan."""
    assert head.intervals, (
        f"arioso_fill sprays the head's signed intervals; head {head.name!r} carries none. A "
        f"head-derived line needs a real head from the subject generator (D020), never a stepwise "
        f"default (#0372)"
    )
    raw: list[RawNote] = []
    for i in range(span.bars):
        abs_bar: int = span.start_bar - 1 + i
        cls: str = plan.bar_class[abs_bar]
        pos_midi: PosMidi = key_pos_midi(frame.local_keys[i])
        bar_start = (span.start_bar - 1 + i) * frame.bar_length
        durs: list = rhythm[i]
        onsets: list = _bar_onsets(bar_start=bar_start, durs=durs)
        positions: list[int] = _class_positions(
            cls=cls, head=head, anchor=frame.mel_base[i] + _ANCHOR_CHORD_STEP,
            base_pos=frame.mel_base[i], onsets=onsets, metre=frame.metre,
            pos_midi=pos_midi,
        )
        assert len(positions) == len(onsets), (
            f"arioso bar {span.start_bar + i}: the {cls!r} class yields {len(positions)} pitches for "
            f"{len(onsets)} rhythm onsets, so the zip below would silently drop the rest of the bar "
            f"(L030). This deployment fits the ARIOSO rhythm classes only -- sustain is 2 onsets, sigh "
            f"3, melisma onset-matched; a rhythm whose cells differ needs its own deployment primitive "
            f"(surface_algebra.md S4.3, #0372)"
        )
        for onset, dur, p in zip(onsets, durs, positions):
            raw.append(RawNote(
                onset=onset, duration=dur, midi=pos_midi(p), degree=(p % 7) + 1,
            ))
    assert_asymmetric(raw=raw)
    return raw
