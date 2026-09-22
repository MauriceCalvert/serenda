## 2026-09-21 (22:26) — #0493 closed: the countersubject mine's key is the BEAT, not the metre

Verified the three p-values FIRST, from an independently written stratified label-permutation
test (n-weighted TVD, 20000 shuffles, labels shuffled within each stratum) against the corpus as
rebuilt 2026-09-21. The statistic matches step 1 to three decimals -- 0.334 / 0.227 / 0.154 /
0.176 -- so it is the same test, not merely a similar one, and the population reproduces exactly
(54 windows of 78, 420 whole beats, skips 23 / 1, 183 of them 4/4).

  T3 beat_patterns  p = 0.2039 (3/4) / 0.1550 (3/4+2/4)  -- metre-INVARIANT, and the ONE table
                                                            the miner filtered, to 4/4
  T2 figures        p = 0.0061 / 0.0062                  -- DISTINCT, and pooled
  T1 beat_attacks   p = 0.0309 / 0.0073                  -- DISTINCT over 3/4+2/4, and pooled
  C  answer bucket  p = 0.1184                           -- not the confound

The finding's open half asked which KEY each table takes, per table, with the pattern table wanting
MORE pooling and the two others LESS -- two keys pulling opposite ways. ONE key resolves both,
because the pulls are about different variables. A newly pre-specified pair of tests (PREDICTIONS.md
R5, alpha 0.025) says the defect in the two pooled tables is not the metre but the BEAT WIDTH they
pool: crotchet against every other width is p < 0.0001 on the attack counts and p = 0.0086 on the
figures. A 2-sixteenth quaver beat cannot hold more than two attacks on the 16th grid while a
12-sixteenth beat routinely holds four, and 176 of the mine's 420 beats were being pooled into
distributions they are not commensurable with -- wider in reach than the 61 crotchet beats the
metre filter was discarding, and named by neither the finding nor step 1.

So all three per-beat tables take the same key and it is the beat: the selection is
`CsWindow.beat == a crotchet`. beat_patterns 167 -> 227 recorded patterns; beat_attacks and
figures_by_attacks 420 -> 244 beats, every row and bucket non-empty (thinnest: figures[0] n=4,
beat_attacks[0] n=6). meta.beats_4_4 -> meta.beats_crotchet, plus meta.beats_by_beat_width
{2: 62, 3: 14, 4: 244, 6: 45, 8: 50, 12: 5} so the unread beats are named, not hidden. Every mine
cell landed exactly on the number predicted before the run.

THE METRE SPLIT IS DECLINED WITH ITS NUMBERS AND MUST NOT BE RE-PROPOSED. Splitting the 244
crotchet beats 183 against 61 leaves the minority beat_attacks[0] EMPTY -- a block
cs_build_table._counts refuses outright -- with figures[0] at 1, beat_attacks[3] at 5, figures[1]
at 7 and beat_attacks[1] at 10. The pre-registered falsifier (every minority cell n >= 10, which
would have made the split obligatory) failed in 4 of 10 blocks. The answer is known; it needs more
corpus, not more design. That is why the finding CLOSES rather than staying open.

Composed four pieces, no dance. Invention C/1000 (37 bars), duetto Am/1000 (48), sinfonia F/1000
(31) all 0 errors, each carrying an inversion entry -- the construction's one compose-time reach.
The finding's own repro composes too: a 3/4 invention on the imported 4-bar subject, 43 bars,
pinned from a brief carrying metre, subject_length_bars, subject_stem and subject_library. Its one
checker error (bar 42, unwarranted_chromatic) reproduces identically on the PREVIOUS table, so it
is pre-existing and not this change's.

Bob read the invention and the sinfonia blind. BOTH NOT FIT, and neither refusal is fault-scoped to
anything this change reaches. The mine gives a constructed line its attack count, its struck 16th
slots and its figure name -- never a pitch, a register or a spacing -- and its compose-time reach is
the inversion counter-line at bar 13 (invention) and bar 11 (sinfonia). Not one named fault sits at
either bar. The invention's are bars 22-27, 35, 7, 21, 3/10/29, 5, 11; the sinfonia's bars 5-7, 14,
21, 27, 30. His roots -- 'no episode material, the episodes present the same leaping surface as the
subject' and 'the upper two voices are written against a shared chord rather than against each
other' -- are the genre's standing verdict (#0496, #0503, the W5/W7 campaign), reproduced, not
regressed.

Doc drift fixed in the same commits: workflow/runbook.md 6b and data/counterpoint/imported/_readme.md
both still said no imitative piece can be composed outside 4/4, and sg_engaging_subjects_solution.md
still described beat_patterns as the 4/4 windows'. All three now state the beat rule, and the runbook
carries the brief form that actually reaches an imported non-4/4 subject.

Branch s/f0493-metre @4d6c1473, three commits. pytest 41 passed over the three touched test modules,
lawcheck exit 0 on explicit paths, validate 489, module statement counts measured directly (largest
touched module 71 of the 80 cap). countersubject_span.yaml untouched. Not committed to master.
