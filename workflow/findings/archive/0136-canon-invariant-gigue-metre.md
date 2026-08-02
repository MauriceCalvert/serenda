---
id: 136
slug: canon-invariant-gigue-metre
severity: low
scope: src/composition_model/imitative.py, data/genres, data/taxonomy/legality.yaml
rules: []
blocked_by: []
disposition: implemented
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

**gigue blocker 1 (km running heads) -- FIXED 2026-07-17.** The metre-relative
head engine (`docs/Tier4_Specs/gigue_0136_closure.md` Change 1) makes a head rhythm
a metre-agnostic proportion and, STARVATION-GATED, down-scales each ratio onto the
metre's grid only where the authored catalogue is empty -- so `running` yields six
6/8 heads (total 3/8) where it formerly hard-asserted, while every 4/4 genre and the
6/8 siciliano are byte-unchanged (no blind global add; no per-metre variant). The
gigue now ships as an IMITATIVE 6/8 preset (`data/genres/gigue.yaml`, `answer_interval
8`) and composes real 6/8 subjects. The dominant residual fault was NOT the parallel
the finding predicted but a voice-0 register seam-leap -- finding
[#0160](archive/0160-ricercar-voice0-register-overflow.md), now fixed (opening-seam
reseat). With both, the gigue is **7/8 clean** (G major, seeds 42-49).

**Still open:**
- **gigue blocker 2 (development parallel).** The one remaining gigue fault (seed 47,
  an episode sustain-straddle `parallel_perfect`) is split to finding
  [#0167](0167-imitative-development-sustain-straddle-parallel.md): route the imitative
  development through `find_pair_parallels` (Change 2). Ear-gated (re-auditions the
  imitative corpus); the gigue is auditionable at 7/8 without it.
- **canon.** Unchanged: a strict-imitation invariant (fixed temporal distance +
  interval between the two voices for the whole piece) is a genuine new generation
  mode on the imitative model (voice 2 mechanically derived from voice 1), not a
  bolt-on constraint. Kept in `legality.yaml`, no preset.

## Skipped 2026-07-19 (overnight run) -- canon is a large new generation mode, not an overnight change

Skipped: the remaining half of this finding (canon) is a genuine NEW generation mode, too large to
build unattended within the way_of_working discipline, and the batch order scoped it "attempt only if
time remains, else skip + diagnose." A canon is strict imitation at a FIXED temporal distance and
interval: voice 2 is MECHANICALLY DERIVED from voice 1 for the whole piece (a dux/comes lock), which
the imitative Form's free subject/answer development does not and cannot express as a knob. Building it
means a new composition-mode contract (the derived-voice generator + its feasibility: a strict canon
constrains the harmony so tightly that not every subject admits one, so the subject generator and the
canon distance/interval must be co-designed) plus its falsifiable invariant checker (voice 2 == voice
1 shifted by the fixed distance/interval, everywhere). That is a focused build session, not a queue
sweep item. The gigue half of this finding is already largely closed (blocker 1 metre-relative heads
FIXED 2026-07-17; gigue ships 7/8; the residual development parallel is split to #0167, itself skipped
this run with a diagnosis). Left open for a dedicated canon build.

## Resolution (2026-08-01) -- the canon half is BUILT; both halves now closed

`--genre canon` and `--occasion canon` both resolve and compose. The `FileNotFoundError` repro
is closed.

### The invariant, which is what this finding actually asked for

`src/canon/canon_invariant.py` states strictness as a **BIJECTION, not a sample**: the multiset
`{(onset + distance, pitch + interval, duration) : dux note}` must EQUAL
`{(onset, pitch, duration) : comes note}`. Every underived sound and every unrealised derivation
is a breach, so a comes deviating by one note fails in both directions at once. Fractions
throughout, no tolerance. It **gates every compose** -- `CanonModel.render_body` asserts zero
breaches on the notes it just built, so a canon that is not strict cannot leave the model.

Five reject fixtures, each mutating a real strict canon: comes off by a semitone (the case this
finding names), off by a beat, changed duration, a note dropped, a note added. Plus a negative
control and a check that the SHIPPED genre is strict. 32-piece sweep (8 keys x 4 seeds):
**0 errors, 0 breaches**, 11 `exposed_second` warnings (D012, never gates).

### The feasibility problem is real at the NOTE and false at the PIECE

This finding predicted that "a strict canon constrains the harmony so tightly that not every
subject admits one", and the co-design it asked for is exactly what dissolves it. Two conditions,
both stated as DATA and both enforced by a refusing gate: the interval must be a whole number of
OCTAVES (the derived voice's pitch classes stay in the local scale, so no chromatic warrant is
needed), and the distance must equal the harmonic ground's PERIOD (the comes always replays its
model over the same chord).

Measured over 32 pieces / 3,184 dux notes: **10.5% of candidate seats refused, 33% of notes could
not take their first-choice seat, 45 notes had exactly ONE legal seat -- and 32 of 32 briefs
admitted a canon on the FIRST subject drawn.** The constraint bites hard note by note and never
fatally piece by piece. The refusal path is real and was OBSERVED firing: an earlier over-strict
gate (consonance at every shared instant) refused all 8 subjects with the loud message naming the
fix. That is L021 working, not a retry loop dressed up.

### Additive, proven 88 of 96

Baseline captured before editing and re-captured after in one checkout, compared as exact note
lists: **88 pairs compared, 88 identical, 0 moved**, including the heaviest genres (bwv1054 at
2,765 notes, fughetta, fugue, gigue, fortspinnung, wtc_prelude).

**The hole is reported rather than papered over**: 8 imitative pairs could not be re-captured
because the machine entered a state where `subject_generator.generate`'s ThreadPoolExecutor
livelocks -- 65-75 live threads at near-zero CPU, with even OS-level timeouts failing to fire.
`gigue|42` composed in 154s earlier in the same session WITH the change in place and byte-matched
its baseline, then would not complete in three later fresh processes. That livelock is
pre-existing and deserves its own finding.

### What ships, and what does not

ONE canon shape: distance 4 bars over a 4-bar I-IV-V-I ground, octave below, 4/4. **A canon at
the fifth is REFUSED by design** -- it would need real/tonal answer mutation on the derived voice,
which would stop the comes being mechanically derived and so stop it being a canon.

NOT auditioned. `output/canon/` holds `canon_C_42`, `canon_Am_13`, `canon_G_101`. The technical
read is 0 errors and strict by the invariant; whether two rotated rhythmic cells over 20 bars read
as authentic or as monotonous is the ear's call, not mine.
