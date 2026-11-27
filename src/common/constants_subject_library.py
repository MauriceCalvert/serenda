"""The subject library's mined-head vocabulary (facade group).

Re-exported by `common.constants`; import from there, not from this module directly. Split from
`constants_figuration` (at its M008 cap) on 2026-09-29 for the names the voice-faithful heads mine writes and
the library's head source reads (subject_quality_first.md P2/P3).
"""

# WHERE a head's Bach opening STARTS in its bar (the voice-faithful heads mine,
# analysis.device.extract_subject_extent), read in the metre the corpus has in force at its first note:
# `downbeat` -- on the bar line; `beat` -- on a later beat (3/den in a compound metre, else 1/den);
# `half_beat` -- on the beat's first division (its half in a simple metre, its third in a compound one);
# `finer` -- anywhere else. The mine records it on every head row and provenance row; the library draws
# rhythms only from heads that started on a beat (counterpoint.subject_heads_library), because it seats
# every head on the downbeat and a rhythm Bach played from a pickup, seated there, displaces the metre.
HEAD_START_DOWNBEAT, HEAD_START_BEAT, HEAD_START_HALF_BEAT, HEAD_START_FINER = (
    "downbeat", "beat", "half_beat", "finer")
HEAD_STARTS: tuple[str, ...] = (HEAD_START_DOWNBEAT, HEAD_START_BEAT, HEAD_START_HALF_BEAT, HEAD_START_FINER)

SUBJECT_SWEEP_MIN_PITCH_CLASSES: int = 3
SUBJECT_LEAP_RECOVERY_STEPS: int = 3
SUBJECT_SWEEP_NOTE_COUNTS: range = range(4, 11)
