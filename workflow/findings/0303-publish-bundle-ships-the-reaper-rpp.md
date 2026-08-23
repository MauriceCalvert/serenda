---
id: 0303
slug: publish-bundle-ships-the-reaper-rpp
severity: low
disposition: implemented
scope: src/publisher/publish.py, src/publisher/render.py, workflow/runbook.md
rules: []
blocked_by: []
---

# The published bundle ships the REAPER `.rpp` project

`tools/compose.py --publish` leaves a `<stem>.rpp` in the delivered folder. Repro
(2026-08-15):

```
python tools/compose.py --genre canon --home-key G --seed 101 --publish
ls publish/015_Canon_G_Major_Harpsichord
```

gives `.brief .flac .human.mid .mid .mxl .note .pdf .rpp .trace`.

The `.rpp` is the generated REAPER project `render.render_flac` writes into the staging
dir to produce the FLAC. `publish.py`'s copy step takes every `<trace_name>.*` artifact
out of staging, so the project file rides along. It is not a deliverable: it is a build
intermediate carrying ABSOLUTE machine paths (the fx_source `.rpp`, the reverb IR under
`src/publisher/fx_sources/ir/`), so it is meaningless on any other machine and leaks the
local tree layout. `runbook.md` §3 already says "Never deliver the `.rpp`" — for the
audition path, which deletes it by hand; publish has no such step.

Fix: the staging→bundle copy should carry a declared allow-list of suffixes rather than a
glob, so a new intermediate can never silently join the bundle.

## Also: the runbook and the publisher disagree on the bundle

Separate, same file. `runbook.md` §1 says a full bundle drops the `.human.mid` because
"the `.flac` supersedes" it, and §4 lists six files (`.note` `.mid` `.flac` `.pdf`
`.brief` `.trace`). The publisher ships the `.human.mid` AND the `.mxl` as well, and its
own docstring (`src/publisher/__init__.py`) names the `.human.mid` as part of the bundle.
Code wins (CLAUDE.md § Documentation), so the runbook is what is stale here — but decide
what the bundle IS before repairing either, because that decision also settles the
allow-list above.

Found while fixing the "clipped note" render bug (log 20260815-151338712340); out of scope
there, and it needs a decision on the bundle's contents rather than a patch.

## Resolution

`publish._rehome` moved every `{trace_name}.*` file with a glob, so `render.render_flac`'s
build-intermediate `.rpp` (absolute machine paths to the fx_source project and reverb IR)
rode into the bundle. Replaced the glob with a declared allow-list `_BUNDLE_SUFFIXES` =
`.brief .note .mid .human.mid .trace .flac .mxl .pdf`; a suffix not in it is left behind in
staging, so no present-or-future intermediate can silently join the bundle. The foreign-file
guard (trace-name prefix assertion) stays. Falsifiable tests added
(`check_rehome_moves_deliverables_and_drops_the_rpp`, `check_rehome_rejects_a_foreign_file`).

Bundle decision (the finding's open question): CODE WINS (CLAUDE.md § Documentation). The
publisher's bundle IS the eight-file set above, matching its module docstring — it keeps the
`.human.mid` and `.mxl`. This is deliberately distinct from §5's manual six-file audition
bundle (rendered via `reaper_render`, which drops the `.human.mid` since the `.flac`
supersedes it, and produces no `.mxl`). `runbook.md` §4 was stale (it listed six and omitted
`.human.mid`/`.mxl`); updated to the eight-file allow-list in the same commit.
