## 2026-09-22 (18:20) — #0435 measured: the residue census re-taken, and the finding has no unrefuted mechanism left

One bounded measurement, no build, and it argues #0435 closes `wontfix`. The front-matter is
NOT flipped and `cleanup.py` was NOT run -- the operator takes that call. Everything is on
`s/f0435close`; master is untouched.

THE NUMBER. The finding's own 17-piece batch (duetto G 1000-1008 less 1004, invention C
1000-1004, invention Am 1000-1003, all `form: imitative`, no dance) recomposed at master
`0f48e1c17` and broken down by the span that precedes the entry, beside the 2026-09-21 residue
table's post-episode-fix column:

    preceding span     n            median        p90         >=12st    falls>=12
    Episode            60 ->  65    3.5 -> 2.0    6 ->  6     2 -> 2    0
    Cadence            16 ->  11    5   -> 5.0    7 -> 12     2 -> 2    2
    Entry               9 ->  11    5   -> 7.0   14 -> 16     4 -> 3    2
    all                85 ->  87    3   -> 3.0    9 -> 10     8 -> 7    4

Bach, same population over BWV 772-786: n=296, median 2, p90 7, an octave or more 3/296 = 1.0%.
Opens below the lead: 0/87, a THIRD independent batch saying the inversion half is refuted.

The first two rows reproduce, which is what certifies the batch. Episode-preceded sits on Bach's
spine (median 2.0 vs 2, p90 6 vs 7) with 0 falls in 65 -- the receipt for `f4ae92415`, the episode
half that landed. Cadence-preceded carries the same two named instances as before (invention
Am/1002 bar 22, C/1002 bar 31). Neither row moved.

THE INSTRUMENT IS NOW IN THE TREE -- `tools/probe_lower_led_seam.py`. The only instrument this
finding ever had was untracked, in the main checkout, one `git clean` from gone. Reproduced ROW
FOR ROW against the original on `output/f0441_duetto` before being trusted, then given the
preceding-span breakdown. It reads `.note`/`.trace` and imports nothing from `src/`, so it
measures any commit's output without sharing that commit's code. 77 statements of the M008 cap
of 80, measured directly rather than off a green lawcheck.

THE SURPRISE, AND IT CORRECTS THE TRIAGE THAT SENT ME. The triage supposed #0526 moved the
entry-preceded class because three of its four plunges are mirror strettos on the delayed path it
rewrote. Isolated by composing four duetti at `cfaab0bf1` and its parent `ffd1fdecd`, with
#0526's own byte-identity claim on G/1005 as the control (confirmed by `cmp`):

    G/1001 bar 30  statement        -14 -> -9     <- the ONE row #0526 moved
    G/1005 bar 23  mirror_stretto   -19 -> -19
    G/1007 bar 23  mirror_stretto   -12 -> -12
    G/1008 bar 29  mirror_stretto    +0 -> +0     <- already cured BEFORE #0526

#0526 moved exactly one plunge, and it is the one plain STATEMENT among the four; it left all
three mirror strettos alone. G/1008 bar 29 had already healed somewhere in the sixty-odd commits
between the residue table's branch and `cfaab0bf1`, under nothing aimed at it. So two of this
class's four plunges healed by accident and neither healing is reproducible on demand -- the class
is eleven seams and its instances move under any commit that reaches the duetto's development.

WHY `wontfix` AND NOT `implemented`. 7/87 = 8.0% against Bach's 1.0% is not "at the corpus rate",
and nobody should write that it is. It closes because nothing is left that may reach it: of the
seven, two are cadence-preceded (`src/cadence`), two are episode-preceded with no free tail to
direct (out of reach by construction), one is the exordium's bar-3 approach, and TWO are in scope
(G/1005 bar 23 at -19, G/1007 bar 23 at -12). For those two the entry's only register lever is a
WHOLE OCTAVE (`entry_planner_octaves.pl_anchored_octaves`, verified at master), and the ear has
refused an octave move three times.

SEVEN MECHANISM CLAIMS RE-VERIFIED AT MASTER rather than believed, including the load-bearing one:
`stamp_figure_register` has exactly two importers, `device_schedule_model` and `prelude_arch`,
and `composition_model/imitative.py` imports neither -- so the 2026-09-22 figure-anchor ruling
genuinely has no call path into duetto or invention. With the register authority closed to the
upper line by S13.7 (not reversed), #0435 has no unrefuted mechanism.

CARRIED, NOT FILED. This census surfaced a live regression and it is on the outstanding list:
`0f48e1c17`, today's L010 `v` half, puts a checker ERROR into duetto G/1007 -- `bar 32 beat 2.5:
unwarranted_chromatic, bass F#3 in the iv (PD) slot of A minor`. Pinned by composing either side:
0 errors at `18a3d777f`, 1 at `0f48e1c17`. The only harmonic difference in the bar is
`Am v D -> Am V D` at beat 3, the amendment doing what it was ruled to do; the error is one beat
earlier, in the approach slot. The warrant set and the raise disagree about the approach bar, not
about the dominant. E010: the piece is not fit for audition while it stands.
