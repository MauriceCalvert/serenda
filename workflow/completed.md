# Completed

## 2026-06-18 16:42 Harmony: minor cadences now sound their leading tone (#0043)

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
  filed: the episode dominant-prep pedal (#0044) and free episode
  dominants (#0045) still don't guarantee the leading tone outside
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

## 2026-06-17 23:00 Humanisation is now the default renderer (everywhere)

Operator: wire 0.35 in as the default renderer everywhere. Flipped
`driver.compose(humanise_profile=...)` from None to
`HUMANISATION_DEFAULT_PROFILE` ("harpsichord/baroque", new constant), so
every composed .mid is humanised at intensity 0.35 — the single seam all
renders pass through, so the lab (shadow_runner) and gesture_sweep
inherit it automatically (they call compose() without the arg). The
.note artifact and the checker/scorer still see mechanical notes.
`compose_cli.py` defaults to humanised with a `--mechanical` escape
hatch; `compose(humanise_profile=None)` is the programmatic opt-out.

Verified: default CLI render → 20 distinct velocities / 238 shaped
onsets; `--mechanical` → 2 velocities / on-grid. New falsifiable guard
(`check_humanisation_is_the_default_renderer`) pins the default-on
decision. Full suite green. Doc banner updated to say "default renderer".

## 2026-06-17 22:52 Humanisation: intensity dial + melody-only lead (too blatant)

Operator's verdict on the first cut: idea right, far too blatant. Two
causes and fixes:

- The melodic-lead model advanced the melody AND delayed the
  accompaniment, splitting every simultaneity into a ~36 ms flam. Now
  only the melody advances (more correct; halves the separation).
- Everything ran at full strength. Added a single `intensity` dial in
  [0, 1] (`HUMANISATION_DEFAULT_INTENSITY`, default 0.35) that scales
  timing shifts, dynamic deviations and articulation gates toward the
  mechanical original. `intensity=0` is bit-for-bit mechanical; 1.0 is
  the raw model. Threaded through `humanise()`, exposed as
  `tools/humanise_midi.py --intensity`; `driver.compose` uses the
  default. Operator chose 0.35 by ear.

Two new falsifiable checks (zero-intensity is mechanical; higher
intensity shifts onsets further). Full suite 519 passed / 3 skipped.

Also added `tools/humanise_midi.py`: humanise any standalone .mid (reads
tempo/metre/key, channel = voice, bar-grouped phrases, project writer).
Used it to produce output/lab/run-0027 from run-0026 (gitignored).

Bob → Chaz checkpoint: Bob — the flam is gone, the melody leads by a few
ms, dynamics sit near the base; it now reads as a player breathing, not a
special effect; 0.35 is the keeper. Chaz — the dial is a clean single
control (lerp toward the mechanical value at every stage), determinism
and the composition/performance split are unchanged.

## 2026-06-17 22:38 Port the humanisation engine into src/ (deterministic)

Operator wanted to hear whether humanisation is a worthwhile avenue, then
asked to port the engine. Reassessing the Tier6 `humanisation/` profiles
turned up the full picture: a real design doc (`docs/Tier5_Guides/
humanisation.md`, with KTH calibration) AND the engine it specifies,
fully built (~2,240 lines) in the retired andante project. Sérenda had
salvaged the doc + the profile YAMLs but not the code.

Ported the engine to `src/humanisation/` (profile, analysis, timing,
dynamics, articulation, engine — 7 modules) adapted to Sérenda's model:
times in whole-note Fractions (the `metric_weights.yaml` grid matches
that unit exactly — no conversion), velocity produced by the layer
(composition has none), and phrase/voice context derived from the
FormalPlan (sections, entries) instead of andante's `lyric` string. The
layer is decoupled from domain types (A006): it takes a `SourceNote`
Protocol and primitive phrase/thematic tuples; the driver adapts the
plan. Wired into `driver.compose` behind opt-in `humanise_profile`
("instrument/style") and `compose_cli.py --humanise`; it shapes only the
rendered `.mid` (checker/scorer/`.note`/returned notes stay mechanical —
performance is not composition).

Determinism (A005): the two andante RNG models (stochastic drift, touch
variation) were dropped, not faked. The layer is a pure function of its
inputs; re-running the humanised compose gives a byte-identical `.mid`
(md5 verified). All constants in `common/constants.py`; profiles are data
(A003). 11 new falsifiable checks (each validator ships a rejection
fixture); full suite 517 passed / 3 skipped, unchanged.

Cleanup: created live `data/humanisation/` from the Tier6 profiles minus
the byte-identical `performance/` duplicate; deleted that duplicate from
Tier6; fixed the design doc's §5.1 schema drift (it documented
never-shipped key names) and added an implementation-status banner.
Follow-ups filed: finding 0039 (melody velocity saturates at the ceiling
post-clamp) + todo.md items (validation corpus, A001 declarative-rules
pass, planner-side seeded stochastic).

Pipeline run: `briefs/v1_freude_c.yaml` seed 42, mechanical vs
`--humanise harpsichord/baroque`. Same 258 notes; humanised `.mid` has 21
distinct velocities (70–90, the harpsichord window) vs 2, and all 258
onsets shaped off-grid vs 0. Rendered both to WAV (Harpsichord_Zell) for
the operator.

Bob → Chaz checkpoint (read the rendered output):
- Bob: the sewing-machine grid is gone — downbeats lean late, the melody
  speaks just ahead of the bass, the line breathes through the phrase.
  Clearly worth pursuing. Reservation: the soprano pins to the ceiling
  and loses its dynamic arc; the rubato is mild and a touch regular.
- Chaz: the layer sits cleanly after composition, determinism holds, and
  it never imports domain types. Three diagnoses — velocity is summed
  then clamped, so the melody saturates (filed 0039); the models still
  use per-note `if` accumulation (A001 follow-up); and the §5.1 doc drift
  (fixed this commit).

## 2026-06-17 21:45 SessionStart hook: auto-load CLAUDE.md mandated files

Operator asked to guarantee (not just nudge) that CLAUDE.md's four
mandated foreground files are in view each session. Added a committed
`.claude/settings.json` with a `SessionStart` command hook (bash) that
prints `docs/Tier1_Normative/laws.md`, `v1_plan.md`, `workflow/chaz.md`,
`workflow/bob.md` (~21 KB total) to stdout, which Claude Code injects as
session context. Paths are relative to the project root, so it works in
the main checkout and every worktree. Committed (operator chose project
scope) so it applies to all current/future checkouts. JSON validated;
the stored command was executed verbatim and reproduces the four files.
Takes effect next session (the settings watcher does not pick up a
file that did not exist at session start; `/hooks` or restart reloads).

Bob → Chaz checkpoint N/A: tooling/config only, no composition output.

## 2026-06-17 21:30 lab soundfont bootstrap (setup_soundfonts.py)

Publishing prep. The lab's optional HQ render needs a `.sf2` under the
gitignored `fluidsynth/`; a fresh public clone has none (banks are large
and often non-redistributable) and falls back to the browser synth. Added
`tools/lab/setup_soundfonts.py`: downloads a free, redistributable bank,
verifies it against a pinned size + SHA-256 (fail-closed — prints both
digests on mismatch), handles both bare `.sf2` and `.zip` downloads
(zip: per-member CRC check + largest-`.sf2` extraction), confirms the
RIFF/sfbk header, and installs atomically. Idempotent; resolves the
target folder exactly as `lab_core` does (`$SERENDA_FLUIDSYNTH_DIR` →
`<repo>/fluidsynth`, `--dir` overrides). Stdlib only.

Three pinned sources, all checksums computed from the actual files:
`Harpsichord_Zell` (musical-artifacts #728, ~420 MB, **default** — the
pipeline composes for harpsichord), `GeneralUser_GS` (Dropbox zip,
~28 MB), `FluidR3_GM` (archive.org GM+GS, ~144 MB). `lab_core`'s
`SF2_PREFERRED_DEFAULT` flipped `MuseScore_General` → `Harpsichord_Zell`
so the lab reaches for the harpsichord first when present (safe fallback
to alphabetical-first when absent; no soundfont required). README and
file list updated.

Verified: ran the script for real — GeneralUser_GS (zip path) and
FluidR3_GM (bare-`.sf2` path) both download/verify/install and stay
gitignored; re-run skips (idempotent); Harpsichord_Zell URL HEAD confirms
live + Content-Length == pinned. 23 falsifiable network-free checks
(header detection, checksum/size mismatch, non-sf2 zip member, empty
archive, registry well-formedness) ship in
`tests/setup_soundfonts_test.py`. Full suite green (506 passed, 3
skipped) on the combined state after rebasing onto #0037 + #0038;
validate.py OK.

Bob → Chaz checkpoint N/A: tooling only, no composition output changed.

## 2026-06-17 20:05 #0037 -- CS suspension reward self-vetoes (implemented)

The CS suspension reward (`suspension_*_bonus`, live at 60/40) was worse
than dead: its held shape `pl[k]==pl[k-1]` was forbidden by the adjacent-
repeat ban, the a==b-free span table, AND Step 2's consonance gate, so
`b_eq` was always false -- it priced a shape the model could never build.

Fix (the finding's order):
1. **Model** -- `solver.py` reifies a suspension only at sanctioned
   interior strong indices (gated on the weights AND a single fixed
   voice): a held repeat `d[k]==d[k-1]` admitted only as a prepared
   (consonant-prep), dissonant, down-by-step-resolving suspension. The
   span table gains the held tuple, the repeat ban skips it, Step 2
   allows `consonant OR held`. Off the path: byte-identical.
2. **Realisation (A007)** -- `_tie_suspensions` promoted to
   `harmony.tie_suspensions`, called by the statement realiser (CS gate),
   episode, entry, and exordium renderers. The solver's re-articulated
   repeat is merged into the sustained note R015 accepts, so the CS gate
   KEEPS the suspension it used to decline and every surface agrees.
3. **Prep definition** unified on the checker's tie (repeat->tie;
   cadence template already realises a sustain).

Scope: single fixed voice (2-voice CS-vs-subject); the fugue's CS2
(multi-fixed-voice) is excluded -- a suspension reified against one voice
cannot stay prepared against a second. The xfail fixture was unsatisfiable
(the fixed voice never moved between prep and resolution); replaced with a
satisfiable one. Tests: ex-xfail asserts a true consonant-resolving
suspension (a chain of two); a tie/R015 test asserts the re-articulated
surface faults and the tied surface does not. Full suite 482 passed, 3
skipped (fugue CS2 best-effort), 0 failed. Determinism holds.

### Bob (perceptual)

The countersubject can finally lean. Where before every strong beat had
to land clean -- the lower voice forbidden from holding a note into a
clash -- it now prepares a note on a weak beat, holds it as the upper
voice moves to bite against it, and eases down a step to resolve. That
suspended ache, held and released, is the single most baroque thing the
two-voice writing has been missing; it was specified, weighted, and
silent. In the invention it sings cleanly and resolves where it should.
The fugue's denser bar shows a few more passing stings at the entries --
but those are at the seams, not where the lower voice suspends; the
suspensions themselves are clean.

### Chaz (architectural)

The reward keyed on `pl[k]==pl[k-1]`, unreachable under three hard
constraints, so the bonus priced an empty set -- dead, not merely self-
vetoing. The reification opens the adjacent-repeat ban, the span table,
and Step 2 at exactly the sanctioned suspension index and gates the whole
block on a single fixed voice, so the subject path and every multi-fixed-
voice solve stay byte-identical. The realisation half was an A007 break:
`_tie_suspensions` lived only in `episode_renderer`, so `realise_statement
_voices` (the gate) and the entry/exordium renderers emitted the held
note as a re-articulation `check_piece` rightly flagged. Promoting the
merge to `harmony` and routing all five paths through it makes the gate
verdict and the rendered surface identical. The +3 fugue warnings are at
entry/seam onsets, never at a held-note onset -- a CS1-changed entry-clang
shift (#0036), not an untied suspension.

## 2026-06-17 19:10 #0038 -- final-cadence soprano/bass span breaches spacing ceiling (implemented)

The bar-29 spacing warning (31 semitones, ceiling 30) on the seed-3331
close was intra-cadence: the cadential soprano climbs to its apex (D5)
while the bass descends onto a low dominant pedal (G2). `_octaves_for`
only coupled the first note, so the running span went unchecked.

Fix (the finding's preferred mechanism -- lift the pedal, keep the
soprano climax): `cadence_planner._octaves_for` now assigns the soprano
first at its arc register, then re-seats the bass in a window floored at
`sop_max - PIECE_MAX_SPACING_SEMITONES` and capped below the soprano floor
**only** when the arc register would otherwise breach. Best-effort when
the instrument range cannot close the gap (no crossing, no assert; L003
soft hint, L025 explicit octaves, X001 no post-realization fix). On the
re-compose the bar-29 pedal rose G2->G3 (gap 19); the spacing warning is
gone (9 -> 8 warnings), no new fault. Interior cadences (bars 14, 20) do
not breach and are untouched. Falsifiable test added; full suite 484.

### Bob (perceptual)

The final cadence no longer gapes. Before, the top voice reached its peak
while the bottom sat on a low pedal a hair too far below -- a hollow at
the very close. The pedal now sits a register higher, the two voices
close the distance, and the cadence lands as one gesture instead of two
strata. The soprano's climb to its peak is untouched -- that was the
point: pull the floor up, not the ceiling down.

### Chaz (architectural)

`_octaves_for` was first-note coupling only (soprano = bass_first + 16),
blind to the running span; the cadenza_trillata bass arc register (41,49)
seated the pedal at G2 while the soprano apex realised at D5. Inverting to
soprano-first exposes sop_max/sop_min; a conditional bass re-seat
(triggered by `bass_register[0] < sop_max - ceiling`) lifts the pedal into
a fitting window above the breach floor. The lift is gated on the breach
so non-breaching cadences keep their arc register; the realiser
(cadence_renderer) reads the planner's explicit octaves unchanged.

## 2026-06-17 18:36 #0035 + #0036 -- terminal-PAC dominant prep + priced CS strong-beat dissonance (implemented)

**#0035 (terminal PAC reached with no dominant preparation).** Chose
option A -- reserve a pre-cadential bar at the source of the squeeze.
`entry_planner.plan_entries` peroration fallback no longer goes flush
against the close (`final_start - entry_bars`, zero prep bars); it
reserves at least one bar (`final_start - entry_bars - 1`), and when no
prep-reserving position fits, drops the peroration so the freed bars
become the grid's dominant-prep episode. Spec updated
(entry_planner.md). Falsifiable test in formal_planner_test (forces the
old flush path; falsified under the reverted code).

**#0036 (unprepared strong-beat dissonance should be priced).** Audit
found no existing CS-objective consonance term (Step 2 is a hard attack
gate; `oblique_motion_bonus` dead; `_count_harsh_contacts` is a
selection-layer sibling that misses class-1 ninths). Added a wire-but-
zeroed CS objective term pricing the fixed-voice-attack-during-CS-sustain
vertical by degree class (seconds/sevenths above fourths), exempting a
downward-step resolution (suspension). Weight in cs_weights.yaml defaults
0 -> byte-identical. Two-arm falsifiable solver test.

Full suite green (483 passed, 1 xfailed). Pipeline (seed 3331, full,
span-10 override) re-composed deterministically.

### Bob (perceptual)

The close finally breathes before it lands: there is now a clear bar of
dominant tension leaning into the final cadence, where before the music
threw itself straight from the last close-packed entry into the cadence
with nothing to set it up. That is the real gain -- the ear is prepared
for the end. Two things are unchanged. The final sonority's outer voices
still yawn apart at the penultimate bar -- the top voice climbs to its
peak just as the bass sinks onto its lowest holding note, and the middle
falls hollow. And the upper voice still bumps against held notes on the
strong beats of the entries -- a seventh, a ninth -- the same small
stings as before; nothing was asked to smooth them yet.

### Chaz (architectural)

#0035: the flush peroration fallback in `entry_planner.plan_entries` was
the root cause; replacing it so the placement reserves >= 1 episode bar
makes `harmonic_planner._apply_dominant_prep` find an episode-owned bar
(28) and emit a V pedal -- the "dominant prep skipped" trace decision is
gone. The bar-29 spacing breach is a separate data flow: the final
cadence's octaves come from `cadence_planner._octaves_for`, whose
soprano-to-bass coupling is a first-note-only target and does not bound
the running span; it is intra-cadence, not an inherited entry octave, so
it is unaffected by the placement change. Split to #0038. #0036: the new
objective term is guarded by a zero-default weight, so it adds nothing to
the model on the frozen path -- the unchanged warning set on this run is
expected; the term is the in-solve gradient the operator will calibrate
against an audition, not a default move.



The operator's lab is launched detached with no console
(`pythonw.exe tools/lab/serve.py`), so `sys.stderr is None`. Every route
worked except `/api/compose`, which closed the connection with no
response -> the browser showed "Failed to fetch". Reproduced against the
operator's running server (PID 22708) and a fresh detached `pythonw`;
the same code under `python.exe` (valid stderr) composes fine, which is
why it never showed in terminal-launched dev runs.

Cause: `LabHandler.log_message` logs ONLY `/api/compose` to cut
polling/static noise, delegating to `BaseHTTPRequestHandler.log_message`,
which does `sys.stderr.write(...)`. That call is reached from
`send_response` BEFORE the body is written, so on `None` stderr it raises
`AttributeError` mid-response and the socket closes empty. The override's
`/api/compose` gate is exactly why this one route crashed and the rest
did not.

Fix (tools/lab/serve.py): `log_message` early-returns when
`sys.stderr is None`; added `import sys`. A logging side-effect must never
kill a request. Regression test `tests/serve_test.py` drives the logger
with `sys.stderr = None` on a `/api/compose` line -- it fails with the
original `AttributeError` pre-fix and passes after. Verified the fix on a
detached `pythonw` server: `/api/compose` now returns `{"job": "..."}`.
Full suite: 479 passed, 1 xfailed.

NOTE for the operator: the running server PID 22708 is the old code; kill
it and relaunch to pick up the fix.

## 2026-06-17 17:30 #0033 -- episode planner tolerates an unviable kopfmotiv skeleton (implemented)

After #0032 unlocked gesture pairs at the generator, seed 44 still failed the
full compose: `episode_planner.extract_all_skeletons` aborts on
`assert "kopfmotiv" in skeletons`. Confirmed cause: the kopfmotiv zone
`[0, 1/2)` holds the 3-note triadic head, but the chosen CS opens with a single
1/2 note spanning it -> 1 CS note < 2 -> kopfmotiv skeleton unviable while
fortspinnung is viable (10 CS notes). Pre-existing on master (fails identically).

The invariant was wrong: episode planning needs SOME viable paired skeleton,
not kopfmotiv specifically, and `_select_skeleton` already cycles to the first
available source. Fixed at the episode layer (NOT by constraining the CS solve
to subdivide the kopfmotiv zone -- that would re-introduce the #0032
over-constraint trap): `extract_all_skeletons` asserts `skeletons` (>= 1
viable) instead of `"kopfmotiv" in skeletons`; `_select_skeleton`'s unreachable
fallback returns any available skeleton instead of `skeletons["kopfmotiv"]`.

Byte-identical for every pair whose kopfmotiv zone is viable; only previously
CRASHING pairs change (now compose via fortspinnung). Verified: seed 44 composes
(36 bars, 277 notes, no parallel_perfect); 42/99/7/13/2026 unchanged; full
pytest 477 passed / 1 xfailed; two new falsifiable tests
(`tests/episode_planner_form_test.py`). Docs: `episode_planner_v2.md` skeleton
sections updated (doc drift). #0033 -> implemented.

**Bob (perceptual):** seed 44's ascending-triad gesture invention now plays end
to end -- its episodes spin out the fortspinnung material (the head's zone was
too compressed to seed episodes), which is idiomatic. Nothing else changes to
the ear.

**Chaz (architectural):** same lesson as #0032, one layer down -- enforce
requirements at the layer that can satisfy them, not by tightening an upstream
solver. The episode planner already had the machinery (skeleton cycling) to
cope with a missing source; the only defect was a too-strong assert encoding a
false invariant ("kopfmotiv always viable"). Relaxing it to "some skeleton
viable" is byte-safe and unblocks the gesture pieces #0028/#0032 unlocked. The
gesture-rendering chain (#0027 admission -> #0028/#0032 CS coupling -> #0033
episode skeleton) is now clear end-to-end for the tested seeds.

## 2026-06-17 16:14 #0032 -- CS realised-pitch coupling moved from hard veto to selection filter (implemented)

#0028 was closed on master (objective-torvalds) by encoding the realised-pitch
D013 coupling as a HARD CP-SAT veto (solver Step 8c). Diagnosis (reproducer
`tools/lab/_falsify_cs.py`) showed that veto over-constrains the CS solve to
infeasibility for gesture subjects with abundant clean CS -- seed 2026's
gesture CS went feasible (21 clean) -> no feasible CS at all, gesture dropped;
raising the rhythm cap 40->400 did not recover it.

Reworked per the operator's generate-and-test design: removed Step 8c and
`_add_realised_parallel_constraints` from the solver; added the shared
realiser `harmony.realise_statement_voices` (the pair gate
`generate._pair_statement_faults` now calls it too -- byte-identical, no
duplication); added `countersubject._cs_realised_clean` and wired it into
`_solve_best_cs_safe` -- for a gesture-led solve, solve freely, DECLINE any CS
whose realised statement walk has a D013 parallel / unprepared dissonance
(the `check_piece` authority), pick best-by-score among the clean, early-exit
on clean count, drop the cap for that path. A selection filter cannot make a
clean-feasible CS disappear; a hard veto can.

Verified: full pytest 475 passed / 1 xfailed (replaced the 8c solver test with
a falsifiable filter test). Byte-identical for non-gesture pieces by
construction (enumerated subjects carry no pitch_levels -> filter skipped, cap
kept, 8c was already inert). Gesture rendering: seed 44 + 99 render
(triadic_ascending_3); seed 42 newly renders dance_bourree_upbeat AND
composes; seed 2026 CS no longer infeasible (regression fixed) though its
gesture still drops downstream. Compose: 42/99 gesture pieces compose, 7/13/2026
enumerated compose; seed 44 fails compose on BOTH master and this branch
(pre-existing episode-planner issue, filed #0033). Findings: #0032 implemented,
#0028 annotated superseded, #0033 (episode kopfmotiv-skeleton) opened.

**Bob (perceptual):** the first audible payoff of the whole gesture thread --
seed 42's Freude invention now opens with the bright bourree-upbeat head
instead of a plain enumerated line, and it actually plays through. Seeds 44/99
carry the ascending-triad head. Nothing else changes to the ear: the plain
inventions sound exactly as before.

**Chaz (architectural):** the fix relocates the D013-coupling enforcement from
INSIDE the search (a hard veto that can empty the feasible set) to AFTER it (a
filter over solved candidates), which is the right altitude for a check that is
expensive/awkward to encode exactly in CP-SAT -- proven by 8c being both
over- and under-tight. One realisation now feeds both the gate and the filter,
so they cannot drift. Blast radius is contained to gesture-led solves;
everything else is byte-identical. The newly exposed episode-skeleton obstacle
(#0033) is the same one-layer-down pattern #0028 itself was relative to #0027.

## 2026-06-17 14:12 #0031 -- lab "generate" parallelism restored (implemented)

User report: a 10-subject lab generate was slow with CPU at a few percent;
parallelism wasn't working. Diagnosis: `subject_runner.py` only takes its
`ProcessPoolExecutor` branch when a batch has >1 seed, but the UI's
`generateCandidates()` issued ONE `/api/subjects/audition` request per seed
(`seeds: [seed]`) in a sequential await loop. Every subprocess saw one task,
took the sequential fallback, and paid a full `build_shadow`/spawn/`drop_shadow`
per seed -- 10 CP-SAT solves serialised on one core. The server's
`_compose_lock` is a second wall (concurrent browser requests would serialise
anyway), so parallelism can only live inside one multi-seed subprocess.

Fix (operator ruling: single batch): `generateCandidates()` now sends the full
seed list in one request; `subject_runner` gets `len(tasks) == count`, spreads
the solves across cores, and builds the shadow once. Tradeoff accepted -- cards
arrive together at batch end, stop cancels the whole batch.

Verified via `lab_core.audition_batch` (8 seeds, invention/Freude, 48-core box):
one 8-seed batch 109s vs eight single calls 260s (2.4x); pair hashes
bit-identical per seed (determinism preserved). Residual gap from 8x is per-seed
solve-time variance -- the batch finishes with its slowest seed, not a
serialisation bug. README and finding #0031 updated; full suite green.

**Bob (perceptual):** nothing changed to hear -- the candidates a 10-seed
generate produces are byte-for-byte the same pairs, just delivered as one strip
that lands sooner instead of trickling in.

**Chaz (architectural):** the fix moves the fan-out boundary to the only layer
that can exploit it. Parallelism was implemented one layer too deep
(`subject_runner` over a batch) while the caller fragmented the batch into
size-1 requests; the lock made browser-side fan-out a dead end. Sending the
whole strip as one batch is the canonical seam -- one shadow, one lock
acquisition, N solves across cores -- and it preserves determinism because each
`_one_seed` generate is independent and seed-pure.

## 2026-06-16 23:37 #0028 Layer 3 -- realised-pitch CS coupling IMPLEMENTED (gestures unlocked, #0028 CLOSED)

Operator chose to take on the deep CP-SAT change (option 2), overriding the
earlier "protect clean baseline" stop for this layer on condition the batch
re-verifies fault-clean. It landed and the batch IS clean -- superseding the
21:53 "attempted/reverted" entry below.

Key enabler: the CS solver already models pitch-level variables (`pl[k]`),
so the fix is exact, not a rewrite. New `solver` Step 8c
(`_add_realised_parallel_constraints`) forbids the CS's pitch-level moves
that realise a D013 parallel with a fixed voice at ANY common offset (the
union of both voices' attacks, incl. a CS attack during a sustained subject
note), scored by `is_parallel_perfect_pair` -- the `check_piece` authority.
`FixedVoice` gained an optional `pitch_levels` contour.

The decisive refinement was GATING: `generate()` hands the realised contour
in for GESTURE-born subjects only. The ungated variant was measured to
regress bias 0 (CS churn pushed two seeds into episode-SKELETON parallels
the figuration repair cannot reach -- a deeper cascade). Gating keeps every
non-gesture subject byte-identical, so the constraint only ever rescues a
gesture that would otherwise be dropped. Also extended #0023's realised
repair to the episode FREE TAIL (it figurates like a rep; the per-rep
repair never reached it).

Result -- batch criterion-2 CLEAN at BOTH biases: bias 0 byte-identical to
the post-#0023 baseline; bias 0.5 three non-gesture seeds byte-identical,
two gesture seeds changed (both clean). Gesture rendering 1 -> 2: C_42 now
wears `dance_bourree_upbeat` (was dropped to a plain subject), with Am_99's
`chromatic_neighbour`. No gesture-drop WARN anywhere. Full pytest 475
passed / 1 xfailed; validate.py OK. #0028 flipped to implemented
(Resolution appended); ask 2 was already done.

**Bob (perceptual):** the Freude C development now opens its episode on the
bourree's spring -- the dotted upbeat lift that the plain rising line had
flattened. It reads as intended character, not decoration: the gesture
that the affect promised finally reaches the ear, over a counter-line that
no longer collides with it. Klage Am keeps its sighing neighbour head. The
other three pieces are note-for-note what they were. Nothing new clashes.

**Chaz (architectural):** the gate's CS coupling was blind in exactly two
ways the realised surface is not -- it sampled the CS's own attacks (never
a CS attack under a sustained subject note) and reasoned in %7 (never the
realised octave). Because the solver already carried pitch-level variables,
the cure is to forbid, over those variables, precisely the moves
`is_parallel_perfect_pair` would later condemn -- detection and prevention
now share one authority across figuration, stretto, and the CS solve.
Gating to gesture heads is the load-bearing decision: it confines an
output-changing constraint to the subjects that need rescuing, so a frozen
generator stays byte-identical everywhere the gesture path is inert.

## 2026-06-16 21:53 #0028 Layer 3 -- CS coupling: attempted, reverted, documented (protect clean baseline)

Third realised-pitch layer (handoff Layer 3 = #0028 asks 1+3, the CS-vs-
gesture coupling). After #0023 Layers 1+2 made the batch criterion-2 CLEAN
at both biases, the operator's standing ruling was "protect the clean
baseline." Verified that the proper fix needs a deep CP-SAT rearchitecture
and that two contained attempts do not clear the gesture-drop without
changing a clean seed, so both were REVERTED and the deep path documented
in #0028. Asks 1+3 stay OPEN; ask 2 was already DONE.

- `solver.solve_pitch_sequence` models DEGREE variables only; pitch levels
  are derived post-solve. Ask 1's pitch-level coupling thus needs octave
  variables ADDED to the model -- a rearchitecture of the ruling-3-frozen
  solver, regression-prone against the now-clean batch.
- Attempt A (anchored prefix for wide heads): byte-identical no-op -- the
  solver's parallel gate stays attack-sampled, so the anchored CS body
  still parallels and the walk still drops the gesture.
- Attempt B (rank CS candidates by realised find_pair_parallels vs the
  subject -- the #0023 at-source pattern): surgical (4/5 batch seeds
  byte-identical) but perturbs C_42 to a different clean NON-gesture
  subject without unlocking its gesture; batch gesture-rendering did not
  increase. Changing a clean seed without delivering ask 3 -> reverted.

Net: NO code change shipped for Layer 3. The repo is at #0023 Layers 1+2
(batch criterion-2 clean both biases). Full pytest 474 passed / 1 xfailed;
validate.py OK.

**Bob (perceptual):** the batch sounds as it did after Layer 2 -- the
parallels are gone from every development episode and from the stretto,
nothing new jars. What is STILL true, unchanged from before, is that the
curated gestures mostly do not reach the ear: only Klage Am 99 wears its
`chromatic_neighbour` head; the Freude developments open on plain
enumerated subjects where a `dance_bourree_upbeat` was meant to dance.
That is a missing flavour, not a wrong note -- the pieces are clean, just
less characterful than the gesture vocabulary promises.

**Chaz (architectural):** the gesture drop is not a fault -- generate()'s
statement walk correctly rejects a gesture pair whose CS parallels the
subject, and ships a clean plain subject instead (the loss is now SIGNALLED,
ask 2). Making the gesture survive means solving its CS to dodge a parallel
the solver cannot currently see: its coupling is attack-sampled and reasons
in `%7` degree class, while the parallel lives at a CS attack during a
sustained subject note, at the realised octave. Closing that needs
pitch-level (octave) variables in the CP-SAT model -- a deliberate
rearchitecture of a frozen component, gated on the operator accepting
batch-wide CS churn. Bolting it onto the parallel-repair pass would have
traded a clean baseline for an unproven flavour gain; correctly declined.

## 2026-06-16 21:40 #0023 Layer 2 -- stretto-entry realised parallel rejected at source (#0023 CLOSED)

Second of the two #0023 classes (stretto folded into scope per operator
ruling). The bias-0 C_42 `29.2` parallel octave/unison (Entry bar 27 C
stretto): the stretto overlap is the subject imitating itself, so the
parallel is octave-invariant and the entry planner's octave-anchor grid
can never escape it (a fifth it could invert to a fourth by crossing, but a
unison/octave stays perfect). Root cause: `entry_planner._build_entry`'s
realisation-gate fallback chain was incomplete -- stretto fell back only to
statement, and at bar 27 (an inverted, lead_voice=1 placement) BOTH
parallel. Diagnostic: stretto 1 fault (unison @bar29), statement 1 fault
(CS-over-subject fifth @bar27), inversion 0 faults.

Fix (D008/D010, minimal): extend the fallback chain to fall through the
other single-line treatments -- statement, then inversion -- so a stretto
whose realised overlap parallels irreducibly is REJECTED at source for the
clean inversion. The chain only fires when the primary plus earlier
fallbacks all fault, so no currently-clean entry changes (verified).

**With Layer 1 + Layer 2 the whole batch is criterion-2 CLEAN at BOTH
biases** (C 42/7/13, Am 99/2026 = 0 errors each at bias 0 and 0.5). The
v1.5 "zero criterion-2 errors batch-wide" acceptance is met for the
figuration + stretto classes. Full pytest 474 passed / 1 xfailed;
validate.py OK. #0023 flipped to `implemented` with Resolution.

**Bob (perceptual):** bar 27 of Freude C (bias 0) no longer slams the two
hands onto the same A-then-C octave -- the hollow doubling that snapped the
development shut is gone. In its place the subject enters inverted over the
counter-line: the upper voice arches A4-C5-E5 while the lower walks its own
descent, two independent hands again. It reads as a deliberate inversion
entry, not a patch. (High confidence: the unison is gone from the file.)

**Chaz (architectural):** the realisation gate already rendered each
candidate and ran check_piece -- the bug was the disposal set, not the
detection. Octave anchoring is the wrong lever for a parallel (interval
class is octave-invariant), so the gate could only ESCAPE a stretto
parallel by changing the treatment. The chain stopped at statement, which
also parallels under this voice inversion; adding inversion completes the
single-line fallback set. Strictly a wider net over the SAME gate, gated on
"all earlier proposals faulted", so it is incapable of regressing a clean
entry -- it only rescues one that currently ships a fault.

## 2026-06-16 21:08 #0023 Layer 1 -- episode-figuration realised-pitch D013 repair (at source)

First of the three realised-pitch parallel layers (handoff
`workflow/handoff_realized_pitch_parallels.md`). Root cause confirmed by
trace: D013 is enforced inside the episode solver attack-sampled and
degree-collapsed (`%7`) against a RESAMPLED partner (episode_solver HC3),
while `check_piece` reads the realised MIDI surface. The Phase-F
diminution decorates both voices with sub-beat motion, so the UNION of the
two voices' attacks creates common offsets neither per-voice solve sampled
-- a partner attack during a sustained note (interior), or a rep's trailing
figure into the next rep's pinned opening / a fixed dominant pedal
(boundary).

**Corrected census (the handoff prose was partly stale, see
`workflow/census_prefix.md`).** Ground truth at HEAD: bias 0.5 figuration
faults were Am_99 `8.4`+`10.1`, Am_2026 `19.1`, AND C_42 bar 9
(`72/72->59/71`) -- NOT the stretto `29.2` the handoff listed for 0.5
(that is a BIAS-0 phenomenon, the Layer-2 stretto class). All four
figuration faults now CLEAR; C_7/C_13 stay 0 at both biases; bias-0 Klage
stays 0; bias-0 C_42 `29.2` is untouched (Layer 2's target). Zero new
faults anywhere. Full pytest 473 passed / 1 xfailed; validate.py OK.

**Fix (D008/D010, no `fix_*`, no RNG -- A005).** A shared realised-pitch
detector `find_pair_parallels` (checker/piece_checker, the single
check_piece authority) is applied AT SOURCE in the renderer: after each
repetition solves, the realised two-voice surface is tested; on a parallel
the repetition falls back to the plain skeleton (original transform,
diminution suppressed) only where that strictly reduces the realised
parallels (a clean repetition is byte-identical). A depth-1 cross-rep
look-back re-solves the EARLIER rep (its trailing figure is the movable
side) when the boundary into the next rep -- pedal reps included -- realises
a parallel. Per-rep solve inputs are bundled into frozen `_RepCtx`/
`_VoicePlan`/`_EpisodeCtx` (M001/M004) so an earlier rep can be replayed.
Falsifiable tests: `find_pair_parallels` rejects fifths/octaves and the
sustain-masked D013 case (piece_checker_test); the renderer realisation +
gate reject parallel fifths and the sustain-masked union-offset case and
pass contrary motion (episode_renderer_test `CheckRealisedParallelGate`).

**Bob (perceptual):** the development episodes of Klage Am (bars 7-10,
12-15, 16-22) and Freude C (bars 7-9) no longer sound the bare parallel
octaves and fifths -- the little hollow "the two hands lock together"
glitches that punctured the sequences. The figuration survives: the lines
still run their sixteenth passing-motion in thirds and sixths through the
sequence; only the handful of bars where two figures collided are plainer,
and that reads as a momentary breath, not a hole. Nothing new jars. (Low
confidence on the held E3 dominant-pedal bar in Am_99 -- it sits under a
cleaner upper line now and no longer doubles it.)

**Chaz (architectural):** the parallels were never in the solver's view to
prevent -- HC3 sees a step-function resampled partner, so a partner attack
during a sustain (or a trailing figure into the next pinned knot) is
structurally invisible. No solver-cost change could reach them (the prior
falsified soft-fallback attempt confirmed this). The correct seam is the
realised surface: detect with the SAME authority the checker uses
(`find_pair_parallels`), prevent at source by suppressing the diminution
for the colliding repetition (the skeleton is knot-level clean, so the
plain skeleton is the safe floor). The repair is gated on a strict
reduction in realised parallels, so currently-clean output is byte-
identical -- the change is surgical, not a global re-solve. Residual: a
plain-skeleton boundary that still parallels is logged and left to the
checker (D015); none remain in the batch.

## 2026-06-16 19:20 #0026 -- bias-0 determinism disentangled (implemented)

Composed the five-seed batch (C 42/7/13, Am 99/2026) at bias 0 (override,
live file untouched) and committed bias 0.5, vs n6_check.

Ask 1 (is bias 0 a no-op for all seeds?): the GESTURE path is inert at
bias 0 BY CONSTRUCTION -- generate() guards `GESTURE_POOL_BIAS != 0`
(skips gesture_seeds entirely) and kopfmotiv's two gesture branches are
dead when gesture_seeds is None, leaving only the base v8 rng.shuffle. The
wire-but-zeroed promise holds; the finding's RNG-perturbation worry is
unfounded. All five n6_check hashes nonetheless DIFFER -- but because
n6_check is a STALE pre-#0027 baseline: #0027's line-span SOFT cost
("output-changing for ALL pairs") and the OD-2 reweighting (both ratified,
post-n6_check) intentionally change every solve. That is calibration
drift, not a determinism bug, and not the gesture path. The finding
conflated "gesture inertness" with "byte-identity to n6_check".

Ask 2 (re-derive zero-error or document residual): documented with owners.
Census: C_42 = 1 error at BOTH biases (29.2 parallel unison 69/69->72/72,
the #0023 episode-interior class, gesture-INDEPENDENT -> owned by #0023,
cross-linked); C_7/C_13 = 0 at both (clean); Am_99 = 2 and Am_2026 = 1
only at 0.5 (gesture-induced -> #0023/#0028). Zero-error batch-wide awaits
#0023 + #0028. Release examples should use C_7/C_13 (reproducibly clean),
not C_42.

**Bob (perceptual):** at bias 0, four of five seeds are fault-free; C_42
has one episode-interior parallel unison (an audible bare-octave glitch in
the development). At 0.5 the gestures add the Am faults. Nothing NEW to
hear here -- this was measurement.

**Chaz (architectural):** the load-bearing result is the attribution.
C_42's fault surviving with gestures OFF proves the episode-interior
parallel class (#0023) is an episode-solver soft-fallback bug, not a
gesture-coupling artefact (#0028) and not calibration per se -- calibration
only nudged C_42 into a pre-existing hole. That sharpens #0023's fix
direction (episode-solver-side) and decouples it cleanly from #0028. No
code change here; the determinism question is closed and the faults are
owned, not silent.

## 2026-06-16 18:55 #0030 -- full seed-13 isolated (wontfix)

Used #0029's new `--max-attempts` to isolate seed 13 cheaply. Ground
truth (cap 1 and cap 2 both): `AssertionError: No piece-clean pair within
N attempts from seed 13` -- the OUTER generate() gate, not the "No
subjects survived" the finding quoted. So subjects DO survive; every
produced pair fails the per-pair gate (D013/R015 statement walk + span
ceiling). That is the #0028 gesture-vs-CS coupling collapse surfaced on
the loosest possible affect (`full`, all 23 heads), NOT a seed-invariant
dead-end. Seed-invariant dead-ends (empty pool/patterns) already fast-fail
via _generate_raw's assert on attempt 0 -- they never pay the retry
budget -- so ask 2's "expensive seed-invariant infeasibility" path does
not exist; the proposed generate() fast-fail would be speculative
machinery. Declined. Config rewrite (ask 1) would mask, not fix (seed 13
is feasible at bias 1.0; the real fix is #0028). Action: documented the
dead seed + cause + --max-attempts workaround in briefs/full.yaml so the
test bed is not a silent trap. Closed wontfix; cause tracked by #0028,
slowness mitigated by #0029.

**Bob (perceptual):** nothing to hear -- diagnosis + a brief comment.

**Chaz (architectural):** the valuable output is the corrected failure
attribution: the retry budget burning on seed 13 is the budget doing its
job (routing around per-pair D013), not a missing fast-fail. The
genuinely structural dead-ends already short-circuit. Adding a
seed-invariant fast-fail would have been machinery for a non-existent
condition -- correctly declined. #0030 collapses into "#0028 surfaced on
the loosest affect" + "#0029 bounds the diagnostic cost."

## 2026-06-16 18:30 #0029 -- gesture_sweep robustness (all four asks)

Made `tools/gesture_sweep.py` trustworthy as an unattended audition
workhorse: (1) probes run `python -u` and orchestrator prints flush, so a
long redirected sweep streams progress; (2) each override copy is
re-read and validated (`_assert_override_consistent`: key set == live,
bias recorded, `assert_r014_ordering` passes) before any probe sees it;
(3) `_write_override` returns a sha256 the orchestrator re-checks (plus
existence) immediately before each probe launch, so external mutation of
the shared `output/gesture_sweep/` scratch fails fast with the cause
named; (4) `generate()` gained an optional `max_attempts` (default None →
production `MAX_PAIR_ATTEMPTS`, byte-identity-safe) and the tool exposes
`--max-attempts N` so a diagnostic sweep can fast-fail dead seeds without
touching the load-bearing pipeline budget (#0030).

**Bob (perceptual):** nothing to hear -- diagnostic tooling plus an
additive, default-preserving generate() param. The default generate()
path is byte-identical (deterministic + parallel-matches-sequential tests
green).

**Chaz (architectural):** the override validator is the load-bearing add
-- it reuses the probe's own R014 guard, so an inconsistent snapshot
cannot diverge between validation and use. The retry cap is correctly
shaped as a tool-side knob with a production default, not a constant edit,
so the byte-identity-sensitive generate() path is untouched while the
diagnostic gets its speed lever. Falsifiable fixtures added for both the
override guard (four malformed shapes rejected) and the cap (forced-fail →
gives up at the cap). Full suite green.

## 2026-06-16 18:01 #0004 + #0005 -- dead sg knob cleanup (delete)

Drained the two ruling-3 dead-knob findings in one commit (shared ruling,
shared v1_5 plan line).

- **#0004 harmonic_direction_bonus** (operator-ruled DELETE): the field
  was wired into `ObjectiveWeights` (25) and looked active, but solver.py
  never built an objective term from it. Removed the field, constant,
  tunable, call-site arg, lab knob, and four doc sites.
- **#0005 oscillation_penalty** (ruling 3 names deletion explicitly): a
  required field every caller supplied but the objective never read; the
  hard k+2 ban (`d[k] != d[k+2]`, D010) does the work. Removed the field,
  constant, tunable, lab knob, all call-site args, and three doc sites.

The non-trivial part of #0005 was the R014 ordering guard (#0001):
`oscillation_penalty` was the SOLE witness in `SG_PENALTY_TIERS`, so a
naive delete would have made the guard vacuous (a validator that cannot
fail). Fixed canonically: `SG_PENALTY_TIERS` is now empty (the honest
state), `assert_r014_ordering` takes an injectable `penalty_tiers` map,
and `relaxation_test.py` exercises every reject path with synthetic maps
(added cross-tier inversion + wrong-tier fixtures). Also repurposed
`check_solver_penalises_oscillation` -> `check_solver_bans_oscillation`:
it had only ever passed because of the hard ban, not the dead penalty.

**Bob (perceptual):** nothing to hear -- output is byte-identical
(Freude C 42/2026 `.note`/`.mid` SHA-256 unchanged pre/post). Neither
knob ever reached the solver objective, so no note moved.

**Chaz (architectural):** two lying knobs removed. #0004 was the worse
offender -- a call site that read as active steering a term that didn't
exist; any past "tuning" of it was noise. #0005's deletion is cleaner
than its discovery suggested: the field's only structural role was as the
R014 guard's witness, and dependency-injecting the tier map severs the
guard's falsifiability from any single live knob -- the guard is now
stronger (four reject fixtures) while the live map honestly reports zero
soft knobs pricing an R014 class. Pipeline ran (compose Freude C 42/2026,
1 known error/seed -- the #0023/#0026 class, untouched here). Full suite
459 passed, 1 xfailed.

## 2026-06-16 #0028 ask 2 -- non-silent gesture->enumerated fallback

Implemented the tractable half of #0028: `generate._log_statement_rejection`
now WARNs (L021-style) when an affect-admitted gesture leads the pool but
its pair is rejected by the D013/R015 statement walk, naming the gesture
and pointing to #0028; a plain enumerated rejection stays INFO. Verified
end-to-end on Freude C 42 (the `dance_bourree_upbeat` drop now warns) and
locked by two falsifiable caplog tests. Logging-only -- generated output
unchanged. The deep at-source coupling fix (ask 1: drive the CS solve's
parallel/consonance constraints over the union of common offsets incl.
sustained-note offsets, against realized pitch levels) and re-audition
(ask 3) are deferred -- a regression-prone CP-SAT change (cf. #0023);
finding enriched with the validated diagnosis. #0028 stays open.

## 2026-06-16 (17:11) File #0029 (gesture_sweep robustness) + #0030 (full seed-13 infeasible)

Two follow-up findings from the gesture audition. #0029: `gesture_sweep.py`
block-buffers progress and trusts an unvalidated live-tunables snapshot in
a non-isolated scratch dir, so it gave no progress and crashed mid-run on a
lost/partial override copy; asks add unbuffered output, self-validating
override copies, isolated scratch, and a tool-side retry cap for the
diagnostic. #0030: `briefs/full.yaml` seed 13 is infeasible at bias 0.5 and
expensively so (burns the full 30-attempt budget, ~4 min, before raising);
asks isolate config-vs-generator and, if real beyond the test bed, add a
seed-invariant structural fast-fail to `generate()` -- explicitly NOT a cut
to `MAX_PAIR_ATTEMPTS` (the D015 substitution budget). Both open.
validate.py: 30 findings valid.

## 2026-06-16 (16:57) `full` gesture-audition test bed + selection-bottleneck investigation (#0028 evidence)

Branch `claude/vibrant-black-2fe05b`. Adds a test affect/genre/brief that
admits the WHOLE head-gesture vocabulary, sweeps it, and runs the
selection-bottleneck investigation to a conclusion that lands as new
evidence on finding #0028. No behaviour change to any committed default.

**Test bed.** `data/rhetoric/affects/full.yaml` (affect `Full`):
`allowed_gestures` lists all 23 head gestures; tonal knobs mirror Freude so
the gesture list is the only variable. `data/genres/full.genre.yaml` (genre
`full`, `default_affect: Full`), registered in
`planner.formal_planner.GENRE_{DEFAULT,MIN}_BARS` / `GENRE_BARS_RANGE`
(invention-shaped geometry). `briefs/full.yaml`. `tools/gesture_sweep.py`
gained `--brief/--out` so a single brief sweeps to a SEPARATE report
without clobbering the committed #0027 one (a no-arg run is unchanged).

**Sweep (`workflow/gesture_sweep_full.md`).** Five batch seeds at
`gesture_pool_bias` 0.5 and 1.0. Admission scales (~15/23 reach the pool vs
the handful Freude admits), but only `triadic_leap_fill` and
`triadic_wide_4` ever survive to render -- on every seed, both bias levels.
The whole vocabulary collapses to two triadic heads.

**Investigation.** The bottleneck is neither admission nor pool promotion
(both work) but the D013/R015 statement walk in `_attempt_pair`, i.e.
finding #0028. Read trail: `kopfmotiv.py` (per-rhythm-best + positional
gesture promotion), `continuation.py` (yields in km-pool order, NOT
globally score-ranked), `generate.py` (`_generate_raw` -> first pair past
the continuation gates -> `_attempt_pair` statement walk). Verified the
actual killer is `checker/piece_checker.is_parallel_perfect_pair`, which
flags ONLY true consecutive parallels (`iv1` perfect, `iv2 == iv1`, similar
motion) -- it excludes oblique and hidden-motion. A reconstruction of the
documented failing pair (Freude C 42, `dance_bourree_upbeat`) confirmed
both hard faults are TRUE consecutive parallel OCTAVES at the
sustained-apex exit, one mid-phrase and one in the cadence bar -- not
hidden fifths. So a D012 cadence-scoping tweak is NOT the fix; the unlock
is #0028 Ask 1 (couple the CS solve to the subject's realized pitch
contour over common offsets). Findings appended to #0028 (still open).

Validate.py: 28 findings valid. Full suite: 455 passed, 1 xfailed.

## 2026-06-15 (23:39) Affect-owned gesture admission (#0027): allow-list + gate rescope + leap split + line-span soft cost

Branch `claude/nostalgic-banzai-8fe68c` (off master 31437ee). Implements
the APPROVED design docs/Tier3_Design/affect_gesture_admission.md -- the
four moves that retire the `gesture_gate_waivers` bandaid and let curated
head gestures actually reach rendered output. Resolves finding #0027;
surfaces a follow-up coupling finding #0028.

**Move 1 -- affects own an allow-list.** Each affect YAML gained
`allowed_gestures: [...]`; brief_resolver validates every name against
head_gestures.yaml (falsifiable: two new rejection tests) and plumbs a
frozenset to `ResolvedBrief.allowed_gestures`. The per-affect lists are
PROVISIONAL (derived from each gesture's `character` vs the affect) and
marked in every YAML as awaiting the operator's subjects-tab audition.

**Move 2 -- interest gates enumerated-only.** `_passes_interest_filters`
(no_repeat/tonic_cap/characteristic_leap) judges enumerated candidates
only; gesture admission is allow-list membership. `gesture_gate_waivers`
and all its plumbing deleted (constant, tunable, the `tunable_str_set`
accessor it was the sole user of, the search_kopfmotiv param).

**Move 3 -- leap-model split.** The gesture path no longer runs
`_passes_legality_filters`, so the affect `max_leap_semitones` no longer
gates the gesture head (the allow-list licenses its leaps);
`max_leap_semitones` still governs the generated continuation / CS.

Moves 1-3 are gesture-path only and VERIFIED byte-identical to master at
`gesture_pool_bias` 0 -- all five batch seeds, .note AND .mid sha1
unchanged (C 42/7/13, Am 99/2026). The enumerated loop is untouched.

**Move 4 -- line span: hard reject -> relaxable cost (separate,
output-changing step).** The line span is now a soft cost in the
continuation AND CS solve (`line_span_excess_penalty` 25 beyond
`line_span_soft_target` 13, PROVISIONAL); the hard post-hoc reject in
`generate()._attempt_pair` is demoted from 13 to a safety ceiling of 16.
This retires an L003 wart (a hard range-style reject in a soft-hints
codebase) and is the D010 prevention move. It changes the solve for ALL
pairs (re-audition), so it is NOT under the byte-identity gate.

**Pipeline (committed config, bias 0.5).** Five batch seeds compose:
Freude 42/7/13 = 1/0/0 errors; Klage 99/2026 = 2/1 errors. Klage 99's
subject is now the `chromatic_neighbour` gesture.

**Gesture funnel (tools/gesture_sweep.py, full sweep ->
workflow/gesture_sweep.md).** BEFORE: every probe `selected: null` --
zero gestures reach render. AFTER, by bias:
- bias 0: no gestures instantiated (byte-identical reference).
- bias 0.5 (committed): Freude admits {scalar_run_4, scalar_run_6,
  triadic_ascending_3, triadic_leap_fill, dance_bourree_upbeat}, Klage
  {chromatic_neighbour, compound_held_run}; all LEAD the pool. Klage Am 99
  SELECTS `chromatic_neighbour` and renders. Freude's leading gestures hit
  the D013 statement walk (hard by design) -> generate() falls back to an
  enumerated subject (the D008 case, now finding #0028).
- bias 1.0: the mechanism delivers end-to-end -- `triadic_leap_fill` is
  selected for all 3 Freude seeds and renders FAULTLESS on 2; the curated
  vocabulary is no longer dead. (rhythmic_hammer, Freude-listed, dies at
  chord_membership_e -- the expected do-not-fix death bridging to the
  suspension machinery.)

**Bob (perceptual).** Klage Am 99, the one gesture that reaches the page:
the head is a neighbour figure circling the tonic -- up a step, down to
the leading tone, back to the tonic (A-B-G#-A) -- then the line descends
in repeated 7-6 sighs (2,7,6 / 1,7,6) into a stepwise fall to the
dominant. High confidence on the shape (it is in the degrees): it leans
on the leading tone twice and never climbs above the second degree, so
the gesture reads as a tight, grieving turn rather than an opening
gambit -- apt for Klage. Low-confidence inference (I am imagining the
sound): against its inverted countersubject it should feel close-knit,
maybe airless; two strong-beat dissonances near bars 12 and 24 will bite.
The Freude pieces are the same enumerated tonic-triad heads as before
(1,5,3 descending arpeggiation) -- pleasant, unsurprising; the brighter
driving/open gestures the affect now lists never make it past the pair
gate, so Freude still sounds like the machine pool, not like a curated
opening.

**Chaz (architectural).** Bob says Klage 99 carries a neighbour-figure
head and Freude carries the old triad heads. Cause: admission (#0027,
search_kopfmotiv allow-list membership) now succeeds for both affects --
gesture candidates lead the rng-shuffled, bias-promoted pool
(kopfmotiv.py, GESTURE_POOL_BIAS 0.5). For Klage 99 the chosen gesture's
pair clears `_attempt_pair`'s D013/R015 statement walk, so
GeneratedSubjectPair.gesture is non-null and the subject_writer emits it.
For Freude the gesture-led pairs return >=1 `parallel_perfect` from
`_pair_statement_faults` (generate.py), `_attempt_pair` returns None, and
the deterministic retry sequence returns an enumerated subject; pair.
gesture is null. Location: the parallels are intrinsic to the
subject-vs-CS statement (the CS kopfmotiv is an inversion transform of
the gesture head, countersubject.py -> transform.generate_cs_kopfmotiv_
candidates), not the admission gate. Fix: tracked in #0028 (fix the
gesture-vs-CS coupling at source, D008; make the fallback non-silent).
Move 4's line-span term is wired into both the continuation objective and
the CS objective (solver.py line_span_excess_penalty); it is the lever
that flipped Klage 99 from null to `chromatic_neighbour` between the
Moves-1-3 funnel and the Moves-1-4 funnel.

**OPEN for the operator (decisions to rule on):**
1. The PROVISIONAL per-affect `allowed_gestures` contents (all 8 affects)
   -- a musical-taste artifact; gate on the subjects-tab audition.
2. Where the line-span cost lives -- continuation solve, CS solve, or
   both (currently BOTH) -- and its weight/target (currently 25 / 13,
   safety ceiling 16), calibrated against the R014 hierarchy.

Full suite: 454 passed, 1 xfailed. validate.py: 28 findings valid.

## 2026-06-15 22:45 Lab: subject-generator widget split + countersubject regroup

Branch `claude/admiring-mcnulty-dd74b8` (worktree). UI-only reorganization of
the serenda-lab knob widgets. No `data/` value or key changed, so composed
output is byte-identical — verified by the full suite staying green.

**Problem:** the "subject generator" widget rendered 41 knobs (15 curated +
26 scanned) — too many to navigate, and it carried knobs that act on the
countersubject.

**Changes:**
- `tools/lab/lab_core.py`: `build_manifest` now lets a curated entry carry
  its own `file:` (defaulting to the group's `file:`), so one widget can
  gather knobs that physically live in several YAML files. The knob id
  already carries the file and `split_overrides` already routes by file, so
  override patching and the shadow build needed no change. `curated_by_file`
  keys off the entry's file (keeps a moved knob out of its origin file's
  "show all"); a small per-file doc cache (`_doc_for`) avoids re-reading.
- `tools/lab/manifest.yaml`:
  - Split the one `sg_tunables` group into three: `subject · kopfmotiv` (9),
    `subject · line` (10), `subject · pair scoring` (2 curated + the 12
    scanned weight-vector leaves; this is the `scan_rest` group). Most
    previously-scanned knobs were promoted to curated with real ranges.
  - Renamed `countersubject weights` → `countersubject`; it now gathers its
    two suspension gates from `cs_weights.yaml` plus the seven CS objective/
    span knobs from `sg_tunables.yaml` (contrary/oblique/stepwise/harmonic-
    direction/max-descent + the two generator-side suspension weights).
    Gate vs generator-side weights disambiguated in the labels.
  - `km` → `kopfmotiv` in the display labels (keys/code untouched, per
    operator ruling — keeps the v8 freeze and the sg_constants loaders).
  - `complementarity_min` placed in `subject · pair scoring` (operator
    ruling: it is a pair-selection gate).
- Sorting unchanged: knobs sort by display label; curated and show-all are
  filtered subsequences of one sorted list, so each is sorted independently
  (`check_widget_knobs_sorted_by_label`).
- Drift fixed same commit: `tools/lab/static/index.html` candidates-pane
  anchor (`sg_tunables` → `subject_kopfmotiv`); `tools/lab/README.md` Subjects-
  tab text; the affect-group scan_doc cross-reference in `manifest.yaml`.
- Tests `tests/lab_core_test.py`: rewrote the three checks that assumed a
  single `sg_tunables` group; added `check_countersubject_gathers_both_files`
  (falsifiable: asserts the moved knob's value tracks the real
  sg_tunables.yaml, and that it no longer appears in any subject group).

**Bob:** Silent. No notes changed — the lab edits values' presentation, not
their values; every composed piece is byte-identical to before.

**Chaz:** The one-file-per-group assumption was the only structural barrier
to "all CS knobs in one widget"; lifting it at the manifest layer (per-entry
`file:`) was the canonical fix — the knob-id/override pipeline was already
file-addressed, so nothing downstream moved. Splitting the subject widget
reused the existing multi-group-per-file + `scan_rest` pattern (as the solver
groups already do). No production loader, key, or default touched, so the v8
freeze is intact by construction.
## 2026-06-15 (21:30) 3-bar invention subjects: scalar length, tunable head-note ceiling, planner robustness

Branch `claude/three-bar-subjects` (off master a77c8ba). Goal: admit the
long head gestures the 2-bar kopfmotiv budget locked out, by lengthening
the invention subject to 3 bars and widening the head-note ceiling. Two
commits.

**Step 1 (cf2c5b2, byte-identical refactor):** `subject_length_bars`
became a single positive int (was a `[min,max]` pair both genres always
set to min==max -- a dead degree of freedom). `KM_MAX_NOTES_OFFSET` (the
kopfmotiv head-note ceiling, km_max = subject_length_bars + offset) moved
from an sg_constants literal to a tunable. Lab: new `genre` manifest group
exposes `subject_length_bars`; `km_max_notes_offset` documented under the
sg_tunables group. Docs (grammar.md Tier1, subject_architecture.md Tier2,
rules.md) updated off the old schema. generate() kept a degenerate
randint(n,n) so the rng stream position held -- verified byte-identical
(all five batch .note/.mid sha1 unchanged at the committed default; suite
447 passed).

**Step 2 (this commit, output change):** invention `subject_length_bars`
2 -> 3; `km_max_notes_offset` 2 -> 3 (km_max = 6 at 3 bars, enough for the
six-note gestures); the transitional randint(n,n) draw removed (clean
scalar assignment) in generate() and gesture_sweep. The episode planner's
hard `assert total_planned <= available` is replaced by graceful handling
(D015): a 3-bar subject makes entry_bars 3, and tiling leaves the
occasional 1-bar connective gap shorter than a single statement span
(~1.5 bars); since the statement span is fixed and n_reps cannot drop
below 1, the single statement is emitted and the renderer clips it to the
gap boundary via the existing R016 truncation (rep_end = min(episode_end,
...)) -- the same mechanism episode tails already use. A short gap is a
fillable connective, not an instability.

**Bob (perceptual):** The subjects breathe longer -- a 3-bar arc with an
extended Fortspinnung rather than the compact 2-bar statement. Characters
the 2-bar head budget had locked out now open subjects: `dance_bourree_
upbeat` (C_42, an upbeat step-leap-fill) and `triadic_wide_4` (Am_99, the
bold wide opening). Smoothness holds across the batch (0.43-0.55, census
stepwise ~0.39-0.58), comparable to the 2-bar default with a touch more
spread (C_7 dips to 0.43, Am_99 rises to 0.55). Two pieces close with a
one-bar truncated dominant-prep connective into the final cadence -- short
by design, to be checked by ear. This wants the operator's audition before
the 3-bar default is blessed.

**Chaz (architectural):** entry_bars = ceil(subject_bars) steps 2 -> 3 and
propagates through the formal layout; the only structural break was the
sub-minimal tail gap, now absorbed at the episode planner's own boundary
(no downstream patch -- the renderer already owned R016 truncation). Batch
criterion-2 errors fell 5 -> 1 (the surviving one is Am_2026's cadence
unprepared_dissonance, pre-existing class, not introduced here). Full
suite 447 passed / 3 skipped / 1 xfailed; validate.py clean (26 findings).
The 2-bar path is untouched and still exercised by the test fixtures and
fugue_2. The 3-bar default is now a single genre-file value plus a tunable
offset, both lab-exposed -- the operator can retune or revert without code.

## 2026-06-15 Phase S gate waivers + survival funnel + retry-parallel speedup

Branch `claude/gesture-funnel`. Let the full head-gesture vocabulary reach
selection in the kopfmotiv search, instrument where each gesture dies, and
(follow-up) cut subject-generation latency. Six step-commits plus a perf
commit; no committed default moved (gesture_pool_bias stays 0.5,
gesture_gate_waivers stays []).

**Code changes:**
- `src/subject_generator/kopfmotiv.py`: split the gates into a LEGALITY
  group (`_passes_legality_filters` -- opening, max leap -- plus the
  (e)/(f)/(g) chord/inversion/stretto/answer block in
  `_evaluate_candidate`) always applied, and an INTEREST group
  (`_passes_interest_filters` -- no_repeat, tonic_cap, characteristic_leap,
  symbolic-named per L002) the gesture loop waives by data. Replaced
  `_passes_degree_filters`. `search_kopfmotiv` takes `gate_waivers`.
- `src/subject_generator/sg_constants.py`: `GATE_*` names,
  `GESTURE_INTEREST_GATES`, `GESTURE_GATE_WAIVERS` (loaded via new
  `tunable_str_set`, validated against the gate names).
- `data/rules/sg_tunables.yaml`: `gesture_gate_waivers: []` (default empty
  == strict v8 at any bias).
- `src/subject_generator/generate.py`: pass the waivers; run the retry
  attempts on a ThreadPoolExecutor (lowest-index passing wins,
  byte-identical), pool size 2, lazy caches warmed first.
- `src/subject_generator/solver.py`: #0025 -- the CS adjacent
  repeated-degree ban now exempts a fixed-prefix pair that actually
  repeats, so a hold-based head can complete a pair (the k+2 oscillation
  ban stays, load-bearing for byte-identity).
- `tools/gesture_sweep.py`: rewritten from selection counts to a
  per-gesture 6-stage survival funnel from real run data (replayed gate
  functions + real pair tag + real driver faults, D003).
- Tests: `tests/exordium_unusual_shapes_test.py` (#0021 regression),
  `tests/cs_prefix_hold_test.py` (#0025), `check_generate_parallel_
  matches_sequential`. Finding `workflow/findings/0025-*`.
  `workflow/gesture_sweep.md` populated; `docs/Tier3_Design/
  subject_gestures.md` as-built deltas.

**Bob:** Operator audition verdict -- with the characteristic_leap waiver
the subjects are "MUCH better". The new audible character is
`scalar_run_dotted_start` (a stepwise/scalar head the v8
characteristic-leap gate blocked): reaches selection on 3/5 seeds at bias
1.0 and renders faultless. `triadic_leap_fill` / `triadic_wide_4` already
won without waivers (triadic_wide_4 always carries 1 render fault).
Recommended for audition: characteristic_leap (or both); NOT tonic_cap
(degrades faultlessness). Several characters that clear the waivers still
die at the strong-beat chord-membership gate (e) -- expected, bridges to
the suspension work, gate (e) left intact.

**Chaz:** Byte-identity held throughout: seeds 42/7/13/99/2026 produce
identical .note/.mid vs v8 master at gesture_pool_bias 0, 0.5, and 1.0
with empty waivers. The gate restructure preserves the candidate set and
pool order; the #0025 carve-out is dormant unless a waiver admits a hold;
the threaded retries return the same lowest-index passing pair (CP-SAT
releases the GIL). Speedup is modest and GIL-bound: profiling put CP-SAT
solving at ~74% with 2-4+ retry attempts per subject (the ~1-min cases are
the many-attempt ones). Retry-parallelism is speculative and the kopfmotiv
scoring is GIL-bound, so W=2 is the largest pool that never regresses a
subject (~1.7x on the many-attempt ones); processes cap at the same ~2.2x
(floor = one attempt's latency). The real levers past ~2x are
parallelizing ACROSS subjects (embarrassingly parallel, scales to the
48-core box) or cutting the retry count -- which means revisiting why so
many pairs fail the D013 statement walk (see the D013 handoff prompt).

**Flags for the operator:**
- `gesture_pool_bias` is committed at 0.5 (operator-ruled S1 verdict), not
  0 as some planning text says; left unchanged per "do not move defaults".
- Pre-existing tracker breakage: two findings share id 24 (committed
  `0024-episode-follower-...` and untracked
  `0024-zeroed-gesture-default-...`), so `validate.py`/`todo.cmd` assert on
  the duplicate. Not mine to renumber; should become 0026.
- Branch is local, not pushed; no PR opened.

Operator pre-listening note: C_42 bars 10-13 one voice alone, "more
or less in all the pieces" (measured: longest solos 4.5/3/2.5/2.5
bars batch-wide). Root cause: asymmetric grid prep in
episode_renderer — the leader's grids always _extend_grid to their
span's end, the follower's were truncate-only, so wherever a span
outlives the lower material (free tails, common since N4's longer
episodes; last repetitions without a tail) the follower ran out of
grid and fell silent. Fixed at source: _follower_rep_grid (shared by
the main path and both soft fallbacks) extends closing spans, and
the free-tail follower grid extends like the leader's. Fixture
falsifiability-verified against the pre-fix renderer (fails there,
passes now).

Re-cut output/v1_5: every piece's longest one-voice span is now
exactly the 2-bar exposition statement (by design); errors 6 -> 5
(the denser C_13 tail retired its interior parallel; the remaining
5 are #0023's, unchanged onsets); smoothness/census held or improved
(C_13 0.615; Am_2026 v0 stepwise 0.31 -> 0.47); +14..+29 notes per
piece (the tails now carry both voices); deterministic (seed-42
re-cut hash-equal). Suite 440 green. Checkpoint dashboard refreshed;
sixth listening remains the gate.

## 2026-06-12 (14:00) V1.5 N8: S1 verdict landed (0.5), batch output/v1_5 — new error class found (#0023)

Operator's S1 audition verdict ruled gesture_pool_bias = 0.5 (the
0.25-0.75 "nice" plateau's midpoint; 1.0 was original-but-wide, 0
pitch-circling). Landed in sg_tunables.yaml; suite 439 green.

Batch output/v1_5 (5 seeds, deterministic — seed-2026 re-cut
hash-equal): the smoothest yet (C_13 0.604/3.35 mean iv; Am_2026's
stepwise share up a tenth in both hands), one gesture-born subject
(C_7 triadic_leap_fill), Am_99 byte-identical (its selection
unaffected by the bias). BUT 6 criterion-2 errors in a class the
zero-error N6 batch never exercised: D013 parallels INSIDE episode
bodies (3 on Am_2026, incl. parallel UNISONS 53/53 -> 55/55 — the
texture collapsing to one voice). The seam contract held (zero seam
errors; vetoes fired and traced). Filed as #0023 (high, open) with
the suspected mechanism: the soft leader-aware fallback prices
parallels instead of blocking them, and free positions admit
distance-zero unisons knots exclude. Bob->Chaz checkpoint appended
(workflow/bob_chaz_v1_batch.md). v1.5's zero-error acceptance is NOT
met pending #0023 — the fix is the next milestone; the sixth
listening proceeds with the dashboard visible.

## 2026-06-12 (13:15) Lab: candidate cards persist + delete; gesture knob takes fractions

Operator-reported during the S1 audition setup:
- Generating new subject candidates WIPED the pane (state.candidates
  reset per run), killing knob A/B comparison. Cards now accumulate;
  each snapshots the brief + overrides that generated it, and save /
  compose-piece use the SNAPSHOT (not the current toolbar), so
  provenance stays honest after knob changes. Per-card "delete"
  (pane only) and a "delete all" header control added.
- gesture_pool_bias 0.5 died with "Integer knob cannot take
  fractional value": the lab coerces overrides to the YAML default's
  type and the default was written 0 (int). Fixed at source: the
  default is 0.0 (regression check in lab_core_test asserts the float
  type, the 0.5 override path, and the curated step <= 0.05).

Byte-identity unaffected (seed 42 .note hash-equal to output/n6_check
after the 0.0 change); 24 lab+gesture checks green; index.html script
block node --check clean.

## 2026-06-12 (12:30) V1.5 N7: Phase S S1 head gestures wired-but-zeroed - AWAITING AUDITION

The dormant head_gestures.yaml vocabulary (23 curated openings,
shape+rhythm coupled) now seeds the kopfmotiv search
(subject_generator/gestures.py): metre- and zone-filtered gestures
instantiate into (interval-tuple, rhythm) candidates that run the
IDENTICAL v8 gate path; survivors carry their gesture name through
KopfmotivCandidate -> ContinuationCandidate ->
GeneratedSubjectPair.gesture into the driver trace (D003), the
subjects-tab candidate card (badge), and the sweep report.
gesture_pool_bias (sg_tunables, default 0, lab-curated 0-1) is both
the score bonus (secures the per-rhythm pool slot) and the positional
promotion fraction in the shuffled pool - the as-built delta from the
design doc, recorded there: a score bonus alone cannot bias selection
through the rng-shuffled pool. At 0 the gesture path is not even
instantiated: .note/.mid byte-identity verified on seeds 42/2026.

Sweep (tools/gesture_sweep.py -> workflow/gesture_sweep.md): at bias
<= 0.25 gestures enter pools but never win selection; 0.5 selects
triadic_leap_fill on seed 7; 1.0 selects gesture-born openings on 4/5
seeds (triadic_leap_fill x2, triadic_wide_4 x2; Klage 2026 stays v8).
Gate attrition is as predicted: holds die at the no-repeat gate,
all-step gestures at the characteristic-leap gate - in 4/4 only the
leap-bearing triadic/dance gestures can be heard at S1. Note: any
non-zero bias changes ALL seeds' output (pool composition + rng
draws), gesture selected or not - visible in the sweep's km columns.

Suite 438 green; validate clean. STOPPED at the audition gate (OD-2
protocol): the operator auditions gesture-born subjects in the lab's
subjects tab (gesture_pool_bias knob curated; badges name the
gesture) and rules the default in chat. NO default move made. N8
(verdict landing + batch output/v1_5 + sixth listening) follows the
verdict; S2/S3 only if S1 survives the ear.

## 2026-06-12 (11:00) V1.5 N6: seam contract at all seams (#0008 closed) - FIRST ZERO-ERROR BATCH

The contract exploits the architecture's own asymmetry: every
non-episode section is a deterministic stamp, so the driver renders
all stamps first, then episodes in time order, threading each episode
the previous music's closing vertical and the next stamp's opening
vertical (render-ahead). Episodes refuse seam-parallel pitch choices
at their boundaries: start side in the #0017 follower re-derivation
(StartSeam), end side at the free-tail target snap, the leader tail
knot over a fixed pedal (the Am_2026 8.1 class), and the last
follower knot (_seam_safe_final_pl, chord-tier escapes - octave
moves cannot escape an interval-class veto). The #0009 entry gate
now renders adjoining stamps ahead and judges candidates by the
faults they ADD (count-aware baseline subtraction) - the C_13 18.4
cadence->entry class the isolated gate could not see. D013's pair
predicate is now one function (is_parallel_perfect_pair) shared by
checker and vetoes (L017). All vetoes traced; unresolved seams left
to the checker (D015).

Batch output/n6_check: ZERO errors on all five seeds (was 7), three
end-side vetoes fired (traced), smoothness 0.32-0.53 unchanged,
seed-2026 recompose hash-equal. Suite 431 green; specs amended
(episode_renderer_v2, entry_planner); v1_5_plan item 5's wrong error
map corrected in place. Remaining toward N8 acceptance: criterion-5
listening; N7 (Phase S S1) next.

## 2026-06-12 (10:00) Finding #0022: cadenza_trillata carried parallel fifths by construction

N6's first step was verifying the live error map against the
artifacts, and the design notes' headline claim did not survive it:
the five recurring "X->cadence seam" errors (72/41 -> 74/43 and
57/38 -> 59/40 at penultimate-bar beats 2.5->3) are INSIDE the
trillata stamp, not at the seam. Template sixteenths 4-5 put soprano
degree 1 over bass 4 then 2 over 5 - fifth-class verticals, both
voices up, octave-invariant. No seam contract can fix data.

Fixed at source (#0022, implemented): the trillata bass drops its
walking fourth sixteenth and holds the dominant ([1,7,5,4,5,5,1] ->
[1,7,5,5,5,1], the historical static-dominant shape); the soprano's
degree-1 sixteenth becomes a stepwise passing fourth over the held 5.
Validator added: every template x metre x mode x suspension renders
parallel-free; falsifiability proven against the old bass. Suite 423
green. The two REAL seam errors (Am_2026 8.1 episode->cadence,
C_13 18.4 cadence->entry) remain N6 proper's targets.

## 2026-06-12 (09:15) V1.5 N5 + N6 scoping: tritone knots barred; seam-contract design banked

N5 committed: _decouple_locked_knots candidates may no longer form
the mode's tritone pair with the leader (the fifth listening's C_7
15-16 "weird intervals" class; fixture added; batch byte-stable —
the guard is preventive). Suite 420 green.

N6 scoped against the live error map (7 errors batch-wide, all
parallels): 5 are X->cadence seams with one recurring shape (the
pre-cadential section ends fifth-class and the deterministic stamp
opens a step higher on the same class); design notes — including
why staggering and octave shifts CANNOT work and where the veto
choice points are — are in v1_5_plan.md item 5. N6 implementation,
N7 (Phase S S1 gestures) and N8 (batch + audition) remain.

## 2026-06-12 (08:30) V1.5 N4 (OD-B): cadence budget lowered + the long-episode repairs it forced

CADENCE_BUDGET_BARS_PER 10 -> 14: 2 interior closes for the 30-33
bar range (was 3); lowest-tension arrivals demote to passing
modulations. The longer demoted spans exposed three latent defects,
all fixed at source:
- sequential drift was unbounded (|trans| * (n_reps-1)); a 9-rep
  episode dove a fifth below the instrument. EPISODE_DRIFT_CAP_
  DIATONIC = 4 caps the reps; remaining bars go to the directed
  free tail (target_pitch_level), which recenters on the last
  statement's frame.
- the free-tail path was dead code: its _compute_pl_range calls
  predated M3's instrument_range parameter (TypeError), and the
  tail follower hard-solve ABORTED on failure (D015) — both fixed
  (param threaded; soft leader-aware fallback added).
- a gap straddling a key change rendered one diatonic frame against
  the other key's slots (8 unwarranted_chromatic on Am_2026):
  split_gaps_at_journeys cuts every gap at interior journey
  arrivals, one frame/register/drift-budget per sub-episode — which
  is what a passing modulation is.
Batch: errors 7 (1/1/1/2/2, best yet), 3 closes per piece, registers
inside the tessitura band, smoothness up again (C seeds 0.47-0.54).
Fixtures in tests/episode_planner_form_test.py. Suite 419 green.

## 2026-06-12 (07:30) V1.5 N3: tessitura_low 41 (OD-C) — the bass floor

harpsichord.yaml left_hand gains tessitura_low: 41 (F2);
Instrument.planning_low(); consumers mirror M3: arc apexes computed
on the planning band, register_target + episode registers clamp at
the floor, and pl_anchored_octaves gains a keyboard-wide floor so
the breach sum compresses wide lines instead of letting them dive.
Voice-1 minima across the batch: 30/35/36/38/40 -> 38/38/41/38/41
with 0-4 notes below F2 per piece (visits, not camping). Errors
8 total (seed 42 improved to 1); fixtures in tessitura_test.py;
suite 414 green.

## 2026-06-12 (06:45) V1.5 N2 (#0021 implemented): CS prefix pls linked to their degrees

Root cause was in the CS CP-SAT model, not the exordium: the span
table skipped the degree<->pl linkage for prefix-internal
transitions (transformed CS kopfmotiv), leaving those pls free for
the objective to park on fake scalar shapes — mod-7-lucky on most
seeds, plainly inconsistent on the repro (degrees [1,4,7,5], pls
[0,-1,-2,-3]). Fixed with a dedicated bidirectional pl linkage to
the known degree pair, leap cap waived. Repro composes; 4/5 batch
seeds byte-identical to the approved v1_4; Am_2026 legitimately
changed (its CS prefix was silently corrupt; warnings 19 -> 5).
Phase S prerequisite cleared. Suite 411 green.

## 2026-06-12 (06:00) V1.5 N1 (#0020 implemented): deterministic CP-SAT budget, zero flips

v1_5 fully ratified (OD-A route c staged, OD-B lower budget, OD-C
tessitura_low 41, OD-D deterministic budget, OD-E all seams; Phase S
design in docs/Tier3_Design/subject_gestures.md). N1 executed:
max_deterministic_time replaces the wall-clock CP-SAT limit, 1:1
unit mapping, no backstop. All five seeds byte-identical to the
approved output/v1_4; two concurrent seed-13 composes under full
pytest CPU load both hash-equal (the wall-clock limit demonstrably
flipped that seed). Criterion 1 now holds across machine states.
Suite 411 green.

## 2026-06-12 (05:00) FIFTH LISTENING: v1_4 preferred on all five seeds

Operator A/B verdict (v1_3 vs v1_4): Am_99, Am_2026, C_13, C_42
better; C_7 slightly better. Criterion 5 passed relative to v1_3.
Recorded in workflow/bob_chaz_v1_batch.md; the v1.5 agenda stands
(subject quality headline + the interim notes).

## 2026-06-12 (04:30) V1.4 M8: weights landed (OD-2 = S40/L10), M5b figure draw + Rule of Three, batch output/v1_4

Operator rulings in chat: OD-2 audition verdict "all equally bland"
-> S=40/L=10 landed on the census tiebreak (subject_step_weight 40,
stepwise_bonus 40, leap_bonus 10 in sg_tunables.yaml — the ruling-3
calibration move); figuration fixes folded in; v1_5 skeleton next.

M5b (the Andante figuration lessons): figure selection now DRAWS
from the best tier weighted by the table's historical frequencies
via a stable gap hash (no RNG, A005) instead of argmax — "style is
the distribution of figures, not their legality" — and the Rule of
Three blocks a third consecutive statement of one figure
(repeatable attribute honoured; forced repeat only when the pool is
a blocked singleton). Per-voice history threads through the
renderer; spec section 12 amended.

Batch output/v1_4 (same five seeds): smooth up on every piece
(batch 0.40 -> 0.46), mean interval down on all five, 118 figure
selections across 15 distinct figures, 8 errors all in ONE class
(cadence-seam parallels, #0008 class 5), deterministic re-cut
hash-equal. Bob->Chaz close-out + the operator's interim notes
(cadence airtime, bass floor, C_7 15-16 tritone vertical, Am_2026
16-17 praise) recorded in workflow/bob_chaz_v1_batch.md. Suite 411
green. AWAITING FIFTH LISTENING.

## 2026-06-12 (03:15) LAB (inherited): OD-2 knobs reachable, widget knobs sorted; audition batches rendered

The lab session ended and handed the lab over. Changes:
- manifest.yaml: `subject_step_weight` curated (0-80 step 5 with the
  OD-2 guidance; auto-scan had guessed 0-10 from its 0 default);
  `stepwise_bonus` help now states it was disconnected before v1.4.
- lab_core.build_manifest sorts every widget's knobs alphabetically
  by label (curated and show-all sections each come out sorted).
- tests/lab_core_test.py: +2 checks (leap-diet knobs curated with
  audition ranges; label-sort invariant). 16 lab checks green.
  OPERATOR: restart server.cmd to pick all of this up.
- OD-2 audition batches rendered to output/od2_audition/
  {v8_reference,S40_L10,S40_L5,S60_L20}/ (5 .mid each) — listen
  there OR twiddle in the lab; same knobs either way.
- Filed #0021 (medium): S=60/L=20 + Klage seed 2026 crashes on an
  L025 degree/pl mismatch in the exordium path — pre-existing
  bookkeeping bug exposed by steppier subjects; blocks weight
  landings near S=60 in minor until diagnosed. The recommended
  S=40/L=10 renders all five seeds.

## 2026-06-12 (02:30) V1.4 M7: treatments.yaml wired (OD-6)

common/treatment_table.py loads data/treatments/treatments.yaml with
_default inheritance and defensive asserts; entry_renderer's
FRAGMENT_NOTES / FRAGMENT_FOLLOWER_DELAY literals now come from the
fragmentation entry, and episode_renderer's pedal realisation reads
pedal_type from pedal_dominant (a tonic pedal becomes a data change).
Same values -> byte-identical outputs (hash-verified on 3 seeds).
POC-era entries the pipeline never reaches stay data-complete.
index.md headline gap 2 closed. Suite 406 green.

## 2026-06-12 (02:00) V1.4 M5+M6: figuration vocabulary wired (Phase F, OD-1 both voices + route A)

The entire data/figuration directory has consumers for the first
time. src/episode/figure_select.py selects a diminution figure per
episode knot gap (exact-length fit; filters: minor_safe vs frame
mode, requires_leading_tone vs the grid slot's declared raises,
cadential_safe vs the solver's cadence zone; ranking: smooth figures
first, density matched to the rep's transform class — the tension
coupling — then bass duration match, table weight, name) and the
solver gains a figure-target track (figure_target_cost in
solver_config.yaml) that replaces the generic contour pull where a
figure is active; all counterpoint costs unchanged (route A: a
figure guides, counterpoint rules). The bass voice draws from
bass_diminutions.yaml first (M6); selected figure names traced
(D003). ~114 figure selections per 5-seed batch; errors stable at 6;
census moves are modest and bounded by grid freedom (most knot gaps
are short) — the subject-weight move (OD-2) remains the heavy
lever, as the sweep predicted. Arrival-anchored short figures were
tried and REJECTED (mid-gap return to the departure pitch
manufactures a leap). Spec amended (episode_solver.md section 12);
index.md figuration entries flipped to LIVE. Suite 401 green.

## 2026-06-12 (01:00) V1.4 M3: #0018 tessitura ceiling (OD-4 = C6)

harpsichord.yaml right_hand tessitura_high: 84; Instrument.
planning_high(); consumers: arc apexes + register_target clamp,
episode _compute_register, exordium ceiling now loaded from the
instrument file (L017) with superlinear excess pricing (the #0008
class 1 G6 escape now costs more than the collision it dodged),
and pl_anchored_octaves ranks a keyboard-wide tessitura cap above
all other anchor criteria. C_13 max 91 -> 84, C_7 max 89 -> 81,
batch errors 8 -> 6 (both exordium squeaks retired; residuals are
cadence-seam parallels). Hard range untouched. Fixtures in
tests/tessitura_test.py; suite 395 green. #0018 implemented.

## 2026-06-12 (00:15) V1.4 M2+M4: leap-diet machinery, R014 guard, sweep shortlist, dotted snap

M2 (two commits): wire-but-zeroed step machinery — subject objective
gains a stepwise term scaled by the affect's step_bias
(subject_step_weight, default 0), the CS's dead stepwise_bonus knob
is actually wired (value 25 never sounded; now 0 = identical output);
byte-identity verified by hash on 4/5 seeds, with seed 13 exposing
#0020 (CP-SAT wall-clock time limit makes borderline solves
load-dependent — same code, two hashes; filed high). #0001
implemented: relaxation_order.yaml (ex-LEGACY) is loaded and
asserted against laws.md R014 at sg_constants import, with rejection
fixtures. Per-voice stepwise census added to the scorer and the
compose dashboard (stepw0/stepw1). The OD-2 sweep (12 vectors x 5
seeds, tools/leap_sweep.py, SERENDA_SG_TUNABLES override) is in
workflow/leap_diet_sweep.md: baseline subjects 0.33 stepwise;
shortlist S=40/L=10 (recommended: every seed >= 0.50, mean 0.56),
S=40/L=5, S=60/L=20. CS census does NOT follow the step push — the
accompaniment's diet must come from Phase F figuration. AWAITING
the operator's lab audition; no weight moved.

M4 (#0019 implemented): the tresillo's real cause was
_subdivide_equal halving a DOTTED base (3/8 -> 3/16+3/16), not the
extender stretch the finding guessed (it is also fixed): equal n=2
of a dotted value now yields long-short (1/4+1/8), dotted shorts
carry a dotted_short_mask, and _extend_grid appends a filler rather
than stretch a marked snap. Seed 13 bar 8: 1/4+1/8+1/8. Suite 388
green.

## 2026-06-11 (23:00) V1.4 M1: #0017 contour-lock decoupling (the planing fix)

v1_4_plan ratified (all seven ODs ruled in chat; OD-2 weight values
still awaiting the lab audition) and M1 executed: the unison-knot
frame shift is replaced by `_decouple_locked_knots` — constant-offset
contour locks (not just unison) re-derive their knots from the
HarmonicGrid slot's root/third on the follower's own side of the
leader, octave classes excluded, tiered relaxation, strong-beat mask
thinning when the lock persists; shared by all three follower paths
via `_prepare_follower`. Seed 7 bars 14-16 planing gone (varied
intervals, contrary motion); batch errors unchanged (2/1/3/1/1);
suite 377 green; #0017 implemented. New fixture file
tests/episode_renderer_test.py includes the falsifying
constant-offset case the old code passed through.

## 2026-06-11 (21:45) V1.3 FORM VARIETY + SPELLING COORDINATION: items 1-11 executed, batch output/v1_3

v1_3_plan ratified across the session's rulings (OD-1 tier 1, OD-2
max(1,bars//10), OD-3 suppress, OD-4 planner+checker, D012 package
agree, D013 gate option B, #0016 must fix, minor DC resolve) and
executed in seven milestones:
- N1 D012 severity tiers (PieceFault.severity; criterion-2 gate =
  errors only) + R015 pedal exemption amending laws.md; compose_cli
  dashboard splits errors/warns.
- N2 spell_lines: coordinated chromatic spelling across all of a
  section's voices (raise yields to a sounding natural, aug2 cascade)
  in episodes/entries/cadences/exordium; entry-bar grid slots from
  the sounding lead line (#0014 implemented — the C_13 17-18 and Am
  bar-4 false relations are gone).
- N3 cross_relation + voice_crossing fault classes (warning tier,
  mutation fixtures, crossing_exempt for inverted-register entries);
  pl_anchored_octaves anchor clamp (+/-7 st of the voice register);
  gate prefers fewest warnings (#0015 implemented — Am_2026 voice 1
  max D6 -> D5, duet restored).
- N4 seed-aware form (bars from genre range, arrival jitter +/-2,
  journey route selection; tier-2 knobs wired frozen), cadence
  budget with passing-modulation demotion, minor DC row, and the
  organum break (unison-knot frame shift + soft leader-aware
  fallbacks; seed 42: 9 -> 2 errors).
- N5 fugue_2 plans and renders (#0016 implemented; fifth-answer pl
  normalisation; first fugues a 2 ever composed).
- N6 D013 pair gate relocated verbatim into generate() (ruling B;
  byte-identical pipeline verified by hash; driver helpers deleted).
- N7 batch output/v1_3 (same five seeds): plans DIFFER (bars
  32/32/33/30/31, distinct cadence geometry), zero cross_relation /
  voice_crossing / unwarranted_chromatic, 8 errors total (v1_2: 65
  undifferentiated), deterministic. Bob->Chaz addendum in
  workflow/bob_chaz_v1_batch.md. Suite: 370 passed.

AWAITING FOURTH LISTENING (criterion 5): output/v1_3/*.mid vs
output/v1_2. Residual error classes: #0008 class 1 (exordium range
squeak) and class 5 (cadence-seam parallels).

## 2026-06-11 (21:30) SÉRENDA LAB: subject audition tab + sg calibration migration

Operator-chosen design (1B/2B/3A) executed in two commits alongside
the running v1.3 session:

- **sg_tunables migration (commit 2fb2198):** the subject generator's
  guesswork calibration (objective weights, kopfmotiv selection and
  character thresholds, span limits, suspension weights, scorer weight
  vectors) moved from Python literals to `data/rules/sg_tunables.yaml`
  with identical values. Acceptance gate: seeds 42/7 byte-identical
  .note at HEAD before/after; 141 sg+scorer tests green. The driver's
  `max_line_span_diatonic` deliberately NOT migrated — v1.3 item 11
  relocates the D013 gate; migrate after.
- **Subjects tab (this commit):** `subject_runner.py` generates raw
  per-seed candidates in a shadow with scorer breakdown, driver pair-
  gate verdict, and statement-alignment playback; candidates can be
  saved to `tools/lab/subjects/*.subject.yaml` with full provenance
  (brief + seed + knob overrides + hashed pair payload). "verify"
  replays generation and hash-compares (loud drift warning); "compose
  piece" replays the inputs through the normal pipeline (gate-clean
  candidates are exactly the pair attempt 0 of a compose selects).
  Lab knob group "subject generator" exposes the migrated YAML.
- Shadow builds are now per-run unique dirs with age-gated sweeping
  (a shared dir raced concurrent lab server processes and the live
  tree's own activity).
- Verified end-to-end in the browser: generate -> save -> verify
  (match) -> compose-from-subject; full pytest 365 green; 14 lab
  checks. NOTE for lab users: restart `server.cmd` to pick this up.

## 2026-06-11 (18:30) SÉRENDA LAB: browser knob UI over the pipeline (tools/lab)

Operator-requested knob-twiddling UI, built alongside (and isolated
from) the v1.2 work, committed after v1.2 closed:

- `tools/lab/serve.py` (stdlib HTTP, port 8765; operator launcher
  `server.cmd`), `lab_core.py`, `shadow_runner.py`, `manifest.yaml`,
  `static/index.html`; tests in `tests/lab_core_test.py` (10 checks).
- Composes run in a shadow copy of src/+tools/+data/ under the
  gitignored `output/lab/_shadow/`; knob overrides
  (`<file>::<dotted.path>`) are patched into the shadow YAMLs only —
  the live tree is never written and the v8 freeze is untouched.
- Manifest-curated knobs (solver, CS weights, affect, rhythm-transform
  weights, draggable tension curves) + auto-scan of remaining numeric
  leaves ("show all"); v1.2's new `suspension_zone_onset` /
  `suspension_chain_reward` appeared via the scan with no lab change.
- Runs persist to `output/lab/run-NNNN/` (run.json: brief + overrides
  + scores + faults); UI: piano roll, GM keyboard soundfont playback
  (harpsichord default) with offline synth fallback, A/B pinned-run
  toggle, knob diff, presets.
- Pipeline note: `rewards.yaml`, `soft_constraints.yaml`,
  `hard_constraints.yaml`, `treatments.yaml` are POC legacy (not read
  by src/) and are deliberately absent from the manifest.
- Filed #0016 (high): fugue_2 genre asserts in formal planning for
  every brief/seed (two failure modes, table in the finding) —
  pre-existing, verified unchanged by v1.2.

Next (operator-approved design, not yet built): subject-generator
knobs via shadow-patched sg_constants, subject audition tab with seed
strips, save/picker for subjects (subject_yaml round-trip exists);
post-v1.2 src/ items: migrate sg constants to YAML, `subject_file`
brief field for true subject injection.

## 2026-06-11 (16:00) V1.2 FUNCTIONAL HARMONY + RHETORIC: Phase H/R executed, batch 3 C major + 2 A minor

v1_2_plan ratified in chat (OD-1 = B2 function-warranted
chromaticism, OD-2 = harpsichord program, batch = 3 C + 2 Am) and
executed across seven milestone commits:
1. M1 ratification record + GM harpsichord program in _write_mid.
2. M2 HarmonicGrid planner stage (per-bar T/PD/D slots, half-bar
   PD|D cadence approach acceleration, dominant-prep overrides with
   V/V at the final close; data/harmony/functions.yaml; L2h trace;
   spec docs/Tier4_Specs/harmonic_grid.md).
3. M3 grid consumption: episode solver chord context from slots
   (replaces per-repetition transposed numerals); chromatic spelling
   (spell_line) at Note construction in episodes/entries/cadences/
   exordium. THREE minor-mode defects found by the first Am compose,
   fixed in-commit: #0010 fragmentation CS rep overlap, #0011
   inversion register crash, #0012 minor journeys spelling tonic
   areas in the parallel MAJOR.
4. M4 grid-aware checker (unwarranted_chromatic + mutation fixtures)
   and the L007/L010 amendment in laws.md; the new check immediately
   caught #0013: every v1/v1_1 batch rendered its Am-area episodes
   in A MAJOR (global mode used with local key roots) — fixed; plus
   a spell_line pass-2 false positive in major keys.
5. M5 dominant preparation realised: peroration entry shifted 2 bars
   early (episode gap -> prep zone), bass dominant pedal under the
   moving upper voice (role swap when the bass led), free-tail knots
   snapped to the grid chord (root in the bass) at phrase joints.
6. M6 Phase R: HC1 suspension license zone-gated pre-cadentially
   (kills mid-phrase syncopation) + 7-6 chain reward; CS suspension
   weights off zero (chain 60 / individual 40 — designed #0003
   calibration, CS lines change, subject stays frozen v8); entrance
   anacrusis as placement data (genre anacrusis: 1/8; subject lines
   delay+shorten their first note; half-breath on short openings).
   NOTE: item 6 was realised at the PLACEMENT layer, not inside
   km_rhythm_templates.yaml — the architecture pins statements to
   bar starts, so the upbeat is placement; flagged for operator
   review.
7. M7 batch output/v1_2: invention_C_{42,7,13} (Freude) +
   invention_Am_{99,2026} (Klage). Deterministic (re-run hash-equal
   .note and .mid). Faults 65 total (C 52 / Am 13), zero
   unwarranted_chromatic; pedal-fourth (cadential 6-4) flags left
   for the D012/criterion-2 discussion. Bob->Chaz addendum in
   workflow/bob_chaz_v1_batch.md. Suite: 354 passed.

AWAITING THIRD LISTENING (criterion 5): output/v1_2/*.mid — first
batch with harpsichord program, minor keys, leading tones, prepared
closes, and entrance breaths.

## 2026-06-11 V1.1-TENSION-PASS: suspension engine, treatments, tension consumers, DC (items 1-4)

Operator calibration verdict on v1: correct but boring — missing
surprise and tension. v1_1_plan.md ratified (items 1-4 now, item 5 =
HarmonicGrid reminder for the next phase). Executed:
1. Suspension engine: the episode solver's HC1 license (repeat
   admitted only into a strong-beat dissonance, next move forced down
   a step; the long-dead suspension_reward in solver_config.yaml is
   now reachable) + episode_renderer._tie_suspensions notates the
   licensed pairs as ties; CS solver suspension terms implemented
   wire-but-zeroed (#0003 implemented; data/rules/cs_weights.yaml,
   model untouched at zero weights, sg suite byte-identical-green).
2. Entry treatments re-enabled behind the realisation gate (#0009
   implemented): table proposes, _build_entry admits only fault-free
   renders, statement fallback logged. v1.1 batch shows stretto
   entries at bars 22/27 and inversions at 13/17 across the batch.
3. Tension consumers: select_transform tension preference
   (dense/calm thresholds), fragmentation acceleration at tension >=
   0.6, PAC template selection by tension (cadenza_doppia
   intermediate, cadenza_trillata final; CadenceSpec.template carries
   the choice; latent missing-metre bug in the episode planner's
   reduction loop fixed in passing).
4. cadence_type_for DC row: major-key arrival at tension >= 0.75
   resolves deceptively — fires at bar 26 in all five batch pieces.
Batch: output/v1_1 (same five seeds; v1 batch left in output/v1 for
A/B listening). Faults 44 -> 65 (anticipated in the plan's fault-risk
note; concentrated at the new devices' seams — #0008 backlog).
Specs updated in-commit (cadence_planner, entry_planner,
episode_solver, rhythm_transform). Bob->Chaz addendum in
workflow/bob_chaz_v1_batch.md. Suite: 317 passed. AWAITING SECOND
LISTENING: output/v1_1/invention_C_{42,7,13,99,2026}.mid vs output/v1.

## 2026-06-10 V1-BATCH: scorer, 5-seed batch, Bob->Chaz — AWAITING OPERATOR EARS (v1 item 6)

src/scorer/evaluation_scorer.py (ruling 7 dashboard: hard-fault count,
Huron smoothness + mean interval, harmonic quality weighted by metric
position, Krumhansl key correlation; spec
docs/Tier4_Specs/evaluation_scorer.md) wired into the driver's trace
(Scores: block) and compose_cli's batch_summary.txt. Cadence octave
coupling added (bass first, soprano anchored above it, register floor
opened when the target sits below — the fully uncoupled version left
every mid-piece cadence 31-33 semitones wide; the residual
suspension-tail cluster is #0008 class 5).

Batch composed: seeds 42/7/13/99/2026 -> output/v1/*.note/.mid/.trace
+ batch_summary.txt. All 34 bars, deterministic; 6-12 hard faults per
piece (44 total, taxonomy in #0008; the span gate fired once — seed
99 retried deterministically to its second derived seed).
Bob -> Chaz checkpoint: workflow/bob_chaz_v1_batch.md (Bob:
seed 7 best tune; texture decoupling, strong-beat passing dissonance,
seam cliffs/octave-doubling as ear priorities. Chaz: each observation
mapped to module/function with fix paths).

v1 acceptance status: criterion 1 (deterministic) MET; criterion 2
(zero hard faults) NOT met — 44 residual, all taxonomised, default
in todo.md is to listen with the dashboard visible; criterion 3
(D003 trace) MET — plan, key journey, per-section dispatch, per-entry
decisions, fault list, scores all in the .trace; criterion 4
(Bob -> Chaz for the batch) MET. Criterion 5 is the operator gate:
listen to output/v1/invention_C_{42,7,13,99,2026}.mid.

## 2026-06-10 DRIVER: end-to-end assembly, first complete pieces (v1 item 5)

src/driver.py compose(brief_dict) -> .note/.mid/.trace: resolve brief
-> driver-side pair selection -> FormalPlan -> exordium (exposition) +
entry renderer (development/peroration) + episode renderer + cadence
renderer -> piece checker -> writers. tools/compose_cli.py runs it
from briefs/*.yaml (briefs/v1_freude_c.yaml is the ruling-2 brief).
New src/entry/entry_renderer.py (statement/inversion/stretto/
fragmentation, R016 asserted). First full run: 34 bars, 303 notes,
deterministic.

Hard-fault count drove the assembly debugging from 95 to 12:
- episode_planner._assign_octaves used midi = pc + 12*oct while every
  other module uses pc + 12*(oct+1): episodes rendered an octave above
  plan; fixed to the canonical convention (masked before by wide demo
  registers).
- episode_renderer._compute_pl_range re-anchors deterministically when
  transposition wraps the opening degree out of the register, clamped
  to the instrument (was an assert crash / silent out-of-range).
- exordium answer events rebuilt pls from degrees via shortest-path
  reconstruction, flipping every wide leap: octave answers drifted two
  octaves down. _answer_pitch_levels now derives them from the
  subject's pls + tonal-mutation deltas.
- Driver pair gate (operator decision logged in todo.md): the frozen
  generator's parallel sampling is strong-beat-only, so the driver
  walks the full D013/R015 statement alignment per journey mode and
  advances a deterministic seed sequence until clean; plus a 13-step
  line-span cap (seed 42's first subject spanned ~2 octaves — no
  anchoring keeps that coupled).
- Entry octaves are PL-anchored: one anchor octave per voice + the
  pair's own pitch levels (per-note greedy assignment re-invented the
  contour and manufactured parallels). CS anchors below the lead's
  opening pitch; _build_entry searches anchor candidates and keeps the
  first whose rendered notes pass the checker (D010).
- Registers: lower-voice apex percentile 0.6 -> 0.8, episode register
  centres pulled toward the texture middle + S11-style coupling,
  spacing ceiling recalibrated 24 -> 30 (2.5 octaves), hard range =
  instrument span not per-hand actuator span (S001).
- Entry treatments restricted to statement for v1 (finding #0009).

Residual 12 hard faults are taxonomised in finding #0008 (episode
solver internals, exordium CS placement, seam parallels) — criterion 2
not yet met; default chosen (todo.md) is to run the listening batch
with the fault dashboard visible. Suite: 310 passed.

## 2026-06-10 FORMAL-PLANNER: arc/key/cadence/entry planners + tracer (v1 item 4)

New src/planner/{key_planner,arc_planner,cadence_planner,entry_planner,
formal_planner}.py and src/tracer.py. formal_planner.plan(brief, pair,
scoring, tension_curve) -> coverage-validated FormalPlan via
key allocation -> arc -> cadences -> entries -> episodes (as-built
episode_planner consumed unchanged). Decisions baked in and reflected
in the Tier4 specs in the same commit:
- Tension curves are the named templates of tension_curves.yaml
  (ruling 4); climax = bar of max sampled tension; the draft's
  hardcoded 3-segment curve and tension_modifier are superseded.
- Key journey KEYS come from brief.subject_key_path (single source of
  truth, L017); key_planner only allocates bars (35% / equal middles /
  return at 80%) and merges the octave-answer tonic repeat.
- Final PAC resolves at total_bars (draft's total_bars - 1 leaves the
  last bar uncovered, contradicting formal_plan.als NoGaps).
- Entry planning runs over the as-built GeneratedSubjectPair; stretto
  viability = stretto_offset present (generator gates imply quality).
- Registers are soft targets (L003): fit_register widens
  progressively then octave-shifts then falls back to the instrument
  range; the draft's single widen-by-3 failed routinely at the climax
  where arc registers are ~7 semitones wide.
- Invention default 34 bars (ruling 2's ~30-40), minimum 12.
- validate_plan_invariants mirrors formal_plan.als at runtime: gaps,
  overlaps, stretto-iff-delay, cadence spans, last-cadence-PAC, voice
  coverage; FormalPlan.coverage_validated set only after it passes.
- tracer.py per tracer.md (L1/L2/L3/L4 + trace_decision + a Scores
  block for the ruling-7 dashboard), singleton, off by default.
24 new tests incl. a full plan() assembly over a hand-built pair.
Suite: 304 passed.

## 2026-06-10 CADENCE-RENDERER: template stamps for PAC/IAC/DC/HC (v1 item 3)

New src/cadence/cadence_renderer.py: render_cadence(spec, metre,
templates_path) -> Notes from data/cadences/templates.yaml. PAC/IAC/DC
stamp cadenza_composta (IAC: soprano final -> mediant; DC: bass final
-> submediant in the dominant's octave), HC stamps half_cadence.
Octaves L025-explicit from CadenceSpec.octaves; R016 asserted on every
note; minor raises 7 only when resolving to 1 (L007/L010 cadential
context). Suspension insertion splits the soprano note over the last
dominant bass note into preparation (+1 diatonic step — which in every
shipped template equals the previous note, i.e. a tied preparation)
and resolution halves; the 4-3/7-6/9-8 TYPE is trace metadata until
the HarmonicGrid lands (documented in the spec). Both old cadence
specs pointed at formal_section_generators.md which was never written;
cadence_renderer.md rewritten as the live contract and
cadence_planner.md's dangling deferral corrected — all cadences incl.
the final PAC are renderer stamps in v1. 13 tests incl. exact-MIDI
expectations and two piece-checker integration checks (PAC stamp and
suspended PAC are hard-fault-free). Suite: 280 passed.

## 2026-06-10 PIECE-CHECKER: piece-level hard-fault gate + mutation fixtures (v1 item 2)

New src/checker/piece_checker.py (spec: docs/Tier4_Specs/piece_checker.md):
check_piece(notes, metre, sections, voice_ranges, max_spacing) -> list
of PieceFault over the four hard-fault classes of acceptance criterion
2 — parallel perfects at common offsets (D013, sounding pitches at
adjacent common offsets, both voices moved, same direction),
unprepared strong-beat dissonance (R015, accented-passing or
downward-step suspension are the only justifications; the fourth is
dissonant in two-voice texture per the generators' standard),
range/spacing, and section boundaries (R016 truncate/drop contract).
Reports all faults, never aborts (D015), changes nothing (D008).
Constants in common/constants.py. 15 mutation fixtures in
tests/piece_checker_test.py prove it rejects (incl. the D013
sustain-masked parallel that attack-only checking misses) and accepts
(suspension, accented passing tone, oblique into a fifth, tiled
sections). tools/check_piece_cli.py runs it over .note CSVs;
smoke run: exordium invention_C_31753260.note is CLEAN, the two old
episode demos surface 20/14 real faults (parallel octaves, P4 strong
beats, >24st spacing) — useful dashboard, those files predate the
current solver and are not gate targets. Suite: 267 passed.

## 2026-06-10 TEST-RECONCILIATION: suite green again (#0006, #0007 implemented)

Full pytest suite was red at baseline (70 failed, 12 errors; untouched
since the source reorg). Reconciled every failure to the as-built code
— 252 passed, 3 skipped, 1 xfailed, zero failures. Production changes
limited to the M006 rename subject_generator/constants.py ->
sg_constants.py (imports only, byte-identical generator behaviour) and
the one-token #0007 fix (brief_resolver read "../exordium", silently
discarding exordium overrides; regression-tested now). All other
changes test-side; full disposition log in finding #0006's Resolution.
Notable contract clarifications now encoded in tests: kopfmotiv
span/direction/closing are soft scoring components, not hard gates;
search_kopfmotiv returns a seed-shuffled per-rhythm-best pool;
episode HC1 blocks any immediate repeat; episode knots widen the pl
range (skeleton authoritative); CS2 is best-effort until 3-voice fugue
lands (post-v1.1); the dead suspension machinery is pinned by an xfail
to parked finding #0003. pytest.ini gained `pythonpath = src`; tests
import bare module paths, fixing the dual-module isinstance breakage.
Hidden never-collected test_*.py files triaged (one deleted as a stale
duplicate, two converted to collected form). This restores the
CLAUDE.md "full suite before any commit" gate for v1 items 2-6.

## 2026-06-10 SUBJECT-PLAN-TAIL: documentation tail executed; plan archived

subject_plan.md's code was implemented earlier but its documentation
tail never ran (v1 build step 0). Executed it against the AS-BUILT
code, which differs from the plan in two places: km rhythms come from
curated templates (km_rhythm_templates.yaml keyed by
rhythmic_archetype), not enumeration; FORT_MIN_NOTES is 3, not 2.
- grammar.md: kopfmotiv_length/stretto_offset removed from
  ResolvedBrief; genre block aligned to as-built
  (development_journey_*, answer_interval, exordium).
- subject_architecture.md: genre table + examples + §9 chain + §15
  rewritten for per-candidate stretto_offset = sum(km.durations) and
  derived zone note counts.
- brief_resolver.md: field list, step 7, stale test removed.
- domain.md: ResolvedBrief block replaced with as-built (also gains
  answer_interval/exordium/notes_per_bar/contour, drops
  rhythm_density); IntervalVocabulary gains
  min_characteristic_leap_semitones.
- subject_generator.md: Phase 1/3 descriptions, new
  enumerate_km_rhythm_patterns section, enumerate_rhythm_patterns
  signature, KopfmotivCandidate fields, pipeline pseudocode rewritten
  to the as-built lazy continuation flow.
- subject_checker.md: verified accurate as-is (local derivation
  matches code); untouched.
- src/subject_generator/rules.md: FORT_MIN_NOTES 2 -> 3 (drift).
- Deleted src/subject_generator/grammar_patch.txt (already applied to
  grammar.md verbatim).
- subject_plan.md -> workflow/archive/.

NOTE: full pytest suite is RED at baseline (70 failed, 12 errors,
pre-existing; tests untouched since the source reorg). This commit is
docs-only and cannot affect it. Filed as finding #0006; reconciliation
pass scheduled before v1 order-of-work item 2 so the commit gate is
meaningful again. Also spotted brief_resolver.py:234 reading
merged.get("../exordium", ...) — impossible key, brief exordium
overrides silently ignored — filed as finding #0007.

## 2026-06-10 V1-PLAN: Seven operator rulings ratified; v1_plan.md created

Stepped through the end-to-end decisions for the first complete piece
(rulings recorded in v1_plan.md): (1) episode canon = skeleton
sequencing + native solver (committed separately, daa99db); (2) v1 =
2-voice C-major Freude invention, 30-40 bars, arch curve, fixed seed;
(3) subject generator frozen at v8, dead knobs filed as findings
#0003-#0005, future wiring is wire-but-zeroed via YAML; (4) tension
curve from brief field with affect defaults — default_tension_curve
added to all 8 affect YAMLs; (5) v1 harmony diatonic, HarmonicGrid
post-v1; (6) acceptance criteria incl. falsifiable piece-level checker
(obligation migrated from #0002, now superseded); (7) sounds_nice
tier-1-4 scorer as dashboard, not gate. Fixed dangling
archetypes.yaml/arc.py references in tension_curves.yaml header.
Verified Tier4 spec filenames are .md (no M006 hazard).

## 2026-06-10 NAME: Rename project to Sérenda

Renamed bravi -> serenda (folder, all file contents, memory notes).
"bravi" was a placeholder after the brava -> bravi de-clash; Sérenda is
the permanent name: Latin gerundive of serere (to interlace, root of
"series") — "the things to be interwoven" — with accidental echoes of
serenade and serene. Historical references to the earlier names in this
log and in git history are intentionally preserved.

## 2026-06-10 WORKFLOW: Retire conductor/player; adopt findings tracking

Renamed project brava -> bravi (separate commit, d31df0d) to avoid the
clash with the Brava compiler. Archived the two-Claude session-handoff
machinery (conductor.md, player.md, result.md, _readme.md) to
workflow/archive/. Ported the Brava compiler's git-native findings
system: workflow/findings/ (NNNN-slug.md with front-matter),
workflow/tools/ (findings_lib.py, todo.py, validate.py), root todo.cmd.
The pre-commit hook running validate.py is NOT installed (permission
denied in-session); the operator installs it manually. Rule ids in finding
front-matter resolve against the law ids in docs/Tier1_Normative/laws.md.
Seeded findings #0001 (R014 relaxation order hard-coded as weights) and
#0002 (cell validator never rejects; needs mutation tests). Rewrote
CLAUDE.md bootstrap; bob.md/chaz.md retained as the evaluation
checkpoint; updated memory.md and workflow/README.md.

## 2026-03-27 EP-SOLVER: Implement episode_solver.py

Implemented the diatonic second-order beam-search solver for episode voice
generation per `docs/Tier4_Specs/episode_solver.md`. Creates `src/episode/`
package with solver, YAML config, and 30 tests. All cost sub-functions,
hard constraints, graceful fallback, and performance target (<100ms) verified.

## 2026-03-24 NPB-1: Replace rhythm_density with notes_per_bar

Replaced the old single-base-note `rhythm_density` system with affect-level
`notes_per_bar: [min, max]` ranges driving zone-specific duration partition
enumeration.

**Code changes:**
- `data/rhetoric/affects/*.yaml` (all 8): replaced `rhythm_density` with `notes_per_bar`
- `src/subject_generator/rhythm_enum.py`: full rewrite — partition-based enumeration
  with `_derive_zone_note_counts`, `_partition_zone`, zone-specific orderings
  (kopfmotiv long-opening, fortspinnung permutation-capped, kadenz ascending)
- `src/subject_generator/continuation.py`: passes `notes_per_bar` from brief
  to `enumerate_rhythm_patterns` for fort and kad zones
- `src/subject_generator/generate.py`: wired to partition-based km enumeration
- `src/subject_generator/constants.py`: zone note-count constants
- `src/domain.py`, `src/brief_resolver.py`: `notes_per_bar` field on ResolvedBrief

**Also completed (deferred fixes):**
- Deleted diagnostic files: `diag_cs.py`, `diag_rhythm.py`, `diag_rank.py`,
  `diag_variety.py`, `diag_seeds.py`
- Removed diagnostic prints from generate.py
- Deleted old monolithic `data/rhetoric/affects.yaml`

## 2026-03-24 EX-1: Exordium Recipe System

Refactored exordium opening technique from hardcoded logic to data-driven YAML recipes.

**Code changes:**
- `src/domain.py`: Added `stretto_offset` to GeneratedSubjectPair, three new dataclasses (ExordiumEventSpec, ExordiumRecipe, ExordiumEvent), `exordium` field on ResolvedBrief
- `src/exordium_recipe.py`: New module with load_recipe, resolve_onset, resolve_material, resolve_recipe
- `src/brief_resolver.py`: Exordium recipe validation, pass exordium to ResolvedBrief
- `src/subject_generator/generate.py`: Populate stretto_offset from candidate
- `tools/exordium_writer.py`: Recipe-driven interpreter replacing hardcoded _build_exordium_events
- `data/exordia/`: Three recipe YAML files (standard_exposition, stretto_exposition, inverted_answer)
- `data/genres/`: Added exordium field to invention and fugue_2
- `tests/exordium_recipe_test.py`: 14 check functions

**Bob:** Byte-identical output for seed 42 key C (both genres). No musical change for standard expositions. Stretto and inverted-answer recipes available via YAML only.

**Chaz:** No material-specific branching in interpreter. Recipe event order preserved via stable onset sort. Octave assignment: tessitura check for first voice only, default octave for subsequent voices, collision-avoidance filtered to temporally overlapping events.
