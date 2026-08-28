# analysis / piece

The **single-piece structural digest** — form-agnostic evidence about one piece, with no
assumption about which Form it belongs to. Where `form/` digests a work-set through a formal
lens, this package asks only what the piece itself does.

- `piece_digest.py` — the digest driver.
- `piece_profile.py` — the surface profile: rhythmic grid, continuity, compass, hygiene.
- `piece_recurrence.py` — bar-level self-similarity; finds a piece's reuse without being told
  what to look for.
- `piece_texture.py` — voice-interaction measures.

**Boredom instrument** (vm_implementation.md T0b — the whole-piece surface profile that
measures whether a piece is inert, our surface set against Bach's):

- `piece_boredom.py` / `piece_boredom_report.py` / `piece_boredom_types.py` — the boredom
  measure, its text dashboard, and the refusal type it is built on.
- `piece_harmony_stasis.py` — harmonic STASIS, measured without a single harmony label.
- `piece_dashboard.py` — the dashboard: our surface against Bach's, and the mutant verdicts.
- `piece_mutants.py` — five deliberately DEAD pieces, mutation-testing the acceptance suite
  itself (E005).

## Outputs

One digest file per piece, written to the path given on the command line.
