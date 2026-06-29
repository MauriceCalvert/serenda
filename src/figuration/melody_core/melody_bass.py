"""Inherited bass for the melody core (stage 1).

The second voice: a chord tone on each strong beat sounding CONSONANT below the
melody there, parallel-clean and stepwise -- the gait renderer's bass derivation
(``_gait_bass_pos``), reused unchanged (A007). The bass adapts to the soprano
(melody-first, consonant bass).

Stage 1 takes the bass as inherited; stage 3 validates and tunes it against the
new gesture-driven melodies, and is the place to fold in the gait renderer's
seam-aware parallel veto and unify this loop with it (the design's gap G2).
"""

from fractions import Fraction

from figuration._skeleton import key_pos_midi
from figuration.gait_renderer import _gait_bass_pos, _strong_beat_offsets
from figuration.melody_core.melody_fill import RawNote
from figuration.melody_core.melody_skeleton import MelodyFrame


def _mel_sounding(*, mel: list[RawNote], when: Fraction, strict: bool) -> int | None:
    """The melody MIDI sounding at ``when`` (strict: strictly before it) -- the
    last note attacking no later. ``None`` before the first note. The melody is
    attack-ordered, so the scan stops at the first later onset."""
    last: int | None = None
    for r in mel:
        if (r.onset < when) if strict else (r.onset <= when):
            last = r.midi
        else:
            break
    return last


def derive_bass(
    *,
    mel_raw: list[RawNote],
    frame: MelodyFrame,
    bass_low: int,
    bass_high: int,
) -> list[RawNote]:
    """A consonant, parallel-clean chord-tone bass below the melody: one note per
    strong beat, held to the next strong beat (the gait bass, reused per strong
    beat). The melody must cover every bar before this runs."""
    strong: list[Fraction] = _strong_beat_offsets(
        bar_length=frame.bar_length, metre=frame.metre,
    )
    n: int = len(frame.local_keys)
    bass: list[RawNote] = []
    prev_pos: int | None = None
    prev_bass_midi: int | None = None
    for i in range(n):
        pos_midi = key_pos_midi(frame.local_keys[i])
        bar_start: Fraction = (frame.start_bar - 1 + i) * frame.bar_length
        bar_end: Fraction = (frame.start_bar + i) * frame.bar_length
        for j, off in enumerate(strong):
            onset: Fraction = bar_start + off
            end: Fraction = (
                bar_start + strong[j + 1] if j + 1 < len(strong) else bar_end
            )
            mel_now: int | None = _mel_sounding(mel=mel_raw, when=onset, strict=False)
            assert mel_now is not None, (
                f"no melody note sounds at strong beat {onset} -- the fill must "
                f"cover every bar before the bass is derived"
            )
            # Force the bass imperfect at BOTH span seams (render_gait's veto,
            # reused): the span's first vertical (against the first melody note)
            # and its last (against the LAST melody note, which sounds over the
            # held last bass), so neither seam can complete a parallel perfect
            # into the abutting cadence stamp.
            seam_mel: int | None = None
            if i == 0 and j == 0:
                seam_mel = mel_raw[0].midi
            elif i == n - 1 and j == len(strong) - 1:
                seam_mel = mel_raw[-1].midi
            bpos: int = _gait_bass_pos(
                prev_pos=prev_pos, prev_bass_midi=prev_bass_midi,
                prev_mel_midi=_mel_sounding(mel=mel_raw, when=onset, strict=True),
                mel_midi=mel_now, bass_base_pos=frame.bass_base[i],
                inst_low=bass_low, inst_high=bass_high, seam_mel_midi=seam_mel,
                pos_midi=pos_midi,
            )
            bass.append(RawNote(
                onset=onset, duration=end - onset, midi=pos_midi(bpos),
                degree=(bpos % 7) + 1,
            ))
            prev_pos = bpos
            prev_bass_midi = pos_midi(bpos)
    return bass
