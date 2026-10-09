## 2026-10-10 (01:44) — Checker: parallel_seconds WARNING kind landed (toccata.md S6cc)

New WARNING kind parallel_seconds (src/checker/piece_checker_parallel_seconds.py): two voices moving together a second or seventh apart into another; Bach median 0/100 notes in the 19 four-voice WTC fugues (max 0.68). A cost via checker.fault_cost, never a veto (laws.md D012).
Q1 every set, re-taken on master 6ab7bf291: exits identical, errors 0; eight sinfonias moved, each with fewer (Am_1001 2.62 -> 1.06 per 100). C/1002 fugue b18 cleared; D/1010 fugue 0.78 -> 0.39 (b58 unchanged).
Bob blind on SQ Am_1001: qualified approval; his b32 BLOCKER (bassoon above its floor, ninths) is reported by the kind but unmoved -- the sinfonia's register, logged.
C/1002 default-consort fugue b6 (peer's BLOCKER): a braid of seconds by oblique motion, not this kind's shape; not caught.
