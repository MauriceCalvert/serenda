# analysis / anticopy

The **anti-copy gate**: a composed line against every Bach movement its slice cites, so a piece that copies its
sources is caught by a measurement before any reader hears it (`docs/Tier3_Design/cello_prelude_passage.md` §7.8;
the violin's `violin_prelude.md` §6.6, which ran it as scratch). Library code only (A010): the entry point is
`tools/analysis/anticopy_cli.py`, the test `tests/analysis/anticopy_test.py`.

- `anticopy_line.py` — a LINE as the gate reads it: the highest pitch at each onset, bar by bar; a bar's CONTOUR
  (the signs of its successive intervals, transposition-proof); the longest run of identical successive semitone
  intervals two lines share; every maximal run of consecutive bars equal in contour.
- `anticopy_sources.py` — the SOURCES of a slice: every movement a `witnesses:` value of its rule files names, plus its
  population's `form` and `idiom` (both required), read-only from `canonical.db` by catalogue triple, never by id. Their
  downbeat ROOTS are the hand (BWV 1007–1009) and machine-read (1010–1012, 1011's intro only) grid that
  `data/mined/cello_preludes/chains.yaml` publishes; the grid lives in its miner (`tools/research/mine_cello_prelude_chains.py`)
  and is imported, never copied. Before a root is trusted it asserts that the miner's table has the position count
  chains.yaml published, and that the bars the grid covers are exactly one metre segment of the movement in TODAY's
  corpus (a grid measured on another corpus generation addresses other bars). A source or a bar no grid reads has no
  root.
- `anticopy_gate.py` — the VERDICT. **HARD:** four or more consecutive bars whose contours AND successive downbeat
  root intervals equal a source's; where the source has no root the run fails CLOSED and is marked unrooted. A contour
  run the roots clear is reported as cleared. **REPORTED:** the longest exact interval run with each source, flagged
  above 13 (Bach's own cross-piece maximum). Our roots are the trace's downbeat `L2h Harmony` numerals.
- `anticopy_landmarks.py` — the LANDMARK report: a passage of ours that sounds a source's pitch (a pedal, a pin, the
  departure's bass), open or stopped, over the same tonic (mode-free), in the same role class — tonic pedal
  (statement, arrival), departure (the first bar of M1, M3 and M4), region pedal (home, M2), dominant pedal (the approach with the
  summit). Ours from the trace's L1 Frame lines, the sources' from the hand-read table `data/anticopy/landmarks.yaml`.
  One hit is (our role, our bars, source, source bars). Reported, not HARD: a registered piece's report must equal its
  committed landmark list (§7.13).

**Not built** (§7.8, declared): "no 3 consecutive passage records in a source's order" needs the sources' passage
tables, which do not exist as data; "no two of 20 seeds share a tiling" is false by construction for a frame with four
tilings. The plan-level copy check is the landmark list plus the reader's COPIED question (`workflow/runbook.md`).

## Outputs

None written. A `Verdict` (HARD runs, cleared runs, longest runs) and a tuple of landmark `Hit`s; the CLI prints them
and exits 1 on a HARD hit.
