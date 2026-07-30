# analysis / piece

The **single-piece structural digest** — form-agnostic evidence about one piece, with no
assumption about which Form it belongs to. Where `form/` digests a work-set through a formal
lens, this package asks only what the piece itself does.

- `piece_digest.py` — the digest driver.
- `piece_profile.py` — the surface profile: rhythmic grid, continuity, compass, hygiene.
- `piece_recurrence.py` — bar-level self-similarity; finds a piece's reuse without being told
  what to look for.
- `piece_texture.py` — voice-interaction measures.

## Outputs

One digest file per piece, written to the path given on the command line.
