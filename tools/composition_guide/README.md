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
  **Hand-harvested, never generated**: there is no extractor to re-run, so a rename
  in the tree reaches the guide only when someone re-reads the moved code. Repoint by
  reading, not by substituting: a rename often moves the basename too (`#0197` turned
  `ritornello/model.py` into `ritornello/ritornello_model.py` after `#0213` had
  already fixed the `verbs`->`figures` parent), and a directory-only sed leaves a path
  that is wrong but no longer looks it.

## Guard

`tests/composition_guide_paths_test.py` fails if any repo path `digests.json` names
has gone missing, in either register: a LIST entry (`source_files`, a table `name`)
must exist repo-root-exact, and a path cited inside a table/example `detail` sentence
must resolve at the repo root or under `src/` (a `detail` writes a module relative to
the import root). Free prose (`overview`, `how_to_use`, `notes_for_author`) is not
scanned -- it deliberately quotes paths that do not exist, to flag a stale spec.
A stale *identifier* is not detectable this way and still relies on review.

**Never hand-edit `composition_guide.html`.** It is generated; an edit there is lost
at the next build, and worse, it hides the drift from the guard, which reads only
`digests.json`. Fix the digest and rebuild.

## Output layout
- Guide: `docs/Tier5_Guides/composition_guide.html`
- Glossary it links to: `docs/Tier5_Guides/music4dummies/<slug>.html`
  (guide → glossary links carry the `music4dummies/` prefix). The build also
  reports any linked glossary slug that has no file yet (`missing_slugs.txt`).
