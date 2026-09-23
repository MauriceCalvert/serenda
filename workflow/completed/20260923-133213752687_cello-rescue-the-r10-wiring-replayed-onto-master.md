## 2026-09-23 (13:32) — Cello rescue: the R10 wiring replayed onto master, the G4 apex un-promoted -- blind Bob refuses it, awaiting the ear

Operator: "Rescue it, now" (the R10 wiring of s/cello-wire, uncommitted since 2026-09-21, 276 commits behind master).

# REPLAYED ONTO MASTER, NOT LANDED -- blind Bob refuses it, and the operator is auditioning it

`git apply --3way` of the branch's diff onto master in `s/cello-wire-rescue`; the original worktree untouched and patch backups kept. Two conflicts: `solo_line.py` keeps #0513's `_hold` beside the wiring's `_form`/`rules_plan`, and the rules-layer doc keeps S11.5/S11.6 beside S12. Master's #0491 work carries through (it changed only the model files' surface tables, which `_surface` still reads). The branch's #0492 edit dropped -- the archived finding says more.

# THE APEX: G4 IN EVERY KEY REFUSED EVERY PIECE IN G OR D

The confirming compose refused G/1000 and D/1000 -- in the untouched branch too. `apex_ceiling` was promoted as a law from 3/3 of the spec while its own mine listed 1010 F4, 1011 D#4, 1012 G5 as counterexamples; V in G or D holds no G. Ruled: a ceiling, not a pitch -- then "that seems to imply that we're hardcoding for cello" -- so the apex is its bar's chord's highest member inside the slice's MINED top band (walk_top.yaml). Law un-promoted, PlanApex carries no pitch, the walk's apex anchor removed. Predicted and confirmed: C/1000, 1001, 1005, 1006 bit-identical; G/1000 and D/1000 compose error-clean (apex F#4, E4). rules_layer S12.7.

# GATES

lawcheck clean on every touched module; M008 measured directly (largest module 78 SLOC, largest function 18); M006 unique; validate OK. Targeted suites: 17 failed / 470 passed against master's 14 / 454 -- the three new: the apex check's spun-G/D (the walk refuses bar 12 on the test's fixed itinerary, a second feasibility fault), and weave [1007-C] slot 1 0.779 < 0.791 on the model path.

Blind Bob, two independent reads of four pieces (rescued G/1000 and C/1005 against master's same seeds, labels hidden): both rescued pieces NOT FIT in both reads, ranked below master's; master's took one FIT in each. Rescued G: "Pleasant for the first minute; after that it just circles the same octave". What the ear held in master's copied form: "a tonic pedal figure that returns, then a dominant pedal and cadential 6/4 peak that end in a real cadence" -- and it heard the copy: "one plan in two keys". A form drawn from archetypes and bands removes the plagiarism and loses the FRAME.

Not committed. Renders for his audition in d:/downloads/serenda/cello_rescue (G/1000, C/1001, C/1005).
