# The toccata section study, 2026-10-08

The record behind `docs/Tier3_Design/toccata.md` S6p: seven musical readings of keyboard toccatas, section by section,
from bar-by-bar digests (`tools/research/toccata_digest.py`). Kept whole because they are not regenerable: each is an agent's
reading, made once.

| file | what it reads |
|---|---|
| `reader_prompt.md` | the one prompt every reader followed |
| `R1_910_911_912.md` | BWV 910, 911, 912 (912 as stored: 111 bars) |
| `R2_913_914_915.md` | BWV 913, 914, 915 |
| `R3_916_903_904_906.md` | BWV 916 and the fantasias with fugue 903, 904, 906 |
| `R4_944_830_toccatinas.md` | BWV 944, the Toccata of Partita 6 (830/1), the "toccatinas" 844, 969, 970 |
| `R5_organ_538_540_565.md` | organ: BWV 538/1, 540/1, 565/1 |
| `R6_organ_564_566.md` | organ: BWV 564, 566 |
| `R7_ours.md` | OURS, read blind: the T2 toccata halves (Gm/1005, Dm/1002, C/1000, D/1004) and two `fugue4`s |

The digests themselves are regenerable and not kept: `tools/research/toccata_digest.py --bwv B --ordinal N` for Bach,
`--note <piece.note> --trace <piece.trace>` for ours. Bar numbers in the readings are the digests' own (each stored
movement from 1). A `SOURCE:` line is a reader's note where the digest disagrees with its memory of the score; S6p
lists them and acts on none.
