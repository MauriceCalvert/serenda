---
id: 68
slug: lab-knob-help-duplicated-not-derived-from-manual
severity: medium
scope: tools/lab (manifest.yaml, lab_core.py build_manifest, static/index.html knobRow; tools/lab/MANUAL.md)
rules: [A007]
blocked_by: []
disposition: implemented
---

# Lab knob help text is hand-duplicated in manifest.yaml and has already drifted; it must be derived on-the-fly from tools/lab/MANUAL.md

## Problem

Every knob's hover help is authored a second time in
`tools/lab/manifest.yaml` (curated `desc:`, plus `scan_docs:` / `scan_desc:`
for the show-all leaves). `build_manifest` copies that string into each
knob's `desc` field (`lab_core.py` lines ~259 and ~281), and the UI shows
it verbatim (`static/index.html` `knobRow`: `lab.title = (k.desc || …)`).

This duplicates the documentation against `tools/lab/MANUAL.md` (the full
musician-facing reference, written 2026-06-21), violating A007. The two
sources have **already diverged**: the manual descriptions are longer and,
in four cases, the manifest text is simply **wrong**.

## Repro (the drift is live, not hypothetical)

Launch the lab (`python tools/lab/serve.py`), pieces tab, expand
**subject · pair scoring** → **show all**, and hover any of:

- `reject crossed minor second`
- `line span soft target`
- `line span excess penalty`
- `line span safety ceiling`

All four show: *"Pair-scoring weight vector entry — one quality's share of
the verdict that ranks finished subject+CS pairs."*

That is false for every one of them. They are an on/off clash gate and the
three voice-span limits respectively (see their entries in `MANUAL.md`).
The cause: these four are uncurated numeric leaves of `sg_tunables.yaml`
that fall under `subject_pair`'s scan, and `subject_pair` declares a
`scan_desc` fallback whose text only fits the `fugue_weights.*` /
`invention_weights.*` leaves it was written for. `build_manifest` hands the
fallback to every undocumented leaf (`scan_docs.get(key, scan_desc)`),
mislabelling these four. `leading_tone_bonus` and `figure_target_cost`
(uncurated leaves of `solver_config.yaml`, no `scan_desc` on the scanning
group) get the empty-string placeholder instead — documented in the manual,
blank in the UI.

So the popups are both **stale** (shorter than the manual) and, for six
knobs, **incorrect**.

## Goal

One source of truth. The popups must be **derived on-the-fly from
`MANUAL.md`** at manifest-build time. Editing the manual must be the only
edit needed to change a popup; `manifest.yaml` keeps structure (groups,
ranges, labels, scan rules) but stops carrying prose.

## Required contract

`MANUAL.md` must become machine-resolvable by knob id without losing its
human readability. Each knob id is `<rel_file>::<key>` (`lab_core._knob_id`),
e.g. `data/episode/solver_config.yaml::leap_no_recovery`,
`data/rhetoric/affects/{affect}.yaml::interval_vocabulary.step_bias`,
`data/episode/rhythm_transforms.yaml::transforms.0.weight`.

Proposed mechanism (decide at implementation, but it must satisfy the
falsifiable tests below):

1. **Anchors.** Precede each knob's paragraph in `MANUAL.md` with an
   invisible anchor carrying its id, e.g.
   `<!-- knob: data/episode/solver_config.yaml::leap_no_recovery -->`.
   Anchors render to nothing, so the manual stays clean for readers.
   - Some paragraphs document several controls at once (e.g. the two
     suspension switch/strength pairs, the three spacing boundary lines,
     the six-entry weight vectors). Allow **multiple ids per paragraph**
     (repeat the anchor) so one prose block can back several knob ids.
   - Affect/genre ids are templated: anchors use the `{affect}` / `{genre}`
     form and the resolver normalises a concrete knob id
     (`…/freude.yaml::…`) back to the template before lookup, so one
     manual entry serves every affect/genre.
   - Per-element list ids (`step_costs.0…7`, `transforms.N.weight`,
     `fugue_weights.0…5`, `arch.points`) map to the paragraph that
     documents the whole list/curve.
2. **Resolver in `lab_core`.** Parse `MANUAL.md` once into
   `{knob_id: paragraph_text}`; `build_manifest` sets `desc` from it. Strip
   the markdown emphasis/anchors to a plain string for the tooltip (the UI
   appends `— {id} · default {value}` itself, as today).
3. **Retire the duplicated prose.** Remove `desc:` from curated entries and
   `scan_docs:`/`scan_desc:` from groups in `manifest.yaml`. Keep `label`,
   `min/max/step`, `note` (the group blurb — or move those to the manual
   too), `file`, scan flags.

## Falsifiable validation (ships with the fix)

A validator that has never failed proves nothing — it must reject these:

- **Coverage:** for the cross-product of every affect and every genre,
  every knob id `build_manifest` emits must resolve to exactly one manual
  paragraph. Fixture that must FAIL: a manifest knob with no anchor.
- **No orphan anchors:** every id named by an anchor must correspond to a
  real knob in some `(affect, genre)` manifest. Fixture that must FAIL: an
  anchor for a deleted/renamed key.
- **No empty/placeholder desc:** no emitted knob may carry the empty string
  or the old generic fallback. Fixture that must FAIL: the current
  `leading_tone_bonus` (blank) and `line_span_soft_target` (generic
  fallback) states.
- **Regression guard for the four mislabels:** assert the resolved `desc`
  for `…sg_tunables.yaml::reject_crossed_minor_second` and the three
  `line_span_*` ids does NOT contain "weight vector".

## Notes

- This subsumes the standalone mislabel defect — once derivation lands, the
  manual is the only place to correct text, and it is already correct.
- `MANUAL.md` is committed first (this finding's commit) without anchors so
  the human reference exists immediately; the anchor pass is step 1 of the
  implementation.
- Out of scope: rewording any description (the manual is the agreed copy);
  rendering markdown in the tooltip (plain text is fine).

## Resolution

`MANUAL.md` is now the single source of truth for every knob popup; the
duplicated prose is gone from `manifest.yaml` and the help is derived
on-the-fly at manifest-build time (A007).

- **Anchors.** Each knob paragraph in `tools/lab/MANUAL.md` is preceded by
  one or more invisible `<!-- knob: <rel_file>::<key> -->` comments (120
  template ids). Shared-prose paragraphs repeat the anchor (the two
  suspension switch/strength pairs, the three spacing boundary lines, etc.);
  affect/genre ids use the `{affect}`/`{genre}` template; per-element list
  ids (`step_costs.0..7`, `transforms.N.weight`, `fugue_weights.0..5`,
  `invention_weights.0..5`, `*.points`) each anchor to the one paragraph
  documenting the whole list/curve.
- **Resolver in `lab_core`.** `parse_manual()` reads the manual once into
  `{knob_id: plain-text paragraph}` (throws on a duplicate id);
  `_template_id()` normalises a concrete affect/genre id back to its
  template; `resolve_desc()` looks it up and throws if a knob has no
  paragraph (a missing popup is a defect, never a silent blank).
  `_strip_markdown()` drops the leading bold-label/default block and italic
  qualifier so the tooltip is pure prose — the UI still appends
  `— {id} · default {value}` itself (`static/index.html` knobRow, line ~490
  unchanged). `build_manifest` sets every emitted knob's `desc` from the
  resolver.
- **Retired prose.** `manifest.yaml` carries no `desc:`/`scan_docs:`/
  `scan_desc:` key anywhere — only structure (label, min/max/step, note,
  file, scan flags). A header comment forbids re-introducing them.

**Falsifiable validators** ship in `tests/lab_manual_help_test.py` (10
checks, all green). Each of the four required guards is non-vacuous —
breaking the real artifact the way the finding names makes the matching
positive validator raise: (a) coverage — strip an anchor and an emitted
knob no longer resolves; (b) no-orphan — add an anchor for a renamed key
and the membership check flags it; (c) no-empty/placeholder — reinstate the
generic "weight vector" fallback or a blank and the guard fires; (d)
regression — reintroduce "weight vector" into
`reject_crossed_minor_second` / the three `line_span_*` paragraphs and the
guard fires. Parser-level negatives reject a duplicate anchor and an empty
paragraph, and a positive check pins the lead-in/emphasis stripping.

**Coverage proof:** across the full 9 affects × 3 genres cross-product
(3240 emitted knob instances → 178 distinct concrete ids → 120 template
ids), every id resolves to exactly one of the 120 anchored paragraphs;
zero unanchored, zero orphan anchors.

Lab tooling only — no engraved `.note` change, byte-identical to the
composed corpus. `validate.py` green (90 findings valid).
