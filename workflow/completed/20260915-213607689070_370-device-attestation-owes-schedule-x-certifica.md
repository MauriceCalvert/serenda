## 2026-09-15 (21:36) — #370 device attestation owes schedule x certification

Worktree s/f0370-device-attest (uncommitted; commit pending operator approval).

Measured (duetto C and G, seeds 1000-1004, composed as publish composes them, output\attest_0370):
8 compose E010-clean, 2 abort (seed 1002, episode bar 7 rep 0 infeasible, #0377 class). Every
composing seed places all three certified exchange intervals and one peroration self-stretto, so
hole 1 trips 0/8 and hole 2 trips 0/8. The gate refuses C/1001 and G/1001 on the mirror stretto for
an unrelated recovery defect: prize_C_16_17 opens on a repeated note and recover_delayed_imitation
tests only the first melodic move.

Changed: checker.device_attest.attest_devices takes the played pair and owes deploy_exchange ∩
invertible_at (an unplaced certified interval refuses), the self-stretto when stretto is
expected/required and stretto_offsets is certified, and the mirror stretto when scheduled and
certified. driver.ComposeResult.pair added; publish.py passes it. Refuse/hold fixtures for the
exchange, hole 1, hole 2, the unplaced mirror, and the optional stretto level; 27/27 green. The
tightened gate re-run on the 8 saved surfaces gave exactly the predicted verdicts. Docs:
bicinium_genre.md S4.2 as-built table and S8 note, duetto.yaml comments.

Open: hole 3 (pseudo_third_voice / implied_polyphony have no falsifiable criterion) needs an
operator ruling. #0370 stays open.
