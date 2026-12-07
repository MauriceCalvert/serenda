# The prelude break plan — form as the break of the figure

**Status: DESIGN, 2026-09-15, after one adversarial pass (five lenses: rulings, code seams, analysis
facts, corpus, operator taste). Step 0 (the mine) RUN 2026-09-16 -- its falsifier FIRED on the
far-point anchor and the placement principle in §5.1 is amended below; see §5.2 *Outcome*. Step B3
(the half-bar clock) BUILT on branch `s/prelude-b3` 2026-09-16 and STOPPED at the Bob checkpoint: its
structural predictions held and its realisation made new faults -- §5.3 B3 *Outcome*; MERGED to master by
operator ruling the same day ("commit, merge, ff, prune"), its three fault classes the next work. The operator's ear
APPROVED `preludes3` the same day; the three fault classes were re-measured from the corpus and redesigned as the
B3 REFIT (§5.3 *B3 refit*, prediction §5.5 row 7b), BUILT on `s/prelude-b3-refit`: it removed the three classes
and the hard stop fired on its follow-on faults (the second chord under-stated, strand collision, within-bar
repeats, downbeat tritones) -- §5.3 *B3 refit Outcome*; delivered as `preludes4`, which the operator's ear
APPROVED the same day, and MERGED on that ruling. The follow-on faults are the next B3 work. 2026-09-25:
A3 REVISED -- a drawn swell never diminishes; its density event (a second voice running a figure of its
own) is the next build, A3b; a first design lifting the free peer was refused by Bob and archived (§5.3
A3 REVISED, §5.6 item 6).**

*(Corrected 2026-12-07: the `praeludium` genre was deleted on 2026-11-25 (operator: "delete praeludium
entirely", d762c8905), and with it the `fixed_leaping_bass` contract, the `spun_leapbass` family and its
drawn-bass planner (design C), the `leaping_bass_2v` preset and the `figure_entry: voice_led` key. The swap
dialogue is the one built contract (`device_schedule/device_schedule_contract.py`,
`common/constants_two_voice_contract.py`). Every statement below that a leaping bass or a praeludium is LIVE
is the record of that line's life between 2026-09-16 and 2026-11-25. A3b's co-run (`realizer/spun_corun.py`)
and the B3 half-bar clock and refit are live on `prelude`.)*

Written against the five preludes the operator
auditioned (`d:\downloads\serenda\preludes`, seeds 1–5, master `1d5d4fbf`) and his verdict: *"they
are all cut from the same cloth and each on its own has little variety, very predictable."*

This is the "break-is-form development — its own spec" that `prelude_subject_spine.md` named as the
live next piece on 2026-08-15 and that was never written. Where the first draft claimed a mechanism
existed and the code says it does not, this version says so; §5 separates what is reachable on
existing seams from what is new machinery, and names the first follow-on fault of each.

---

## 0 · The verdict

The prelude engine is a **tiling machine with a two-verb break vocabulary**. It draws one bar-figure
(from a corpus-wide pool in which the five auditioned pieces drew a pedal exercise, a gigue, a
fantasia, a trio-sonata movement and a concerto transcription), re-seats it once per bar on a
one-root-per-bar walk for a 15-bar opening block that every piece shares, hands it to the bass for
exactly one bar every few bars, halves its note-values once at the tonal far point when the journey
has one, doubles them once before the close, and cadences. Between pieces only the key, the metre,
the bar-figure and a one-to-four-device tail change. Within a piece the running voice's contour is
the opening bar's contour in 43–78 % of bars, the piece holds 4–7 distinct bar-contours and 2–6
distinct bar-rhythms in total, and the running voice's note count per bar holds one value for 60–80 %
of bars, changing only by halving or doubling at the far-point panel, the relief bars, the bass turns
and the close.

Bach's motion prelude is the same monothematic Fortspinnung shape — one short head, re-entered over a
harmonic journey, one terminal cadence — but **its form is the break of the figure**, and the four
ideals break four different ways: a terminal seam where the bass doubles its onsets (BWV 850), a
currency staircase triplet → sixteenth → thirty-second (856), a density swell in which the figure
migrates from the treble into the bass (860), a mid-piece contrapuntal loosening (865). Across the
20-piece motion slice, 16 pieces carry at least one such event outside the closing window and four
carry none. The engine has one break, in one place, in the pieces whose journey leaves home, and
none otherwise.

The fix is a **per-piece BREAK PLAN** — the two-voice contract, the figure, the harmonic clock, the
break event at its musical anchor, and the close — drawn from a mined alphabet and handed to the
device walk, which realises inside it. That completes the subordination `harmonic_journey_spine.md`
§4 ruled and left unbuilt. The adversarial pass showed that only part of it rides seams that exist;
the rest is new machinery, listed as such, and the build order puts the operator's named texture
first because a different two-voice contract is a different piece, not a variant.

---

## 1 · The five preludes — what was heard, measured

Read from the `.trace`, `.brief`, `.artefacts` and `.note` files; every number below was reproduced
independently by the facts lens. Contour identity is the running voice's per-bar semitone-interval
sign pattern; "head" is bar 1's. The running voice is the track with more onsets in the bar
(equal-onset bars counted soprano-led: F_2 b20, Bb_3 b15, Bb_4 b21). "Running share" is the share of
all notes with duration ≤ 1/16.

| piece | key · metre | bars | device walk | cell drawn from | head-contour bars | distinct contours | distinct bar-rhythms | soprano-led | running share |
|---|---|---|---|---|---|---|---|---|---|
| Bb_1 | Bb · 4/4 | 29 | trade 15 · imitate 4 · modulate 2 · seq.down 3 · seq.up 3 · close | **BWV 598 "Pedal exercise (perhaps by C.P.E. Bach)"**, 16 × 1/16 | 20 / 28 | 4 | 4 | 24 / 28 | 0.81 |
| F_2 | F · 3/8 | 23 | trade 15 · seq.down 3 · seq.up 3 · close | **BWV 827 Fantasia**, 6 × 1/16 | 18 / 23 | 4 | 2 | 19 / 23 | 0.68 |
| Bb_3 | Bb · 6/8 | 23 | trade 15 · seq.down 3 · seq.up 3 · close | **BWV 814 Gigue**, 6 × 1/16 (half a bar, stated twice) | 10 / 23 | 7 | 6 | 19 / 23 | 0.70 |
| Bb_4 | Bb · 4/4 | 21 | trade 15 · imitate 4 · close | **BWV 530 trio sonata**, 8 × 1/16 (half a bar, stated twice) | 14 / 21 | 4 | 4 | 18 / 21 | 0.67 |
| Eb_5 | Eb · 3/4 | 25 | trade 15 · seq.down 3 · seq.up 3 · modulate 2 · close | **BWV 982 Allegro (concerto arrangement)**, 12 × 1/16 | 15 / 25 | 6 | 5 | 20 / 25 | 0.81 |

Running-voice onsets per bar, in order (the rhythmic shape of each piece, whole):

```
Bb_1  16 ×19 | 32 ×4 | 16 | 8 ×4
F_2    6 ×18 | 3 ×3 | 6 | 3
Bb_3  12 ×11 | 7 ×4 | 24 | 12 12 | 6 ×3 | 10 6
Bb_4  16 ×4 | 8 | 16 ×5 | 8 | 16 ×5 | 8 ×3 | 24 | 1
Eb_5  12 ×15 | 24 | 12 ×5 | 6 6 | 11 9
```

What the ear meets:

- **One shape, every bar.** The same bar-figure, re-seated on the next chord. In Bb_1 it is the
  pedal exercise's upper-pedal oscillation — one chord tone struck on every other sixteenth,
  re-seated each bar (D6 in bar 1) — for nineteen bars. Two of the five cells (530, 814) are half-bar
  cells the tiling already states twice per bar, on one root: sub-bar re-entry exists mechanically;
  it re-enters a literal repeat on the same chord.
- **The same opening block.** `D.trade` for exactly 15 bars is the first device of all five (the
  grammar's other opener, `D.pedal`, is forbidden as a start), and its swap schedule hands the
  figure to the bass for **exactly one bar** at a time — an interruption, not a migration.
- **One chord per bar, always** (`body_max_root_run: 1`; the brief's `harmonic_rhythm` is inert here).
- **The same rhythmic events.** In the three seeds whose journey leaves home (Bb_1, Bb_3, Eb_5) the
  figure's note-values halve at the tonal far point — a 32nd flurry three-quarters through; F_2 and
  Bb_4 never leave home and get no flurry. All five double the note-values in the last block (an
  eighth-note wind-down), and Bb_4 additionally carries the periodic augmented relief bars (5, 11,
  17). Then a two-bar retrieved final.
- **The same second voice**: the moving-peer counter-line under every trade and imitate block, the
  parallel-sixth shadow under every sequence, the held support under every modulate.
- **The same currency world**: all five drew 16ths (the 8th world is drawn at 24 % when both
  currencies have a seatable cell; seeds 1–5 did not draw it).

The companion figure (`planner_authority.md` §13) is scheduled on every 15-bar ground but appears in
two of the five (Bb_3 b12–15; Eb_5 b6–8 and b14–15): `device_schedule_seat.seat_spun_cell` drops it
**by documented policy, untraced,** when the first distinct seatable cell is not at the piece's
currency — and the trace labels every spin bar `F.subject`, so even where the companion runs the
trace does not say so. A prelude planned to alternate two figures runs one, and nothing reports it.

---

## 2 · Root cause — six pins on one engine

Each pin is a place where the design fixes a value the corpus varies. Together they are why every
seed is the same piece in a different key. Every seam below was confirmed at file:line by the seam
and facts lenses.

**P1 — Material.** `motion_preludes_cells.yaml` is built corpus-wide (`tools/corpus/build_prelude_cells.py`,
81 cells): 10 come from preludes; the rest are menuets, gigues, bourrées, chorales, arias, Goldberg
variations, concerto transcriptions and a pedal exercise. The five auditioned pieces drew none of the
ten. The 2026-08-19 widening was right to refuse a four-cell pool (and the tool records why: the
motion slice alone yields 8 figures under the soprano-only mine); it admitted the whole corpus to get
there. Three of the five drawn cells are whole-bar statements (598, 827, 982); two are half-bar
cells tiled twice on one root.

**P2 — Development vocabulary = {transpose, swap, halve, double, relief}.** `develop ∈ {state,
descend, ascend}` is transposition; the carrier swap changes the hand; `transform_block_cell` halves
or doubles durations; `stamp_relief_bars` augments a drawn few bars. Nothing else reaches the surface:

- `device_schedule_figure_schedule.bar_figures` returns `["F.subject"] * bars` for every spin
  device; `draw_figure` (the weighted figure draw) has no production caller.
- `base_recipes.yaml` gives every spin device `expands: {F.subject: 100}`.
- The mined figure overlay in `motion_preludes.yaml` — F.scale (342 cells, 20 pieces), F.arpeggio
  (197), F.osc_axis (215), V.neighbour (320), V.turn (44), F.trill (252) — is loaded, validated and
  never drawn. `realize_plan.vm_figure_bars` claims every spun family as `state_subject × bars`
  (whole-span delegation to the spun engine); only `broken_chord` is ever reached, via the pedal's
  F.arpeggio (`realize_span.py:133`); `scale`, `oscillate` and `hold` have no production caller.
- `planner/cell_transforms.py` carries invert, retrograde, lift_rest, drop_anchor, step_run,
  ornament, subdivide. Their only callers are `derivation_scheduler.py` / `derivation_pool.py`, whose
  Form `prelude_derivation` was deleted under the D3 roster cull (`composition_model/__init__.py`
  records that `vm_migration.md` S5.6 names the genre line that restores it). Only augment/diminish
  are live. [Since: B2 made the others live through `cell_derivations`; `ornament`, the derivation
  modules and `material_ledger.py` were deleted at the parts core's K3, address-or-delete.]

**P3 — Break grammar = one event, one place, when the journey allows it.** `plan_and_sustain_climax`
diminishes the cell at the far-point block if that block is ≤ 6 bars, ends by 0.75 of the span, sits
in a key away from home and its peer is not a moving peer; it augments the last block if ≤ 4 bars.
A piece with a far point gets the same event at the same relative bar; one without gets none. The
events the ideals actually use — migration, loosening, seam, staircase — do not exist.

**P4 — Two-voice contract = one, plus a walking pedal.** The moving-peer dialogue with 1-bar bass
turns. Soprano-led 80–86 % of bars in all five; Bach's two-voice clavier bars are upper-busier 60.6 %,
lower-busier 26.7 %, equal 13.6 % (`constants_two_voice_texture.py`); 7 of the 20 motion preludes
open treble-led and later reach a body window where the bass out-onsets the treble (14 have such a
window somewhere; 860 inverts 86:34 → 70:85 at its climax). `D.pedal` renders rung 0, but its bass
is drawn walk 93 % / drone 7 % (`realize_companion_draw.py`), so the "held pedal" is mostly a
walking bass under an arpeggio. BWV 850 — one of the operator's four named ideals — is not a dialogue
at all: one unbroken running line over a bass that strikes one leaping harmony note per beat, 4:1,
no swap. The opening dossier calls that texture *"the sharpest gap of the three"*; no figure family
renders it, and neither does the interlocked bass engine of 865.

**P5 — Harmonic clock = one root per bar.** `plan_phrased_body(max_root_run=1)`; the bar is the
unit at every link (the phrase plan, `FigurationSpec.progression`, the ISA's `len(progression) ==
bars`, one grid proto per bar, and `spun_gesture` reading one slot per bar). Half-bar slots exist
only as applied-dominant blooms, and the figure never sees them. *(B3, 2026-09-16: a duple-metre
`prelude` now splits a plain bar at its half and the figure re-seats there; §5.3 B3.)* The motion slice turns 1.2 (850) to
5.5 (856) chords per bar — the dossier's chord-row counts index density only, its key-area labels
are near-floor confidence, but the contrast with a flat one-per-bar is not in doubt.

**P6 — Form = the device walk.** `walk_schedule` starts `{D.trade: 16, D.pedal: 4}` with the
dominant `D.pedal` forbidden as an opener, so 100 % of pieces open on a 15-bar `D.trade`; the tail
is one to four devices drawn from the bigrams. The journey spine sets keys and forces block seams,
but no layer plans **what happens to the material** in each phase — `harmonic_journey_spine.md` §4
named the device-tiling/phase alignment as "the genuine architectural change" and it is unbuilt.

Two prior conclusions this analysis overturns, stated so they are not re-argued:

- `harmonic_journey_spine.md` §2's calibration ("the monotony is harmonic, not bar-shape … this
  de-prioritises lead transformation") was measured on a seed whose contour turned over via the
  harmony. The journey landed; the operator's ear now reports the residual, and §6 item 3 says what
  to do then: *"mine this only if, after the journey lands, the ear still wants germ development."*
- `build_prelude_cells.py`'s retained corpus-wide pool (operator ruling 2026-08-19) is overturned on
  this evidence: five seeds, zero prelude figures drawn. A pool three-quarters non-prelude is not
  cross-seed variety; it is a different repertoire.

What is NOT a blocker any more, and what still is: `chord_not_stated` has been a **warning** since
2026-08-26 (the gate that deferred 0330's Stage 1), but 0330 itself is WONTFIX by operator ruling and
its Lever 3 was rate-bounded to about one piece in five; the figure stays dense (2026-08-15) and
rhythmic variety lives in the break, not the cell.

---

## 3 · The corpus fact — what a motion prelude is

Sources: `data/mined/motion_preludes/{form_dossier,opening_dossier}.md`, `form/*.txt`,
`tier2/*.txt`, `prelude_journey.yaml`; `planner_authority.md` §13.1 (96 preludes);
`bach_prelude_grammar.md`. The corpus lens re-derived every number; corrections are folded in.

**3.1 The shape is right.** All four ideals are through-composed monothematic Fortspinnung over a
harmonic journey (slice median 8 key areas, ~3 bars each; 856 itself has 4), no second theme, no
reprise, exactly one terminal cadence, a terminal density collapse over the last 2–3 bars. Three of
the four re-enter a short head at sub-bar offsets (860 every 0.5 wn, 856 every 0.75 wn); 850
re-enters a 1.25-wn head every 0.5 wn — overlapping statements, longer than its bar; 865 re-enters
once per 9/8 bar. The engine already has the skeleton (spine, continuous flow, appended close).
**The sameness is not the skeleton; it is that the skeleton is filled identically.**

**3.2 The break IS the form** (form dossier, figuration_type lens, a four-piece read: *"in a
one-figure prelude the break IS the form. Four distinct break-grammars appear, one per piece"*):

| BWV | the break | the corpus signal |
|---|---|---|
| 850 | **terminal seam** — figure rigidly invariant for 28 bars, then the bass doubles its onsets for four bars, then the currency dissolves into the close | treble:bass 64:16 every window from b5, 64:32 at b29–32, then 54:9 |
| 856 | **currency staircase** — triplet → 16th → 32nd climax → collapse (with a dip at b5–8) | curr 0.0417 → 16th → 0.0417 → 32nd; n/bar 47 → 35.5 → 51 → 53.5 → 19.8 |
| 860 | **swell with migration** — density and voice-lock rise monotonically and the figure moves into the bass at the climax | 86:34 → 70:85; homo 0.28 → 0.69 |
| 865 | **contrapuntal loosening** — voices de-lock to their most independent at the homorhythm minimum over a chromatic bass, then regather (the dossier's "widest compass" is wrong on its own digest: b17–20 is the fourth-widest of seven windows) | homo 0.61 → 0.30 at b17–20, bass A♯ |

Contrast between sections, in the four-piece dossier's reading, is carried by density, homorhythm,
register and key area — never metre, never tempo, and among those four only once by currency. The
events sit at musical anchors: the swell, staircase and migration crest at the tonal far point
(b13–16 of 18–19 bars); the loosening at the homorhythm minimum / far point; the seam in the
dominant-preparation window immediately before the close.

**3.3 The break alphabet over the whole slice.** A read of the 20 pieces' 4-bar form windows
(closing window dropped; swell = late peak ≥ 1.25 × opening density; migration = treble-led opening
with a later bass-heavier body window; loosening = homorhythm falls ≥ 0.25; seam = last body
window's bass onsets ≥ 1.6 × the body median; currency change = any change of fastest currency
between body windows):

| event | pieces | share |
|---|---|---|
| currency change between windows (any) | 899 856 861 863 847 888 871 872 925 937 | 10 / 20 |
| — of which a sustained gear change (held ≥ 2 windows or ending at the far point) | 856 863 847 888 (871) | 3–5 / 20 |
| carrier migration | 860 861 863 868 872 901 925 | 7 / 20 |
| density swell | 860 863 868 821 899 865 | 6 / 20 |
| loosening | 847 865 888 872 | 4 / 20 |
| terminal seam | 850 872 | 2 / 20 |
| **flat (no event outside the closing window)** | 846 927 866 851 | 4 / 20 |

Six of the ten "currency change" pieces are single-window flickers to sub-32nd ornaments; 872's four
events are one sectional texture change at bar 25 counted four times; 866's only event is a closing
64th cadenza, the toccata class §4 excludes. So pieces carry 0–3 events, the modal prelude one or
two, a fifth none. **This 20-piece table fixes the alphabet's SHAPE, not its rates:** the same rule
on the 96-file preludes slice gives staircase 72, migration 49, swell 51, loosening 17, seam 6, flat 9
— the rates move by up to 2.5× with the population, and a 2/20 seam rate is not estimable. The mine
(§5.2) names its population.

**3.4 The figure is not one bar.** `planner_authority.md` §13.1: the most-common bar-shape covers
13 % of the median prelude's figure bars; 6 of 94 preludes hold one dominant figure across all
quartiles; the opening figure's median contiguous run is **one bar**. The 846-type mono-figure
prelude is the 6 % tail — and it is 846's transparent arpeggio over a slow bass, which the engine
also cannot produce (P4). The operator excluded that type from his ideals
(`prelude_subject_spine.md`).

**3.5 The second voice is a contract, drawn per piece.** Opening dossier: carrier-swap
Fortspinnung (856, 860), fixed-division leaping bass (850), interlocked pedal-oscillation bass
engine (865). `bach_prelude_grammar.md` rungs 0–4. The engine renders rung 3 (`D.trade`) and rung 0
as a walking/held pedal (`D.pedal`, never an opener); the leaping bass and the interlocked engine
are absent. *(Since built and since deleted: the leaping bass at B1a below, as 850's every-beat strike, was
live on every praeludium until the genre's deletion on 2026-11-25. The parts core's M1w built a bass drawn per piece from a hull of three Bach keyboard-prelude
bass models under a running figure, and did NOT enable it: Bob refused both blind reads, B1 below,
`figure_memory.md` S4.2 "M1w".)*

**3.6 The harmonic clock.** Chord turnover 1.2 / 2.5 / 2.5 / 5.5 per bar (850 / 860 / 865 / 856;
chord rows index density only); key-area rate near one per bar in the tour pieces (labels
near-floor confidence). *"Harmony moves on the figure, key moves on the phrase."*

---

## 4 · What the goal requires that the engine does not address (CLAUDE.md § Designing)

- **G1 — a piece must EVOLVE, not tile.** One planned break event (or two, or none, at the mined
  rate) at a musical anchor, realised as a real change of texture, weight or currency; not a fixed
  halving at a fixed place.
- **G2 — pieces must differ in KIND, not in costume.** The two-voice contract, the harmonic clock,
  the break event and the currency world drawn per seed from the alphabet, so two seeds can be a
  toccata over a leaping bass and a swap dialogue that migrates into the bass.
- **G3 — the material must be PRELUDE material.**
- **G4 — the operator's named textures (850, 865) must be reachable.**
- **G5 — additive.** `D.trade`, the dialogue peer, the spine, the companion, the currency draw and
  the register authority stay; the break plan sits above them and the new textures beside them. One
  default changes (the universal climax diminution becomes a drawn event) and is an explicit
  decision (§5.6 item 6), not a silent replacement.

What this does **not** address, stated so it is not oversold:

- **Memory and a second idea.** The operator's 2026-07-21 reading of BWV 926 — a derivation tree in
  which bar 14 *recalls* bar 10, and two distinct ideas A + B — is not served. E5 gives a figure
  *derived* from the head per phase (related material), not recall of an earlier bar, and the
  material ledger is not consumed. No ruling supersedes that direction; the `prelude_derivation`
  Form was deleted in the VM roster cull, not by a verdict on the music, and `vm_migration.md` S5.6
  names its restore line. §5.6 item 7 asks whether the break plan and the derivation tree are one
  thread or two.
- Harmonic colour and chromaticism (`planner_authority.md` §10, #0384); interior-cadence
  confirmation of the journey; the provisional length window (#0385); the free/praeludium with
  15+ note-length classes (0330's honest ceiling — a different Form); three voices.
- A sub-bar HEAD re-entered on its own clock independent of bar tiling (850's 1.25-wn head every
  0.5 wn, 856's 0.31-wn head every 0.75) — a statement model the tiling engine cannot express and
  no element below builds.

---

## 5 · The design — the BREAK PLAN

### 5.1 Principle

A prelude's form is the break of its figure. The planner draws, per seed and before any device is
walked, a `BreakPlan`:

```
BreakPlan
  contract   ∈ {swap_dialogue, fixed_leaping_bass, interlocked_bass_engine}   # the two-voice texture
  figure     : a prelude-provenance cell (+ a derived companion per phase), at the drawn currency
  clock      ∈ {bar, half_bar}                                                 # harmonic turnover class
  events     : 0..2 of {migration, staircase, swell, seam, loosening}, each with its anchor
  close      : the terminal collapse (universal), seam-intensified when `seam` is drawn
```

The event KIND and COUNT are drawn per piece at the mined rates (R4: *where the corpus measures
that Bach does X at frequency Y, the planner draws X at Y*); their PLACEMENT was to be by musical
anchor — the tonal far point, the dominant-preparation window. **The step-0 mine refuted the far
point** (§5.2 *Outcome*: 5 of 14 event pieces crest there, under any of three key-distance readings).
What the corpus does state is a characteristic POSITION per event kind — migration in the first half
of the span, swell / staircase / loosening around the second-half centre, the seam in the last body
window — stable across the 20-piece and the 91-piece populations (`break_grammar.yaml`
`crest_fraction`). The anchor is therefore the kind's mined crest position, snapped to the nearest
block seam or journey-phase boundary so an event still lands on a structural joint. That is the
musical reason `planner_authority_rejected.md` §3 demands (*"a per-PIECE random draw of which bars
get a musical event … the switching needs a musical reason"*): the position is Bach's own per kind,
never a coin over bars, and the joint it snaps to is the form's. The device walk fills the journey's phases inside
the plan: devices become texture choices within a phase (`harmonic_journey_spine.md` §4). The
(contract, clock) pair is drawn jointly from the mined per-piece rows, never from the marginals.

### 5.2 The alphabet — one mine, and an independent prediction

One measurement pass emitted as `data/mined/motion_preludes/break_grammar.yaml` (provenance-stamped;
per-piece rows kept beside the pooled rates — a pooled mean is a piece nobody wrote):

- **contract** per piece — swap / fixed leaping bass / interlocked — from the opening lens's
  treble:bass ratio, bass-leap share and swap presence; plus the per-piece upper:lower busy share
  with the same overdispersion test `constants_two_voice_texture.py` applied to the equal class, so
  a per-piece contract draw is measured, not asserted.
- **events** per piece — the §3.3 classifier made rigorous (density, sustained currency, treble:bass,
  homorhythm per window), each event's kind and anchor as a fraction of the span, and — the one
  column §3.3 did not read — its relation to the key journey's far point (`tHarmony` / Tier-2 key
  areas).
- **clock** per piece — chord rows per bar, binned {≤ 1.5 → bar, > 1.5 → half_bar}.
- **rate population**: the 20 motion preludes for the contract and the anchors; the 92-piece
  preludes slice (`args.json`; the four unlisted `form/` files excluded, and the English-Suite,
  lute and toccata members flagged so a motion-only subset can be taken) for the event rates, with
  both sets of rates reported.

**Prediction (independent of the §3.3 read, which cannot fail against itself):** in at least 12 of
the 16 motion pieces with an event, the crest window contains the far-point key area; and the
92-piece event rates keep the same ordering as the 20-piece ones (migration and currency change
most common, seam and loosening rarest, flat a minority). A miss on either is a full stop before code.

**Outcome (2026-09-16, `tools/research/mine_prelude_break.py` → `data/mined/{motion_preludes,preludes}/
break_grammar.yaml`; pure core `src/analysis/form/break_{windows,events,contract}.py`, tests
`tests/break_grammar_mine_test.py`).** The first half FAILED: 14 of the 20 motion pieces carry an
event and **5** crest in a window overlapping the far-point key area (the engine's own
`fifths_distance`, mode-blind); re-read against key-signature distance it is 4/14 and against the
last excursion before the final home return 8/14 — no key-based anchor reaches 12. The second half
HELD: over 91 pieces (5 single-stream openings skipped) swell 49 · migration 45 · staircase 27 ·
loosening 17 · seam 9 · flat 18, the same ordering as the 20 (6 · 7 · 1 · 4 · 2 · 6), seam and
loosening rarest, flat a fifth. So the full stop applied to the PLACEMENT rule only, and the
re-analysis replaced it (§5.1): each kind crests at a characteristic span position, stable across
the two populations —

| kind | 20-piece p10 / median / p90 | 91-piece p10 / median / p90 |
|---|---|---|
| migration | 0.34 / 0.41 / 0.58 | 0.10 / 0.28 / 0.58 |
| swell | 0.38 / 0.55 / 0.76 | 0.17 / 0.54 / 0.85 |
| staircase | 0.58 (n = 1) | 0.22 / 0.63 / 0.84 |
| loosening | 0.44 / 0.66 / 0.78 | 0.09 / 0.62 / 0.84 |
| seam | 0.87 / 0.87 / 0.90 | 0.77 / 0.89 / 0.95 |

Three more measurements the mine settled. The **contract** classifier bins the four ideals as the
dossier named them (850 fixed leaping bass, 865 interlocked, 856/860 swap dialogue) and needed a
fourth bin the design had only named in passing: `slow_bass` (846 and three others of the 20 — the
rung-0 arpeggio over a stepping/static bass), so the 20 read swap 9 · interlocked 6 · slow 4 · fixed
1. The **clock** is half-bar in 17 of 20 (only 846, 850 and 899 turn ≤ 1.5 chord rows a bar), so B3
is the majority case, not a variant. *(Re-measured 2026-09-16 at the start of B3: `tHarmony` rows are
sparse beat-windows kept where the labeller was confident — 850 has gaps of 1–2 bars — so rows per bar
counts coverage, not chord changes. Read instead as "the bar's second half carries a different chord"
from the decorated `harm X|Y` labels: swap dialogue median 0.86 of bars (9 pieces, 0.67–1.00),
interlocked 0.83, slow bass 0.79, 846 0.00, 856 1.00 — and 850 0.86, confirmed against its notes: bar 2
ii → V7, bar 4 vii°/V → V, bar 5 → V/V at mid-bar. The labeller's root names are noisy, the second chord
is real. So the half-bar clock is stronger than the row count said, and §3.6's "850 turns 1.2 chords a
bar" is that sparse table's artefact.)* The per-bar **busy share** is overdispersed — X²/df 5.63 (20)
and 7.95 (91) on the lower-busier class, per-piece lower share p10 0.00 / median 0.21 / p90 0.56 —
which is decision 4's condition: the migration contract is lifted (§5.6 item 4). One correction to
§3.2: 856's "32nd climax" is ten notes, under the 10 % floor a window currency must carry, so the
rigorous read gives it ONE sustained gear-up (16th → triplet at b9–12, overlapping its far point),
not a three-step staircase; the three-step reading was the digest's single-shortest-duration artefact.

### 5.3 The elements

Two groups. **Group A** rides seams that exist and needs a contract change or a planner draw only;
**Group B** is new machinery. Every element names its first follow-on fault — the coupled-space
signal that would stop it.

#### Group A — on existing seams

**A1 — Prelude-provenance figure pool, and the companion fixed at source (E1).** Rebuild
`motion_preludes_cells.yaml` from the preludes slice's own invariant cells
(`data/mined/preludes/cell_vocabulary.yaml`, 46 rows / 44 distinct figures, every source a prelude —
WTC I/II, English Suites, the little preludes, BWV 999, 1006). Under the live gates: 39 pass
`is_prelude_suitable`, 35 also pass `_interesting`; per composing metre before the seat gate
4/4 17, 3/4 17, 6/8 17, 3/8 6; modal currency 23 × 16th, 15 × 8th, 7 × quarter, 1 × 32nd, so the
24 % eighth world is served by real prelude eighth figures. Sub-bar cells in this population: four
distinct, all half-bar in 4/4 (846, 846a, 847, 921/922); none in 3/4, 3/8 or 6/8 — so A1 buys
**provenance**, not sub-bar re-entry, and says so. The Tier-2 head spans are detector spans with no
intervals or durations and none tiles its own metre; they are not cells and do not enter the pool.
The corpus-wide file is kept as a separate slice for any genre that wants it. This overturns the
2026-08-19 corpus-wide ruling on the five-seed evidence. The companion draw is constrained at
source — drawn only among seatable cells at the piece's currency, refusing loudly when none — and
the trace labels companion bars distinctly instead of `F.subject`.
*First follow-on fault:* the 3/8 pool (6 candidates before the seat gate) empties on a narrow
compass; the draw already throws naming each gate's toll.

**A2 — Migration (E3).** *(M2, 2026-10-01: the migration is the SWAP DIALOGUE's event only. Under the fixed
leaping bass the contract admits none -- `device_schedule_contract.admits_migration`, ruled 2026-09-28 -- so the
draw keeps the member, drops the run onto the plan's `dropped` and the trace names it "forbidden by the
fixed_leaping_bass contract".)* The corpus event the operator would hear as a form event: *the tune goes
to the left hand for a section and comes back for the close.* NOT at the far point: the mine (§5.2
*Outcome*) crests migration in the FIRST half of the span (median 0.41 / 0.28, p90 0.58) — the
figure sinks into the bass after the opening statement, at a block seam there. Seam: `swap_roles` (planner.device_schedule_owner since S1.0 C3)
takes a per-piece swap PLAN (a roles list; `_trade_specs` consumes any). Two contracts stand in the
way and are named, not bypassed: `bass_led_bars` refuses a bass turn longer than the soprano's
("never longer … would invert the very ratio this exists to state"), so the plan is capped at equal
turns (2/2) unless that contract is lifted for a migration piece — the per-piece dispersion the mine
measures decides; and the piece-level `swap_halves_at` (0.65) lands inside the far-point window, so
a migration plan must own the halving rather than run beside it. And the climax panel is almost
never a trade block (`climax_block` declines blocks over 6 bars; the tail devices are develop
rosalias, soprano-led by definition, with an assertion refusing any other lead role) — so a
bass-led far point needs `_develop_specs` and that assertion to admit a bass-led develop block.
That is a contract change, listed as such.
*First follow-on fault:* the bass-led develop block's register (the figure at –12 under a peer that
was seated above it) — the #0333 seam class.

**A3 — Swell (E3), and the default it changes.** Today's climax diminution on a held-support
far-point block, unchanged in mechanism; the code holds the diminution and the peer's rising lift as
ALTERNATIVES (2026-08-15) and every spun_dialogue piece keeps the pinned RISING peer curve
regardless of drawn events — the pin is not touched. What changes is the DEFAULT: the diminution
fires on pieces that draw `swell` or `staircase` instead of on every piece with a far point. That is
a replacement of behaviour (the "32nds sparingly" complaint supports it) and is §5.6 item 6.

**A3 REVISED 2026-09-25 — the swell is a DENSITY event at the running note value, never a
diminution (swell-idiom).** The operator asked of `publish\006_Prelude_B_Minor_Organ` (Bm, 6/8, seed
2366, trace `BREAK from BWV 821: swell@b20 x4`): *"is the 1/32 run starting bar 20 idiomatic?"* No.
Bars 20-22 put the right hand into 72 unbroken 32nds (the 16th cell (-1, 1, -3, 3, 2) at twice
speed, 35 % stepwise) over a left hand thinned to 2-3 held notes a bar, and bar 23 snaps back to
16ths. That is A3 as built above: the drawn swell realised as the old climax diminution.

*What a swell IS, measured* (`break_grammar.yaml` windows; the per-bar read and the 32nd census from
`canonical.db`, by catalogue number, because the mined yaml's movement ids predate the corpus rebuild
and now name other pieces). The mine's swell is a window whose notes per bar reach 1.25 x the
opening's; inside the six swelling motion preludes, per bar:

| BWV | metre | opening -> swell (notes/bar) | note value | what gains the notes | entry / exit |
|---|---|---|---|---|---|
| 821 | 4/4 | 17.25 -> 28.25 (b9-12) | 16th throughout | a third part joins the running 16ths (two busy parts become three) | gradual from b5 (20, 24, 30); plateau to b17 |
| 860 | 4/4 (16th-triplet) | 30 -> 38.75 (b13-16) | 16th-triplet throughout | the non-figure hand rises from 8ths (6-8 a bar) to the running value (15-24); a mostly stepwise counter-line against the arpeggio | b11-12 both hands half-running, then b13; sustained to the final bar |
| 863 | 6/8 | 18 -> 22.75 (b21-24) | 16th throughout | the upper voice leaves its held notes (3 a bar) for a running 16th counter-line (12 a bar, 59 % stepwise) over the bass's figure | abrupt at b22, out at b24: two bars |
| 865 | 9/8 | 18 -> 24.75 (b9-12) | 16th throughout | the figure fills its bar (10 -> 14 onsets) and the cadence-bar dip is not taken | at a seam (b8 12 -> b9 24) |
| 868 | 4/4 | 19 -> 25.25 (b9-12) | 16th throughout | two parts run 16ths at once where one held before | gradual both sides (b4-8, b13-16) |
| 899 | 3/4 | 13.25 -> 22.25 (b9-12) | 32nd class | three WRITTEN-OUT TRILLS (11 notes, 3 pitches) traded hand to hand over 16ths | at a seam; b12 out |

Five of six hold the note value and put the second hand (or a third part) into it: the density rises
because the voices that were taking turns now RUN TOGETHER (homorhythm 0.28 -> 0.69 in 860, 0.18 ->
0.65 in 868). The sixth is an ornament, not the figure. The second voice Bach writes in the swell is
a counter-line of its own in the running value (863 b22-23, 860 b13-15), not the figure doubled.

*Where a 32nd run IS idiomatic* (every run of >= 6 notes at <= a 32nd apart, both slices). 20 motion
preludes: 27 runs in 5 pieces -- trills (861, 899), the toccata-surface 866, and the final flourishes
of 847 (b34-36, 9 notes) and 850 (b33-34, 31 notes), stepwise, the other voice silent. 91 preludes:
252 runs in 38 pieces. In compound metre (6/8, 9/8, 12/8, 12/16, 6/4): 28 trills and 9 figural runs,
every one under one bar (turns of 4 pitches in 810; half-bar scale runs in 858). No compound-metre
prelude has a figural 32nd passage a bar long. In simple metre the bar-long figural 32nd passages are
the toccata / fantasia preludes (823, 852's opening, 894, 895, 900, 966, 996), most with the other
voice silent or striking (<= 2.7 onsets a bar), and the closing flourishes. **No prelude anywhere
states its running figure at double speed as a mid-piece density event.** Ours did: 72 notes, three
bars, 6/8, two-thirds through, over a thinned bass.

*The first design -- REFUSED by Bob, archived as tag `archive/swell-lift`.* A drawn swell is realised
as the moving PEER LIFTED TO THE FIGURE'S RATE over the swell panel: both hands at the piece's running note value, the second hand a counter-line of its own
(`spun_peer`: steps and thirds, contrary motion first, parallel-free). The panel is chosen as before
(`swell_block`, the eligible block nearest the mined crest, widened and moved by the fifths as the
climax panel always was); what changes is its texture and the currency:

1. The swell block wears the MOVING PEER (`spun_dialogue`) whatever its device's own texture
   (`device_schedule_break.swell_recipe`). A break event may split a phase (decision 9). The figure
   keeps the head cell: the diminution is declined by the existing alternatives rule
   (`transform_block_cell`: a block whose peer carries the lift never diminishes).
2. The peer grammar LIFTS every bar of the panel to the figure's onset cap -- the seam's own
   mechanism (A4), `stamp_peer_grammar(lift_bars=...)` -- so the peer attacks with every figure
   onset, capped as always at the figure's count. The panel's bars are taken out of the rising
   trajectory's stretch only where the swell IMPOSED the peer (the device had another texture), so
   every other bar's drawn peer rhythm is byte-identical; the seam is left as built.
3. The swell is placed only on a block that CAN carry a lifted peer: a spin device other than
   `D.solo` (tacet second voice) -- never `D.pedal` (a drone). Before, a crest nearest a pedal or
   solo block was placed there and made no sound, untraced.
4. The `can_diminish(probe)` guard is dropped from the swell: it was the diminution's precondition,
   read off the pre-seat PROBE cell that never reaches the surface, and it left swells unrealised
   without a trace (D003). Under the fixed-leaping-bass contract (`praeludium`) the swell is
   UNREALISED and the trace says why: that contract is one texture for the whole piece and has no
   moving peer to lift (a leaping-bass density event is not built).
5. A lifted bar is marked on its trace leaf (`(peer lifted to the figure's rate)`), the seam's
   bars included, read from `PeerBarGrammar.lift_bars`; the BREAK node names an unrealised swell's
   reason.

*What happens to the diminution.* Nothing is deleted. `diminish_cell`, `transform_block_cell`'s
diminution branch and `plan_and_sustain_climax`'s far-point default stay: they are the path of a
device-schedule genre whose `schedule_type` ships no break grammar -- none today (`prelude` and
`praeludium` both read `motion_preludes`), so the path is DORMANT, not removed. The corpus's
one idiomatic 32nd place in these preludes is the closing flourish (847, 850: <= 31 notes, <= 2
bars, stepwise, the other voice silent) -- the close engine's, not the break plan's, and not built
here. Decision 6 is revised accordingly (§5.6).

*The V/V inside a swell panel (first design).* A dialogue span never carries the sequence's applied dominant
(`harmonic_planner_dominant`: the moving peer cannot keep off the raised leading tone), so a panel
that was a V/V-bearing sequence loses its V/V -- the chord keeps its root and becomes the diatonic
ii. Local to the panel.

*Predictions for the first design, written before code* (baseline: this worktree at master `97fe7d523`, organ consort
(the compose folder deleted 2026-09-28); `prelude` seeds 1-12 and 2366, `praeludium` seeds 1-16):

- **Seed 2366 (Bm 6/8).** The panel stays b20-22 (`D.sequence.down`; the 1-bar follower cannot
  donate). Right hand b20-22: 12 sixteenths a bar, the head cell stated twice a bar down the rosalia
  (was 24 thirty-seconds). Left hand b20-22: 12 sixteenths a bar, a moving counter-line (was 2, 3, 2
  held notes). b22's chord keeps root E and loses the V/V: leaf `D:E PD` (was `D:E D`). Every other
  bar, b1-19 and b23-31, byte-identical in both voices; 513 notes (was 520); 0 errors.
- **Seed 1 (Bb 3/8, 860 swell@22).** Panel b20-23 as today (`D.modulate` widened). Right hand 6
  sixteenths a bar (was 12 thirty-seconds), left hand 6 sixteenths a bar (was one dotted crotchet).
  No V/V in the panel today, so no harmony changes. b1-19 and b24-29 byte-identical.
- **Seed 8 (Bb 4/4, 899 swell@15).** Panel b15-17 (`D.trade` widened, as today, where it was
  inert). The non-runner in b15-17 attacks 16 sixteenths a bar (was 6-8; b17 is bass-led, so there
  the SOPRANO is the lifted peer). The figure and every other bar byte-identical.
- **Seed 11 (C 4/4, 863 swell@19).** Panel b17-18 (`D.sequence.down`; the `D.modulate` follower
  cannot donate) -- NEW: the guard left it unrealised. Its parallel-sixth shadow (6 a bar) becomes
  the lifted peer (16 a bar). Everything else byte-identical.
- **Seed 5 (Eb 2/4, 863 swell@19).** Panel starts b17 (`D.sequence.down`), NEW; 2 bars, or 4
  (b17-20) where the model's key journey lets it absorb two bars of the `D.sequence.up` follower. The
  shadow (4 a bar) becomes the lifted peer (8 a bar). Outside the panel byte-identical, except the
  follower's first remaining bar if the panel widened.
- **Seeds 2, 4, 9, 10 (the other swells; F_2 swell@19, Bb_4 @8, C_9 @11, F_10 @7).** Each lands on
  the `D.trade` sub-block nearest the crest (F_2 b14, Bb_4 b8, C_9 b11, F_10 b7) and lifts its
  non-runner; a panel that is newly realised widens forward inside the ground, which can re-plan that
  ground's carrier turns and head/companion schedule and, where a sequence bar joins the trade, the
  peer trajectory. **Seed 7 (Eb, swell@28)** moves off `D.pedal` b26-27 to the nearest carrier,
  `D.sequence.up` b23-25.
- **Byte-identical in `.note` and `.mid`:** `prelude` seeds 3 (migration only), 6 and 12 (seam only);
  every `praeludium` seed 1-16 -- A_11, D_7 and F_5 draw a swell, which today realises nothing
  and now traces `(unrealised: ...)`; `prelude_arch` seed 1.
- **Across every recomposed prelude:** no 32nd in any body bar; in every swell panel both hands at
  the running note value, the peer's onsets per bar equal to the figure's; 0 checker errors (the
  pre-existing `praeludium` G_1 error excepted, byte-identical); `parallel_perfect` 0 in every
  panel.

[a 32nd in a body bar; a non-swell piece or any bar named byte-identical above that moves; a swell
panel whose peer attacks fewer than the figure's onsets; a checker error; a parallel perfect in a
panel]

*Outcome of the first design (2026-09-25, one confirming compose, `after` against `baseline`; evidence in `serenda-wt\_archive\swell-lift`).*
**HELD:** seed 2366 exactly -- 513 notes, 0 errors, b20-22 12 + 12 sixteenths a bar, b22's V/V gone
(G natural for G sharp); seed 1 exactly (b20-23, 6 + 6 sixteenths, 256 notes, nothing else moved);
seed 8 exactly (b15-17, the non-runner at 16 a bar); seed 11's panel b17-18; seed 5's panel at b17
(2 bars: no widening); the panels of seeds 2, 4, 9, 10 at b14-15, b8-10, b11-15, b7-9, and seed 7's
moved off the pedal to b23-25; `prelude` 3, 6, 12 and fourteen of sixteen `praeludium` seeds
byte-identical in `.note` and `.mid`; no 32nd in any body bar of any recomposed prelude; the peer's
onsets equal the figure's in every panel bar; 0 checker errors (G_1's pre-existing error unchanged);
no parallel anywhere; 322 targeted tests green. **MISSED, each understood without a second
compose:** (1) the `praeludium` seeds A_11 and D_7 MOVED where I predicted byte-identity: their
swell realised nothing audible but was still PLACED, and the placement re-planned the tail -- D_7's
swell@28 landed on its `D.pedal` b26-27 and the panel widening stretched the gather pedal to b26-29;
A_11's panel on a ground sub-block (b10-15) kept the ground's companion figure out of those bars.
With the swell unrealised under the fixed leaping bass both phantoms are gone (D_7's pedal is 2 bars
again, A_11's b10-15 play the derived companion the phase schedule gives them). (2) Inside a panel
whose second voice was a shadow or a held support, the FIGURE re-seats too (seed 11 b17-18 climbs a
third, to A6; seed 5 b17-18; seed 7 b24): the figure's seat reads the family of the voice beside it.
(3) The bar after a panel, when a parallel-sixth shadow, re-octaves by register continuity (seed
2366 b23 C#3 -> C#4, which then steps into b24's B3 instead of leaping a sixth; seed 5 b19). (4) My
arithmetic on seed 11: its figure attacks 12 times a bar, so the lifted peer does too, not 16.
Warnings moved only inside panels: seed 5 loses a `chord_not_stated`, seed 7 loses two and gains a
`monotone_pitch_field` (its panel's lost V/V was the piece's only E natural); `praeludium` D_7
gains a `bar_shape_repeat` at b29 (its sequence is no longer eaten by the pedal).

**BOB, blind, 0 of 4 FIT (seeds 2366, 1, 11, 7) -- and every read names the swell panel as a fault of
its own.** Seed 2366 b20-22: *"both voices run in equal semiquavers and the bass paces inside B2-G3.
Neither voice leads; it is noodling"*. Seed 1 b20-23, his worst stretch: *"the bass wriggles around
one pitch per bar"*, a struck seventh on every second beat, parallel sevenths. Seed 11 b17-18: the bass
*"circles D3-G3 for 24 notes in a row ... has no direction"*. Seed 7 b23-25: *"both voices churn in
semiquavers with nobody leading"*. (The rest of each read -- phrases that never arrive, recycled bars,
bar-to-bar register lurches -- is the engine's standing carriers, not this change's.) **The hard stop
fired: the lifted free peer is a follow-on fault.** Root, measured against the corpus: Bach's second
voice in a swell MOVES -- its bar centres travel 3-8 semitones across the window (860 b13-18 72 -> 79
-> 64, an arc; 863 54 -> 51; 868 58 -> 53), its verticals with the figure are 3rds/6ths 0.59-0.79,
contrary 0.19-0.39 and parallel 0.23-0.52 of its co-onset moves -- because it is itself FIGURAL: a
sequenced cell of its own (863 b22-23 step-down-and-arpeggio-up per dotted crotchet; 860 b13-15 a
scale descent and arpeggio climb, a step higher each bar), the head in imitation (868 b9-10), or
directed scale lines (868 b11-12, 821 b9-11). `spun_peer` chooses note by note -- nearest candidate,
contrary to the figure's last move, pulled to its seat -- which at a 16th rate against a leaping
arpeggio IS a wriggle in a fourth (seed 2366's left-hand bar centres 50, 50, 52). The parallel-sixth
shadow is no answer either: the same seed 7 read refuses it as a bass (*"it shadows the treble rather
than acting as a bass"*). The attempt is archived as tag `archive/swell-lift` (restore: `git branch
s/swell-lift archive/swell-lift`); its carrier filter, fixed-leaping-bass refusal and trajectory
skip are sound and wait there for the realisation below.

**What LANDED (2026-09-25): a drawn swell's panel never diminishes; its density event is not built.**
The fault the operator named is the 32nd run, and the provenance rule says fix it however few notes
it moves. The swell keeps everything it had -- its placement (`swell_block`, the `can_diminish(probe)`
gate included, so no panel appears or vanishes anywhere), its width and its fifths motion -- and the
one thing that changes is that `transform_block_cell` diminishes only a FAR-POINT climax (the
no-grammar default, dormant), never a drawn swell's panel (`far_point=break_plan is NO_BREAK_PLAN`).
The BREAK node says so on every swell: *"no density event: the diminution is retired, its second
running voice not built"* (D003). The panel spins the head cell at the running note value over its
block's own texture, exactly as every neighbouring bar does.

*Predictions, written before code* (against the same baseline; master moved to `8933d0470` in
between, publisher code only): the two pieces whose panel diminished change inside the panel and
nowhere else but a possible re-octave of the next bar's second voice (the seam carry); every other
piece is byte-identical in `.note` and `.mid`.

- **Seed 2366:** right hand b20-22 12 sixteenths a bar, the head cell twice a bar down the rosalia
  on the bar's two chords -- b20 F#5 E5 F#5 C#5 F#5 A5 | G5 F#5 G5 D5 G5 B5, b22 on the V/V with its
  G# kept; left hand the same suspension support, 2-3 held notes a bar, its pitches free to differ
  where the figure's beat notes did. About 484 notes (was 520). b1-19 and b24-31 byte-identical.
- **Seed 1:** right hand b20-23 6 sixteenths a bar (was 12 thirty-seconds), left hand one held note a
  bar as before. About 236 notes (was 260). b1-19 and b25-29 byte-identical.
- **Byte-identical:** `prelude` seeds 2-12 and every `praeludium` seed 1-16 in `.note` and `.mid`
  (their `.trace` changes only on a swell's BREAK note). 0 checker errors (G_1's pre-existing one
  unchanged); no 32nd in any prelude body bar.

[any other piece or bar moves; a 32nd left in a body bar; a checker error]

*Outcome (one confirming compose; it and its measurement scripts deleted 2026-09-28, the numbers
below are the record):* **every prediction HELD.** Seed 2366
484 notes, right hand b20-22 exactly as written (b20 F#5 E5 F#5 C#5 F#5 A5 | G5 F#5 G5 D5 G5 B5, b22's
G# kept), the support's rhythm unchanged and one pitch moved (b22's second held note E3 -> B3), so
b23's shadow re-octaves by continuity (C#3 -> C#4, a step from B3 where it leapt); seed 1 236 notes,
b20-23 6 + 1 a bar, its held bass untouched; `prelude` 2-12 and `praeludium` 1-16 byte-identical
in `.note` and `.mid`; 0 errors; no 32nd in any body bar; 145 targeted tests green. **Bob, blind, 0
of 2 FIT -- on the standing carriers, not on this change.** Seed 2366: the stall of bars 14-25 (the
figure re-dealt at the same pitches over roots that never move by fifth), the peak in bar 4, the
slips of bars 10-15; he counts b20 and b22 among the stall's recycled half-bars -- true, and the
measure of what the swell still lacks (A3b), not a fault the change made. Seed 1: the close (bars
24-29), the cell by rote, parallels on the quaver pulse; bars 19-23 a "treadmill" whose escape-tone
ninths he calls legitimate one by one -- against the lifted-peer version's *"grinding churn"*, his
worst stretch there. Released under the operator's delegation on that reading: the named fault is
gone and no blind read attributes a fault to the change. **OPERATOR, 2026-09-28, on the renders of
seeds 2366 and 1: "approved both"** -- decision 6 as revised stands with his ear, and
`publish\006_Prelude_B_Minor_Organ` was republished from seed 2366 (its `.note` identical to the
approved piece; the pre-swell bundle deleted 2026-09-28). **Chaz:** the stall is the phrase walk's
(`phrase_plan` / `harmonic_grammar`: a root that moves every bar, by step and third, re-seated by
`spun_cell` at the same pitch -- the #0404 harmonic-walk carrier); the bar-4 peak is the register
trajectory's (no planned apex; `figure_register_trajectory` optimises continuity against a fixed
home); bar 12b is the half-bar clock's second chord against the figure seat (the B3 refit's recorded
follow-on class). None of them runs through `transform_block_cell` or the break plan.

*A3b BUILT (2026-10-02, `output/nvoice_parts/a3b/design.md` rev 3.4).* Over a realised swell panel the formation's principal becomes the CO-RUNNER, the fixed spun family `spun_corun`: its rhythm per bar one of B (both run), F (the figure runs, the co-runner walks) or C (the co-runner runs, the figure walks), centre-sampled from the member's own mined classes (`data/mined/motion_preludes/swell_corun.yaml`, `planner.swell_corun_pace`); its octave the register plan's, chosen over the turn with a directed home and turn prices (`planner.register_corun_turns`); its material, since A3b.3, its member's mined second SHAPE -- a stepwise `line` or a chord `outline`, in the head's rhythm -- SOLVED by fill 2 over the whole turn, the checker's D013 a veto and the metric class priced (`planner.spun_corun_plan`; A3b's head derivations `inv`/`run+`/`run-` are retired: Bach's co-run seconds are never a mirror, `output/nvoice_parts/a3b/design_r5.md` S0). The swell's placement: under a preset that lists the `swell` co-run cause and a member whose swell is a co-run, the eligible block nearest the crest whose second voice sounds (never a pedal or a solo), with no probe gate; otherwise the LEGACY placement stands, unrealised (865's swell is a figure fill, 899's an ornament: S9 Q1, Q2). The comma's precedence: a panel of n bars whose last bar closes a phrase V -> I or vii -> I yields where n - 1 < `CORUN_MIN_BARS` (2) -- the 2-bar panels, F_2 and Eb_5 -- traced. The corrected corpus numbers (the 3-8 semitones below were the FIGURE's travels) are the design's S0.2. What follows is the spec as written before the build.

*The swell's density event, next -- A3b (the spec).* What the corpus asks, measured above: over the
swell panel the second voice runs at the figure's note value a FIGURE OF ITS OWN -- a derived cell
(the head's `run+`/`run-` step run, or its inversion, `planner/cell_derivations.py`) tiled per chord
and sequenced so its bar centre TRAVELS 3-8 semitones across the panel -- in EITHER relation to the
figure's own travel (the two voices' bar centres move the same way in 821 b9-12 and 865 b9-12, opposite
ways in 868 b9-12, and in 860 b13-18 the second voice arcs 72 -> 79 -> 64 over a figure that holds its
register), so the direction is a drawn property of the event, not a contrary-motion default -- 3rds and
6ths with the figure on the beat (0.59-0.79 of co-onsets), mixed contrary and parallel motion, the
parallel authority vetoing a seat that would make a perfect parallel (the cell is fixed, so the veto
chooses the seat, not the note). That is a second SPUN voice on one span -- a new family beside
`spun_dialogue`, whose spans today spin one cell -- and it is the build the swell waits on. It touches
the texture plan (`planner/texture_plan.py`, `constants_texture.PRINCIPAL_BY_FAMILY`), the root-pin
table and the family dispatch, so it is built with the N-voice prelude's owner of those tables, not
beside them. The first design's carrier filter (no pedal, no solo), fixed-leaping-bass refusal and
trajectory skip carry over from `archive/swell-lift`.

**A4 — Seam (E3).** No "stepped" peer-curve class exists (`rising_shapes()` only; 850's curve is one
row, and drawing one movement's curve is template replay). The seam is therefore a planned event
realised at the render seam the peer already owns: in the dominant-preparation window before the
close, the peer's per-bar onset set is lifted to the figure's rate (`peer_onsets_in_bar` caps the
peer at the figure's onsets; the seam raises the drawn set to that cap for those bars) and the
terminal collapse follows. Not a curve draw; no density-class artefact.
*First follow-on fault:* a peer at the figure's rate for four bars is the #0278 rhythmic-unison
territory the parallel authority was measured never to exhaust — predict zero `parallel_perfect`
inside the window; a rise is the stop.

**A5 — `none`.** No interior event; the terminal collapse only. Legitimate only for a contract whose
texture carries itself without an event (A6's leaping bass, the interlocked engine, a future
rung-0 arpeggio-over-slow-bass); for the swap dialogue it is today's piece minus the flurry, which
the operator has heard five times, so it is refused there until those contracts exist.

**A1b — the figure SHAPE drawn per piece (added 2026-09-16 after the operator's audition of the A1 +
events + B2 state: *"they are still all cut from the same cloth, alternating notes"*).** Measured
(`composition_model/device_schedule_shape.py` docstring): the promoted pool is balanced by shape —
arpeggio 12, alternation 11, scale 11, mixed 3 — but every alternation cell is "interesting" and most
are sixteenth-currency, so under the variety-first and currency-first ordering the first admissible
candidate is an alternation cell 45–65 % of the time in the triple metres (forty seeds simulated) and
was on four of the five delivered pieces; the seat refused nothing. The shape was a musical decision the
piece never made (D018): it fell out of an ordering. It is now drawn per piece exactly as the currency
is (finding 0330 Stage 2): among the shapes feasible at the drawn currency, at the pool's own counts, on
its own stream; `draw_cell` ranks the drawn shape first, the currency next, variety within. The trace's
new `FIGURE` node names the head's shape, currency and cell. Confirming compose, seeds 1–5 (0 errors):
scale (BWV 855), scale (938's neighbour), alternation (884), arpeggio (846), scale — three classes, the
alternation on one seed instead of four. Prediction [≥ 3 classes across the five, alternation ≤ 2] HELD.
Re-delivered to `d:\downloads\serenda\preludes2`. **Operator audition 2026-09-16: "all good; Bb_4, F_2 and
Eb_5 are very good"** — the first acceptance of five distinct preludes since the 2026-09-15 verdict. The
three he singles out are the arpeggio (846's cell), the leap-and-run 3/8 and the stepwise 3/4 wave; the
alternation piece (Bb_3) and the wobble-run (Bb_1) are the two "good". Bob's blind carriers (#0404, #0407,
#0399, the peer under a bass-led figure) stay open as findings, not blockers.

#### Group B — new machinery

**B1 — The two missing textures (E4), as genre lines.** Per the opening dossier's own reuse map and
the genre-pluralism charter, each contract is a **preset**, not a weight: `prelude` keeps the swap
dialogue byte-identical; a praeludium line pins `fixed_leaping_bass`; a pedal-prelude line pins
`interlocked_bass_engine`. So there is no "contract rate" to author and nothing stacks on the
existing prelude.
- `spun_leapbass`: a fifth spun family on `spun_gesture`'s `second_voice` seam — a SecondVoice that
  strikes the chord root (± 3rd/5th) once per beat by leap, seated like the strong-beat support —
  under the unbroken running figure, no swap. **Not** the pedal bass leg: that leg's runner is
  hardcoded `F.arpeggio` and its holder is drawn walk/drone, so 850's running head cannot ride it.
  The 2026-07-02 "follower never broken" ruling (on the culled fortspinnung engine) is flagged for
  the ear: 850's foundation is a harmony note per beat, not a broken follower.
- The interlocked engine in three audition steps the dossier itself prescribes: first `D.pedal`
  as-is with a **tonic** degree as the opener (`non_tonic_pedal_openers` forbids degree ≠ 1 only;
  the mined start row must be extended for the new line, which re-rolls no `prelude` seed because it
  is a different genre); then, only if the ear asks, an `oscillate` companion — `bass_figure` is
  parsed and consumed by no renderer today, and `realize_osc_axis` is a runner primitive on a
  `RealizeCtx`, so a `CompanionCtx` oscillate companion plus a `bass_figure → companion` pin must be
  wired; no SLOC estimate is offered.
*First follow-on fault:* the leaping bass against a moving figure without the peer's parallel veto —
route it through `find_pair_parallels` at source as the peer does (the 2026-07-15 root fix).
*The parts core's M1w* (`figure_memory.md` S4.2 "M1w"; his 2026-10-01 "praeludium_D_7 follow is all
crotchets, bland") BUILT a replacement and did NOT enable it: per bar one bar of a per-piece hull of three
Bach keyboard-prelude bass models (its onsets, detached flags and contour, priced), solved for pitch with
the planned low root as its floor (`planner/leapbass_rhythm.py`, `planner/spun_line_bass.py`). Bob refused
both blind preview reads (D_7, G_4: a bar-by-bar patchwork of three models' rhythms; contours re-fitted into
see-saws, D-A-D-A and a B2-F3 tritone bounce), so under the stage's separability rule it was not stamped and
this B1a strike stayed LIVE on every praeludium pending a redesign. *The redesign, design C (2026-10-02,
`output/nvoice_parts/bass/design_c.md`; his ruling: one Bach model per run is acceptable against the quote gate),
is LIVE:* per run of leaping-bass bars ONE hull model, each bar one of its slower units, the previous bar's rhythm
restated at the model's own rate, and a `seesaw` tier in the bass's solve (a pitch-class see-saw or pivot pays,
octave alternation free). It replaces this strike on every 2/4, 3/4 and 4/4 praeludium; a 6/8 praeludium (G_3,
G_8) keeps the B1a strike (under the hull floor). Q1 moved only C_2, F_5, G_4, D_1's bass tracks, 0 errors; Bob,
blind, preferred the drawn bass on D_7, G_4 and D_1 by a wide/clear margin, the 850 strike NOT FIT (a mechanical
every-beat pulse, rocking). *(Both basses, the strike and design C, were deleted with the praeludium on 2026-11-25,
d762c8905; the swap dialogue is the one built contract.)*

**Surfaced 2026-09-25 (swell-idiom): `praeludium` G/1 carries one `literal_repeat` ERROR on
master** -- the bass loops A3-E4 four times over bars 25-26 (then A3-D3 in 27). Root, traced: the
body's phrase walk plans its last two bars against `TONIC_CLOSE` = (5, 1), but the final cadence's
dominant prep (`harmonic_planner_dominant._apply_dominant_prep`, two bars V/V -> V before a
two-bar final) then OVERWRITES them, so what sounds is (degree 2 as V/V, 5). The walk's run guard
(`body_max_root_run: 1`, `harmonic_grammar_sampler._close_is_reachable`) checked the close that is
overwritten, not the one heard, and let the walk put degree 2 (ii) on bar 25, immediately before the
V/V on bar 26: one root, two bars, the body's own contract broken downstream of its check. The
leaping bass strikes root and fifth, which ii and V/V share, so it states two identical bars. (Bach's
850 bass does bounce an octave on a held chord for up to 10 strikes -- F#2-F#3 over bars 8-9 -- so the
checker's error on the toccata is arguably strict; the corpus proof already reads `literal_repeat` as
a warning, #0236. But the defect here is upstream: the plan breaks its own one-root-per-bar rule.)
The canonical fix is to give the walk the ending that sounds -- the prep's roots, degree (2, 5), as its
terminal close wherever the final cadence takes the two-bar prep -- which re-plans the last phrase of
every device-schedule prelude and is its own predicted, Bob-gated change, not part of the swell's.

**The final-prep close, measured, and a fix attempted and REFUSED (2026-09-25; its
branch deleted 2026-09-28, this section is the record).** Over `prelude`
and `praeludium` seeds 1-30 on master `9e97ebfcf` (59 pieces; toccata G/26 has no `D.close`),
the last body bars sound ONE root on two adjacent bars in 21 pieces -- in three different ways, only
one of them this defect:
(a) **the prep duplicated, 8 pieces** (`prelude` Bb/1, Bb/8, F/19, Eb/30; `praeludium` C/19,
F/30, G/1, G/8): the walk's last free bar is degree 2, the sequence's applied-dominant pass then blooms
it V/V because the walk's next bar is 5, and the prep stamps V/V on the next bar too -- the same chord
twice before the cadence; G/1's error is this;
(b) **a key seam that keeps the root, 4 pieces** (`praeludium` F/6, C/28, F/17, G/20): two phrases in
different keys meet on one pitch class (G/20: D as I of D, then D as V of G -- its `literal_repeat`
error), because the walk's run guard carries raw DEGREES across the seam, compared in two keys;
(c) **the gather's held dominant, 9 pieces** (the `D.pedal` endings): V over the pedal for 2-3 bars
is the gather's authored arc, not a fault.
**Attempted: (a) only.** The walk's terminal close became the tail AS IT SOUNDS
(`device_schedule_gather.terminal_close`): the prep's roots (2, 5) -- the V/V's root, the supertonic,
then V -- whenever the final cadence takes the two-bar prep (`harmonic_planner_dominant.takes_
dominant_prep`, one predicate shared with the prep); `TONIC_CLOSE` on a gather ending and on
a self-prepared final, byte-identical. (b) is a walk in PITCH CLASSES across every key seam: it
re-plans every piece's harmony after its first seam, which is the harmonic-walk campaign's work
(#0404 class), not a drain -- G/20's error stays until then.

*Predictions, written before code* (baseline on master `9e97ebfcf`, prelude and toccata seeds 1-30,
organ): the fourteen gather endings (`prelude` Bb/15, Bb/20, Bb/21, C/12, Eb/7, Eb/16, F/10;
`praeludium` A/12, D/7, D/16, F/10, G/15, G/20, G/21) byte-identical
in `.note` and `.mid`; in every prep ending the ROOTS of every bar up to the last free bar are
unchanged except that last free bar, the prep bars stay (V/V, V), and in the eight (a) pieces the last
free bar is no longer the V/V's root; the realised notes may move in the last three body bars and,
where the walk's draw count changed (the direction draw takes one or two tickets), in RELIEF bars
anywhere in the piece -- `content_rng`'s next consumer; G/1's `literal_repeat` gone, G/20's unchanged,
no new checker error. [a gather ending moves; a root before the last free bar changes; an (a) piece
keeps its duplicate; a new error]

*Outcome (one confirming compose; its folders deleted 2026-09-28):*
**HELD** -- all fourteen gather endings and 30 more pieces byte-identical (44 of 59); in the 15 that
moved, the downbeat root changed ONLY on the last free bar (G/3 moved by relief alone), and all eight (a) pieces lost their
duplicate (G/1 b25 A -> F#, prelude Bb/1 b25 C -> A, Bb/8 b33 C -> F|G, F/19 b27 G -> Bb|D, Eb/30
b18 F -> D|C, toccata C/19 b27 D -> F, F/30 b18 G -> E, G/8 b33 A -> D); earlier bars moved only as
relief re-rolls (a breath moved: prelude Bb/22 b7, C/27 b9, toccata C/19 b17 and b24, G/3 b19, G/22
b7, A/27 b9); G/1's `literal_repeat` is gone (0 errors, 0 warnings) and G/20's remains; no new error;
177 targeted tests green. **Missed, both understood inside the final span:** Bb/8 b32's SECOND
half-bar chord changed (A|D -> A|C) -- the half-bar clock reads the next bar's root; and prelude
Eb/23 b25-26's second voice changed from the parallel-sixth shadow to the held support -- its new last
free bar is V, so the bar before blooms to V/V, the sequence span now carries a V/V, and
`auto_texture_sequences` upgrades the WHOLE span (Eb/23 now closes V/V V V/V V). Also surfaced:
`praeludium` seed 26 refuses to compose on master (*"no derivation of the head is admissible as
its companion"*) -- the companion draw's designed loud refusal (A1), not this change's.
**Bob, blind, 0 of 2 FIT -- and the change made a fault he names: PARKED, then
DELETED 2026-09-28.** Eb/23: *"the climax is jumped into and dropped out of"* -- a seventh
up into bar 25, G6 at its peak, then *"a fall of an octave and a fifth into bar 28"*. The chain, traced:
planning (2, 5) as the close newly ADMITS V on the last free bar (the old (5, 1) forbade it by the run
rule, by accident), so Eb/23 drew B-flat there; the sequence pass then blooms the bar before (F, the
supertonic, before V) into a V/V; that V/V makes the b25-27 sequence span "carry a V/V", so
`auto_texture_sequences` flips the WHOLE span from the parallel shadow to the held support; and the
figure re-seats with its second voice's family, an octave and more up (G#5-D#6 became C6-G6). The tail
now reads V/V V V/V V. G/1: the literal repeat is gone, but the new b25 (F#-diminished) into the V/V
reads as a C -> C# cross-relation to him. The coupled space answered a one-line fix with four moves,
so the fix is NOT a close tuple: the walk has to plan the APPROACH to the final V/V -- which degree may
precede a dominant-of-the-dominant (not V, not its own root), and what the bloom and the span texture
do with it -- as the harmonic-walk campaign's work (#0404 class), together with (b). Until then G/1's and
G/20's `literal_repeat` errors stand -- tracked as finding #0527 (filed with the operator's approval, 2026-09-28).

**#0527 -- the walk plans the roots that SOUND (designed and built 2026-09-28, branch `s/f0527-tail-roots`).**
*The defect, re-measured* (master `6c5aea948`, `prelude` + `praeludium` seeds 1-30, organ, 59 pieces, a
fresh baseline and a planning dump; the finding's evidence folder was deleted the same day). Judged on what
sounds -- a bar's LAST slot against the next bar's first, in pitch classes -- 40 barlines in 31 pieces repeat a
root; outside the gather's authored hold (V7 x2 over the pedal, by design) **32 in 25 pieces**, only 8 of them
the finding's (a): (a) the walked ii bloomed to V/V before the prep's V/V, 8 (the bloom fires because the prep
stamps BOTH its bars `root_degree=5`, so any ii before its V/V blooms); a key seam compared in raw degrees, 10
interior + 1 tail (toccata C/28); the SEAM PIVOT, 9, all toccata (a voiced seam re-roots its last outgoing bar
to V/incoming: 5 times the walk then drew V of the new key, 3 times the walk had drawn ii before it, once a
bloom then a pivot); a close appended verbatim onto a neighbouring fixed root, 2 (F/6, F/17: the region
before the prep closed on the V/V's root); the gather's entry, 2 (G/20 b15, a one-bar region's close on the
V7's root; C/12 b15, the half-bar clock reading the prep's V/V -- never heard, the gather overwrites it -- as
the next downbeat). Both ERRORs are among them: G/1 b25 is (a); **G/20's is the interior bloom-then-pivot at
b3-5, not a tail key seam** as the finding said. Structure (60 plans): every final is two bars, so the prep
always fires; the last two body bars are home 60/60; gather bars are home 14/14; 27 of 198 seams are voiced;
32 phrases have no free bar.
*Corpus fact* (`data/mined/motion_preludes/decorated`, 20 pieces, 476 barlines): an IDENTICAL chord on adjacent
bars outside a pedal is not idiomatic -- 0 repeated V/V, 0 repeated pre-dominant, the root carries across 0 of
31 confident seams outside a pedal. The final V/V (major II or vii/V) is in the approach of 11 of 20, immediately
before the final V in 8; it is preceded by IV/iv with 4 -> #4 IN THE BASS 7, i 2, VI 1, vi 1, and ii on the same
root WITHIN one bar once (BWV 937 b15) -- never V, never vii, never the V/V's root across a barline.
*The design, as built* (three blind critics attacked the first draft before code: the #0360 re-root, an OPEN
fallback, the approach law, stamp-on-stamp collisions and M008 were theirs):
1. **The walk's state is the sounding pitch class** (`harmonic_grammar`, `harmonic_grammar_sampler`): the move is
   scored from the root that sounded and the run and alternation laws compare ROOT SETS -- a bar's natural pc,
   plus the semitone above on a minor 6 or 7, which the quality draw may raise after the walk (#0360,
   `fixed_roots.root_set`). Inside one key the sets are equal or disjoint, so every single-key walk is
   unchanged (screened: 14,400 of 14,400 walks identical to the degree walk).
2. **Fixed roots** (`planner.fixed_roots`, `device_schedule_sounding_roots`): every body bar a later pass fixes
   reaches the walk as a `FixedRoot`, through the predicate the pass itself fires on -- the final prep
   (`takes_dominant_prep`: V/V then V), each voiced seam's pivot (`voices_seam`, with `device_family` for the
   outgoing texture: the outgoing supertonic), the gather (`gather_block_range`: V7, later V7s an authored
   HOLD the run law does not count, then the tonic); with neither prep nor gather, the terminal contract (5, 1).
   The walk states them verbatim and plans every other bar against them; a free bar before a run of stated
   roots draws only what that run can legally follow (`fixed_roots.legal_after`, shared with the close draw).
3. **The final approach is a law, not a list** (finding Q1): the bar before the final V/V sounds neither home V
   nor vii, nor the V/V's root, nor a chord holding the natural of a pitch the V/V raises -- the root-position
   V/V the prep stamps cross-relates with it, which is what blind Bob named on the refused attempt (C -> C#).
   It leaves I, iii, vi in major and i, III in minor; the half-bar clock's second chord on that bar obeys it too.
   IV is out though the corpus's commonest predecessor, because Bach's IV moves 4 -> #4 in ONE voice and the
   prep's V/V is root position. ii -> V/V on one root is not admitted: the one-root-per-bar ruling binds the body.
4. **Closes are drawn conditioned on the roots stated around them** (`phrase_close_fit`, the L021 support
   precedent): a row whose sounding close breaks the run it abuts is not drawn. One run closes a phrase by
   itself: the final prep's V/V -> V is V -> I of the home dominant, so a phrase in that key ending on it draws
   no close (`closed_by_final_prep`; F/6, a one-bar C region before F's prep, whose only closing roots were home
   V and the V/V's root). Any other empty support still refuses loudly (`_weighted`).
5. **One owner per bar**: the gather writes its own arc, so the grid is told its bars are `authored` -- no prep
   stamps them (its V/V there was never heard, only read by the clock) and no pivot arrives on them; nor does a
   pivot arrive on the prep's V/V (the imitative `_cadence_joint` precedent: the approach is the joint). This
   changes none of the 27 measured pivots.
6. **Order**: `plan_break` reads no root and now runs before the walk, so the walk reads the final tiling;
   `_sequence_climax_panel` runs after it and has nothing to break under the one-root body.
7. **The guard** (`device_schedule_sounding_guard`, D010): after the gather every body downbeat must root on
   what was planned (a fixed root's pc, or a walked degree's root set) and no barline may repeat a root beyond
   `body_max_root_run`, except inside the gather's hold. A pass that re-roots a bar behind the walk's back now
   refuses the piece instead of sounding a duplicate.
*Not addressed* (CLAUDE.md "Designing"; each needs its own design and the operator's word): (i) interior applied
dominants -- the seam pivot and the sequence bloom keep today's approach (baseline: 16 of 27 pivots preceded by
the natural of the pitch they raise, 10 of 28 blooms by vii or IV) and the pivot's resolution (2 of 27 reach the
new tonic; replayed Eb/23 b24 -> b25 resolves to IV); the lasting cure is the walk PLANNING every applied dominant
(the cello's `secondaries` route); (ii) the body -> retrieved-final junction: the prep's V meets a Bach final that
the grid labels IV|V whatever its gesture opens on (V -> IV, #0048's accepted retrogression, or V -> V); (iii)
the prep's V/V is root position where Bach's sits over #4 -- the voicing is the lasting cure for (3)'s narrowed
approach.
*Predictions, written before the one confirming compose* (the same 59 pieces; the walk replayed offline on the
60 dumped plans, exactly as composed, since the phrased body is the content stream's first consumer):
P1. Every other genre byte-identical in `.note` (screen: invention, prelude_arch and a solo-line prelude, before
and after in this checkout). P2. Every device-schedule piece moves (the replay: 638 of 1,412 planned roots
change, 0 of 60 plans identical); 0 checker errors -- G/1's and G/20's `literal_repeat` gone -- and no new one;
the guard holds in all 59. P3. 0 barlines repeat a root outside a gather's hold, last-slot and downbeat readings
alike. P4. The bar before the final V/V (46 prep endings): home I 15, iii 13, vi 17, and F/6's C-region B-dim
(both genres); no prelude second chord there is home V, vii, or holds home 4. P5. The 14 gathers keep their arc;
the bar before never sounds home V. P6. `closed_by_final_prep` fires in F/6 only (both genres). P7. The voiced
seams are the same 27. [refuted by: another genre moving; a checker error; a guard refusal; a repeated root outside
a hold; a V, ii, IV or vii before a final V/V; a different voiced-seam set]
*The one confirming compose, read (2026-09-28; same seeds, organ; the predictions re-derived on the final code
first -- the replay gave the same numbers).* **P1 held**: 15 of 15 pieces byte-identical (invention, prelude_arch,
sinfonia, duetto seeds 1-3, violin and cello preludes seeds 1-2; minuet is shelved; invention seed 3's designed
development-draw refusal identical before and after). **P3 held**: 0 barlines repeat a root outside a gather's hold,
last-slot and downbeat alike (baseline 32 in 25 pieces; the gather's 8 authored holds unchanged). **P4 held**
exactly as the replay counted -- home I 15, iii 13, vi 17, and F/6's C-region B-dim in the `prelude` only (the
prediction's "(both genres)" was a slip; the replay itself counted one). **P5, P6, P7 held**: the 14 gathers keep
their arc and never follow home V; `closed_by_final_prep` fires in F/6 of both genres only; 27 pivots, and every
composed downbeat is the replayed plan's root (0 of 1,412 differ). **P2 held in part**: every piece moves (13.4% to
88.9% of its notes, median 40.3%); G/1's and G/20's errors are gone; the guard held in all 60 -- toccata G/26, which
refused on master (a companion draw, content-dependent), now composes clean. **P2 is REFUTED by one new ERROR**:
toccata F/10 b10 `literal_repeat`, the leaping bass D3-F3 x3 over b10-12 (B dim -> Dm -> F in C, roots rising by
thirds, each pair sharing two tones). Diagnosis: not the walk's -- master's F/10 has a rising-third chain on the same
bars (C -> E -> G), and same-direction third chains are as common before as after (57 in 59 pieces, 52 in 60). The
mechanism is `spun_leapbass._strike_order`, which ranks each strike by its move from the previous one only, so over
two chords sharing two tones it ping-pongs between them. Master does it everywhere: two-pitch-class bass
alternations of 5+ strikes, 17 in toccata seeds 1-30 and 32 in seeds 31-90 (22 after the change); master's own G/20
error at b2 was one. Bach's leaping bass never does (BWV 850, canonical.db movement 1569: every bass alternation of
5+ strikes -- 5, 5, 10, 9, 5 -- is an OCTAVE bounce on one pitch class; no two-pitch-class alternation reaches even
4 strikes). A leapbass rule at 850's bound would move 92 strikes (3.8% of the toccata bass) in 17 of 30 pieces --
its own change, predicted and Bob-gated, not a repair inside this one.
*Bob, blind* (one isolated reader per piece, `.note` only): Bb/1 and 006 (Bm, seed 2366) -- the two the operator
approved by ear today -- **FIT**; toccata G/20, G/1, F/6 and prelude F/6, Eb/23 NOT FIT. *Chaz* traced all 54 named
faults: none has its mechanism in the #0527 code; 31 are pre-existing (the same bars byte-identical, or the same
fault on master), 23 mixed -- a standing mechanism fired where the change re-drew roots: the A-B-A-B root
alternation the law admits (only the fifth bar is refused) under a figure that is a function of its root, so two
roots alternating are two bars alternating (Bb/1 b9-12, Eb/23 b15-27); literal bar returns (#0415 class; G/1 has 7
before and after, moved); the interior applied dominants' unplanned approach (not addressed (i) above: a pivot
carries no approach law, toccata F/6 b7-8); the per-bar seat that loses the high register after new roots (F/6).

**The leaping bass never alternates two pitch classes (operator 2026-09-28: "1a", then "option 2") -- REFUSED BY
BOB TWICE, the code deleted; the record.** *Corpus fact* (BWV 850, canonical.db movement 1569, the lower voice's 153 strikes): ten two-pitch-class
alternations of three strikes (A-B-A), none of four -- read by pitch or by pitch class; every alternation of five
or more (5, 5, 10, 9, 5 strikes) is an OCTAVE bounce on one pitch class, on a held root. A critic's survey of other
Bach lower lines found four or more alternating strikes only over one held chord, a pedal, or by step (BWV 999,
926, 848, 941, 930) -- never across a chord change in a leaping bass. *Ours* (`spun_leapbass._strike_order` ranks
a strike by its move from the previous strike alone, then the seat, then the support's order): over two chords that
share two tones it ping-pongs between them -- two-pitch-class runs of {3: 155, 4: 38, 5: 10, 6: 2, 7: 1} strikes in
`praeludium` seeds 1-30, and at six the checker's `literal_repeat` fires (F/10 b10 after #0527; master's G/20
b2). *The law* (`_completes_alternation`): a strike whose PITCH CLASS completes a four-strike two-pitch-class
alternation A-B-A-B is barred; the octave bounce (A and B one pitch class) and A-B-A stay free. At a PINNED strike
(a soprano-led window's first beat, which owes the chord's root, #0381) whose owed root is the completing pitch
class, only the root's literal repeat is barred and the root's other octaves rank first -- the root is kept, in
another register (850's own root-then-octave move), never traded for the fifth, which would put a 6/4 on the
downbeat (the critic's count: 9 of the 13 pinned sites under a plain pitch-class bar). The bar EXCLUDES candidates
before the parallel veto -- never a demotion that veto could override -- from a set that veto "cannot exhaust in any
real bar" (`_first_parallel_free`), and asserts, naming this law, if the two ever leave nothing. *The history it
reads*: the leaping voice's own last strikes, which no request carried (`prev_pos` is one strike, `prev_sup` the
previous WINDOW's tail -- two strikes in a two-beat metre), so `render_spun_span` threads the walk voice's sounded
line through the span (`SecondVoiceRequest.sup_line`), seeded from the seam carry only where the previous spun span
had the SAME lead role (`seam_carry.walk_line`, `SeamCarry.lead_role`): after a migration run (the break plan sinks
the figure into the bass for a few bars in 11 of these 30 pieces, until M2 forbade it, 2026-10-01) the carry's tail at the walk voice's index is the
previous FIGURE, not strikes. Every other family and `prev_sup` read nothing new.
*Predictions, before the one confirming compose* (`prelude` and `praeludium` seeds 1-30, organ, against the
#0527 compose; derived by `predict_leap2.py`, which reads each bar's roles from its trace leaf): L1. `prelude`
byte-identical, 30 of 30, and 006 (Bm, 2366) too. L2. In `praeludium` exactly 13 pieces move, each first at
the bar of its first barred strike: A/25 b15, A/9 b8, C/2 b17, D/13 b2, D/23 b2, D/7 b7, F/10 b7, G/1 b3, G/15 b1,
G/18 b2, G/21 b10, G/26 b3, G/4 b5 (80 barred strikes before any cascade); the other 17 byte-identical, F/6 and G/20
among them. L3. The running figure keeps every MIDI pitch and onset in all 30 (read by role: track 0 soprano-led,
track 1 in a migration run). L4. No leaping-bass strike completes a two-pitch-class A-B-A-B by pitch class inside
continuous leaping-bass bars of one lead role, except at a pinned root in another octave; the octave bounce survives.
L5. No pinned downbeat loses its root to the law: soprano-led leaping-bass downbeats sounding their root, summed over
the 13 movers, do not fall. L6. 0 checker errors in all 60 pieces (F/10's `literal_repeat` gone), no parallel perfect
added, no refusal. [refuted by: a `prelude` note moving; a different set of moved toccatas or a different first bar;
a figure pitch moving; any two-pitch-class A-B-A-B left outside a pinned root's octave; fewer rooted downbeats; any
error or refusal]
*The law alone, read (2026-09-28).* All six predictions held exactly (13 pieces moved at the predicted bars, the
figure untouched, 0 errors, F/10's `literal_repeat` gone), and Bob, blind, read G/15, F/10, D/23 and G/1 NOT FIT --
as before -- with Chaz tying parts of several named faults to the law's replacement strikes: bare octaves with the
figure on beat 4 and an exact two-bar bass loop (G/15 b12-15, Bob's one high-confidence fault), a barline tritone
A3-Eb3 (F/10 b7-8; 850's bass has none in 31 barline moves), octave moves 11 -> 16 and a new `beat_octaves` warning
(G/1), leaps of a sixth or more 13 -> 17 (D/23). The law barred the chord's third, the only imperfect consonance with
the figure on that beat, and the strike ORDER then fell onto a perfect interval or a tritone: the refusal is the
order's, and the operator chose to redesign it (option 2). The law stays, as the backstop.
*What the order gets wrong, measured* (`bass_vs_upper.py`: every leaping-bass strike against the figure note
sounding at its onset; BWV 850, movement 1569, 153 strikes, against `praeludium` seeds 1-30, 1,836): the bass
MOVES by a 3rd-6th 72% (850: 38%), an octave 15% (26%), a 7th 5% (14%), a step 4% (14%); a perfect interval with the
figure is reached by similar motion 64 of 188 times (850: 3 of 22). Its verticals are MORE consonant than Bach's
(imperfect 81% against 69%), so consonance is not what is missing; the gesture is. Read bar by bar, 850's bass is a
LINE of downbeats -- D3 E3 D3 D3 B2 A2 A2 F#2 F#2 F#2 E2 E2 D2 D2 D2 B2 B2 B2 A2 G2 A2 G2 G2 E2 D2 G2 A2, every move
within five semitones -- each BOUNCED an octave up on beat 2 (16 of 28 bars; the other 12 leap to a 7th or 3rd over
an inversion our one-chord bars do not plan), the chord filled on beats 3-4. Ours ranks every strike by its move from
the previous strike (`_move_class` first, the planned root pin only a tiebreak inside the support's order), so it
has no line, no bounce and a ping-pong: Bob's own sentences -- "the bass beats time rather than sings", "not a line".
*The redesign, as it was built* (a `spun_leapbass_order` module, since deleted; the candidates stay the support's -- root, third, fifth on
the voice's own side, the leading-tone exclusion -- and the parallel veto still decides last): (1) the owed ROOT first on
a downbeat (the #0381 pin, which the move order used to override; the pin's stand-down, the figure already on the root,
is one helper the held support and the bass both read, `spun_support.figure_states_root`, so the support is unchanged);
(2) among the root's octaves on a downbeat under the figure: clear of it and in the register band, then reached from the
previous strike within the octave (`_NEAR_MOVES`: the root's octaves are twelve apart, so one always is), then nearest the
previous bar's downbeat -- the LINE, read off the voice's (onset, pitch) history, `sup_line`; (3) an octave or fifth
reached with the figure by similar motion demoted; (4) the previous strike's pitch demoted (850 never repeats one); (5) a
strike more than an octave above the bar's downbeat demoted (`_above_the_bar`: 850's bars keep within it 24 of 27
times, so after the bounce the bass comes back down, D3 D4 F#3 D4); (6) the BOUNCE -- the strike after the downbeat an
octave up -- only in a bar of three strikes or more, under the figure, landing on a third, sixth or fifth with it
(`_bounce`; 850's sixteen bounces land on fifteen fifths); then the old order (leap, step, beyond; the floor; the support).
The alternation law stays as the filter. A migration run (the leaping voice above the figure) takes none of (2), (5), (6)
*(no praeludium draws one since M2, 2026-10-01; the family keeps the case for any lead part)*.
*How it got there, before any compose.* Two blind reviewers attacked the first build (the line as a continuous key above
the floor, the bounce unconditioned) and one simulated it -- the real `_leaping_bass`, chained over the 530 soprano-led,
one-chord, diatonic leaping-bass bars of the 30 toccatas, figure and seats as composed: the line drifted up under the
figure (89 -> 137 downbeats an octave over the lane), the bounce landed on a dissonance or a fourth 31% and on a bare
octave 14% of the time, every two-strike bar became root-then-octave, and the next downbeat fell beyond an octave at 49
of 360 barlines (14 before). Their fixes are (2), (6) and the migration gate. A compound-line variant (each strike
nearest the previous bar's strike on the same beat, no bounce) was simulated and REFUSED on the numbers: beyond-octave
barlines 63, moves beyond the octave 9%, new beat octaves. (5) and the near-move tier of (2) brought the barlines to 7.
The simulation of the build, against the law alone as composed (and BWV 850): downbeats within six semitones of the
previous 79% (56%; 850 all within five); owed downbeats on the root 530 of 530; perfect intervals by similar motion 0 of
129 (41 of 125; 850 3 of 22); barline leaps beyond the octave 7 (14); repeated pitches 0 (7); moves -- octave 19% (13%;
850 26%), 3rd-6th 67% (76%; 38%), step 7% (2%; 14%), 7th 3% (5%; 14%), beyond the octave 0.5% (1%; 3%); beat 2 against
the figure imperfect 77%, fifth 12%, dissonant 8%, octave 2% (81, 9, 7, 1). Not reached, and not claimed: 850's
barline SEVENTH -- its last strike falls a seventh or an octave onto the next root from that root's step or unison, in
25 of 27 barlines, which needs the next bar's root in the request -- and bar-shape variety (67 shapes over 530 bars
against 105): two-bar bass loops 4 (2), where the walk's legal A-B-A-B roots now give identical bars.
*Predictions, before the one confirming compose* (`prelude` and `praeludium` seeds 1-30, organ, and 006, against
the #0527 compose; read by `verify_redesign.py` over every leaping-bass bar by role, and `bass_vs_upper.py`): N1.
`prelude` 30 of 30 and 006 byte-identical. N2. The figure keeps every MIDI pitch and onset in all 30 toccatas; all 30
compose. N3. Every owed soprano-led downbeat strikes its root (the #0527 compose: 74 of 627 did not). N4. Downbeats
within six semitones of the previous one in at least 75% of in-role barlines (59%). N5. The second strike is the
downbeat's octave in at least 20% of bars of three strikes or more (13%). N6. Perfect intervals with the figure reached
by similar motion at most 20 (64). N7. The bass's octave share above 15%, its 3rd-6th share below 72%. N8. Barline
leaps beyond the octave and repeated pitches no more than the #0527 compose's. N9. Beat 2 against the figure no more
than two points above the #0527 compose's 8% dissonant and 5% bare octave (the simulation: +1 each; the review's
first build: 31% and 14%). N10. 0 checker errors, 0 two-pitch-class A-B-A-B, no parallel perfect, no refusal.
[refuted by: any of N1-N10 not met]
*The first compose, read.* N1, N2, N4-N7 and N10 held (downbeats within six 81%, the bounce 36%, perfect intervals by
similar motion 2 against 64, octave moves 23%, 3rd-6th 59%, 0 errors). N3 and N9 were refuted by their MEASURE: the nine
owed downbeats without their root were all RAISED roots (A# in C#m, E# in F#m, F#/G# in Am, B in Dm, C# in Em), which
the leading-tone exclusion leaves no candidate for -- counted over reachable roots, 0 of 618 (the #0527 compose 65 of
618); and beat 2's 11% dissonance is BWV 850's own rate (13% of its strikes, 19% of its downbeats), where the +2-point
bound was arbitrary. N8 was refuted by the build: barline leaps beyond the octave 38 against 19, repeated pitches 14
against 9. Traced case by case, two defects -- (a) at an UNSEEDED span start (every trade sub-span) the threaded
position is None, so the downbeat's within-an-octave tier never fired, though the previous strike stood in the line
(`_slot` now reads it there); (b) a repeat is oblique motion, so in a dominant bar whose raised third is excluded it
escaped the similar-motion demotion that its two alternatives both took (the repeat demotion now ranks above it) -- and
one trade-off kept on purpose: where the figure drops so low that the root's octave within reach sits under it by less
than a sixth or crosses it (8 in-span barlines), clearance wins and the bass falls further.
*Predictions for the re-verification compose* (the same, restated where the measure was wrong): P1 = N1; P2 = N2; P3
every owed soprano-led downbeat on a REACHABLE root (a natural degree of its key) strikes it; P4 = N4; P5 = N5; P6 = N6;
P7 = N7; P8 barline leaps beyond the octave and repeated pitches no more than the #0527 compose's (19, 9); P9 beat 2 at
most 13% dissonant (850's rate) and no more than two points over the #0527 compose's bare octaves; P10 = N10.
[refuted by: any of P1-P10 not met]
*The re-verification compose, read -- and the refusal.* P1-P10 all held: `prelude` and 006 byte-identical; the figure
untouched in all 30; owed reachable roots struck 618 of 618 (the #0527 compose: 65 missed); downbeats within six 75%
(59%); the bounce 33% (13%); perfect intervals by similar motion 9 (64); octave moves 23%, 3rd-6th 61%; barline leaps
beyond the octave 13 (19), repeats 1 (9); beat 2 dissonant 11%, octave 5%; 0 errors, 0 alternations, 0 refusals.
Bob, blind: A/12 (2/4) FIT; G/15, F/10, D/23, G/1 NOT FIT. Chaz tied PARTS of named faults to the order in all five --
G/1 the worst: the downbeat tiers (band, near-move, line) put 10 downbeats an octave BELOW the planned seat, which made
a root-octave-root stereotype in 9 bars and raised "both hands leaping an octave together" from 1 to 14; A/12 and D/23:
identical bass bars doubled (5 -> 10), because the order is now a function of the root alone, so equal roots give equal
bars; G/15: a refused bounce is not DEMOTED, so the seat floor still takes that pitch (a beat-2 major seventh); F/10:
barline tritones stay, since no strike knows the next bar's root. On what the earlier rounds named, the bass improved
(ping-pong 7 -> 0 in G/1, similar-motion perfects to 0, a line of downbeats Bob praised in D/23), but the gate is the
ear's and it refused. Two designs refused, each fix surfacing the next fault: the coupled-space stop
(way_of_working.md). The code is DELETED (parked work is addressed or deleted, never archived); this note is the record.
*What the next attempt must answer* (its own design, not more ranking tiers): (1) LOOKAHEAD -- 850's last strike falls a
seventh or an octave onto the next root from that root's step or unison (25 of 27 barlines), so the request needs the
next bar's root; (2) a BAR GESTURE mined from 850 (root, bounce, fill; the compound low/high strands) chosen per bar with
its own variety, not a ranking that makes a bar a function of its root; (3) the seat as the register authority's
floor AND ceiling for the downbeat, not a band either side; (4) motion against the figure measured as a pair (both
hands leaping together), not only similar motion into a perfect interval. Until then the leaping bass is master's, and
toccata F/10's `literal_repeat` stands (the #0527 change removed G/1's and G/20's).

**The third attempt -- the compound line with lookahead, STOPPED IN SIMULATION before any build (2026-09-29).** It
answered all four points above, and the pre-read shows the leaping bass is not where these pieces fail. *Corpus.* Over
every two-actuator movement in canonical.db, only BWV 850 (and the lute 999) strikes about once a beat, by leap, under a
running upper line; 924a (a rising arpeggio dropping an octave into the barline, stepwise descents, an octave bounce on a
pedal) and 926 (an octave bounce, low-high-low, on held harmony) are its nearest relatives. Read as strands, 850 zigzags
low-high in 24 of its 28 bars; its downbeats move within five semitones 27 of 27; its beat-2/beat-4 strand holds or
steps in about 40 of 55 moves; its last strike falls a seventh (15) or an octave (7) onto the next root. Read as a PAIR,
the hands never leap a fourth or more the same way at one onset (0 of 111; 924a 1 of 37, 926 0 of 61) and both leap
contrary 49 of 111 times, because 850's figure mirrors the bass (its beat contour down-up-down against the bass's
up-down-up, contrary 79%) and STEPS into its downbeats (24 of 27). Ours (`praeludium` seeds 1-30, organ, 627
soprano-led windows) leaps with the figure 112 times in 1,081 moves, and the figure LEAPS into 65% of its downbeats,
either way about equally: the drawn cell re-seats on each chord. *The design, simulated.* A pre-compose simulator (the
real requests of real composes recorded and a candidate replayed over them, chained; master's own `_leaping_bass`
replays 1,910 of 1,910 windows exactly, and its output spliced into the composed `.note` is byte-identical to it) ran
the downbeat on the plan's lane, a low strand on even strikes and a tenor on odd ones, the last strike planned against
the NEXT window's lane and figure note (the renderer spinning every window's figure before any second voice, which moves
no note), and as rules: no repeated pitch, no two-pitch-class A-B-A-B, no leap a fourth or more with the figure's own
leap into that onset or into the next downbeat, no tritone or unison into the next downbeat, no move beyond the octave,
and the operator's 2026-08-14 shape ruling ("a shape may repeat once transposed, but the third bar must change") applied
to the bass bar, the bar chosen whole by depth-first search. Against master: leaps with the figure 112 -> 0-6, downbeats
on the lane 464 -> 618 of 618 owed, barline tritones 18 -> 1, and the `literal_repeat` loops of F/10 and C/46 gone.
*The pre-read.* Bob read the simulated bass spliced into master's composed pieces (G/1, G/15, F/10, D/23, A/12), and
master's same five, and BWV 850 itself, all blind under one prompt: 11 of 11 NOT FIT, 850 included (on its cadenza's
chords, a MIDI actuator split, and a "stall" in bars 18-26). In all ten of ours the first faults are INHERITED and none
is the bass's: the figure transposed as a block a tenth over the bass root (planed sevenths, parallel tenths and fifths,
register cliffs at the barline), a root walk that circles (dominants unresolved, two-chord rocking, no cadence for 16
bars) and literal bar repeats. Of the bass faults master's reads name, the candidate removed the downbeat in the tenor
(G/15 5, 15, 17; F/10 13, 15), the unvoiced and tritone barlines (F/10 9-10; A/12 3-4, 4-5, 8-9, 13-14), the octave on
beat 4 dropping a ninth or more (G/15 3-4, 6-7, 8-9, 9-10) and the two-note shuttle (G/15); it introduced open fifths
and octave doubling against the figure on beat 2 (D/23 throughout; A/12 7, 9, 11-13) and drops beyond the octave inside
the bar (G/1 3, 12, 17, 18, 20, 26; F/10 13). *The stop.* Refined in simulation, each fix surfaced the next named fault:
the octave bound cut the drops (moves beyond the octave 9% -> 2%); the tenor on an imperfect consonance first cleared
the beat-2 fifths and fell back to root-third-root, master's own stamp (named in D/23's master read); master's strike
order kept under the same rules doubled the octaves with the figure (strike 2 5% -> 12%, strike 4 11% -> 22%), because
the pair and repeat rules take the imperfect strikes away (the refusals of an imperfect last strike: pair 92, repeat 75,
the octave bound 38, the alternation 32). The coupled-space stop (way_of_working.md), reached before a compose.
*Chaz.* The cause is upstream of the bass, twice. 850's figure steps into its downbeats and mirrors the bass, so its
bass has every chord tone free; ours re-seats by leap into two downbeats in three, so the pair rule leaves the bass one
or two chord tones, often the figure's own. And what Bob hears as a bass line is the LONG-RANGE downbeat line -- of 850:
"two long descents, D3 to D2 in bars 1-13 and B2 to D2 in bars 16-25" -- which 850 gets from inversions and pedals under
a directed harmony; ours are root-position roots of a walk that circles, pinned on the lane. Nothing of the bass was
built. What would move these pieces is the figure's voice-leading across the barline and a walk with a directed bass
line, not the leaping bass. *The figure's barline entry was then designed and prototyped the same day and STOPPED at the
prototype* (`praeludium_figure_entry.md` §6): a planned opening member and octave took the barline within a step 25% -> 39%
and cleared F/10's block jumps, but the fifth opening brought four new faults Bob named, and the third alone is
marginal; both his reads point at the figure's generative model -- a cell transposed per chord, where a pattern
prelude arpeggiates a voice-led chorale. *The operator then heard the five prototype pieces and ruled "toccatas are
all approved" (2026-09-29), overruling Bob: the entry was BUILT the same day, reproducing the prototype note for note
(`praeludium_figure_entry.md` §7; the texture preset key `figure_entry: voice_led`).* *(The N-voice parts core's M1
plans it inside fill 1 of the line plan, `planner.spun_runner_entry`, and records each bar's entry on its runner
window; the key and the programme stand, `figure_memory.md` S3.5. Its generalisation to every statement seam, LINE,
is designed, not built: stage M1c, S3.2.)* *(A fourth attempt, the N-voice parts core's M1w on his D_7 note ("follow
is all crotchets, bland"), built not a refined 850 strike but Bach's other keyboard-prelude basses under a running
figure, drawn per piece as a hull and solved for pitch -- B1 above, `figure_memory.md` S4.2 "M1w". BUILT, NOT
ENABLED: Bob refused both blind reads (a patchwork of models' rhythms; contours re-fitted into see-saws), so
master's 850 strike stayed on every praeludium.)* *(Its redesign, design C (2026-10-02,
`output/nvoice_parts/bass/design_c.md`: one model per run, its own restatement rate, the bass solve's `seesaw` tier),
is LIVE on every 2/4, 3/4 and 4/4 praeludium; Bob, blind, preferred it to the 850 strike on D_7, G_4 and D_1. The
strike stays on a 6/8 praeludium only, under the hull floor.)* *(All of it, the voice-led entry included, was
deleted with the praeludium on 2026-11-25, d762c8905.)*

**B1b step 1 re-analysed before build (2026-09-16) — "`D.pedal` as-is" is not the corpus's opening,
and the build takes the corpus's.** Read from `data/mined/motion_preludes/decorated/`: the slice's
tonic-pedal openings are 846 (tonic held 2 bars), 861 (2.2), 860 (2.5, re-struck in octave eighths),
872 (3.5, held halves) and 865 (4, the low tonic struck on every downbeat inside its running bass —
which is why the device detector files 865's opening under `D.trade`, not `D.pedal`). In **all five the
piece's own running figure sounds over the tonic from bar 1**, and at bar level every chord above the
pedal keeps the tonic (I · IV · vi; 872's vii° and 860's ♯iv° are half-bar passing chords, B3's clock).
The engine's `D.pedal` is none of that: its upper voice is the VM gather's generic `F.arpeggio`, not the
drawn figure (the second note-maker B2 forbids conflating); its holder is drawn `walk` 93 % (a chord
tone re-chosen each bar, so the tonic is gone at the first chord without it); its last bar funnels
through `cadence_arch` "into the close"; its roots are the body walk's slice with no pedal constraint;
and a 2-bar pedal block is swell-eligible. Forcing the walk to START on the mined `D.pedal` also hands
it that device's successor row (`D.trade 3 · D.sequence.down 2 · D.close 1`): no ground in about two
seeds of five and an 8-bar all-pedal body in one in ten. So step 1 was built as follows — **and
RETIRED the same day by the operator's ear** (2026-09-16, `d:\downloads\serenda\pedal_preludes`:
*"preludes2 were quite good. pedal_preludes are bad"*; ruling: remove the line from master and move on
to B3; the code below was reverted, `prelude` never changed). The A/B was not clean, which is the lesson
to keep: prepending three bars changed `body_bars`, so the phrase plan, the spine's phases and the break
crests were all re-drawn and only the last 2–4 bars of each piece matched its `prelude` seed — five new
pieces, not preludes2 with a foundation. A future pedal opening must leave the body note-for-note (plan
the pedal outside the body) or it cannot be heard alone. The one fault Bob named in the opening itself,
a returning chord replaying bar 1 at bar 3, is the engine-wide #0415.
- **`pedal_prelude`** — `prelude.yaml` with `contract: interlocked_bass_engine`; nothing else differs.
- **`D.pedal.tonic`**, a base recipe: a STATE SPIN of the drawn figure (`F.subject`) over
  `harmony: {op: pedal, degree: 1}` in the new texture `spun_pedal`, `span_bars: 3` (four of the five
  openings hold into a third bar; median 2.5). The contract PREPENDS it to the walked chain after the
  walk and the #0207 gather have decided exactly as the `prelude` seed does
  (`device_schedule_contract.with_opening_pedal`), so the rest of the piece is the prelude's walk.
- **`spun_pedal`** (`realizer/spun_pedal.py`): the figure over the tonic, struck on every strong beat
  and held to the next (the `spun_gesture` support's rhythm, 846/872's held halves in 4/4), one pitch
  for the whole span, seated nearest the bass seat on its own side of the figure; the render REFUSES a
  span whose grid slot lacks the pedal's pitch class (the applied-dominant bloom and the key-seam pivot
  skip it, as they skip `pedal`).
- **The harmony over a held pedal** (`planner.harmonic_grammar`, `planner.phrase_plan`): over the held
  bars the walk withholds every root whose triad lacks the held degree, and a phrase close that lands
  there is drawn only from closes that keep it (the plagal IV→I over a tonic pedal); empty `held` is
  byte-identical.
- **The swell never crests on a pedal**: `swell_block` declines a block whose harmony op is `pedal`
  (a held foundation is not a diminution panel; on the VM gather the drawn swell was a silent no-op
  that widened the pedal). `prelude` seeds 1–5 walk no `D.pedal`.
*Prediction, stated before code (§5.5 step 6).*

**B2 — The derived companion per phase (E5), replacing the unrelated second cell.** The §13
companion mechanism already carries a per-span cell and splits the ground at slot boundaries
(`_split_by_slot`). B2 changes WHAT the companion is and WHEN it enters: a DERIVATION of the head
from the live-able `cell_transforms` verbs (`step_run`, `invert_cell`, `lift_rest`, `drop_anchor`,
`subdivide_cell`, `ornament_cell` -- the last never wired, deleted at the parts core's K3), assigned per journey PHASE — a new phase is a new figure, the
48/94 majority's behaviour — never a per-bar coin and never a weighted `draw_figure` with authored
weights. The VM's per-run `realize_scale` / `realize_broken_chord` are **not** used: `realize_span`
delegates a whole span on `state_subject`, its per-bar path seats a pedal pitch and swaps the moving
peer for the pedal companion, and `realize_scale` draws its own run and never sees the head — two
note-makers that must not be conflated. The trace's per-bar label (today a third source,
`plan_tree_block.bar_figures`) reads the realised cell so label and realiser cannot diverge.
*First follow-on fault:* a derived cell whose reach exceeds the head's fails `cell_seats_spans` on
some bar — derivations are drawn seatable like the companion is.

**B3 — The half-bar harmonic clock (E2).** The first draft cited #0344 as proof the body renders two
figures per bar on half-bar slots; #0344's own 2026-09-05 update retracts that root cause
(`slots_per_bar` is 1 for every bar; the collapse was the liquidation augment). B3 is new machinery
at four links: a slot-resolution proto builder in the harmonic planner, a slot-keyed
`FigurationSpec.progression`, a slot-aware ISA slice, and a per-slot spin loop in
`spun_gesture`/`spun_cell` (the figure re-seats per slot; a half-bar cell then states each of its two
statements on its own chord — the re-entry that is not a literal repeat). `max_root_run` stays 1 at
slot resolution: two identical adjacent half-bar chords are forbidden, so a whole-bar chord is
unreachable on a `half_bar` piece — intended.
*First follow-on fault:* the figure stating slot 1's chord across slot 2 — `chord_not_stated` on
every second slot and strong-beat non-chord tones against it; a rise of either is the stop.

**B3 re-analysed before build (2026-09-16) — the clock is a METRE property, the dominant holds its
bar, and the figure re-seats; the four-link sketch above is replaced by a lighter one.** Measured by
`tools/research/mine_half_bar_clock.py` → `data/mined/_corpus/half_bar_clock.yaml` over the 91 members of the
preludes slice's break grammar. A bar's chords are the runs of equal roots over its notated beats
(`tHarmony`), a single-beat chord between two equal roots collapsed as the figure's neighbour (BWV 847
bar 2 alternates F minor and D diminished every quarter); a bar with an unnamed beat is skipped.

1. **What "half bar" means, per metre.** One-chord share of named bars, swap-dialogue members (all
   contracts in brackets): 4/4 **0.13** (0.23), 2/4 0.32 (0.32), 2/2 0.35 (0.31) — against 3/4
   **0.48** (0.51) and 3/8 **0.46** (0.51). A two-chord duple bar changes on its midpoint beat (4/4
   beat 3 in 64 % of the raw reading; collapsing neighbours moves part of it to a last-beat approach
   chord; 2/4 and 2/2 beat 2, forced). 6/8 and 12/8 are named too sparsely to read (14 % and 24 % of
   bars), so the decorated midpoint labels stand in — there the midpoint IS the dotted beat — and read
   6/8 swap dialogue 0.85 changed. So a half bar is the midpoint of a bar that divides into two equal
   beat groups (2/4, 4/4, 2/2, 6/8, 12/8). **A triple bar has none**: in Bach's triple-metre preludes a
   bar keeps its chord about half the time, the second chord (when there is one) lands on beat 3 of 3/4
   (55 %) or beat 2, on the third eighth of 3/8 (70 %), per-piece one-chord shares run 0.12–0.87, and
   no structural correlate separates the one-chord bars (tonic root 0.59 against 0.40, the previous
   bar's downbeat root again 0.60 against 0.45, the root falling a fifth into the next bar 0.60 against
   0.44). There is no half-bar clock to build there: **3/4 and 3/8 preludes keep the bar clock.**
2. **Which duple bars keep one chord: the dominant held into its resolution.** A bar whose root FALLS A
   FIFTH into the next downbeat keeps one chord in **0.60** of such bars against **0.21** of every other
   bar (all contracts, 119 / 439 bars; swap dialogue 0.52 against 0.16; the decorated midpoint reading
   agrees in direction, 0.30 against 0.13).
3. **The figure RE-SEATS at the change.** 4/4 bars changing on beat 3, running voice: the first note at
   the half bar is a tone of the new chord in 0.94 (swap dialogue 0.97); the halves share a rhythm in
   0.56, and given a shared rhythm the contour in 0.78 (1.00) but the exact intervals in only **0.07**
   (0.11) — against **0.76** (0.38) exact intervals over one chord. The second half restates the
   gesture on the new chord, its intervals re-fitted; it does not run the first half's pitches on. The
   baseline shows what running through costs: `prelude` Bb_1's head is BWV 855's two-half cell, and its
   artefact sheet marks the upper voice's beat-3 note FREE (a non-chord tone) in bars 1, 2, 5, 13 and
   20–24 — the cell's literal −4 join lands where 855 changed chord.
4. **The within-bar move and the landing** (duple bars changing at the half, all contracts, 144 bars):
   X→Y falls a fifth 0.33, rises a fifth 0.10, falls a third 0.20, rises a third 0.08, steps up 0.11,
   down 0.12, tritone 0.06; the second chord into the next downbeat, Y→Z: falls a fifth 0.38 (the
   second chord is the next downbeat's dominant), steps up 0.20, falls a third 0.12, steps down 0.11,
   the same root 0.09, tritone 0.06, rises a fifth 0.03, rises a third 0.01.

**The design.** Every other genre, and every 3/4 and 3/8 prelude, stays byte-identical.

- **(a) The clock is the brief's `harmonic_rhythm` axis** (definitions.md: `bar` · `half_bar` · `beat`),
  inert until now. `prelude.yaml` declares `half_bar` — the swap dialogue's mined clock, 9 of 9 motion
  members; the brief resolver narrows it to `bar` on a metre with no half bar (item 1), so the score
  header's "Harmonic rhythm" states the piece's real clock. `praeludium` keeps `bar` (its
  contract's mined clock).
- **(b) The grid (planner).** On a `half_bar` piece `plan_harmonic_grid` takes a clock context (as it
  takes `quality`) and, AFTER the functional passes (the dominant prep, the applied V/V, the seam pivot)
  and before resolve, splits each plain figuration bar of a spun family at its half: the bar's planned
  root X on the first half; on the second, Y drawn on the clock's own seeded stream among the local
  key's diatonic degrees, Y ≠ X and Y ≠ Z (Z the next downbeat's root: a chord held over the barline
  re-seats the figure onto the chord it just left), weighted by the mined within-bar move X→Y times the
  mined landing Y→Z, each pooled to motion class and direction (the finest fold grain has an empty
  cell at 144 bars). It HOLDS a bar whose root falls a fifth into the next downbeat (item 2), a bar that
  already carries an authored whole-bar function (the final dominant prep, an applied V/V, a seam
  pivot), a pedal bar, a bar with no next downbeat, and (A3b) a co-run's C bar, where the figure walks: the breath
  slows the harmony with it, its ticket still thrown. The bar-level walk, the phrase plan, the break
  plan and every earlier draw are untouched. A half-bar slot draws a triad through the existing
  `MIN_SEVENTH_SPAN` gate; a held bar keeps its bar-long draw.
- **(c) The figure (realiser).** The spun orchestrator reads every chord window of a bar
  (`realize_window.bar_windows`, now `register/chord_window.bar_windows`; one window per bar everywhere today). The cell still tiles from the
  barline; at a window start the note there re-opens on that chord's opening tone (the third for an
  upper figure, the root for a bass figure, exactly as at a barline) and the cell's intervals run on
  from it — a half-bar cell states each statement on its own chord, a whole-bar cell keeps every note
  and its rhythm and re-seats its second half (item 3). The second voice is called per window on that
  window's seat, leading tones and quality tones; a window start is always an attack (the moving peer
  re-attacks it and states the new root when it is the bass; a held support strikes it even on a weak
  beat, 2/4). The cell draw admits a cell only with an onset at the half bar (2 of the 16 4/4 pool
  cells lack one) that seats in every window.
- **(d) The trace** names both chords of a split bar and the piece's clock.

Not addressed, stated: the triple metres' one-chord-in-two bars and the duple last-beat approach chord
(no placement rule measured); the tonic correlate (0.32 against 0.14, second-order); #0415 — a bar
replays only if both its chords return, so replays should thin, but no bar-identity rule is added;
#0404 — split bars draw triads through the existing span gate, which removes their bar-long sevenths as
a consequence, not as that finding's fix.

**Outcome (2026-09-16, built on `s/prelude-b3`; MERGED by operator ruling after the delivery) — the structure held, the realisation made new
faults, and the method's hard stop fired.** One confirming compose against the fresh master baseline
(`output\pruned_worktrees\prelude-b3\b3_baseline` (deleted 2026-10-06) / `output\pruned_worktrees\prelude-b3\b3_confirm` (deleted 2026-10-06), read by file only):

- *Held.* F_2 (3/8) and Eb_5 (3/4) byte-identical in `.note`/`.mid`/`.trace`/`.brief`; `praeludium`
  1–2, `prelude_arch` 1 and `invention` 1000 byte-identical in `.note`/`.mid`. Bb_1, Bb_3, Bb_4 keep the
  walk, blocks, break plan, head figure, companion verb and every downbeat root; Bb_3 and Bb_4 hold exactly
  the predicted bars; every split bar engraves two triads; in every split bar the figure's note at the half
  sounds the second chord; the lower voice attacks every half (47 of 47) and states the new root in 41;
  0 errors, 0 `chord_not_stated`, 0 `parallel_perfect`; Bb_1's beat-3 FREE marks are gone from bars 1, 2,
  5, 13, 20–22, 24. 737 targeted tests green, lawcheck clean.
- *Missed, both in the bar list and not in the rule.* Bb_1 bar 25 also holds: it carries the sequence's
  applied V/V (the prep's degree 5 blooms the degree-2 bar before it), an authored whole-bar function the
  design names; the list modelled falling fifths and the final prep only. Bb_1 bar 23 keeps its FREE mark:
  it is a held bar (A falls a fifth to D), so the list contradicted itself.
- *Blind Bob, 0 of 3 FIT* (Bb_1, Bb_3, Bb_4; the unchanged F_2 and Eb_5 not re-read). Attributed bar by bar
  against the baseline, his faults split into what the baseline already had -- the appended close (Bb_1
  b28, #0417/#0407/#0399), the replay of a returning bar (Bb_1 b25–26, Bb_3 b8/b11, #0415), the
  parallel-sixth return (Bb_3 b16–18), the seams' cross-relations -- and faults B3 MADE, from three roots:
  1. **The mid-statement re-seat (realiser; the design's over-claim).** `spun_cell.spin_bar_figure` /
     `spun_rosalia._spin_bar_rosalia` re-open the FIRST note inside a window on the chord's opening tone and
     run the cell's intervals on from it. Where the window starts inside a statement -- every whole-bar
     cell, and a relief or liquidation augment of a half-bar one -- that note is not the statement's
     opening, so the cell's skeleton lands on the new chord a step or two off: F5 repeated over E2 (Bb_1
     b17–19), the alternation cell's axis on B♭1 under F (Bb_3 b10), a held E♭5 over G minor (Bb_4 b17).
     Item 3 measured that Bach RE-FITS the intervals at the change (exact intervals kept in 0.07); the build
     kept them literal. Anchoring the statement instead of the note is not the cure: it puts BWV 855's
     second half a step below its chord on the strong beat. How a whole-bar gesture's second half is
     re-fitted to a new chord is unmeasured -- the next analysis.
  2. **Two root obligations a bar (realiser, the moving peer).** `spun_peer._ranked_peer_positions` ranks the
     root above the step tier at each window's first onset (#0329), and nothing vetoes a melodic tritone:
     with a root at every half the bass leaps twice as often -- B♭2→E3 into Bb_4 b6, E3→B♭3 in b11 -- and
     the peer's consonance with the figure after the leap gave Bb_3 b3 parallel ninths.
  3. **The second chord's context (planner).** `harmonic_planner_clock.second_degree` (a) draws in the
     outgoing key at a key seam, so A minor slides a semitone into the incoming A♭ (Bb_4 b12→13); (b)
     concentrates on the next downbeat's dominant, so bars sharing their neighbours draw one chord and a
     literal bass-led half repeats (Bb_3 b8, b9, b11 all over G minor; Bb_1 b11–12 over D).

  These are follow-on faults of the change -- the first hard stop in `way_of_working.md` -- so no second
  compose was run and the build was held off master until the operator ruled; he ruled "commit, merge, ff,
  prune" (2026-09-16), so B3 is the `prelude` on master and roots 1-3 are the next B3 work. Delivered for the ear as built (`d:\downloads\serenda\preludes3`,
  F_2 and Eb_5 unchanged against a fresh master). Next: re-analyse root 1 (the re-fit) and roots 2–3 into a
  second B3 build. The operator's ear verdict on `preludes3` against `preludes2` came the same day: APPROVED.

**B3 refit — the three fault classes re-measured from the corpus (2026-09-16).** The same 91 members, the same
bar reading (`tools/research/mine_half_bar_clock.py`: `tHarmony` beat roots, neighbour flickers collapsed), simple duple
bars whose one chord change lands on the half. Numbers are all contracts (swap dialogue in brackets). The
measurement scripts are preserved beside the confirming compose (`output\pruned_worktrees\prelude-b3-refit\scripts` (deleted 2026-10-06)).

1. **How Bach re-fits a statement's second half (root 1).** 91 bars (56) whose running voice states both halves
   in one rhythm, at least four notes a half. The second half is not the first TRANSPOSED: one uniform diatonic
   shift carries it in 0.20 of the two-chord bars (0.18), exact semitones in 0.02 (0.03), each note keeping its
   chord role (root to root, third to third) in 0.27 (0.30). It is RE-FITTED: a first-half chord tone is a chord
   tone again in 0.90 (0.90); the second half's pulse notes (its eighth grid) sound the new chord in 0.82
   (0.88); its contour survives in 0.48 (0.66); a note moves 2.1 diatonic steps on average. Five rules rebuilt
   Bach's second half from his first and were scored against it:

   | rule | pulse notes on the new chord | contour kept | note match (best tied option) |
   |---|---|---|---|
   | literal — no re-fit | 0.49 (0.47) | 1.00 | 0.16 (0.19) |
   | the root motion — a chord-relative transposition | 0.72 (0.77) | 1.00 | 0.16 (0.18) |
   | one uniform shift, the smallest putting the pulse on the chord | 0.83 (0.89) | 1.00 | 0.28 (0.28) |
   | **that shift per STRAND** | **0.87 (0.95)** | **0.96 (0.93)** | **0.32 (0.35)** |
   | every pulse note to its nearest chord tone | 1.00 | 0.55 (0.70) | 0.38 (0.39) |

   The strand shift reaches Bach's consonance and keeps the gesture. A running figure is an implied polyphony:
   BWV 855's low note under its oscillating upper line (in its bars 5–7 the low note steps down at the half
   while the upper line holds or rises a step), an alternation's axis against its moving line (BWV 881: the axis
   holds as a common tone while the line moves a third). Where two shifts are equally near (a pulse note a step
   between two chord tones), the figure's top note went down (17 of 18; 12 of 12) and its bottom note up (9 of
   21; 9 of 11): ties move INWARD, so an implied voice closes on its partner instead of splaying away. (Scored
   whole, down-at-every-tie and inward differ by 8 notes in 549.) The build's re-seat is none of these rules:
   it re-opens the window's first note on the chord's opening tone and runs the intervals on, so where that
   note is a figure's low note or its moving line, the other strand lands a step off the chord for the rest of
   the bar — Bb_1 b17–19's F5 pulse, Bb_3 b10's axis on B♭1, Bb_4 b17's held E♭5.
2. **The bass at the change (root 2).** The lower voice under a running upper voice, 138 bars (106). At the half
   it attacks in 0.77 (0.74) and sounds the ROOT in only 0.32 (0.28) — the third 0.26 (0.23), the seventh 0.21
   (0.24), the fifth 0.15 (0.17) — against 0.46 (0.49) at the downbeat; it arrives by a step or a third in 0.73
   (0.69), and by a tritone NEVER (0 of 106 moves; 0 of 78), where the downbeat takes one in 0.05 (0.06). The
   upper voice over a running bass does the same at the half: a chord tone in 0.98 (0.94), by a step in 0.59
   (0.47), never by a tritone (0 of 41; 0 of 17). `preludes3`'s lower voice states the root at 41 of its 47 halves:
   `spin_bar_peer` ranks each window's first onset as a DOWNBEAT, so the root obligation (#0329) fires twice a bar.
3. **The second chord's context (root 3).** (a) The bar BEFORE a key change, 135 bars (79): it splits as often as
   any bar (two chords 0.29 against 0.25 elsewhere; 0.35 against 0.28), and its second chord's triad is diatonic
   to BOTH keys in 0.59 (0.54), to one key in 0.38 (0.42), to neither in 0.03 (0.04) — the second chord is the
   PIVOT. The build draws among the outgoing key's degrees only: Bb_4 b12's A minor is F major's and not E♭
   major's, and slides a semitone into A♭. (b) CONSECUTIVE split bars, 90 pairs (52): the second chord repeats in
   0.13 (0.06); `preludes3` repeats it in 6 of 36 pairs (0.17).

**The design — additive to B3.** The clock, the hold rule, the windows, every statement that OPENS at a window
start and every downbeat stay as built.

- **(e) Root 1: the tail re-fits; the statement does not re-open** (`realizer/spun_refit.py`). Where a chord
  window starts INSIDE a statement (a whole-bar cell; a relief-augmented half-bar cell), the statement's notes in
  the window are its literal CONTINUATION — the positions it takes from its own opening on the chord it began
  on — re-fitted strand by strand onto the window's chord. The strands are the cell's own: its register halves
  where the widest gap between its position levels is a fourth or more (855, 846), its even and odd notes where
  every interval turns (884, 887: the alternations), else the whole cell. Each strand's notes in the window move
  by ONE diatonic shift within a fourth: the one putting the most of its pulse notes (the grid twice the cell's
  shortest value; all its notes where none falls on it) on the chord's tones, the smallest such, inward at a tie
  (the top strand down, a strand below it up), never out of the figure's compass. The note builders
  (`spin_bar_figure`, `_spin_bar_rosalia`) now render only the statements that START inside a window — the
  re-seat is gone — and the strong-beat snap and the quality-tone weave apply to the window as before.
- **(f) Root 2: the half is a line onset, not a second downbeat** (`realizer/spun_peer_change.py`). The moving
  peer's first onset in a window that starts inside the bar keeps its attack but loses the root obligation. Its
  ranking: no melodic tritone first; then the consonance and clearance keys; then a tone of the window's chord;
  then the near tier; then a step or a third over a repeat or a wider move; then the line's own keys. The bar's
  downbeat ranks exactly as before. `SecondVoiceRequest` gains the window's `chord_pcs`.
- **(g) Root 3: the second chord is a pivot at a seam and new each bar** (`planner/harmonic_planner_clock.py`).
  At a key seam the second chord's natural triad must lie inside the incoming key (its scale; the raised sixth
  and seventh in minor); after a split bar it must not repeat that bar's second chord. The ticket is still
  thrown over every option. A draw the refit admits stands where it fell; an excluded draw is re-mapped by its
  position inside the excluded mass onto the admitted mass. That is the filtered distribution, without
  spending the stream again, so only a bar whose own draw was excluded changes its chord. A bar left with no
  admitted second chord holds, its ticket spent.

Not addressed, stated: the downbeat's root obligation and its own leaps (Bach takes a tritone there in 0.05);
the triple metres; #0415 (a bar with both chords returning replays: Bb_3 b8/b11); a second chord's drawn
QUALITY (the quality draw may raise a degree's root, #0360, and the pivot rule reads the degree's natural
triad); the parallel ninths and sevenths between a moving peer and a stepping figure line that the bar clock
already makes (Bb_3 b10, b13).

**B3 refit Outcome (2026-09-16, built on `s/prelude-b3-refit`; one confirming compose; the method's hard stop
FIRED on two follow-on faults; held off master until the operator's ear on `preludes4`: "preludes4 approved" --
MERGED, rebased onto master `5e47e2d2` and re-gated).** Read by file against the fresh master baseline (`output\pruned_worktrees\prelude-b3-refit\refit_baseline` (deleted 2026-10-06)
and `output\pruned_worktrees\prelude-b3-refit\refit_confirm` (deleted 2026-10-06), the scripts beside them in `scripts`, blind Bob's inputs in `bob`):

- *Held.* F_2, Eb_5 and the four other-genre pieces byte-identical. Walk, blocks, break plan, CLOCK count, heads,
  companion verbs and every split/held bar unchanged. The second chord moved in exactly the eight predicted bars,
  seven to the predicted root and Bb_1 b18 to the predicted degree (VII, which the quality draw spelled C♯°). Five
  of the six named tails note for note; Bb_1 b18 the same positions, C♯5 for C5 under that C♯°. The re-fitted
  tails' pulse notes sound the chord at 62 of 64 in Bb_1 (the two misses in b12, where the speller writes C natural
  against A major because C♯ would stand next to B♭ — L007's no augmented second), at two of three in eleven Bb_3
  tails, at 1 of 1 in Bb_4. At the 47 halves the peer never leaps a tritone (baseline 2), takes the root at 9 (28)
  and a chord tone at 43 (42). 0 errors, 0 `parallel_perfect`; 265 targeted tests green; lawcheck clean.
- *Missed, and understood.* (a) Bb_1 b13's DOWNBEAT root moved C → C♯: b12's new second chord changed the quality
  draw's no-repeat chain, b13 drew VII's diminished quality, and #0360 roots that a semitone up. "A root never"
  was wrong: a root moves with its quality. (b) The peer repeats its pitch at 11 halves, not at most 5
  (baseline 10): the change onset ranks consonance, clearance, the chord, the tier, the register window and the
  seam approach above "a second or a third", so a consonant common tone still repeats. (c) Bb_3 b19, a split relief
  bar the prediction's tail count left out.
- *The FOLLOW-ON FAULTS — the stop.*
  1. **The second chord goes unstated.** `chord_not_stated` rose from 0 to 8 in Bb_1 (b2, 9, 12, 13, 14, 15, 17, 24,
     every one a second half) and from 0 to 1 in Bb_4 (b11), against at most 1 predicted. Roots 1 and 2 were
     designed apart and are coupled through WHO STATES THE CHORD at the change. The strand re-fit keeps a pulse
     that already sits on any chord tone — often the fifth: Bb_1 b2's upper line circles D6 over G minor with its
     low note on D5 — and the change onset no longer takes the root, so the root goes unsounded (b2's bass takes
     B♭1). Measured after the fact, which is the analysis that should have come first
     (`half_statement_mine.py`): in Bach's two-chord bars the FIRST BEAT of the second half sounds the root in
     some voice in 0.91 (all contracts 0.90), in the lower voice in 0.54 (0.60), the third 0.94 (0.88), the fifth
     0.87 (0.81), and the whole second half sounds root and third in 0.91 (0.84). The baseline sounded the root in
     that beat in 0.98, in the lower voice 0.87; the refit 0.77 and 0.36. Root 2's corpus read measured the note
     attacked AT the half (the root 0.28–0.32), not the beat after it, where Bach's bass reaches the root more
     often than not.
  2. **Two strands collide.** Bb_3 b19's relief-augmented alternation has its axis on E♭5 a third above its line on
     C5. Neither is on B♭ major, and each is a tie between a step up and a step down. The INWARD tie rule sends
     the line up and the axis down, both onto D5, and the alternation flattens to D5 D5 D5. The tie data was
     single notes (the top note down, the bottom up); two strands a third apart must not both move inward.
- *What the next analysis must settle, before any code.* (i) Who states the second chord's root in the first
  beat of the second half, voice by voice, and whether the change onset should carry a chord-statement
  obligation (the chord tones the window's first beat does not already sound, root first — the mirror of the
  quality-tone `want`) or the re-fit should prefer the shift that states the root. (ii) A strand tie rule that
  keeps each strand's interval sign against the other (no crossing, no unison). (iii) Whether the speller's
  L007 un-raise belongs in the re-fit's chord model. Delivered as built to `d:\downloads\serenda\preludes4`
  (copied from the confirming compose, not recomposed).
- *Blind Bob, 0 of 3 FIT* (Bb_1, Bb_3, Bb_4 as `piece_m`, `piece_t`, `piece_x`; the rubric and the `.note` alone),
  attributed bar by bar against the baseline and his `preludes3` reads:
  - **Gone — the three B3 fault classes as he named them.** Bb_1 b17–19's F5 pulse over E2 and E5 over F2; Bb_3
    b10's axis on B♭1 and b3's parallel ninths (a passing major-seventh rub is left at b3 beat 6); Bb_4 b17's held E♭5
    over G minor; the bass tritones into Bb_4 b6 and b11; the A minor sliding a semitone into A♭ at Bb_4 b12→13;
    the half-bar G2-C2-F2-C2-E2-C2 three times in Bb_3 (only the #0415 pair b8/b11 is left, identical in both
    chords); Bb_1 b11–12's recycled bass halves (bars 8–12 now "a line that goes somewhere").
  - **Kept — the classes the baseline already had.** The appended close (Bb_1 b24–29, Bb_4 b17–21; #0417, #0407,
    #0399), bars replaying a returning chord pair (#0415), the parallel-sixth shadow (Bb_3 b16–18), the tiled
    single figure and its early apex, the dialogue ending at Bb_1 b15, the drawn peer rhythm's off-semiquaver
    entries, the sour held notes at Bb_4's hand-offs (b3, b10), the downbeat diminished triads (Bb_4 b2, b6).
  - **Made by the refit — follow-on faults beyond the two above.**
    3. *An exact within-bar repeat.* Where the two chords share the tones a strand sits on, the smallest shift puts
       the tail back on the first half's pitches: Bb_1 b7 (B♭ → G minor) states D5 A4 G4 F4 G4 F4 G4 A4 twice, the
       bass rocking B♭2–A2 under it. In b17–18 the same pull undoes the rosalia's step: the upper line F5 G5 A5 G5
       A5 G5 F5 three times running ("a sequence that forgot to transpose"). Bach's second half repeats the first
       exactly in about one bar in a hundred (a uniform shift of 0, 0.05 of the 0.20 uniform bars).
    4. *Downbeat tritones doubled, 2 → 4.* The half's line onset leaves the bass where the next downbeat's root
       obligation must leap a tritone: Bb_4 b12's half on D3 (G minor's fifth), then A♭2 at b13 — the seam still
       lurches, now in the bass; also Bb_1 b9 and Bb_3 b17 (into the parallel-sixth shadow). The downbeat branch
       has no tritone veto (Bach 0.05 there), so the two onsets must be designed as one move.
    5. *The re-struck note at the half stays* (Bb_3 b8, b9; Bb_1 b13, b17), the repeat the change onset ranks too low.

  The verdict on the design: the figure re-fit and the change onset are each Bach-shaped alone, and together they
  under-state the second chord, repeat where the harmony shares tones, and push a leap onto the next downbeat.
  All three are one missing fact: at a half-bar change Bach composes the BEAT, both voices at once (the root
  sounding in 0.91 of first beats, the texture not repeating, the bass's path into the next downbeat), and the
  refit chose each voice's notes independently. The next B3 analysis is that joint beat, measured first.

**B3 follow-on faults re-measured, the change beat built and REFUTED (2026-10-02 night, lane D; his rule: measure the
change on the beat jointly before any code).** The pieces preludes4 measured no longer exist (the metre draw moved;
2/4 and 2/2 came in 2026-09-17), so the four faults were re-measured on today's half-bar pieces: `prelude` seeds 1-24
on master, 11 half-bar duple pieces (Bb_3, Bb_8, C_11, C_24, Eb_16 in 4/4; Bb_20, C_12, C_17, Eb_5, F_6 in 2/4;
F_19 in 2/2), 179 split bars (`b3_beat_census.py`, kept with the lane's other scripts in its record).
- **Three of the four sit at or under Bach's rate today:** strand collision 2 (0.01); an exact within-bar repeat
  3 (0.02, Bach ~0.01); a lower-voice tritone into the next downbeat 3 (0.02, Bach 0.05); the peer repeating at the
  half 3 (0.02, Bach 0.06-0.08). Nothing to build for them.
- **The second chord's root, measured jointly** (`joint_beat_mine.py`; Bach re-keyed by work, metre and bars, n per
  cell Bach / ours): with the runner on the root at the half the beat states it 1.00 / 1.00 (47 / 45); on the third
  1.00 / 0.81 (40 / 64; the other voice takes it 0.65 / 0.62); on the fifth 0.81 / 0.62 (37 / 53; the other voice
  0.51 / 0.53, already Bach's); 'other' 0.95 / 0.76 (40 / 17). `chord_not_stated` 31 over the 11 pieces (F_19 9).
- **Built as designed (two critique rounds: round 1 FATAL -- v1 wired the dead pre-M1w peer ranker; round 2 folded):**
  the solved peer's change row WANTS the new root when the runner's first beat lacks it (an own profile field, the
  `want` tier under `perf`, compound metres gated out). One confirming compose of the 24 seeds: only C_17 and C_24
  moved, 9 notes in all (about 0.15 %); the runner-on-third cell 0.81 -> 0.88 (>= 0.92 predicted), `chord_not_stated`
  31 -> 28 (<= 22 predicted); every bar-clock piece byte-identical. **E011 refutes it** (under 2 % moved; the fault is
  the checker's, not a listener's) and the misses are understood: the remaining unstated roots sit where `persist`,
  `tier`, `shape`, `diss` or `perf` outrank the want, and lifting the root above them is the weight knob the method
  forbids. Reverted; nothing on master. What remains is a RANKING decision -- where stating the new root sits against
  the peer's line constraints -- and the trade it buys (a leap or a reversal for the root) is the ear's.
- **Found on the way (outstanding, not this lane's to fix):** the preludes slice and its break grammar were staged
  against the corpus generation BEFORE the 2026-09-29 rebuild, and that rebuild was NOT same-roster for them: 24 of
  the break grammar's 91 member ids now address other movements (`rekey_members.py` re-keyed 87 by work, metre and
  bars). The composer reads the artefacts' content, so no composed note is wrong; every id-joined re-measurement
  against today's database refuses (the stamp gates) or would read other music.

**B3 defect — a half with no figure attack crashed the peer (found and fixed 2026-09-17,
`s/close-draw-guarantee`; operator: fix it in this branch).** Two confirming composes refused inside the body with a bare `ValueError: min()
iterable argument is empty`: prelude C seed 1000 in 2/2, and prelude Cm (klage) seed 1001 in 2/4. Path:
`spun_gesture._spin_window` → `spun_dialogue._moving_peer` → `spun_peer.spin_bar_peer` →
`spun_vertical.figure_clear_midi(fig_notes=[])`. B3 already held the DRAWN cell to a rule --
`spun_seat.cell_seats_spans` refuses a cell that does not attack at each chord window's start, where the figure
re-seats onto the new chord -- but a bar does not always play the drawn cell. Two transforms double its
durations after that gate, and a long note doubled can hold across the half with no attack: a RELIEF bar's
breath (`spun_elaboration.bar_rhythm_cell`; BWV 539's `5/8 1/8 1/8 1/8`, BWV 872's `3/8`) and the terminal
LIQUIDATION panel's augmentation (`device_schedule_seat._rederive_cell`). Seed 1001 was the second: its last body
span, bars 36-39, played BWV 922's `1/16 3/16 1/16 3/16` augmented to `1/8 3/8 1/8 3/8` in 2/4, so bar 36's second
chord got no figure note (established by instrumenting the figure build on that one compose: not a relief bar, the
cell and span as stated). `_bar_fig_notes` then returns nothing for the window and the moving peer asks for the
edge pitch of nothing. It is B3's, not the close's: latent on master in every half-bar metre (4/4 and 2/4 since B3
merged), made more reachable by unlocking 2/2 and by letting minor 2/4 seeds reach the body at all.

*The fix: one rule, applied wherever a bar's cell is decided.* The rule moved to `theory.cell_attack`
(`attacks_at`, `attacks_every_chord`) and is read by all three: the head draw (unchanged), `_rederive_cell` -- a
panel's diminution or augmentation is applied only where the transformed cell still attacks every chord window
start of the panel's bars, else the panel plays the head, as it already did when the duration vocabulary refused
the transform -- and `relief_schedule._relieved_bar_statable`, which drops a breath that would break it (after the
draw, so the stream is unchanged). The relief side has corpus backing in a count §10.4 of
`planner_authority_measurements.md` never drew out: Bach's 218 relief bars carry 217 harmony windows, about ONE
chord a bar, against about two a running bar (7,754 over 4,027) -- his breath slows the harmony with it. A bar
holding one chord is attacked at its barline by every cell, so only split bars are affected, and
`spun_vertical.figure_clear_midi` now refuses an empty figure by name. Confirmed, one compose per change: after
the relief side, C 2/2 seed 1000 composed (0 errors) and the four pieces that composed before were
note-identical; after the one rule, all five were note-identical again, and Cm seed 1001 rendered its whole body
-- to be refused at ENGRAVE by an unrelated, latent speller fault in its bar-20 gather pedal (#0480), which the
bar-36 crash had hidden.

**Carried here from the peer-currency change (2026-09-23) -- the dialogue texture's standing faults.**
Blind Bob on prelude 15 (re-drawn as a 16th figure) and prelude 24 (4/4, 8ths); Chaz traced each against
the pre-change compose of the same seed (peer_rhythm_grammar.md §6). None is that change's; all three are
this plan's texture, and the first is what the currency-keyed peer rates now wait on.

1. *A held peer note is never checked against the figure onsets it sounds through.* `spun_peer` ranks a
   candidate against `_fig_sounding(onset)` -- the figure at the peer's OWN onset -- and the parallel veto
   is the only test over the note's length (`_first_parallel_free`, perfect intervals only). Present on
   master: prelude 24 b14 beats 2 and 4 (E4 over a held D2, F4 over a held E2, ninths), b20-21 (the held
   `spun_support` bass, the same blind spot). A sparser peer exposes it more: the currency-keyed draw made
   prelude 24's peer Bach-sparse against its 8ths and gained eight clashes (parallel 7ths at b15, 9ths at
   b17; b5, b7, b8, b18), which is why the split ruling parked the keying. Direction (Chaz): score a
   candidate by its worst interval against every figure onset in `[onset, end)`, above `melodic` on weak
   onsets. It moves every dialogue piece, 16th pieces included -- an ear-gated change of its own.
2. *Weak-onset consonance ranks ninth of ten keys* in `_ranked_peer_positions` (under step size and line
   continuation), so a weak peer onset lands on the figure's dissonance freely: prelude 15 b6 and b9
   (ninths on beat 2, identical before the change), b14 (M7, m9, P4 in three 16ths), b15, b19 beat 2.5
   (D4 over C3), and the beat-3 ninths of b5, b7, b11. The same family as 1.
   *(1 and 2 are taken up by the N-voice parts core's M1w, `figure_memory.md` S4.2 "M1w": the peer is solved per
   span, a skeleton note a chord tone, no note a semitone off a figure note under its sustain, a weak fill note
   licensed by R1-R3, the attack's dissonance ranked above the line tiers; the currency-keyed rates are drawn,
   `peer_rhythm_grammar.md` S6.)*
3. *`spun_parallel`'s drum bass.* Its bass strikes every other figure note a sixth below
   (`_shadow_period`, `spin_bar_parallel`), so a 16th cell that returns to its head pitch on every 8th makes
   the bass one pitch struck three times a bar -- prelude 15 b20-24 (B♭2, D3, E♭3). Direction (Chaz): skip a
   strike that repeats the previous struck pitch, or strike the cell's pitch-distinct notes. Any
   head-returning 16th cell exposes it.

**B4 — Staircase (E3).** `transform_block_cell` generalised from two block indices to an N-step
currency plan across the tail blocks (the ground is never climax-eligible), the last step the
climax. Reachable as ≥ 2 steps only on an 8th-currency seed (about one in four where 8ths are admissible --
never in a 3/8 dialogue piece, peer_rhythm_grammar.md §6) since 1/64 is not a
legal value, and only where the alternatives rule (A3) admits the last step. 0330 is WONTFIX by
operator ruling; this reopens its Lever 3 at the sustained-block rate (about one piece in five) and
needs his explicit decision (§5.6 item 8).

**B5 — Loosening: measured, not built.** The peer draw is blind to the figure; R015 makes every
strong-beat figure onset a mandatory peer attack, and under a dense running figure every slot is a
figure slot — so onset non-coincidence cannot fall without density falling, and a slot-weight tilt
is the generation knob way_of_working names. Loosening stays in the alphabet and the mine; it gets
a mechanism only when its perceptual premise exists in words (the operator's "conversation": one
voice drives while the other reposes — a rhythmic complement, or pitch-contrary motion, which
`_ranked_peer_positions` already ranks). Not in any build step.

**B6 — The walk subordinated (E6).** The journey's phases are the frame; the plan's anchors are
forced block seams as the spine's phase boundaries already are. Known consequence (seam lens): a
forced seam splits the 15-bar `D.trade` into sub-blocks; a ≤ 6-bar sub-block becomes
climax-eligible and, if last, liquidation-eligible, `swap_roles` restarts at soprano at each
sub-block and the develop stream is reseeded per block — so the prelude's own baseline shifts under
any seam before an event is heard. B6 therefore exempts the trade ground from sub-block climax
eligibility and predicts which block carries the climax after the seam. The devices-per-phase and
textures-per-phase choices are the operator's (§5.6 item 9), not a `D.trade` 15-bar default.
Byte-identical for any schedule_type without a break grammar (the `has_journey_spine` pattern).

### 5.4 What is NOT re-proposed

- Curated rhythm templates for the cell (`prelude_subject_spine.md` — refuted by ear, "unbearably
  slow"). The figure stays dense; rhythm lives in the break.
- Rhythm-varied cells as the primary lever (0330 Stage 1). Subordinate to A1's provenance fix.
- A per-piece random draw of *which bars* get an event (`planner_authority_rejected.md` §3): kind
  and count are drawn, placement is by anchor.
- The refused rhythm plan (`planner_authority_rejected.md` §9): nothing here ships a per-slot
  density class, a bar-context multiplier or a density-curve walk; A4 raises the peer's drawn set to
  an existing cap in one anchored window and B5 builds nothing.
- A learned or fitted model of form (§4). The alphabet is mined; the deployment is authored.
- The July derivation scheduler and its tiling-washed realisation (`prelude-unification-design-
  diagnosis`, 2026-07-22): B2 takes the verbs and the per-phase assignment, not the per-bar
  generational tree; A1's tiling of a half-bar cell twice on one chord is the same washer and is
  claimed only as provenance until B3 gives the two statements two chords.
- Density or register as **#0207 tension carriers**: swell, staircase and seam ARE density events,
  proposed as drawn FORM events at mined rates, never driven toward `tension_dtw`; the #0207
  negatives (relief-driven density, the far-point octave event, arc-to-far-point reshaping) are not
  re-run.

### 5.5 Build order, gates, predictions

Each step is one ear-gated unit, one confirming compose, a prediction written before it. Two
ear-gated prelude changes are never stacked; the peer layer's own open Phase-C ear gate is heard
with the first step that touches the peer (A4), not before.

| step | element | what the operator hears | prediction (falsifier in brackets) |
|---|---|---|---|
| 0 | the mine (§5.2) — **DONE 2026-09-16** | nothing yet | the §5.2 prediction [crest-window miss < 12/16, or the 92-piece ordering differs] — **first half FIRED (5/14), second held; placement re-based on the mined crest position (§5.1)** |
| 1 | **B1a** — the praeludium line (`spun_leapbass`; built as `toccata_prelude`, renamed `praeludium` by the operator 2026-09-29) — **BUILT 2026-09-16** *(M1w, 2026-10-01, built a drawn hull of Bach keyboard-prelude basses to replace it, not enabled -- Bob refused it; its redesign, design C, LIVE 2026-10-02, replaces this strike on every 2/4, 3/4 and 4/4 praeludium, which stays live on a 6/8 praeludium only, §5.3 B1)* | a different PIECE: one running line over a bass that kicks once a beat, no hand-off | `prelude` byte-identical; the new line's treble:bass ≈ 4:1, bass entirely by leap, 0 errors [`prelude` differs, or `parallel_perfect` > 0 in the new line] — **HELD**: `prelude` seeds 1–2 byte-identical in `.note`/`.mid`/`.trace` (the `.brief` gains its `contract:` line); `praeludium` seeds 1–3 compose at 0 errors, one strike per beat on every body bar, leap share 0.94–1.00, treble:bass 3.7:1 in 4/4 (5.4–6:1 in 6/8, the dotted beat), no hand-over. The first draft ranked every leap alike and the bass fell two octaves in a bar (Bob, blind: "a chord root in a random octave"); completed from 850's measured bass (82 % leaps within the octave, the octave the commonest move, the low root the floor): a strike prefers a leap within the octave, then a step, then beyond, never a repeat, and never under its seat. Bob's remaining verdict (NOT FIT, three seeds) is on the tiled figure (27 bars of one cell, verbatim bars) and the harmonic walk (a seventh chord on most downbeats, V7→ii four times) — shared with `prelude`, the material of steps 2–5 and of the quality-route finding filed from these reads. |
| 2 | **A1** — prelude pool + companion at source + trace labels — **BUILT 2026-09-16.** The pool is promoted from `data/mined/preludes/cell_vocabulary.yaml` (46 rows → 39 suitable → 37 figures; 15–17 candidates per common metre, 6 at 3/8; the corpus-wide pool retired as `corpus_wide_cells.yaml`), not re-mined: `mine_slice_cells` admits a soprano-only cell and yields 8 figures on the same slice. Confirming compose, seeds 1–5: all compose at 0 errors; heads BWV 855, 884, 887, 938, 938 (4 distinct of 5); companion bars 7 / 3 / 6 / 6 / 5, every one labelled `F.companion`; head-contour share 0.50 / 0.71 / 0.52 / 0.47 / 0.65 (was 0.77 / 0.86 / 0.62 / 0.74 / 0.65). **One surprise, understood and fixed at source:** the first compose ran the companion on two seeds only (4–5 bars) — the spine's forced key seams split the 15-bar ground into sub-blocks and the figure schedule restarted on the head in each (B6's seam-baseline drift); the schedule now runs over the MERGED ground (`device_schedule_seat.merged_grounds`), a key seam not being a figure seam. The below-50 % prediction was optimistic for 3–7 companion bars a piece; 2 of 5 reach it. | the same form on Bach's own prelude figures; the second figure audibly present where scheduled | every seed's cell has prelude provenance; head-contour bars fall below 50 % on the seeds that draw a companion; a companion bar is labelled as such; all five seeds compose (the companion draw refuses rather than drops) [a non-prelude source drawn; a scheduled companion absent from the notes; a refusal on the 3/8 pool] |
| 3 | **A2** — migration — **BUILT 2026-09-16** (with A3/A4/A5, one draw: `planner/break_plan.py`, `composition_model/device_schedule_break.py`) *(M2, 2026-10-01: on the swap dialogue only; the fixed leaping bass admits none, `admits_migration`)* | the tune sinks into the left hand for a section in the first half and comes back | the seeds that draw migration show a bass-led run ≥ 3 bars whose centre falls inside the mined migration window (span fraction 0.34–0.58); the others are byte-identical to step 2 [no bass-led run, a run outside the window, or a #0333-class seam leap] |
| 4 | **B2** — derived companion per phase — **BUILT 2026-09-16.** `planner/cell_derivations.py` names the head's derivations by verb (inv, retro, run±, lift, drop, sub±; the ornament is a first-note figure, not a bar cell) and draws ONE admissible one (distinct, at the piece's currency, seatable) on the companion's own stream; `figure_slot_schedule.phase_figure_slots` assigns the figure PER PHASE — the ground's spine-split sub-blocks alternate head / derivation from the head (decision 9), replacing the 4–8-bar run band on the prelude; the trace labels a companion bar `F.subject~<verb>`. Confirming compose, seeds 1–5 (0 errors): companion bars 3 / 3 / 8 / 5 / 7, verbs inv, retro, inv, inv, inv (the inversion is admissible on every head; the draw favoured it); head-contour share 0.65 / 0.71 / 0.48 / 0.47 / 0.52. No bar is labelled a bare `F.companion` any more. | the second figure is recognisably the first, changed | the companion cell is a named derivation of the head; the trace names the verb per phase [companion == head, or an unlabelled figure] — **HELD** |
| 5 | **A3 + A4 + A5** — swell as a drawn event, the seam, `none` on self-carrying contracts — **BUILT 2026-09-16.** The plan draws ONE member's event set from `break_grammar.yaml` on its own stream (kinds co-occur as Bach's; loosening/staircase dropped as unbuilt); a swap-dialogue piece draws among event-carrying members only (decision 2), a self-carrying contract among all; each crest is the source's span fraction snapped to a block seam, the migration into the merged swap ground with room for its run, the swell to the climax-eligible block nearest its crest (the far-point default is retired, decision 6), the seam over the last body bars as a peer lift to the figure's onset cap. The trace's `BREAK` node states the draw and why an event left no mark *(M2, 2026-10-01: and every drawn event the plan does NOT keep, at its drawn crest with why -- "not built", or a migration "forbidden by the fixed_leaping_bass contract" -- through one formatter, `break_plan.dropped_clause`, on the BREAK node and the `L2b` line alike; before M2 the unbuilt kinds were dropped silently)*. Confirming compose, seeds 1–5 (0 errors): 860 {swell@22, migration@9}, 860 {swell@19 unrealised, migration@9}, 901 {migration@8}, 899 {swell@8 unrealised}, 863 {swell@19, migration@9} — four-bar bass-led runs at 8–12 / 8–12 / 8–11 / 9–12, diminution panels at 20–21 and 17–18 only. A swell is unrealised on the two 21–23-bar pieces: no block after the 15-bar ground ends by the 0.75 closing bound, and the last block is the liquidation. No seed drew a seam (2 of 11 members carry one). **REVISED 2026-09-25 (§5.3 A3 REVISED): the swell's panel no longer diminishes; its density event is the next build (A3b).** | some pieces flat, some crest, one thickens two bars before the end | event sets differ across seeds; a `none` toccata seed has no flurry; a seam seed's peer reaches the figure's rate in the pre-close window with 0 `parallel_perfect` there [all seeds draw the same set; a parallel inside the seam] |
| 6 | **B1b** — the pedal-prelude line (tonic pedal opener, held), then oscillate only if the ear asks — step 1 re-analysed and specified in §5.3 B1 before build | a piece that opens on a sounding foundation | opens on a tonic pedal; bass out-onsets the treble only if the oscillate step is taken [an inverted arrival at bar 1]. **Step 1, written before code:** `prelude` seeds 1–5 byte-identical in `.note`/`.mid`/`.trace`; `pedal_prelude` seeds 1–5 compose at 0 errors, each in its `prelude` seed's key and metre, its WALK the `prelude` seed's walk with `D.pedal.tonic` prepended; bars 1–3 (± 1 from the tiling's rounding) are the drawn head figure, soprano-led, over ONE bass pitch — the tonic, struck on each strong beat — with bar 1 on I and every pedal bar's root in {I, IV, vi}, no two adjacent alike; the ground's carrier swap starts after the pedal; no swell on bars 1–3; 0 `parallel_perfect` and no dissonance fault inside the pedal [a `prelude` seed differs; a compose throws; the bass moves or leaves the tonic inside the pedal; a pedal bar on ii, iii, V or vii; an inverted arrival at bar 1; any checker error] — **step 1 BUILT 2026-09-16, every prediction HELD** (re-gated after rebasing onto master `da1806fe`, which itself moved `prelude` seeds 1/2/3/5 in their last two bars through #0346's final draw): `prelude` 1–5 byte-identical with and without the change; `pedal_prelude` Bb/1, F/2, Bb/3, Bb/4, Eb/5 at 0 errors, 3 bars longer than their `prelude` seed, the same walk with `D.pedal.tonic` first, the same head cell and break-plan source; bars 1–3 over one bass pitch, the tonic (B♭2 ×3, F3, E♭3), struck on each strong beat, roots I·vi·I / I·vi·IV / I·IV·I / I·vi·IV / I·IV·I; the carrier swap from bar 4; swell panels at b23–24 and b21, migrations at the `prelude`'s bars + 3. One warning is new to the opening: Bb/3's `bar_shape_repeat` at bar 1. **Blind Bob panel 0/5 FIT**: the carriers are the `prelude`'s own (the bass peer smearing the chord, no interior arrival, the parallel-sixth sequence, the close — #0404, #0407, #0399), with two readings of the opening itself: "B♭ major is established convincingly over the pedal" (Bb/4) and "opens cleanly" (F/2), against "the opening stands still for three bars — bar 3 is a copy of bar 1" on Bb/1, Bb/3 and Eb/5. Measured, that replay is the engine's, not the pedal's: `prelude` replays whole bars 1–3 times a piece; the I–x–I pedal walk puts it in bars 1–3 over an identical bass. Filed as **#0415** (distinct chords inside the pedal cannot fill four bars; the corpus's answer is a figure that travels across bars, which the spun engine lacks). Delivered to `d:\downloads\serenda\pedal_preludes`. **OPERATOR, same day: "preludes2 were quite good. pedal_preludes are bad" — the line is RETIRED and reverted from master; the A/B was confounded (only the last 2–4 bars of each piece matched its `prelude` seed, §5.3 B1).** |
| 7 | **B3** — the half-bar clock — re-analysed and specified in §5.3 B3 before build | the harmony moves inside the bar; the same figure on two chords; a dominant bar still held into its arrival | two roots per bar in the trace, two re-seats per bar in the notes on `half_bar` seeds [`chord_not_stated` on second slots rises, or strong-beat non-chord tones against them]. **Written before code, against a fresh master baseline (`e28a6a72`, `prelude` seeds 1–5 composed to `output\pruned_worktrees\prelude-b3\b3_baseline` (deleted 2026-10-06)):** F_2 (3/8) and Eb_5 (3/4) byte-identical in `.note`/`.mid`/`.trace`/`.brief`, and `praeludium` seeds 1–2, `prelude_arch` seed 1 and `invention` seed 1000 byte-identical in `.note`/`.mid` (`output\pruned_worktrees\prelude-b3\b3_baseline_others` (deleted 2026-10-06)); Bb_1 (4/4), Bb_3 (6/8) and Bb_4 (4/4) keep the baseline's walk, blocks, break plan, head cell, companion verb and downbeat root on every bar, their brief reads `harmonic_rhythm: half_bar`, and the spun bars holding ONE chord are exactly those the hold rule names from the baseline's roots — Bb_1 3, 4, 10, 16, 23, 26, 27 (7 of 27), Bb_3 2, 5, 6, 12–15, 20, 21 (9 of 21), Bb_4 7, 18, 19 (3 of 19), 28 % over the three against Bach's 13–35 % for duple swap dialogues — every other spun bar two slots split at the half (beat 3; the second dotted beat in 6/8), each split slot a triad; in every split bar the figure's note at the half bar sounds the second slot's chord, so Bb_1's beat-3 FREE marks in bars 1, 2, 5, 13 and 20–24 are gone; 0 checker errors on all five, `parallel_perfect` 0, `chord_not_stated` on a second slot at most 1 a piece [a triple-metre seed or another genre differs; a duple seed's walk, head or downbeat roots differ; a held bar other than those named; a split slot's half-bar note off its chord; `chord_not_stated` on second slots above 1 in a piece; any error] — **BUILT 2026-09-16 on `s/prelude-b3`, every structural prediction HELD** (byte-identity, walk/head/roots, two triads and the second chord's tone at every half, 0 errors, 0 `chord_not_stated`, 0 parallels) **with two misses in the bar list, not the rule** (Bb_1 b25 holds as an applied V/V; b23 is held, so its FREE mark stays). **Blind Bob 0 of 3 FIT, and three of his fault classes are B3's own** (the mid-statement re-seat, the bass leaping to two roots a bar, the second chord's context at seams and repeats; §5.3 B3 *Outcome*): the hard stop fired; delivered to `d:\downloads\serenda\preludes3`; MERGED by operator ruling ("commit, merge, ff, prune"), roots 1-3 the next work. |
| 7b | **B3 refit** — the three fault classes (§5.3 *B3 refit*: (e) the strand re-fit, (f) the half as a line onset, (g) the pivot and no-repeat second chord) | the same pieces as `preludes3`, the second half of each bar landing on its chord, the bass stepping into it, no seam slide | **Written before code**, against a fresh master compose (`68275514`, `output\pruned_worktrees\prelude-b3-refit\refit_baseline` (deleted 2026-10-06), byte-identical to `preludes3` in all five seeds' `.note`/`.mid`/`.trace`/`.brief`). *Unchanged:* F_2 and Eb_5 byte-identical in `.note`/`.mid`/`.trace`/`.brief`; `praeludium` 1–2, `prelude_arch` 1, `invention` 1000 in `.note`/`.mid`. Bb_1, Bb_3, Bb_4 keep the walk, blocks, break plan, the CLOCK line's split count (its text now names the pivot and no-repeat rules), head, companion verb, every downbeat root and the split/held bar list; a statement that opens at the half keeps its notes wherever its second chord is unchanged. *Root 3:* the second chord's root changes in exactly eight bars — Bb_1 b12 D→A, b18 E→C; Bb_3 b9 G→E; Bb_4 b4 A→E♭, b5 A→G (a seam; E♭ is not in F), b6 G→A (it would repeat b5's new G), b12 A→G (a seam; the only pivot left), b17 G→B♭ — and in no other bar (replayed from the clock's own stream: the replay reproduces every `preludes3` second chord); no bar holds that split. A chord QUALITY may differ after a piece's first changed second chord (the quality draw's no-repeat chain); a root never. *Root 1:* the re-fitted tails, from the half, in the figure voice: Bb_1 b17 B♭4 F5 G5 A5 G5 A5 G5 F5 (E°: the low note moves up a step at a tie), b18 C5 F5 G5 A5 G5 A5 G5 F5 (C), b19 A4 E5 F5 G5 F5 G5 F5 E5 (D minor); Bb_3 b9 the bass G3 B♭2 F3 B♭2 E3 B♭2 (E°: the line up a third, the axis up a step), b10 C3 F2 B♭2 F2 A2 F2 (F: the literal continuation, the axis on F2); Bb_4 b17 B♭4 (⅛) D5 (⅜) (B♭). One weak sixteenth may differ where the weave states an owed quality tone. Over every re-fitted tail the pulse notes sound the second chord in all of Bb_1's and Bb_4's and exactly two of three in Bb_3's (a stepwise line of three cannot sit on a triad) [baseline 83 of 164 over every second half]. *Root 2:* at the 47 halves the peer still attacks every one; a melodic tritone into a half 0 [baseline 2]; a chord tone at ≥ 43 [42]; the root at ≤ 23 [28]; a repeat of its previous pitch at ≤ 5 [10]. Checker 0 errors on all five, `parallel_perfect` 0, `chord_not_stated` at most 1 a piece [a triple-metre seed or another genre differs; a downbeat root, walk, block, head or break plan differs; a second chord changes outside the eight or takes another root; a split bar holds; a named tail differs by more than one note; a tritone into a half; any checker error] — **BUILT 2026-09-16 on `s/prelude-b3-refit`: the byte-identities, the unchanged structure, the eight second chords (seven roots; Bb_1 b18's degree, spelled C♯° by the quality draw), five named tails exactly and the sixth within one note, no tritone into a half, the root at 9 halves and 0 errors HELD; MISSED: Bb_1 b13's downbeat root C → C♯ (the quality chain, #0360), repeats at the half 11 (≤ 5 predicted), Bb_1's tail pulse 62 of 64, and — the stop — `chord_not_stated` 8 in Bb_1 and 1 in Bb_4 (≤ 1 predicted) and a strand collision in Bb_3 b19 (D5 D5 D5)**: roots 1 and 2 are coupled through who states the second chord's root, and the inward tie rule is wrong for two strands a third apart (§5.3 *B3 refit Outcome*). Delivered as built to `d:\downloads\serenda\preludes4`. **OPERATOR, same day: "preludes4 approved" -- MERGED.** Re-gated after rebasing onto master `5e47e2d2` (which had landed #0394's retrieved close; `output\pruned_worktrees\prelude-b3-refit\regate_master` (deleted 2026-10-06) and `regate_branch`): master's own changes move only Bb_1 bars 28–29 (and add that close's three bar-28 `voice_crossing` warnings); the refit moves the same bars on the new master as on the old in all three duple pieces; F_2, Eb_5, `praeludium` 1–2, `prelude_arch` 1 and `invention` 1000 byte-identical master against branch; the merged pieces differ from `preludes4` only in Bb_1 bars 28–29; 265 targeted tests green. |
| 8 | **B4** — staircase (needs §5.6 item 8) | an audible gear-up in stages | ≥ 2 currency steps ending at the far point on an 8th-currency seed [a step on a dialogue block the alternatives rule forbids] |
| 9 | **B6** — alignment | anchors and seams coincide; no baseline drift | non-prelude byte-identical; the climax block after the seam is the one predicted [the ground's sub-block takes the climax] |

Gate order per CLAUDE.md: checker 0 errors → Bob → Chaz → operator's ear, per step. Recommended
because the operator hears a different two-voice contract as a different piece, and everything from
step 2 on is then heard against two textures rather than one.

### 5.6 The nine decisions — RULED by the operator, 2026-09-15 ("agree with all your calls")

1. **Contracts as presets.** RULED: presets. Two new genre lines (praeludium pinning
   `fixed_leaping_bass`, pedal-prelude pinning `interlocked_bass_engine`) beside `prelude`, which
   keeps the swap dialogue byte-identical. No contract rate is authored.
2. **The flat class.** RULED: `none` is refused on the swap dialogue and allowed on the
   self-carrying contracts (A5) until a rung-0 arpeggio-over-slow-bass texture exists.
3. **Events per piece.** RULED: drawn at the mined count, no cap.
4. **The migration contract change.** RULED: lift "the bass turn never outruns the soprano's" for a
   migration piece, on condition that the §5.2 mine shows Bach's per-piece dispersion of the
   upper:lower share; otherwise cap at equal turns. **CONDITION MET (step 0, 2026-09-16):** X²/df
   5.63 over the 20 and 7.95 over the 91 on the lower-busier class (per-piece p10 0.00 / median
   0.21 / p90 0.56) — the contract is lifted for a migration piece.
5. **Step order.** RULED: B1a (the praeludium line) first, then A1, A2, B2, A3/A4/A5, B1b, B3,
   B4, B6 — the §5.5 table as written. **B1b step 1 built and retired by ear 2026-09-16** (§5.3 B1,
   §5.5 step 6); next is B3.
6. **The climax default.** RULED: retire the universal far-point diminution; `swell` is a drawn
   event (A3). The "32nds sparingly" complaint is the ground. **REVISED 2026-09-25 (swell-idiom,
   decided under the operator's delegation of that session, and APPROVED by his ear 2026-09-28 -- "make sensible decisions yourself", Bob
   the musical gate -- after his question whether the 32nd run of `006_Prelude_B_Minor_Organ` b20 was
   idiomatic):** the swell stays a drawn event, but it is no longer the diminution: its panel spins the running note value (A3 REVISED: five of six corpus swells hold
   the note value; no prelude diminishes its running figure mid-piece; no compound-metre prelude has a
   figural 32nd passage a bar long). Its density event -- a second voice running a figure of its own
   -- is the next build (A3b); lifting the free peer to the figure's rate was built and refused by Bob
   (`archive/swell-lift`). The diminution is not
   deleted: it remains the far-point default of a break-grammar-less schedule type, dormant today.
7. **The derivation thread.** RULED: one thread. The 2026-07-21 derivation-tree-with-memory
   direction is not superseded; B2 (the derived companion per phase) is its first step on the break
   plan, and recall of an earlier bar is the next element on the same plan. `prelude_derivation` is
   not restored as a second engine.
8. **Reopen 0330 Lever 3** (the staircase). RULED: yes, at the sustained-block rate (about one piece
   in five), on eighth-currency seeds only, and last in the order (B4). Finding 0330's WONTFIX
   stands for everything but this lever.
9. **Alignment taste** (B6). RULED: one texture per journey phase as the default, a break event
   allowed to split a phase.

---

## 6 · Provenance

Measured this session: the five `.note`/`.trace` files (contour, rhythm-profile, onset and lead
counts, reproduced by the facts lens); the cell provenance against `motion_preludes_cells.yaml`; the
20-piece break table from `data/mined/motion_preludes/form/*.txt` (re-derived by the corpus lens,
swell corrected 4 → 6); the preludes-slice cell census (`data/mined/preludes/cell_vocabulary.yaml`,
re-derived under the live gates by the seam lens). Cited: `form_dossier.md`, `opening_dossier.md`,
`tier2/{1533,1076,1088,1106}.txt`, `prelude_journey.yaml`, `planner_authority.md` §12–§13,
`planner_authority_rejected.md`, `prelude_subject_spine.md`, `harmonic_journey_spine.md` §2–§4,
`bach_prelude_grammar.md`, findings 0207 / 0320 / 0330 / 0344, `constants_two_voice_texture.py`,
`peer_rhythm_source.py`, `peer_rhythm_table.py`, `spun_peer.py`, `device_schedule_{walk,device_isa,
figure_schedule,cells,seat,currency,climax,texture,vm_route}.py`, `realize_{span,table,plan,
companion_draw}.py`, `cell_transforms.py`, `composition_model/__init__.py`, `build_prelude_cells.py`.
The adversarial pass's per-lens findings are in the session log entry of 2026-09-15.
