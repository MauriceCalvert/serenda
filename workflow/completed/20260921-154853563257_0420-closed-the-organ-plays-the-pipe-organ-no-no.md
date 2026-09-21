## 2026-09-21 (15:48) — 0420 closed: the organ plays the Pipe Organ, no note changed, and the silent keys are gone

EAR-APPROVED. Operator on invention_C_1000 through the new patch: "lovely". Delivered at
d:\downloads\serenda\f0420_organ_pipe\.

THE DEFECT. The organ's compass runs to key 96; the Renaissance Organ patch has no samples above
89. Every note written up there was sent to Sforzando and sounded NOTHING -- no error, no warning,
a hole in the render. Measured over a 20-piece sweep: 227 notes of 11,443 silent, in 20 of 20
pieces. The organ has no planning headroom (tessitura_high == range high), so lines are planned
into the silent keys as freely as anywhere.

THE FIX, and it is the one that moves no music. src/publisher/fx_sources/organ.rpp now loads
Pipe Organ - Quiet.sfz, which sounds 36-97: ZERO silent keys in the compass. Not one note changes
anywhere. That is why it beat the alternative this finding was first ruled toward -- narrowing the
compass moves 13-21 bars in every organ piece and reverses the 2026-08-24 widening. The 2026-09-16
"narrow the compass" ruling is superseded by his 2026-09-21 ruling, taken after the measurement.

Re-certified over the full compass: A4 414.95 / 414.81 against 415, fits 0.01-0.15 cents -- now
INCLUDING keys 85-96, which previously had no samples to certify at all.

I WAS WRONG ABOUT THE PROCEDURE, and the operator corrected me: "the tooling to zap rpp files
already exists". I had read src/publisher/_readme.md section 4 -- "the permanent human step" -- and
declared the swap unbuildable without REAPER. That sentence is about BUILDING an fx_source, not
REPOINTING one. publisher.rpp_sforzando.repoint_file decodes the base64 Sforzando state chunk,
rewrites the <Slot name="...sfz"> path, rebuilds the state and its declared header length, and
re-verifies by decoding what it wrote. apply_remaps is PREFIX-ANCHORED, so passing the full old
path as the prefix replaces the entire patch -- no new code and no GUI. The lesson is narrow and
worth keeping: a readme sentence about one operation is not a statement about a neighbouring one,
and the tool index is worth a grep before declaring a hard stop.

GATES: 97 targeted tests (sfz / temperament / certificate / rpp), lawcheck exit 0, validate 489.
Pipeline run and read: invention C/1000 organ, 37 bars, 592 notes, 0 errors, 4 warnings, rendered.
