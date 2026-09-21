---
id: 398
slug: gait-seam-rules-stricter-than-bach
severity: low
disposition: wontfix
scope: gait.gait_bass, gait.gait_span
rules: [D012, D013]
blocked_by: [389]
---

## Problem

At a gait span's seams, the dances' bass must sit a third or sixth under the melody. That is
stricter than Bach.

- **The rule.** `gait_bass._gait_bass_candidates` (the `seam_mel_midi` branch) refuses a seam bass
  whose interval under the seam melody pitch is a unison, octave or fifth
  (`PIECE_PERFECT_SEMITONE_CLASSES`). It also refuses a fourth, which is not in
  `_CONSONANT_ABOVE_BASS`.
- **Where it applies.** `gait_span._bass_beats` sets the seam pitch in two places:
  - the span's first strong beat (the cadence-to-span seam, except at the piece's opening);
  - the span's last strong beat, against the span's LAST melody note (the span-to-cadence seam).
    That note may be a weak attack sounding over the held bass.
- **Bach.** In the 14 two-voice Bach bourrées (`canonical.db`), at a bar's last weak attack over a
  held bass, the interval is a perfect one 38.8% of the time and a fourth 10.2%. Measured in the
  #0362 session (activity log 2026-09-15 21:45).
- **Why the rule exists.** It is a proxy. It stands in for a parallel-perfect check against the
  cadence stamp that follows, which the span renderer cannot see. D012 forbids applying a Fux-strict
  rule uniformly. The proxy also shrinks the legal set: the #0362 aborts ran out of basses partly
  because C was perfect and G a fourth under the seam.

## Repro

Read on the tree 2026-09-15 (`33f7155e`):

- `src/gait/gait_bass.py`, `_gait_bass_candidates`, the `if beat.seam_mel_midi is not None:` block;
- `src/gait/gait_span.py`, `_bass_beats`, the two `seam_mel = ...` assignments.

The Bach figure was measured over every bar's last weak attack, not only at span seams.
Re-measuring at the exact position (the last weak attack before a cadence) is part of the work.

## Fix sketch

1. **Measure first.** Get Bach's interval distribution at the span-to-cadence and cadence-to-span
   positions specifically (read `data/mined` first, then `canonical.db`).
2. **Replace the proxy with the real check.** The span renderer sees the abutting cadence stamp's
   first vertical (a render-order or plumbing change) and refuses only an actual parallel perfect
   across the seam (D013, at common offsets).
3. **Keep a preference only if measured.** If Bach prefers imperfect intervals there, keep that as a
   ranking preference, never as legality.
4. **Verify by corpus measurement.** Compare the realised seam intervals over a seed sweep with
   Bach's. Do not use a blind A/B: the operator finds dances too simple to judge that way (#0389).

## Why its own session

It changes the bass of every periodic dance at its span seams. It needs a corpus measurement at a
position nobody has measured yet, and a change to what the span renderer can see of the next
cadence. Related: #0389, which cites this rule and works in the same module; its root is the line's
shape, not the seam legality.

## Measured (2026-09-21): Bach's two seam positions, over nine dance genres

`output/f0398_measure/measure_gait_seam.py` against the rebuilt `corpus/canonical.db`.
Population: the **113** two-actuator BARRED movements of the corpus's dance genres --
allemande 19, bourree 11, courante 17, gavotte 7, gigue 18, menuet 17, passepied 1,
polonaise 3, sarabande 20. **24 are counted out by name**: 23 state no metre at all and 1
changes metre, so neither has one bar grid. (The corpus rebuild has since given us 35
`menuet` movements, which #0403 recorded as absent -- that note is stale.) 4,197 of 75,846
onsets are double stops; the TOP note is taken for the upper voice and the BOTTOM for the
lower, and the lower voice's sounding pitch at *t* is its last onset at or before *t*
(`Duration` is a gate-truncated inter-onset interval, so a held note can read as ended).

The unit is the interval class `(upper - lower) mod 12`. The rule's admitted set is
`{3, 4, 8, 9}` -- a third or a sixth; it refuses the perfect classes `{0, 7}`, the fourth
`{5}`, and every other dissonance.

**Position A, the span->cadence seam** (the bar's LAST melody attack against the bass
sounding under it):

| slice | n | perfect (0,7) | fourth (5) | admitted by the rule |
|---|---|---|---|---|
| every bar | 6313 | 1794 (28.4%) | 555 (8.8%) | 2655 (42.1%) |
| ...over a HELD bass (the engine's case) | 3960 | 1233 (31.1%) | 410 (10.4%) | 1387 (35.0%) |
| bars closing a four-bar group | 1573 | 497 (31.6%) | 163 (10.4%) | 591 (37.6%) |
| ...over a held bass | 968 | 279 (28.8%) | 125 (12.9%) | **329 (34.0%)** |
| each movement's PENULTIMATE bar | 110 | 22 (20.0%) | **28 (25.5%)** | 41 (37.3%) |

**Position B, the cadence->span seam** (the bar's downbeat vertical):

| slice | n | perfect (0,7) | fourth (5) | thirds (3,4) |
|---|---|---|---|---|
| every downbeat | 6287 | 1231 (19.6%) | 434 (6.9%) | 2532 (40.3%) |
| phrase-opening downbeats (bar = 1 mod 4, past bar 1) | 1531 | 356 (23.3%) | 98 (6.4%) | 595 (38.9%) |

### The predictions, written before the run

- **P1** (position A over every bar: perfect 30-50%, fourth 5-15%) **missed on the low
  side for the perfect share** -- 28.4%, and 31.1% once restricted to a held bass. The
  #0362 figure it reproduces (38.8% / 10.2%) was over 14 bourrees; across nine genres the
  perfect share is 7-10 points lower. The fourth reproduces exactly (10.4% held).
- **P2** (at a phrase close the refused share stays above 25%) **HELD: 42.0%** (41.7% over
  a held bass). Its falsifier -- below 10%, meaning the rule matches Bach where it applies
  and #0398 closes `superseded` -- **did not fire**.
- **P3** (position B's perfect share HIGHER than position A's) **FAILED, and this re-aimed
  the fix.** It is LOWER: 23.3% at a phrase open against 28.4% at position A, and Bach's
  phrase-opening downbeat is a THIRD 38.9% of the time. At the span OPEN the engine's
  imperfect force sits with Bach's own majority preference. **The over-strictness is at the
  span CLOSE, not at the open** -- so nothing was changed at the open.
- **P4** (each movement's penultimate bar within 15 points of the four-bar-aligned figure)
  **HELD**: 45.5% against 42.0%. The four-bar alignment is corroborated at a position that
  needs no alignment proxy at all.

## The design the measurement settles, and the HARD STOP that ends it here (2026-09-21)

**The rule is a SPINE plus ONE partner, and the partner is the fourth.** At the span
CLOSE the seam pitch is a WEAK attack over the HELD bass, and that is where the style puts
its dissonance: 125 of 968 (12.9%) at a four-bar phrase close and **28 of 110 (25.5%) at
the penultimate bar, where it all but ties the major third (29 of 110) as the commonest of
the twelve classes** -- the 4-3 suspension into the cadence. No other refused class reaches
8% there, which is why this is a partner and not a band. Corroboration from inside the
codebase: the walk family's own span-close guard (`gait_walk_line._first_legal_bass`,
`if last and (close_midi - m) % 12 in PIECE_PERFECT_SEMITONE_CLASSES`) has always refused
only the PERFECT interval, never the fourth. The gait's extra consonance clause is the
outlier.

**Scope, fixed by P3's failure.** At a span OPEN `seam_mel_midi` IS `mel_midi`, which the
off-seam consonance guard has already judged, so admitting the fourth cannot reach that
position -- and the measurement says it should not: Bach's phrase-opening downbeat is a
THIRD 38.9% of the time and perfect only 23.3%, so the engine's imperfect force there sits
with his own majority. **The over-strictness is at the span CLOSE alone.**

**The negative result, recorded rather than quietly dropped: the PERFECT force must stay,
and it IS stricter than Bach.** It refuses 279 of 968 (28.8%) of his phrase closes over a
held bass, 22 of 110 (20.0%) of his penultimate bars and 356 of 1531 (23.3%) of his phrase
opens. It stays because it is the anti-parallel proxy and the fix sketch's step 2 is NOT
reachable from the span renderer: `driver_pipeline._render_cadences` runs AFTER
`model.render_body`, and `render_cadence` takes no `placed` argument, so neither side of
the seam can see the other's verticals. Making the real check means reordering the driver's
render stages for every genre. Do not attempt it from inside `src/gait/`.

### BUILT, RUN, AND STOPPED -- Bob refused, and the bar he named worst is this bar

The change was made (`_SEAM_INTERVAL_CLASSES` = the imperfect consonances plus
`PIECE_FOURTH_SEMITONE_CLASS`, replacing the two conditions `seam_iv in
PIECE_PERFECT_SEMITONE_CLASSES or seam_iv not in _CONSONANT_ABOVE_BASS`), the two #0362
fixtures it dissolves were re-aimed onto a G5 seam note where the same positions are
octaves, two must-reject fixtures were added, `tests/gait_test.py` went 21 passed, and the
confirming compose -- `bourree --home-key C --seed 2003`, the finding's own genre -- gave
18 bars, 98 notes, **0 errors, 0 warnings**. Both long spans closed on the admitted fourth,
bar 7 C5 over G2 and bar 16 C5 over **G1**, the very bass the #0362 session recorded as
refused "because ... G [is] a fourth under the seam". By the checker it was a clean win.

**Blind Bob read the error-clean piece and returned NOT FIT TO AUDITION, naming bar 16 the
single worst moment**: *"the one place where the piece repeats itself verbatim and blows
its own texture apart -- E5 over G1, nearly four octaves of empty air."*

**Bar 16 is the bar this change moved, in the direction it moved it.** Under the old rule
the line search took `C3, E2` into the close (recorded in #0389's own repro note); under the
new one it takes `C2, G1`, and the widest outer interval goes from 36 semitones to 45. The
candidate set at that slot is exactly `[G1=31, G2=43, G3=55]`, and the per-beat ranking
picks G1 because it is **two semitones nearer** the previous bass than G2. Nothing in the
ranking sees the register.

**That is #0389's root, not this one.** The admission is right by the corpus; the
consumer of the wider set is blind. Widening a candidate set in front of a register-blind
ranking is how a measured improvement becomes an audible regression, and Bob is the gate
(ruling 2026-09-21), so the change ENDS here. The code is reverted; only the docstring now
records that the fourth's refusal is known to be stricter than Bach and deliberately kept.

**`blocked_by: [389]`.** When the per-beat preference can see the line's register, re-apply
this change exactly as specified above and re-run blind Bob on bourree C/2003. The corpus
work is DONE and banked in the tables above -- do not re-measure it.

**What the next session must NOT do:** relax the consonance clause on its own (measured
here, refused by Bob on the finding's own repro); relax the PERFECT force from inside
`src/gait/` (the real check needs the driver's render order); or narrow the newly admitted
set by hand to dodge bar 16 (that is reaching for a knob to silence a reported fault).

### Chaz, on Bob's other three complaints (none of them this finding)

- *"It brakes every single bar ... twelve of eighteen bars do exactly this, in exactly the
  same place"* and *"bars 13 and 14 are the same bar twice over; bars 15-16 are bars 6-7
  again"*: `PeriodicModel.build_spans` draws ONE `GaitVariant` per piece and stamps it on
  every figuration span, so `gait_rhythm._phrase_rhythm` writes the same cells and the same
  `cadence_cell` in every span. **#0403**, open, measured.
- *"The bass thumps the same note twice a bar ... in twelve of them the second is the same
  pitch as the first"*: `_gait_bass_candidates` ranks the root first and then by nearness,
  and with `harmonic_rhythm: bar` both strong beats of a bar sit under one chord. **#0389**,
  open, with its unconditional-demotion fix already REFUTED.
- *"Bars 15-16 the texture falls into a hole"*: bar 15's G1 is an INTERIOR slot of the
  bars 10-16 span and is unchanged by this finding; it is the same register blindness as
  #0389. Only bar 16's second slot moved here.

Instrument: `output/f0398_measure/measure_gait_seam.py` (gitignored with the rest of
`output/`; the tables above are the durable record).

## Resolution -- wontfix: the seam rule is dance-only code, and the dances stay shelved

Closed by the operator's 2026-09-21 shelving ruling (*"it's still generating hornpipes and
bourrees, tell it to stop that"*), the same ruling that closes
`archive/0372-render-surface-opt-in-cannot-be-taken.md`. **No dance was composed to close
this.** The route is a reachability trace of this finding's own root, taken independently of
#0389's -- this Resolution does not rest on that one.

**Which half was tested: where the seam rule LIVES, not where Bob heard it.** This finding's
root is two code sites, both named in its Repro: the `seam_mel_midi` branch of
`gait.gait_bass._gait_bass_candidates`, and the two `seam_mel = ...` assignments in
`gait.gait_span._bass_beats`. Traced by grep on `s/f0403-shelve`:

- both symbols are private to `src/gait/`; `gait_bass` and `gait_span` are imported only by
  `gait.gait_renderer`, `gait.gait_span` and `gait.gait_dev_span`;
- `src/gait/` is entered from outside at five sites and only ONE is a body path,
  `src/composition_model/periodic.py:52` -> `render_gait`. The four `surface/*` importers
  take the leaf helpers `_strong_beat_offsets`, `_nearest_chord_tone` and
  `_walk_melody_pitches` only, and none of them touches a seam;
- `render_gait` has exactly one production caller, `periodic.py:353`;
- `periodic` is in `legal_forms` in `data/taxonomy/legality.yaml` for exactly four occasions
  -- sarabande (line 149), minuet (150), bourree (151), hornpipe (152); the other five
  `periodic` matches (lines 27, 32, 34, 35, 36) are inside the retired-occasion COMMENT
  block. All four are shelved dances.

So the seam rule cannot fire in `prelude`, `invention`, `sinfonia`, `duetto` or
`cello_prelude`, and it cannot be re-verified without composing a dance -- which its own
step 4 requires (*"compare the realised seam intervals over a seed sweep with Bach's"*).

**The one shared thing this finding touches, checked and NOT taken.** Its fix sketch step 2
wants the span renderer to see the abutting cadence stamp's first vertical, which means
reordering `driver_pipeline._render_cadences` against `model.render_body` -- shared plumbing
that seats every genre. The finding already forbids that route from inside `src/gait/`
(*"Making the real check means reordering the driver's render stages for every genre. Do not
attempt it from inside `src/gait/`"*), and taking it would be a change to live code made
solely to serve shelved code. Not taken. The shared module is untouched and stays clean.

**`blocked_by: [389]` is discharged, not inherited.** #0389 is closed `wontfix` on the same
shelving, so the register-aware ranking this finding waits on will not be built. That is a
reason this finding cannot proceed, not the reason it closes: it closes because its own root
is unreachable from every live genre.

**What is banked for a future un-shelving** -- the corpus work is DONE, do not re-measure it:
Bach's 113 two-actuator barred dance movements over nine genres, position A (span->cadence
seam) perfect 28.4% / fourth 8.8%, over a held bass 31.1% / 10.4%, penultimate bar
20.0% / 25.5%; position B (cadence->span seam) phrase-opening downbeats perfect 23.3%,
thirds 38.9%. The rule is a SPINE (refuse the perfect classes, kept as the anti-parallel
proxy) plus ONE partner (admit the fourth), at the span CLOSE only -- P3 failed and fixed
that scope. And the hard stop stands: the admission was built, composed error-clean, and
blind Bob returned NOT FIT TO AUDITION naming the bar the change moved, because widening a
candidate set in front of #0389's register-blind ranking is how a measured improvement
becomes an audible regression.

**Still do NOT do, if reopened:** relax the consonance clause on its own; relax the PERFECT
force from inside `src/gait/`; or narrow the newly admitted set by hand to dodge bar 16.
