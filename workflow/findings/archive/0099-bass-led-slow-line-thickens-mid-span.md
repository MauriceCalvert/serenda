---
id: 99
slug: bass-led-slow-line-thickens-mid-span
severity: low
scope: figuration/rhythm_budget
rules: [D005]
blocked_by: [72]
disposition: implemented
---

# The bass-led slow line thickens in the middle of long trading spans

## Origin (figure-trading build, #0072, 2026-06-25)

While building figure-trading (#0072), the bass-led span's SLOW upper line is
the figure's rhythmic complement, kept moving by a small period-3 oscillation of
its complement band (`rhythm_budget.bass_note_band` / `choose_bass_rhythm`,
`variety_index`). It never out-attacks the figure, never chatters, never crosses
(the voice-density check is clean). But in the MIDDLE of a long bass-led span the
slow line's attack count climbs close to the figure's, narrowing the fast/slow
contrast that is the whole point of the trade.

## Repro

`compose(brief_dict={"genre":"prelude","seed":3331,"home_key":"C",
"figure_trading":True}, total_bars=34)`, the bass-led span bars 13-24. Per-bar
(slow v0 / figure v1) attack counts:

```
bar 13: 5 / 8     bar 18: 5 / 9     bar 23: 4 / 11
bar 14: 8 / 8     bar 19: 4 / 10    bar 24: 1 / 11
bar 15: 9 / 9     bar 20: 3 / 10
bar 16: 8 / 9     bar 21: 5 / 10
bar 17: 7 / 9     bar 22: 9 / 10
```

The conversation is crisp at the span edges (bar 13 = 5 vs 8; bars 19-24 thin to
1-5 vs 10-11) but muddy mid-span (bars 14-16, 22 the slow line touches 8-9
attacks against the figure's 8-10). The slow line stays ≤ the figure and always
holds a longer note, so it never chatters — but the perceptual gap is thin where
it should be widest (the singing line should breathe under the running bass, not
nearly match its pace).

## Direction

The slow line's density is `total - figure_count + tension` plus the trade
oscillation. When the figure count is high (mid-span peak) the complement floors
near the figure. The slow line should follow its OWN arc — a melodic line that
breathes independently, sparser at the figure's busiest — rather than tracking
the figure's inverse so closely that a busy figure drags the slow line up with
it. Size the slow line's count from the section arc (a melody contour, D005), capped
well below the figure's, not purely as the figure's arithmetic complement.

Blocked on the #0072 operator ear verdict: if the operator finds the mid-span
density acceptable by ear, this is a wontfix; if the contrast reads thin, this is
the tuning. Do not pre-tune before the audition.

## Resolution

Bob ruled the mid-span contrast THIN — so this was the tuning. Implemented as
the finding's Direction: the bass-led slow line is now sized from its OWN
descending arc, capped a clear margin below the figure, not as the figure's
arithmetic complement.

**Where it lives.** `src/figuration/rhythm_budget.py`. `bass_note_band` splits by
lead role: the soprano-led path (`variety_index is None` — every non-trading
caller, the whole corpus) keeps the historical complement
(`total - figure_count + tension + drive`), untouched and byte-identical; the
bass-led path (`variety_index` set) routes to a new `_trade_slow_centre`. That
helper interpolates the slow-line count from `_TRADE_SLOW_COUNT_CALM` (5) attacks
where the figure runs calmest down to `_TRADE_SLOW_COUNT_BUSY` (3) where the
figure peaks — by the figure's position in its OWN dynamic range
(`soprano_count_range`, a new helper sharing the figure's density clamp, A007) —
so the singing line breathes WIDER as the figure accelerates (D005, a melody
contour). The centre is then floored to the contour-walk need and CAP-overridden
to stay at least `_TRADE_SLOW_MARGIN` (2) attacks below the figure (the cap wins
on conflict — the below-figure gap is the trade's whole point). The figure's
`tension` and drive bonus no longer reach the slow line: thickening the
complement was exactly what dragged the slow line up to the figure mid-span,
where tension peaked.

**Sustain-leak guard fix (same commit).** The sparser slow line sustains across
more figure attacks, which exposed a latent blind spot in the walk's
parallel-perfect guard: it sampled the figure only at the walk's OWN onsets
(`fig_at(onsets[k-1])`), missing a parallel that forms while the figure attacks
UNDER a sustained walk note (the #0023/#0028 sustain-leak class). The guard now
takes the figure pitch IMMEDIATELY before the walk's new onset
(`fig_before(onsets[k])` in `figuration_renderer._render_arpeggio_span`), so it
sees the same prior vertical the checker pairs. For contiguous walk/figure onsets
this equals the old value, so the soprano-led corpus is unchanged (byte-identity
guard passes). Without this fix the new density produced one parallel octave at
bar 15 (the checker caught it; the guard did not).

**Before / after — bars 13-24 (seed 3331), slow v0 / figure v1:**

```
        before            after
bar13   5 / 8    m3       5 / 8    m3
bar14   8 / 8    m0       6 / 8    m2
bar15   9 / 9    m0       4 / 9    m5
bar16   8 / 9    m1       4 / 9    m5
bar17   7 / 9    m2       4 / 9    m5
bar18   5 / 9    m4       3 / 9    m6
bar19   4 / 10   m6       3 / 10   m7
bar20   3 / 10   m7       4 / 10   m6
bar21   5 / 10   m5       5 / 10   m5
bar22   9 / 10   m1       4 / 10   m6
bar23   4 / 11   m7       3 / 11   m8
bar24   1 / 11   m10      1 / 11   m9
```

The muddy mid-span bars are gone: bar15 9/9 → 4/9, bar22 9/10 → 4/10, bar14 8/8
→ 6/8. The slow line now keeps margin ≥ 2 below the figure across the WHOLE span
(no bar with slow ≥ figure − 1), and where the figure is densest (bars 15-23,
figure 9-11) it breathes at 3-5 (ratios 0.27-0.50, well under 0.6). It still
never chatters (slow ≤ figure − 2 always), never crosses (voice 0 above voice 1),
always holds a note at least as long as the figure's longest, and the
voice-density / anti-stall checks stay clean — 0 hard faults on trading seeds
3331/42/13.

**Byte-identity:** figure-trading is opt-in, off for the whole corpus, so the
engraved corpus is byte-identical — `tests/byte_identity_guard_test.py` passes
unchanged (6 passed, 1 skipped). The walk-guard `fig_before` change is value-
identical on the contiguous (soprano-led) path, confirmed by the same guard.

**Falsifiable test:** `tests/figtrade_density_test.py`. The bug fixture
(`check_trade_slow_band_stays_below_a_dense_figure_under_peak_tension`: a dense
figure 9 under peak tension 5 on a drive bar) returned a band centred at the
figure's own count (9/9) pre-fix and is rejected; `..._ignores_the_figures_harmonic_tension`
pins the slow line flat across tension (pre-fix it rose 1 attack per unit of
tension, 4 → 9); the integration tests reject any bass-led bar where slow ≥
figure − 1 and require sparseness at the figure's peak across three seeds.
