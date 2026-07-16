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
from figuration._skeleton import PosMidi, key_pos_midi
from figuration.gait_renderer import _nearest_chord_tone
from figuration.melody_core.melody_fill import (
    RawNote,
    _bar_onsets,
    assert_asymmetric,
)
from figuration.melody_core.melody_skeleton import MelodyFrame
from theory.gestures import GestureSeed


# The melisma's scalar arch is capped this many diatonic steps above the anchor, so a
# decorative burst stays in the singing register instead of leaping away.
_MELISMA_PEAK_CAP: int = 3
# The melody sings on the chord's THIRD, not its root: build_frame seats mel_base on the
# chord ROOT, and the bass also plays the root, so a root-anchored line doubles the bass
# in parallel octaves. Anchoring a diatonic third above (a chord tone of a root triad)
# makes every melody-vs-bass motion a tenth (imperfect, legal) instead. The third is also
# the singer's "sweet" note. The appoggiatura (anchor+1) stays a non-chord-tone sigh.
_ANCHOR_CHORD_STEP: int = 2


def _head_step(head: GestureSeed) -> int:
    """The head's first signed diatonic step (a stepwise +1 fallback for an empty head)."""
    return head.intervals[0] if head.intervals else 1


def _land(*, anchor: int, head: GestureSeed, pos_midi: PosMidi) -> int:
    """A chord tone ONE step in the head's direction from the anchor -- a bounded,
    singing landing. Never the head's full (possibly leaping) reach, which would
    plunge the cantabile line out of its register."""
    step: int = 1 if _head_step(head) >= 0 else -1
    return _nearest_chord_tone(
        base_pos=anchor, target_pos=anchor + step, pos_midi=pos_midi,
    )


def _melisma_positions(*, anchor: int, land: int, n: int) -> list[int]:
    """A bounded scalar arch: the anchor, a stepwise rise-and-fall over the burst
    (capped near the anchor), then the landing chord tone. An arioso melisma is a
    flourish AROUND the singing register, never a descent that camps low."""
    out: list[int] = [anchor]
    inner: int = n - 2
    for k in range(1, inner + 1):
        step: int = min(k, inner + 1 - k, _MELISMA_PEAK_CAP)
        out.append(anchor + max(1, step))
    out.append(land)
    return out


def _class_positions(
    *, cls: str, head: GestureSeed, anchor: int, onsets: list, pos_midi: PosMidi,
) -> list[int]:
    """One bar's diatonic positions for a rhythm class (len == len(onsets))."""
    land: int = _land(anchor=anchor, head=head, pos_midi=pos_midi)
    if cls == "sustain":
        return [anchor, land]
    if cls == "sigh":
        return [anchor + 1, anchor, land]     # appoggiatura -> step-down resolution -> held
    return _melisma_positions(anchor=anchor, land=land, n=len(onsets))


def arioso_fill(
    *, head: GestureSeed, span: FigurationSpec, rhythm: list[list], frame: MelodyFrame,
    plan: AriosoPlan,
) -> list[RawNote]:
    """The span's singing line, emitted as pre-spelling RawNotes (degree = (pos%7)+1,
    the family convention). Deterministic: a pure function of head/frame/rhythm/plan."""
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
            onsets=onsets, pos_midi=pos_midi,
        )
        for onset, dur, p in zip(onsets, durs, positions):
            raw.append(RawNote(
                onset=onset, duration=dur, midi=pos_midi(p), degree=(p % 7) + 1,
            ))
    assert_asymmetric(raw=raw)
    return raw
