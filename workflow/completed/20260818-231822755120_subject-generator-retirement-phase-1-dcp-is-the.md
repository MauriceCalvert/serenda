## 2026-08-18 (23:18) — subject_generator retirement Phase 1: DCP is the sole subject source (landed 8c6b1b97)

Phase 1 of docs/Tier3_Design/subject_generator_retirement.md landed @8c6b1b97 (master + maurice ff'd).

DcpSubjectSource is now DEFAULT_SUBJECT_SOURCE; the legacy subject_generator.generate route is
excised from the content seam (subject_source.py). The composer draws every imitative subject/CS
pair from the committed DCP counterpoint-solver library at data/counterpoint/subjects/<frame>/.

Built: subject_source_dcp.DcpSubjectSource (frame->mode->seed->pair_from_survivor->realise-to-key,
lazy import preserving the composition_model<->subject_generator cycle-break); subject_dcp_frame
(shared leaf frame_dirname, moved out of the engine-dragging campaign module); subject_dcp_promote
+ tools/dcp_promote_subjects.py (verbatim copy of a certified manifest into the tracked store).
Committed frames 4-4_1bar_bar (swept this session) and 4-4_1bar_beat (operator's manifest).
invention.yaml -> 1-bar/bar (4-4_1bar_bar), the frame the library covers.

Ear-gate: operator A/B'd bar vs beat harmony renders (d:/downloads) -- "a bit strange due to rests
but not unpleasant". Kept bar. 20 targeted tests + validate.py + lawcheck green.

OUTSTANDING (deferred, operator deprioritised): DCP realisations sound "strange due to rests" --
subject rhythm/rest quality, a future session. Coverage: only 1-bar frames committed; other frames
added by sweep+promote as genres need them. Old generator MODULES still present -- Phase 2 severs
the DCP bridge from them before deletion.
