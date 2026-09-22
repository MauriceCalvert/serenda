## 2026-09-22 (22:32) — Axis 1 of #0496 ruled and built: the invention may exchange and mirror-stretto, and stretto: optional was never the gate

AXIS 1 OF #0496 IS RULED AND BUILT. The operator reversed his own 2026-08-16 ruling ("inventions
are not stretto pieces; stretto is fugal -- reserve it for the fugue") and re-opened exchange and
mirror stretto for the invention. Evidence he ruled on: data/mined/inventions/entry_spacing.yaml's
23 entry piles across 13 of the 15 inventions, 13 at the exposition.

WHAT ACTUALLY GATED THE DEVICES, and it was not the flag everyone named. `stretto: optional` is a
RED HERRING: exhibition_ledger.py:99 refuses only `stretto: none`, so a certified self-stretto has
always reached the invention's ledger -- invention Am/1002 places one at bar 34 with the genre file
untouched. The real gate was the ABSENT `duetto:` device-schedule block: brief_resolver.py:139
reads `merged.get("duetto")` for EVERY genre, absent gives ((), False, False, False), and then
exhibition_ledger._add_exchanges iterates an empty tuple while _add_mirror_strettos returns at once.

BUILT AS A DECLARATION. data/genres/invention.yaml gains `duetto: {deploy_exchange: [8],
deploy_mirror_stretto: true}`. ZERO Python statements added -- every src hunk is a comment, a
docstring or an f-string message, measured file by file with check_m008._statement_lines against
master (nine files, all identical). `[8]` and not [8,10,12] because the line frame certifies the
octave on 512 of 512 rows and the 10th/12th on ~70%, `invertible: false` refuses those by
construction, and 2-3 owed exchange panels do not fit a 30-40 bar body.

PREDICTED PER SEED FROM THE MANIFESTS, THEN ONE CONFIRMING COMPOSE. Six pieces (invention C and Am,
seeds 1000-1002). Predicted: exchange@8 on all six, a mirror stretto at the far-point pile on
Am/1000 alone, no walk refusal, 0 errors. Result: every predicted ledger is the ledger that was
built, every bar count held, 0 errors on all six, and attest_entries reported no breach on any.

E011'S SCREEN (the law landed mid-session): 2,336 of 3,422 notes moved = 68.26%, 0 of 6 pieces
bit-identical. The tool flags every row as a floor because note counts differ, so the honest
bar-aligned reading is 301 of 3,439 notes in moved bars = 8.8% (17 of 224 bars). Both clear the 2%
bar and neither proves anything; the ear decides.

BLIND BOB REFUSES, AND THE REFUSAL IS FAULT-SCOPED AWAY FROM THIS CHANGE. His single biggest
obstacle is "the two voices stop being two voices from bar 33 to the end". Bars 33-37 of Am/1000 are
BYTE-IDENTICAL before and after -- the change moved bars 9 and 22-27 only -- and his bar-34 parallel
octave is in the baseline's own checker output verbatim. It is the register root (#0414/#0417/#0435/
#0515, drain doc section 3b). His fault 2 IS axis 1's own and survives: one further combination per
piece does not make the subject travel, which is the cost the ruling accepted. Unsolicited, he names
the mirror stretto's follower at bar 22 as the ONLY inversion he can hear in the piece -- and does
not hear it as a stretto. So the device deploys, attests and sounds, and does not yet READ.

FOLLOW-ON FAULT, REPORTED NOT FIXED. device_attest_recover._INTERVAL_CLASSES[8] = {0} asks whether
any vertical in the exchange episode is an octave. For the 10th and 12th that class IS the
constructive lift; for the OCTAVE it is a coincidence. invention C/1001's exchange seats on all four
repetitions and has NO class-0 vertical, so its publish would refuse although the device sounds --
one seed in six. Composing and auditioning are untouched. Not repaired: it is the publish
attestation, a subsystem the ruling never named, and the repair is a design question (the signature
of an octave exchange is the SWAP, which the recovery never looks for).

AXIS 2'S RE-SWEEP IS NOW MORE OWED AND HAS A SECOND CONSUMER. The invention's frame records 82
offsets against 541 live, and the live mirror certification is 292 of 512 rows against the
manifests' 52. Today one invention seed in six carries a mirror stretto; after the sweep it would be
about five in six. The sweep's ear cost is now a two-genre cost, and the invention's walk-refusal
rate must be measured before the swept frames are promoted (pile_floor rises and the invention's
body is 30-40 bars against the duetto's 44-50).

Axes 2 and 3 untouched; #0496 stays OPEN. Uncommitted-to-master: s/f0496stretto, awaiting the
operator's approval to integrate.
