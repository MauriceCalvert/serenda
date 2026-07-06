---
id: 136
slug: canon-invariant-gigue-metre
severity: low
scope: src/composition_model/imitative.py, data/genres, data/taxonomy/legality.yaml
rules: []
blocked_by: []
disposition: open
---

# `canon` needs a strict-imitation invariant; `gigue`/compound-metre dances not yet shipped

Two imitative-group items from genre_taxonomy.md Phase 3 need real code beyond a
preset YAML, so they are deferred:

1. **canon** — a canon is strict imitation at a fixed distance and interval. The
   imitative Form's free subject/answer development does not enforce that
   invariant; a `canon` occasion needs a strict-imitation constraint (fixed
   temporal distance + interval between the two voices for the whole piece), which
   is a code item, not a knob. Placed in `legality.yaml` (occasion `canon`,
   default_idiom `dialogue`); no preset shipped until the invariant exists.
2. **gigue** — binds the **imitative** Form (its fugal tell, ruled §5.3), but its
   characteristic metre is compound (6/8, 12/8) with a running/dotted surface.
   The imitative Form is exercised only in simple metres (4/4). A gigue preset in
   4/4 would be composable but drop the compound-metre identity; deferred until
   the imitative Form is verified in compound metre (and the "running" idiom
   exists). Same for the unusual-metre dances: **passepied** (3/8), **loure**
   (6/4), **hornpipe** (3/2) — placed in `legality.yaml`, no preset until the
   periodic gait is verified in those metres.

## Repro

`--occasion canon` / `--occasion gigue` / `--occasion passepied` throw
`FileNotFoundError` (placed in legality, no preset file) — the honest "not built
yet" boundary.

## Fix

canon: add a strict-imitation invariant to the imitative model + a `canon.genre.yaml`
with the fixed distance/interval. gigue/passepied/loure/hornpipe: verify the
periodic/imitative gait in the target metre, then ship the presets.

## Update (confirmed blocker)

`aria` (song occasion, periodic 4/4) now SHIPS and composes fault-clean. The
compound/unusual-metre occasions are confirmed blocked on cadence-realisation
templates: gigue (6/8) fails "no curated km rhythm templates for archetype
'running'"; passepied (3/8), loure (6/4), hornpipe (3/2) fail "no realisation for
'IAC' at strength 4, metre X" -- `data/cadences/templates.yaml` covers 3/4 and 4/4
(and a partial 3/8) only. So the real work is authoring cadence templates (and, for
gigue, km rhythm templates) for these metres; then the presets ship. `canon` still
needs its strict-imitation invariant independently.
