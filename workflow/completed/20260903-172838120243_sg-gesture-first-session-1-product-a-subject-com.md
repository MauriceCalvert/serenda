## 2026-09-03 (17:28) — SG gesture-first Session 1: product-A subject composer

Built the gesture-first subject COMPOSER (product A) per sg_engaging_subjects_solution.md
sec 4.2 / sec 6 Session 1, on worktree s/sg-composer. Construct-don't-solve: assemble a
subject from a corpus head + spin operators + a broadened close, then CHECK the realised
line legal -- never a CP-SAT solve of the subject line. Additive: a wholly new path; the
DCP subject solve (enumerated + the head_gesture step-1 switch) is untouched, so the
default output is byte-identical.

WHY (the reversal): the §7 measure-first probe (scratchpad) showed the head-cell
restatement metric -- character the summed objective STRUCTURALLY cannot make -- moves
0.00 (library) -> 1.00 (constructed) vs Bach 0.27, and freely-constructed subjects admit
an invertible countersubject at a healthy rate. So fork 2 of subject_gesture_first.md is
reversed: the tail is CONSTRUCTED, not a CP-SAT figure-placement constraint. Operator
ear-approved the probe demos ("lots of character, right direction") and said build.

New modules (src/counterpoint/, all under M008): gesture_source (head_source reader +
shape classifier), gesture_class (corpus-share class quota x archetype_bias, largest-
remainder schedule), gesture_figure (mined figure currencies + run bands), gesture_head
(head selection per class, widening head_gesture's resolved-leap case), gesture_spin
(bounded fixed-transposition sequence + neighbour decoration, currency-drawn, run-capped),
gesture_close (Kadenz), gesture_legal (single-line legality: compass, ambitus, leap,
aug2, D006 -- with must-reject fixtures, E007), gesture_compose (compose_subject +
compose_batch). New DTO common.domain_subject.Subject. Tool tools/gesture_subjects.py.

Gate: 10 targeted tests pass (tests/counterpoint/gesture_compose_test.py); the full
lawcheck battery reports NO VIOLATIONS on every new file (M008 measured directly per
module; L028 legal-identity sites justified, the k%2 oscillation restructured to a
toggle); confirming compose reproduces the probe (1-bar restatement 0.42, 2-bar 1.00,
ends-on-tonic 1.00, ambitus 4.8-6.8 in the Bach band). Ear-gate palette (29 bare .mid,
C 1-bar / C 2-bar / Am 2-bar) rendered to D:\Downloads\serenda\sg_session1.

Doc drift fixed in the same change: subject_gesture_first.md STATUS + fork 2 + a new
Session-1 section record the construct reversal and the modules.

Deferred (later sessions): the countersubject/complex product + DcpSubjectSource.
generate_subject + the solo library rung (2); subject_capabilities (built where consumed);
per-genre currency/frame/close (3); the ruler floor + retiring the old paths (4).
