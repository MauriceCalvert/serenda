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

canon: add a strict-imitation invariant to the imitative model + a `canon.yaml`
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

## Progress (partial -- the 3 periodic dances SHIPPED; gigue + canon remain)

**Shipped fault-clean (0 errors, major + minor, seeds 42/13):**
`passepied` (3/8), `loure` (6/4), `hornpipe` (3/2) -- all PERIODIC, so they needed
only cadence templates, no km subject rhythm. Delivered:
- `data/cadences/templates.yaml`: `3/8`, `6/8`, `6/4`, `3/2` branches for
  `cadenza_composta`, `half_cadence`, `phrygian_cadence`, `cadenza_finale` (the
  schemas the periodic slots select: final PAC, double-bar IAC/PAC, phrase-
  antecedent HC/PHRYGIAN). Durations scale the 3/4 clausula to each metre's bar
  (3/8 = half a 3/4 bar; 6/4 and 3/2 = a doubled bar = 3/2 whole).
- `common/constants_notation.py`: `CADENCE_BROADENING_DURATIONS` gains `3/2` -- the
  full-bar tonic of the WIDE triple metres (6/4, 3/2) is a dotted semibreve, which
  L006's former {3/4, 1} broadening rejected.
- Presets `data/genres/{passepied,loure,hornpipe}.yaml`. TEMPO NOTE (operator ear,
  2026-07-07): `tempo:` is emitted as CROTCHET BPM, so a wide-metre preset must
  pre-convert the felt beat (dance_idiom_model.md S5 -- the automatic conversion is
  the deferred #0134 overlay). loure (6/4) and hornpipe (3/2) are felt in
  dotted-half beats, so their crotchet tempos are 3x the felt pulse (180 and 216);
  first-draft flat values (60, 72) played 3x too slow. passepied (3/8) at 120 was
  already right.
- Test `tests/compound_metre_dance_test.py` (6 cases, fault-clean gate). Existing
  3/4 / 4/4 genres unaffected (additive: only new metre keys, and the broadening
  set only ever permits MORE); 184 cadence/notation tests green.

**Still open:**
- **gigue (6/8, imitative).** Needs `running` km rhythm templates that fit the
  6/8 subject's `km_dur_cap` (<= 5/8; the shipped `running` templates all sum to
  3/4). Adding shorter `running` templates PERTURBS the existing 4/4 fugue /
  invention subject selection (the km filter is not metre-keyed) -- an ear-gated
  change to auditioned genres, so it must NOT be a blind global add: it needs a
  metre-scoped archetype (a `running` variant the gigue selects, or a metre gate
  in `enumerate_km_rhythm_patterns`). Even with km templates a first gigue draft
  showed seed-dependent `parallel_perfect` in the imitative counterpoint at 6/8
  (2 of 8 seeds) -- the imitative model's strong-beat/voice-leading in compound
  metre needs the same hardening the 4/4 R015 work did. Preset reverted (kept in
  `legality.yaml` only) until this lands.
- **canon.** Unchanged: a strict-imitation invariant (fixed temporal distance +
  interval between the two voices for the whole piece) is a genuine new generation
  mode on the imitative model (voice 2 mechanically derived from voice 1), not a
  bolt-on constraint. Kept in `legality.yaml`, no preset.
