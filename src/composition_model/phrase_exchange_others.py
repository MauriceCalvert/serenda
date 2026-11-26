"""The OTHER upper parts through one window (`docs/Tier3_Design/intrada/_readme.md` S6.3): at each attack the row's
mode gives them -- the window line for `hold` (tied on while their pitch stays a chord tone), the window line and
every chord tone the carrier strikes for `follow`, none for `rest` -- chosen jointly against what already sounds."""
from __future__ import annotations

from fractions import Fraction

from composition_model.phrase_exchange_grid import Window
from composition_model.phrase_exchange_records import ROLES
from composition_model.phrase_exchange_score import Note, Score
from composition_model.phrase_exchange_voicing import Voice, voice_others

_BEFORE = Fraction(1, 64)           # how far before an attack the parts' previous sounding pitches are read
_OCTAVE = 12


def _times(w: Window, notes: list[Note]) -> list[Fraction]:
    if w.row.others == "hold":
        return [w.start]
    return [w.start, *(o for o, _, p in notes if o > w.start and p % _OCTAVE in w.slot.chord_pcs)]  # lawcheck: L028 pitch-class fold


def write_others(score: Score, w: Window, notes: list[Note]) -> None:
    taken = {score.roles[r] for r in (w.row.carrier, w.row.third) if r}
    parts = [score.roles[r] for r in ROLES[:-1] if r in score.roles and score.roles[r] not in taken]
    for part in set(parts) & score.pitch_sets.keys():
        score.silence(part)
    parts = [part for part in parts if part not in score.pitch_sets]
    if w.row.others == "rest":
        for part in parts:
            score.silence(part)
        return
    ranks = {score.roles[r]: i for i, r in enumerate(ROLES) if r in score.roles}
    struck_at_start = any(o == w.start for o, _, _ in notes)
    times = _times(w, notes)
    for t, end in zip(times, [*times[1:], w.end], strict=True):
        fixed = {p: x for p in (*taken, score.roles["foundation"]) if (x := score.sounding(p, t)) is not None}
        prev = {p: score.sounding(p, t - _BEFORE) for p in ranks}
        holding = t == w.start and (w.row.others == "hold" or not struck_at_start)
        voices = [Voice(part=p, rank=ranks[p], low=score.band(p)[0], high=score.band(p)[1],
                        prev=score.last(p), hold=holding and bool(score.open.get(p)), home=score.centre(p))
                  for p in parts]
        bass = fixed.get(score.roles["foundation"], min(fixed.values(), default=0))
        chosen = voice_others(voices=voices, fixed=fixed, ranks=ranks, prev=prev, slot=w.slot, bass=bass,
                              centres={p: score.centre(p) for p in parts})
        for part, pitch in chosen.items():
            if not (holding and score.extend(part, at=t, length=end - t, pitch=pitch)):
                score.add(part, (t, end - t, pitch))
