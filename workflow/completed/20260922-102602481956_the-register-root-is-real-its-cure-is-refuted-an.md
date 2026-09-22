## 2026-09-22 (10:26) — The register root is real, its CURE is refuted, and the decision is a different one

Took the register-authority root the handoff said was owed under #0414, #0417, #0435 and #0515.
Read the source with five independent readers -- one per unit kind (entry, close, episode, the
register script) and one through the approved design and spec in full. No code changed; what
changed is that four findings are no longer waiting on a premise that does not hold.

CONFIRMED, and it is the half that matters. The correction is quantised to a whole octave. The
close computes a genuinely CONTINUOUS compromise between its two voices and then throws the
remainder away at round(ideal / 12) * 12 (cadence_gesture_render.py:76-77) -- it never attempts
the small correction, it cannot express one. Same arithmetic in the entry anchor (octaves 1..7),
the episode downstream 7-pitch-level shifts, and the script chord-root seats.

REFUTED, all four, each by a reader that went looking to confirm it:

1. "a unit never sees the note the voice just left" -- WRONG on the path that realises most
episode reps. render_certified_arpeggio._voice_near hands the arpeggio exactly that note at every
joint and _register_frame interpolates the whole episode between arrival and departure. It still
lands an octave off, because arpeggiate._carrier_pls bounds the seed to [-3,+3] with a reach
filter of 4, so FOR 5 OF 7 SEED VALUES THE CANDIDATE LIST HAS LENGTH ONE. It looks; the correction
is unavailable. A fix aimed at "make it read the departing note" would change nothing.

2. "dropped into whatever octave it was written in" -- wrong everywhere checked. The retrieved
close DISCARDS its source octave by design (delta_pc is pitch-class only), the template close has
no notated octave at all, an entry pitch-level set fixes CONTOUR only with the anchor chosen fresh
from the arc, and the register script discards EntrySpec.octaves and re-derives. Nothing is
transcribed and then quantised: each unit CHOOSES from its own reference, and the references
disagree. The script is a THIRD opinion agreeing with neither planner.

3. "every row reports 12" -- measured seams are -23..+25. And the ROW COUNT IS AN INSTRUMENT
ARTEFACT: sequence_walk p99 = 10 is the only one of five mined bounds below 12, so an octave jump
is a violation at an entry-to-episode seam and INVISIBLE at every other kind; an episode with
exchange_at emits mid-episode so its opening seam falls to continuation (13) and a full octave
passes silently. Nobody has measured how much the ledger never reports.

4. "nothing carries the departing pitch" -- driver_spans.planned_stamp_pitches (#0518) does, and
it is proven. Its reach is one span kind: the EPISODE as receiver. At the close the dependency
runs the OTHER way -- the close is the fixed point and the episode is authored toward it.

THE CURE IS BLOCKED BY HIS OWN RULING, which is the finding here. The figure/subject/upper line is
contractually outside the register authority: specs S13.7 (2026-08-27) and S13.14 (2026-08-28)
keep the trajectory voices ear-tuned, report_only, never replaced, and the DP computes a figure
thread and DISCARDS it. So "until the octave of each entry is chosen from the departing note"
describes work already excluded for that voice. The design has also stated this exact root cause
since 2026-08-27 (S2 table: episodes/entries/cadences, repairs only) and has three registered
rejected routes for closing a sub-octave gap with the octave lattice (#0520, #0514, S13.11). Its
own sub-octave fix, S4.3 bass-function line, is S6, unbuilt, and is a LOW-voice mechanism -- there
is no upper-voice counterpart in either document.

SO THE DECISION IS NOT "do the register-authority session". That session central move is
forbidden. It is: does the upper line come under a sub-octave register authority, reversing S13.7
and S13.14, and what would its mechanism be? If it stays outside, the four findings are each
bounded to a 12-semitone lever and three have already been ear-refused pulling it -- which makes
them wontfix on their current framing rather than open work.

METHOD NOTE. This is the fourth time this queue has paid for a diagnosis measured from one symptom
and never checked against the population. The blind read was RIGHT that the four are one defect
and right that tidying individual leaps will not fix it; it was wrong about why, and the wrongness
pointed at a cure that cannot be built. Reading the source before building cost one pass and saved
a session that would have been ear-refused a fourth time.

Fixed in passing: the spec status header claimed S3-S8 were re-scoped with no build outcome
recorded, while S4.4 of the same file records S3 DONE (#0518).
