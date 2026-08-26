## 2026-08-23 (19:13) — duetto genre engine landed (bicinium_genre.md Devices A/B/C + gates)

Implemented docs/Tier3_Design/bicinium_genre.md -- the 2-voice grail-DISPLAY genre. Committed
2a94e2f4, integrated into master+maurice @135533a7.

DEVICES (confirmed by compose): A -- inversion_stretto_offsets carried onto the pair; C -- the
mirror_stretto entry treatment (leader states the subject, follower its certified pitch-level
melodic_inversion at the certified delay -- NOT the geometric mirror, which diverges for leaps>=5th);
B -- the certified 8th/10th/12th voice exchange in the episodes (seated_at_interval lifts the CS by
the certified shift, dropped to the lowest clean octave in compass; exchange@8/@10/@12 all fire, seed
1003 bars 8,12,15,20). Plus the grail intricacy rung, duetto.yaml + legality, DeviceSchedule threading,
StrettoIffDelay(widened)/MirrorStrettoIffOffset/ExchangeIffShift invariants (+ formal_plan.als), the
S4.2 attestation publish-gate (checker.duetto_attest), 8 must-reject fixtures.

VERIFIED: the invention is BYTE-IDENTICAL (additive proof). OPERATOR EAR-APPROVED the device sound
(diagnostic render duetto_C_1003): "for a first effort: damn impressive".

DEVIATIONS (S8): scope=extended (~34 bars, not ~90-110 -- `long` invalid); deploy-or-throw made GRACEFUL
(ship-the-device, never degrade to statement, but do not throw) while #0314 is open; Device D deferred.
~60% of seeds compose; the rest fail on PRE-EXISTING hard problems (episode 2-voice dev, cross-rep
crossing) + carry the pre-existing chord_not_stated (#0314). E010-clean audition awaits those threads.
