# Completed

## 2026-06-18 Bob -> Chaz checkpoint: Full / seeds 13, 42, 3331 (after the harmonic + episode-clang fixes)

Pieces read: `output/ckpt_{42,3331,13}/full_C_*.note` (briefs/full.yaml,
default tunables). All three generate, 0 hard errors.

**Bob (perceptual).** The three pieces hold together -- clear entries,
the subject is recognisable, and the closes land cleanly: the minor
cadences sound their leading tone now (no hollow aeolian endings, high
confidence), and the approach to each cadence gathers instead of sagging
back on itself. One blemish recurs, and it is the loud one: nearly every
time the second voice joins the theme at an entry, the two collide on the
downbeat -- a second or a seventh that just sits there, unprepared (the
opening pair-up around bars 4-6 in all three seeds; again at the close
stretti, bars 22-29). High confidence: it reads identically across the
seeds and it is the theme's own entry, so the ear goes straight to it.
Two smaller interior rubs: a bare fourth mid-episode (seed 42 ~bar 15,
seed 3331 ~bar 12) and a spot where the right hand dips under the left
for about a beat (seed 42 ~bar 9, 3331 ~bar 10, 13 ~bar 30) -- medium
confidence on how audible, but the crossing is real. Free-tail rhythm
not yet separately audited (#0042).

**Chaz (diagnosis).** Bob's recurring entry collision = the
countersubject solve pinning a kopfmotiv-prefix / contour-locked knot
that forms a 2nd/7th with the FIXED subject on a strong beat; one legal
pitch level per knot, so the wired strong-beat price is inert. Root
cause filed as #0056 (CS-side sibling of #0054); repros #0050/#0051
re-pointed there; fix = constrain the CS knot at construction. The bare
fourth and the dip-under = episode-side: a register-dependent P4 (#0052)
and a leader-side persistent crossing (#0044), both on #0054; the
contour-locked follower 2nd/7th clangs are already prevented (episode
bar-8 cleared). The clean closes = #0045 cadence cantizans + the #0055
spelling contract (verified G#/C# sound). The gathered approach = #0053
(no dominant prep stamped before a self-prepared cadence). Cadence
leading tones and the retrogression are resolved; the entry clangs
(#0056) are the dominant remaining high-confidence fault, with the
episode crossings (#0044) next.



Goal: drain the finding queue to "Bob high-confidence clean" on Full
(`briefs/full.yaml`, default tunables) seeds 13/42/3331. Baseline: all
three feasible and error-free (seed 13 generates fine at default tunables
-- the #0030 infeasibility was specific to gesture_pool_bias 0.5). Warning
landscape: 18 unprepared_dissonance + 7 voice_crossing + 2 spacing across
the three, dominated by the #0054 knot-pinning family.

Landed (5 commits):
- **#0049 implemented** -- `_apply_dominant_prep` no longer drops the
  final V/V when an entry collapses the prep zone to one bar (gate on
  `is_final and j==0`, not `len(zone)==2`). Trace + fixture.
- **#0048 wontfix** -- the V->IV->V->I retrogression is in the cadence
  TEMPLATE not the grid; a grid relabel would be cosmetic. Superseded by
  the cheap #0053 guard.
- **#0053 implemented** -- don't stamp a dominant prep in front of a
  self-prepared cadence (composta/doppia open on their own pre-dominant);
  declarative `CADENCE_TEMPLATES_SELF_PREPARED`; trillata untouched.
  Removes the retrogression at the source. Fixture pair.
- **Leading-tone bonus infrastructure** (zeroed) wired through the
  episode solver -- a free-position nicety, NOT the fix for #0046/#0047.
- **Strategy correction (operator):** soft terms cannot close a finding
  whose target is skeleton-pinned (`episode_solver.py:996`, one legal
  pitch level per knot) or whose leading tone is left natural by
  line-scoped `spell_lines`. Re-dispositioned: #0044/#0050/#0051/#0052
  blocked_by [54]; #0046/#0047 blocked_by [55].

Remaining to reach the bar: **#0054** (knot-pinning -- the real lever for
the 25 dissonance/crossing warnings; episode skeleton + CS solve),
**#0055** (deterministic dominant-scoped spelling for #0046/#0047),
**#0042** (free-tail figure tiling), then the Bob->Chaz checkpoint on the
three seeds. Tree clean, full suite 535 passed.

## 2026-06-18 16:42 Harmony: minor cadences now sound their leading tone (#0045)

A full cadence in a minor key sounded a hollow, leading-tone-less
dominant (aeolian) — exactly the defect the HarmonicGrid was built to
cure, still live at the surface. Root cause, two layers:

1. The workhorse cadence template `cadenza_composta` (backing PAC, IAC,
   DC) voiced the dominant as soprano degree 2 over bass degree 5 — the
   cantizans clausula (7 -> 1) was in neither voice, so in two parts the
   leading tone simply didn't exist. `spell_lines` cannot raise a degree
   7 that was never sounded.
2. Even with the leading tone voiced, the grid modelled the whole
   resolution bar as tonic, while `cadenza_composta` holds the dominant
   across the barline (bass deg 5 spans approach-beat-3 through
   resolution-beat-2, resolving on beat 3). The leading tone sounded over
   a grid "T" slot, so `spell_lines` left it natural and the checker
   rejected any forced raise as `unwarranted_chromatic`.

Fix (both layers, canonical, no downstream patch):
- `data/cadences/templates.yaml`: `cadenza_composta` soprano
  `[4,3,2,1] -> [4,2,7,1]` (4/4 and 3/4). The 2 -> 7 step is a
  descending consonant third (not the augmented 3 -> 7 minor would
  force); `assign_octaves` places degree 7 just below the tonic, so
  7 -> 1 resolves up a semitone.
- `harmonic_planner._cadence_bar_protos`: the full-cadence resolution
  bar splits half-bar D (true V, held) | half-bar T (I for PAC/IAC, vi
  for DC). The two D half-slots across the barline are contiguous: one
  held dominant. The leading tone now takes its raise warrant
  (`raised_natural_pcs`) from a real D slot. The cadence renderer is
  unchanged — a renderer-local force was tried and discarded as the
  wrong layer (the grid is the single source of harmonic truth the
  checker reads).

Operator chose the `[4,2,7,1]` clausula (vs adding a 5th note).

Verified: freude C seed 42 -> G# 0 -> 1 (the Am cadence), C# 1 -> 2 (Dm
cadence), both warranted, 0 hard faults (was 0; the prior `forced`
attempt raised 2 `unwarranted_chromatic`, now gone). klage Am seed 42 ->
G# 3, including the home-key Am final PAC; 0 hard faults. Full suite
green (526 passed, 3 skipped). Two falsifiable guards:
`check_render_pac_minor_voices_leading_tone` (renderer voices the raised
deg 7) and `check_minor_full_cadence_resolution_warrants_leading_tone`
(grid held-dominant slot carries `raised_natural_pcs={7}`); both fail if
either layer regresses. Docs updated in the same commit: harmonic_grid.md
(resolution-bar split, half-bar-slots paragraph), design.md (cadence
cantizans).

Bob -> Chaz checkpoint:
- Bob: the minor sections no longer wash into the aeolian. Every minor
  cadence — the A-minor and D-minor episodes of the Freude piece and the
  home-key A-minor close of the Klage — now bites up into its tonic with
  a real leading tone, so the closes pull instead of sagging onto a
  hollow chord. The outer C-major cadences are unchanged to the ear
  (their leading tone was always the natural B). The soprano turns
  through the leading tone into the close rather than stepping flatly
  down to it.
- Chaz: the leading tone was emergent (respell-only); it is now voiced
  by the template and warranted by the grid. `cadenza_composta` carries
  the cantizans; the resolution bar's first half is a true-V slot whose
  `raised_natural_pcs` licenses the raise; `spell_lines` does the rest
  with no renderer special-casing. Scorer moved harm_q 0.600 -> 0.576,
  key_corr 0.851 -> 0.816 — expected and correct: a leading tone is a
  chromatic note that lowers Krumhansl diatonic correlation. Dashboard,
  not gate (ruling 7); the gate (zero hard faults) holds. Follow-ons
  filed: the episode dominant-prep pedal (#0046) and free episode
  dominants (#0047) still don't guarantee the leading tone outside
  cadences.

## 2026-06-18 15:52 Episode free-tail D013 parallel prevention (#0043)

Closed #0043: the episode free tail emitted a realised parallel octave at
a bar seam (lab full/C/3331, bar 12→13: bass C3/upper C4 → bass D3/upper
D4) that the solver never saw. HC3 samples parallels at the follower's
attacks against the leader resampled onto the follower grid; a leader
neighbour figure (D4–C4–D4) dipping to C4 *during the follower's sustain*
resamples to a static D4, so `both_move` is false and HC3 stays silent.
Same span as #0042; the realised-pitch leak class of #0023/#0028.

Fixed at source (D010, not a downstream re-check): the parallel hard
constraint now reads the leader's value at the common offset just before
each follower attack (latest attack < onset) via a new optional
`ExistingVoiceGrid.pre_pitch_levels`, used in the HC3/HC6 block only;
`None` falls back to the attack-sampled previous (other call sites
byte-identical). `_resample_pre_attack_pls` feeds it in the free-tail
follower solves. Output: the bass's two bar-13 pitches (D3, F#3) reorder
so the consonant F#3 (G-major leading tone, a sixth under the upper D4)
lands on the downbeat — same pitches, parallel gone.

Verify: seed 3331 hard_fault_count 1.0 → 0.0, no new fault; five-seed
batch (Freude C 42/7/13, Klage Am 99/2026) at gesture_pool_bias 0 AND 0.5
zero criterion-2 errors; pytest 521 passed/3 skipped; validate.py OK.
Bob perceptual checkpoint: clean improvement, ship it (Chaz pass not run).
Systemic root (attack-sampled `%7` vs realised surface, #0023/#0028)
remains a tracked follow-up.

## 2026-06-18 15:19 Lab: live intensity slider (re-humanise without recompose)

Operator wanted to twiddle intensity and hear it immediately. Since
humanisation is a deterministic post-pass, an intensity change needs no
recompose — only the performance pass + the WAV render repeat.

- compose now persists a self-contained replay record per run
  (`<run>.humanise.json`: mechanical notes + plan-derived phrase/thematic
  spans + metre/tempo/bar_length/base velocities/profile/home_key).
  `driver.build_humanise_sidecar` builds it; `humanise_events_from_sidecar`
  replays it at any intensity. compose itself now renders through this one
  path (round-trips through the dict; output unchanged, determinism held).
- `lab_core.rehumanise_wav(run_id, intensity, sf2)` replays the sidecar,
  writes `<run>.i<X>.mid`, renders WAV. `GET /api/run/<id>/wav?intensity=X`
  routes to it (no query = the stored genre-default .mid, as before).
- Lab transport gains an intensity slider (debounced, re-renders in place;
  HQ run playback only — auditions have no sidecar). Listen-only: find a
  value, then set the genre's humanisation_intensity. Per-URL caching
  makes re-twiddling a prior value instant.

Verified end to end (compose → run-9999 → rehumanise_wav): i0.00 -> 2
velocities (mechanical), i0.80 -> 21 (70–90); both WAVs render, no
recompose. Two new falsifiable driver checks (sidecar replay: zero
intensity == mechanical; higher intensity changes the render). Full suite
green. Frontend slider wired but unverifiable headlessly — needs operator
confirmation in the running lab.

Bob -> Chaz checkpoint:
- Bob: the dial now does what the ear wants — nudge it and the same piece
  loosens or tightens within a second or two, so you can settle a genre's
  level by listening rather than guessing a number.
- Chaz: one replay path serves both compose and the slider (the slider
  hears exactly what compose will render at that value); the sidecar is
  self-contained so re-humanise needs no plan reload; determinism (A005)
  intact; the lab mutates only its own run dir (listen-only, no data
  write-back). The src-path insert in lab_core is the one wart — the lab
  process reaches into src lazily; acceptable, isolated to the function.

## 2026-06-18 15:03 Humanisation intensity is a genre-owned knob

Operator ruling: performance is out of scope, humanisation is the one
exception, and it should be a single intensity knob the operator twiddles
per genre. Implemented exactly that.

`humanisation_intensity` (float in [0, 1]) is now a `data/genres/
*.genre.yaml` field (all three shipped genres set 0.35). It overlays via
the brief like any genre field, is validated to [0, 1] at resolve time
(faulty YAML rejected with a clear message — not deep in the renderer),
and rides on `ResolvedBrief.humanisation_intensity`. `driver.compose`
threads it into `humanise(intensity=...)`. `HUMANISATION_DEFAULT_INTENSITY`
(0.35) is the fallback when a genre omits it; the field defaults to that
constant so the existing `ResolvedBrief` constructors/tests are
unchanged.

Pipeline check (seed 42 invention): genre 0.35 -> soprano vel 81–90,
1378 ticks of timing shift; brief override 0.80 -> 77–90, 3067 ticks. The
knob bites end to end. Two new falsifiable resolver checks (genre value
flows + brief override; out-of-range rejected). Full suite green.

Bob -> Chaz checkpoint:
- Bob: one dial now sets how much each genre breathes. At 0.35 the
  invention is gently inflected; pushed up it visibly loosens — more
  rubato, wider dynamics. The right single control to find a genre's
  level by ear.
- Chaz: intensity is data (A003), owned by the genre, validated at the
  brief boundary, and flows genre -> ResolvedBrief -> compose -> humanise
  as a pure float — determinism (A005) untouched. The field default ties
  to the one constant (no duplicated 0.35), and the brief override is
  free via the existing genre overlay; no new override path invented.

## 2026-06-18 14:39 Finding 0039: humanised melody no longer saturates at the ceiling

The humanisation dynamics layer hard-clamped each note's velocity
independently, so the high melody voice — whose contour + balance +
metric boosts overshoot the narrow harpsichord window (70–90) — collapsed
onto velocity 90, erasing the phrase envelope exactly where it matters.

Fix in `src/humanisation/dynamics.py` `apply_dynamics`: compute every
note's raw expressive velocity, then fit the whole set into the window
with a new global `_fit_to_window` — slide the relief in when it already
fits (no stretching, which would re-blatantise), linearly compress only
when it is wider than the window, order always preserved. Global (one
mapping for all voices) keeps the inter-voice balance; per-voice would
erase it. Operator approved the audio A/B.

Seed 42 @ intensity 0.35: soprano ceiling-pinned notes 11/142 -> 1/142,
soprano spread 81–90, bass 70–78 (balance intact). New falsifiable
check rejects the old flat-top. Full suite green.

Bob -> Chaz checkpoint (read before/after .mid + rendered WAVs):
- Bob: the soprano had a plateau at the top — every climb arrived at the
  same loudness, so the line stopped phrasing once it got high. After the
  fix the arc is continuous again: the high notes still lead but breathe
  within a real range, and the bass keeps its place underneath. The
  relief is there without tipping back into the "too blatant" zone.
- Chaz: the fix is at the source (the velocity model), not a downstream
  patch (D008). One global mapping preserves inter-voice balance; the
  slide-not-stretch rule keeps an already-fitting relief unamplified;
  determinism (A005) holds — `_fit_to_window` is a pure function of the
  note set.

Also filed finding 0042 (episode free tail over static harmony renders as
rhythmically dead crotchets) — a separate composition defect, not part of
this fix.

## 2026-06-18 12:17 Lab UI: toolbar labels, panel hide-toggles, resizable faults

Three operator-requested tweaks to tools/lab/static/index.html (no
finding -- feature requests, not defects):

1. Toolbar selects now carry visible labels: Genre / Affekt / Key / Arc /
   Family (wrapping `<label>`s; the rich tooltips stay on the selects).

2. The group-chip bar is reworked. `all groups` and `changed only` remain
   the exclusive knob-filter mode (`state.chip` is now just all|changed).
   The remaining chips are sorted by title and each became an independent
   show/hide toggle for its own panel: click dims the chip (`.chip.off`,
   line-through) and removes the panel; click again restores it. New
   `state.hidden` (groupId -> true) drives the skip in renderGroups; it
   and the filter mode persist in localStorage and restore defensively.

3. The faults list under the piano roll is vertically resizable
   (`resize: vertical`, height 110px, min 28px, max 70vh).

Verified live against an isolated worktree server on :8766 (so the real
:8765 build and the served file were untouched): labels render; chips are
alphabetical; hiding countersubject dimmed its chip and removed the
panel; the hidden state survived a reload and toggled back on a second
click; faults computed style is resize:vertical. Persistence/markup/CSS
only; no generation/realisation or .note/.mid output changes.

## 2026-06-18 12:02 Lab subject candidates now survive a page refresh

Operator (browser walkthrough): generated subject candidates vanish when
the page is refreshed.

Root cause (finding 0041): candidate cards live only in
`state.candidates` (tools/lab/static/index.html). `persist()` saved the
toolbar/knobs/brief to localStorage but not `candidates`, `restore()`
never read them back, and the three mutation sites (generate push,
per-card delete, delete-all) only re-rendered -- never persisted. Library
keepers survived only because they are stored server-side.

Fix: `persist()` includes `candidates`; `restore()` restores them
defensively (non-array/garbage -> []) and re-renders; the three mutation
sites now call `persist()`. `_brief`/`_overrides` provenance round-trips,
so restored cards still save/verify/compose. Verified live: generated
seed 3330, reloaded the real page, the localStorage blob survived and the
fixed restore repopulated state.candidates (1) and rendered the card (1
DOM card); the unpatched served file dropped to 0 on the same reload.
Persistence-layer only; no generation/realisation/`.note`/`.mid` output
changes (nothing for Bob to re-assess).

## 2026-06-18 11:29 Lab piano-roll: right margin so final notes are not clipped

Operator (via browser walkthrough): in the library widget, subject
`full-C-3331` -> **pair** drops the last few notes off the right edge.

Root cause (finding 0040): `drawRoll` (tools/lab/static/index.html)
mapped the musical extent `[0, maxOff]` onto `[GUT, W]` with a left
gutter but no right margin, so any note ending at `maxOff` landed on the
canvas boundary `x = W` (then clipped by the `cv.width = W*dpr`
truncation). Conspicuous in pair view because both voices terminate at
`maxOff` at once.

Fix: reserve `RPAD = 12` and map onto `[GUT, W - RPAD]`; notes, bar
lines, playhead and octave guides inherit the margin. Verified live in
the browser: rightmost note edge 789px (= W, 0 margin) -> 777px (12px
margin), zero notes at/beyond W, final subject + CS notes fully drawn.
Visualisation-only change; no generation/realisation/`.note`/`.mid`
output is touched, so pipeline output is unchanged (nothing for Bob to
re-assess).

