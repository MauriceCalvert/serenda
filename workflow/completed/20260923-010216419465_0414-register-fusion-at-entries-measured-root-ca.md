## 2026-09-23 (01:02) — #0414 register fusion at entries: measured, root-caused, cure built and reverted on a follow-on fault

#0414, holding 2 (the register FUSION at entries, homed by S5.1 item 13). Diagnosis written into #0414; the
cure was built once, hit the first follow-on fault, and is REVERTED -- no engine change in the tree.

- Reproduced on master 69e0c6730: invention G/1000 bars 2, 7, 21 (partner a third over the bass's
  top; bar 7's countersubject floor D4 is the subject's peak) and 16-20; duetto G/1005 bar 2-3 (the
  answer D4-A4 under B4-D5) and 23-24 (the mirror follower sinks to E3 over B2).
- Corpus (canonical.db, exact entries, one bar): at a LOWER-voice-led entry Bach's median vertical is
  20 and 1 entry in 33 sounds any vertical within a major third; ours 9 and 10 in 18. His partner
  holds its home (dev p50 0.0) and his bass drops for its entry (p50 -1.5, p10 -7.8); ours sinks
  onto the lead (p50 -3.5, p10 -9.7) and moves with it (r +0.43..+0.73, Bach near 0).
- Root: entry_planner_lines.py:165-171 places the partner from the lead's OPENING pitch (a grid built
  for a counter-voice below the lead, mirrored for above); entry_planner_crossing.py:16 calls a third
  clean; entry_planner_octaves.py:189-202 ranks the tessitura cap first, so a bass lead can never
  visit below F2 to drop; exordium_span_octave.py:40-41 keeps the countersubject at the subject's
  octave number while the answer stacks under it.
- Built (A) line-facing-extreme anchor + (P) collision band to a major third: 0 errors in eight
  pieces, the fusion gone at every development entry (inventions lower-led median vertical 9 -> 20,
  Bach 20) -- and new episode octave joints either side of the raised partners (invention C/1000
  bars 8-9 -21/+16/-17, E6 over the tessitura; duetto G/1005 13->14 -12; three more). Hard stop,
  reverted, Bob not asked. The next attempt is the pair as ONE decision in Bach's yield order (the
  lead drops first), which needs an OD-C reading of the left hand's floor -- recorded in #0414.
- Also fixed: CS_ANCHOR_CANDIDATES' comment named the wrong intervals (9 semitones is a sixth, not
  a tenth).
