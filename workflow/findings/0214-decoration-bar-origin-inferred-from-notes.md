---
id: 214
slug: decoration-bar-origin-inferred-from-notes
severity: medium
disposition: implemented
scope: corpus/tools/canonical/decorate_line
rules: [D008]
blocked_by: []
---

# Decoration infers a bar's origin from the notes present, so a bar resting on its downbeat mis-measures every beat strength

## What

`decorate_line._bar_starts` takes a bar's origin to be the **earliest note in that bar**:

```python
if n.bar not in starts or n.offset < starts[n.bar]:
    starts[n.bar] = n.offset
```

`beat_strength` and `on_beat` are then measured as `n.offset - bar_start[n.bar]`. When a
bar carries no note on its downbeat -- a rest, a tie held over from the previous bar, or
simply a stream that is silent there -- the origin slides forward to the first sounding
note, and every metric weight in that bar is computed from the wrong place.

Carried unchanged from the retired `analysis/decoration/line.py` during the canonical
port (deliberately: a port should not smuggle in behaviour changes).

## Repro

```python
from corpus.tools.canonical.decorate_line import decorate_line
from corpus.tools.canonical.decorate_rows import DecoRow

# One stream, bar 1 of 4/4, silent until the half-bar.
notes = [DecoRow(1, "s", 60, 0.5, 0.25, 1, 3.0, 0),
         DecoRow(2, "s", 62, 0.75, 0.25, 1, 4.0, 0)]
got = decorate_line(notes, 0, "major", [(0.0, 4, 4)])[0]
assert got.beat_strength == 1.0     # reads as a DOWNBEAT
```

The note sits on the second half-bar of 4/4, so the correct weight is `0.75` and
`on_beat` should describe beat 3 -- not the downbeat. The same shift corrupts the whole
bar, because every offset in it is measured from the displaced origin.

Pinned by `tests/corpus/decorate_line_test.py::check_bar_origin_is_inferred_from_notes_present`,
which characterises the CURRENT behaviour so the fix cannot land unnoticed.

## Why it matters beyond one column

`beat_strength` is not decorative. It is the metric substrate Tier 2 reads: the
`metricConsonance` rule (one of the three near-universal mined rules, 53/54 pieces) is a
claim about what falls on a strong beat, and suspension/NCT detection keys on the same
weights. A displaced origin does not merely mislabel one note -- it can invert strong and
weak across a bar, which is exactly the distinction those detectors rest on.

Bars that rest on the downbeat are ordinary in this repertoire, not an edge case: any
imitative texture has voices entering mid-bar, and the corpus reads STREAMS (a stream is
silent whenever its line is).

## Fix

Do not infer the origin -- compute it. Canonical carries what the retired corpus did not:

- `tTimeSignature` per change, MIDI-authoritative (this is why `bar` was rebarred at all);
- rebarred `tNote.bar`, so a note's bar number is trustworthy;
- `tEncoding.tick_lo`, so the movement's own origin is known and a pickup is measurable
  rather than guessed.

Bar origin becomes a cumulative walk over the metre map from `tick_lo`, with the pickup as
the first (short) bar. `analysis/form/form_windows.{bar_length,rebar}` already does this
arithmetic for the harness, but `analysis` is not importable from `corpus` (A009), so the
walk is either duplicated deliberately or -- better -- lands in the canonical package and
the harness repoints to it once the decoration phase exists.

Fix at source (D008): the origin must be right when computed, never patched afterwards.

## Resolution

The origin is no longer computed at all -- it is **read**. `tNote.beat` already holds the
1-based denominator-unit position the quantise pass derived from the source's own metre,
so `decorate_line._metric` takes the position within the bar as `(beat - 1) / den` and
`_bar_starts` is deleted. Nothing infers a bar line any more, so a bar resting through its
downbeat is measured correctly by construction.

`den`/`num` come from `quantise_rebar.segment_at`, extracted from `bar_and_beat` in this
change so that decoration and the rebar pass read the metre through ONE walk rather than
two that can drift (A007). `decorate_rows.movement_metre` builds the map via the pass's own
`canonical_quantise.source_metre` (per source, same-tick conflicts last-wins) instead of
re-querying `tTimeSignature`.

**A second, latent defect surfaced while fixing this.** The corpus stores `bar`/`beat` NULL
where the source's metre is untrustworthy -- 191,867 notes, 4.95%, across 24 movements --
and the read edge coerced them with `int(bar)`, so the pass would have crashed the first
time it met one. `DecoRow.bar`/`beat` are now `int | None`/`float | None`, and metric
decoration is WITHHELD for those notes (`beat_strength`/`on_beat` None) while melodic and
degree decoration still lands. Withheld, never defaulted: a 4/4 fallback is precisely the
S0 sin this corpus exists to retire.

Verified on the live corpus (read-only; no rebuild): BWV 846 Prelude decorates to 35
downbeats and 34 half-bars over its 36 bars, and refused-metre movement 1063 yields 566
notes with every `beat_strength` None and 565 melodic intervals intact.

Checks: `tests/corpus/decorate_line_test.py` --
`check_bar_resting_on_its_downbeat_is_measured_from_the_bar_line` is the regression (the
old inference read that note as a downbeat, 1.0; it is now 0.75), plus
`check_unusable_metre_withholds_metric_decoration` and
`check_unusable_metre_map_also_withholds` for the two NULL routes. The 13 existing
`canonical_quantise_test` checks guard the `segment_at` extraction as behaviour-preserving.
