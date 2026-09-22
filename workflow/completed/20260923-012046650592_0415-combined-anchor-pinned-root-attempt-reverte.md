## 2026-09-23 (01:20) — #0415 combined anchor + pinned-root attempt reverted -- root rule 70/71 under a perfect fifth, anchor opens diminished chords on the tritone

#0415, the COMBINED attempt ordered by the coordinator (operator delegation): the anchor line (a38812a80, which was 30c4174ff before the rebase onto master fc511092e) plus the moving peer's pinned-downbeat key (cons, clear, root, ...) -> (clash, clear, root, cons, ...), plus the docstring count (8 of 20). Built once, composed once, REVERTED on the guard. Preserved at ec563f249.

MEASURED, same 14 prelude seeds, --workers 1; the re-composed base is byte-identical to the 4834937bd base. Errors 0. Upper-figure opening median 5.00 -> 3.00 and centre 3.67 -> 3.17, both exactly as predicted. Literal pairs 74 -> 62 (predicted 59-66). chord_not_stated 36 -> 28 (predicted 34-41; better). parallel_perfect 0 -> 3 (predicted 3-8). Lowest downbeat voice on the root 0.839 -> 0.797 against the 0.82 guard (predicted 0.83-0.86): HARD STOP. Peer on the root under a fifth opening 0/88 -> 70/88 (predicted >= 80).

ROOT. The root key works: 70 of 71 bars whose figure opens on a PERFECT fifth. The 17 other misses are all DIMINISHED chords (vii, ii of minor): their fifth is a tritone over the root, so the root is a dissonance under the figure and the key rightly refuses it. The anchor line admits the diminished fifth as an opening -- the 'turkish' b5 of planner_authority S12.6 by another road -- and must not. Estimate with that one condition: ~0.84.

ALSO. tests/half_bar_clock_test.py's change-onset foil used the pinned downbeat's old key to reach a tritone; the new key takes the root there, so the foil must be re-derived (red at ec563f249 only). Bob not asked: the stop fired first.

NEXT (small): ec563f249 + a fifth opening only where the fifth is perfect + the re-derived foil + a reject fixture for the diminished fifth; then Bob on Bb/4, C/1 and one fifth-heavy piece. Recorded in #0415, register_authority.md S2, continue_code_drain.md item 5. No finding filed.
