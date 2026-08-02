# analysis / form

The **whole-piece form digest**. The baroque corpus DBs hold complete pieces, so form and
development are already present in the data — this package measures them rather than
reconstructing them.

- `form_digest.py` — the digest driver over a slice.
- `form_windows.py` — the per-window helpers the digest is built from. Two markers were
  DELETED here (#0257, #0259): a cadence/arrest flag that was an absolute half-note
  threshold knowing nothing of the bar (55.56% of windows, a 25.4x spread driven by the
  metre alone) and a `~bX` return marker that reported a da capo in 21 of 77 preludes. What
  survives is measurement, not judgement.
- `tier2_report.py` — what the CORPUS states about a movement's tonal and formal
  architecture: the key-area path, the cadence list, the section spans, the theme roles and
  the movement class, with `method` and `confidence` on EVERY value (#0258). It is where the
  two deleted markers' questions are now answered, and the reason deleting them left an
  answer rather than a silence.

## Outputs

One digest text file and one Tier-2 report per movement, written into the run directory.
