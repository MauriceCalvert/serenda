## 2026-11-28 (16:09) — Natural minor, devices, held stretto leader and flat auditions for the subject sweep

The subject generator, after the library composer landed (5f0bfe10c and the frames commits):
- Natural minor everywhere in the sweep: leading_tone_alterations(natural_minor=), no leading-note duty for a natural line, SolveFrame.natural_minor with law_leading_tone.add_natural_minor, spell_melody natural, demo natural. pair_diatonic now passes 100%.
- Stage 1 yield: a subject-only stretto screen (subject_dcp_stretto_screen) runs before any countersubject is solved; composed pool 48 -> 144 per frame; --devices N counts every distinct clean device (invertible distances, direct and mirror stretto, transform devices) on top of the hard requirements.
- Transform devices (midi/subject_demo_devices): S and CS1 as themselves, inverted, augmented, diminished, every pair of distinct items; the shorter line repeats until the longer ends; no note under a sixteenth.
- Stretto overflow: a swept leader holds its closing note through the overhang (counterpoint/stretto_hold) instead of playing cs1's closing tail; certifier and demo judge the same line.
- Audition layout: one first-level auditions/ folder per run, named M-Q-R-S-T-U-D-V in base 36; the watcher re-renders when the demo modules change.
- Campaign: Stage 1 composed once for all frames; frame lines are debug, one funnel for all subjects.
Measured (8 seeds, both modes, 10 frames): 3014 pairs checked, 201 pass stretto+mirror+tenth+twelfth; 100 auditions; device counts 2-19.
Tests were NOT run (operator: skip until the design is final). Open: bar-7 style stretto ending rule settled by the held leader only; per-frame certification still sequential.
