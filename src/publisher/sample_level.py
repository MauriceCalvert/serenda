"""Where a recorded note starts to speak, and how loud it plays from there.

A sample set recorded note by note does not begin its notes where they speak: measured on the
Philharmonia cello, a "0.25 s" forte can sit 25 to 35 dB under its own body for 300 ms while the
bow leans in, so a 100 ms note played off the file's start plays almost nothing and the next
note, off a take that speaks at once, is 20 dB louder -- the operator's *"volumes all over the
place"*. So a generated patch starts each region a fixed PRE-ROLL before its take reaches its
body (``speaks_at``), and levels it by what the ear gets from there: the level over the first
fraction of a second (``played_level``), not over the whole file. The builder that uses them
sizes both and records them (``tools/build_philharmonia_cello_patch.py``,
``publisher.patch_calibration``).
"""
import numpy as np

_FRAME_S: float = 0.02
_SOUNDING_BELOW_PEAK_DB: float = 20.0   # frames this close to the peak are the note sounding
_BODY_BELOW_PEAK_DB: float = 10.0       # ... and one this close to their median has arrived
_SILENCE: float = 1e-12                 # the RMS a silent frame is read at, so its dB is finite


def speaks_at(mono: np.ndarray, rate: int, *, pre_roll_s: float) -> int:
    """The frame a region of *mono* starts at: *pre_roll_s* before the take reaches its body.
    The body is the median level of the frames within ``_SOUNDING_BELOW_PEAK_DB`` of the peak;
    the take has reached it at its first frame within ``_BODY_BELOW_PEAK_DB`` of that."""
    frame: int = int(_FRAME_S * rate)
    levels: np.ndarray = 20.0 * np.log10(np.maximum(np.array(
        [float(np.sqrt(np.mean(mono[i:i + frame] ** 2)))
         for i in range(0, max(len(mono) - frame, 1), frame)]), _SILENCE))
    body: float = float(np.median(levels[levels > levels.max() - _SOUNDING_BELOW_PEAK_DB]))
    arrived: np.ndarray = np.flatnonzero(levels >= body - _BODY_BELOW_PEAK_DB)
    at_body: int = int(arrived[0]) * frame if len(arrived) else 0
    return max(0, at_body - int(pre_roll_s * rate))


def played_level(mono: np.ndarray, rate: int, *, offset: int, window_s: float) -> float:
    """The level, in dB RMS, over *window_s* of *mono* from frame *offset*.

    Plain energy, never A-weighted: the ear's weighting drops 25 dB at the cello's bottom C, so
    matching perceived loudness would lift the C string into something no cello does."""
    window: np.ndarray = mono[offset:offset + int(window_s * rate)]
    assert len(window), f"nothing to play after frame {offset} of {len(mono)}"
    return float(20.0 * np.log10(max(float(np.sqrt(np.mean(window ** 2))), _SILENCE)))
