# analysis / form

The **whole-piece form digest**. The baroque corpus DBs hold complete pieces, so form and
development are already present in the data — this package measures them rather than
reconstructing them.

- `form_digest.py` — the digest driver over a work-set.
- `form_windows.py` — the per-window helpers the digest is built from.

## Outputs

One digest text file per piece, written into the output directory given on the command line.
