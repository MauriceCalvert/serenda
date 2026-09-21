## 2026-09-21 (14:27) — Canon findings wontfix by operator ruling -- 56 ready to 52

Operator ruling, 2026-09-21: "set canon findings wontfix". This supersedes the standing note
that open canon findings stay in the queue, which had them listed as READY work on a genre he
closed on 2026-09-14 ("approved, reluctantly, we've gone as far as we can on canons").

CLOSED as wontfix, each with a ## Resolution recording the ruling and the 09-14 closure:
  #0353 canon.canon_metrics          nct bands measured with a replaced reader
  #0363 canon.canon_admit            the admit clash test is vacuous
  #0364 analysis.device.extract_canon_rhythm_io   the rhythm mine assumes pair ordinals
  #0365 canon.canon_engine           the seat is chosen from the subject, applied to the body

NOT closed, and the distinction is the point -- a scope grep for "canon" catches two families
that have nothing to do with each other:
  - #0390, #0405, #0471, #0473 are `corpus.canonical` / `corpus.tools.canonical`: the canonical
    DB and its build, not the canon genre. #0473 is the corpus freeze the operator still owes.
  - #0351 is `checker.repetition`. Its slug reads "repetition-gate-flags-ground-bass-canons",
    but the canons in it are Bach pieces in the corpus that TRIP the gate (BWV 1074, BWV 1078);
    the defect is the literal-repeat gate false-positiving on any ground bass or continuo
    ostinato -- 10 of 1221 real openings -- which every genre shares. Closing the canon genre
    retires none of it.
  A previous memory note listed #0351 among the canon findings. It is not one.

The defect each closed finding describes is still in the tree; the files are kept verbatim in
findings/archive/ and `FindingStore` still resolves every id, so reopening canons reopens them.

QUEUE: 56 ready / 7 awaiting operator / 3 blocked  ->  52 ready / 7 / 3.
Live findings directory 66 -> 62 files. Remaining ready: 11 high, 31 medium, 10 low.
Gates re-run: validate 485 valid; 15 targeted tests pass; lawcheck exit 0.
