# composition_guide — build tooling

Assembles `docs/Tier5_Guides/composition_guide.html` (the Sérenda Composer's Guide)
from hand-authored HTML fragments plus harvested reference-table data.

## Run
```
python tools/composition_guide/build.py
```
Writes `docs/Tier5_Guides/composition_guide.html`. Paths are derived from the
script's own location, so it is portable within the repo.

## Inputs (in this folder)
- `frag/*.html` — the guide's prose, one file per section, concatenated in filename
  order (`00_header.html` … `21_mining.html`). Edit these to change wording.
  Two directives are expanded at build time:
  - `@@TABLE <section_id>@@` — the alphabetical reference table for that section.
  - `@@GLOSS <section_id>@@` — a linked strip of that section's musical terms.
- `digests.json` — the per-section reference-table data + musical-term lists the
  directives draw from (harvested from a read of `src/`, `data/`, `docs/Tier1-6`).

## Output layout
- Guide: `docs/Tier5_Guides/composition_guide.html`
- Glossary it links to: `docs/Tier5_Guides/music4dummies/<slug>.html`
  (guide → glossary links carry the `music4dummies/` prefix). The build also
  reports any linked glossary slug that has no file yet (`missing_slugs.txt`).
