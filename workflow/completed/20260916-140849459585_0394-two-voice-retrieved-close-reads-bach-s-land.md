## 2026-09-16 (14:08) — 0394 two-voice retrieved close reads Bach's landing voices, not spliced strata (ear-gated, not merged)

Finding #0394 (branch s/f0394-close-strata): analysis first, then layer 1 built. Ear-gated; not merged.

Which layer was wrong (measured, worktree output\f0394\analysis):
- Layer 1, the n=2 strata splice, was wrong.
  - 12 of the 27 two-voice-drawable finals from windows of three or more voices splice, and 7 of the 20
    native windows.
  - Seed share with a spliced close: 44% major 4/4, 46% minor 4/4, 58% major 3/4, 100% major 2/4.
  - The splices fabricate leaps (BWV 854 bass +8/-15, 949 soprano -14, 543 bass +18/-21) and refused
    Bach's own two-part closes (BWV 778: bass C3, D#5, C4).
- Layer 2, the seat, is not wrong. Bach's outer voices enter his closing windows by median 2 semitones,
  p95 9, max 11 over the 47 drawable finals.
- Layer 3 was wrong, but not as stated. The planned window is dark on the imitative path. The -12 is an
  anchor/bounds octave mismatch in prep-swapped episode reps (1 invention C seed in 8). Filed as #0426.
- A new layer 4: stored windows are cut from the final chord, not a barline (179 of 405 start off the
  barline; BWV 990 at phase 7/8 is Bob's "quaver late"). Filed as #0425.

Built:
- `finals_geometry.landing_voice_lines`: soprano and bass are the voices sounding the top and bottom of the
  final sonority, each read as its own outer line.
- `pair_distinctness`: the existing distinctness contract, judged on the drawn pair.
- `cadence_retrieval`'s two-voice walk reads them. It passes over a one-voice resolution and a
  non-distinct pair.
- Identical to the strata on all 211 unspliced finals.
- Docs updated: `unified_close.md`, `data/cadences/_readme.md`, the miner docstring, `RetrievedFinal`.
- `tools/finals_sampler.py` repaired (broken since `3fc25b3f`).

Confirmed: one compose per piece, every prediction held.
- Closes match note for note on invention C/1000, 1001, 1006 and 1013; duetto C/1006; prelude C/1000,
  1001 and 1002; Am/1003.
- Invention C/1003, prelude C/1004, sinfonia Am/1000 and bourree D/1000 are byte-identical.
- 0 errors on every clean piece. Am/1003 goes from 2 errors to 1: #0406's splice half is settled.

Gate: 187 targeted tests passed; lawcheck --new-only clean; M008 measured (`finals_geometry` 66,
`cadence_retrieval` 76); `validate.py` OK.

Checkpoint: an isolated Bob prefers the branch on C/1000. The baseline's bar-36 downbeat is "a blunder";
the branch "ends, just". Chaz attributes the rest to #0425, #0426 and the doubled dominant preparation
(#0386).

Blind A/B: `d:\downloads\serenda\f0394_close_ab` (5 pairs); key in the worktree `output\f0394\ab_key.txt`.
