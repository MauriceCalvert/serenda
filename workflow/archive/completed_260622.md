# Completed

## 2026-06-22 (23:26) — #0073 figuration rhythm: one computed engine, both voices

Retired the figuration rhythm TABLES (FIGURATION_FIGURE_RHYTHMS + the
blocky bass-rhythm constants + the cross-span cursor + the rejected
_walking_bass/_voice_bass_rhythm) and replaced them with one computed
budget realised through the subject generator's partition engine
(rhythm_enum) â€” A002/A007/D005. Operator decision: one engine, both
voices.

New figuration/rhythm_budget.py: soprano note count rises with the arc
(the lead holds a figure per section, denser into the cadence); the bass
takes the INVERSE band plus the bar's circle-of-fifths harmonic tension
and is chosen as the soprano's rhythmic COMPLEMENT
(score_rhythmic_complementarity, deterministic argmax â€” A005). The bass
pitch is a non-stalling walk over the engine's onsets (never re-strikes a
pitch). New figuration/figuration_checker.py rejects a uniform bass bar
or an unvaried multi-bar stretch (falsifiable, reject fixtures shipped);
wired as a post-render guard on the arpeggio family.

Result (seed 42): bass count 3-10 (sustains to semiquaver runs), 8
distinct bar rhythms over 26 bars, durations 1/16..1/2 incl. dotted,
bursts denser than the soprano where it thins, no uniform bar / no
unvaried stretch. 0 hard faults on seeds 42/3331; renders byte-
deterministic. 4 residual warnings are mid-phrase unprepared P4/tritone
(D012 downgrade), not hard faults. Closes on the operator's ear.

Bob (perceptual): the bass now has a rhythmic profile, not a crotchet
drone â€” it breathes on stable bars (held halves), runs semiquavers under
harmonic tension, and turns over faster than the soprano where the figure
thins. Soloed it traces a stepwise tune. Caveat for the ear: the soprano
figure repeats within a section (by design, the held lead) and a few
mid-phrase fourths are unprepared.

Chaz (architectural): the rhythm vocabulary is no longer data masquerading
as a table â€” both voices flow from one partition engine shared with the
subject generator, so the D005/A002 violation is closed at the root, not
patched. Variation is emergent (arc + harmonic tension + complement), not
enumerated. The one seam to watch: the bass's per-bar variation leans on
the harmonic-tension signal sweeping the descending-fifths progression; a
genre whose harmony sits still would lean harder on the soprano complement
and could re-approach a stretch â€” the guard would catch it.

NOTE: runtests.cmd still needs running (full suite). Pre-existing,
unrelated: rtsf/chromatic/panel_render.py builds FigurationSpec without
'progression' (fails on base commit too) â€” out of scope for #0073.

## 2026-06-22 (22:33) — Prelude bass: redesign attempt rejected; #0073 filed (compute, don't predefine)

Removed the rejected blocky bass acceleration (FIGURATION_BASS_RHYTHMS
semibreve->minim->crotchet by section, and FIGURATION_WALKING_BASS_SECTION).
The bass now walks every bar (the accepted S3c pitch logic) and its rhythm was
voiced from harmonic function + contour: run (passing quavers) on dominant /
pre-dominant bars, breathe (crotchets, merged sustains) on tonic bars. Clean
(0/0 both seeds), 23 figuration + 61 related tests green, validate OK.

Operator REJECTED it by ear: "the bass rhythm is static, bars of nothing but
crotchets... solo, it's just noodling. the bass must interact, a tune with
rhythm, occasionally faster than the soprano." The two temperaments tried
(drive on D vs D+PD) sounded identical. Root cause: deriving rhythm by
subdividing a stepwise scale-walk only fires on third-leaps, so bars default to
uniform crotchets.

Operator also flagged the deeper error (D005): the soprano FIGURATION_FIGURE_
RHYTHMS is a hard-coded table of bar patterns, and giving the bass the same
("add another 2 just in case") predefines variants instead of computing them.

Filed #0073 (high): the bass rhythm must be COMPUTED (from the soprano's rhythm
as its complement, the harmonic rhythm, contour/budget, the arc), not a table;
continuously varied, occasionally faster than the soprano, interacting, no
trading (#0072 stays deferred; operator chose soprano-stays-lead). The current
working-tree bass is committed as a waypoint; #0073 owns the real fix.

runtests.cmd (full suite) NOT run -- flagged.

## 2026-06-22 (22:12) — Operator ruling: A005 bounds the engraved music, not humanisation

Recorded the 2026-06-22 operator ruling and fixed the doc/comment drift it
exposes. A005 (RNG in planner, determinism in executor) governs everything
up to and including the engraved music â€” composition, the .note file, the
score must stay byte-reproducible. Performance is OOS; humanisation is the
one sanctioned exception, and because it sits past the engraving boundary
A005 does not reach it. Humanisation may therefore use a true render-time
RNG: a second render of the same piece differs, as a human performance
would (default fresh seed per render, log the seed so a take can be replayed,
pinning opt-in).

This supersedes the prior "planner-seeded replay is the only A005-legal
path" framing. The dropped Â§2.5 stochastic-drift and Â§3.5 touch-variation
models are now PERMITTED, not forbidden â€” still unbuilt and still gated on
C2 (add only if the deterministic layer reads as mechanically regular
against the Bach samples), but the legality blocker is removed.

No behaviour change. Touched: v1_6_plan.md (C3 rewritten + ruling), CLAUDE.md
(scoped the realisation-determinism rule), workflow/todo.md, humanisation.md
(status block + Â§5.1 profile comments), and the now-stale rationale in
src/humanisation/{__init__,timing,dynamics,engine,profile}.py.

## 2026-06-22 (21:45) — Repo-wide LF normalisation (B)

Followed the targeted EOL fix (A) with the full normalisation. `.gitattributes`
now declares `* text=auto` (all text -> LF in the blob) with explicit `binary`
rules for .mid/.png and the other non-text types so normalisation never touches
them. `git add --renormalize .` converted the 185 CRLF blobs + 4 mixed-ending
files (.gitignore, a test, two findings) to LF; the 593 already-LF files are
untouched. Verified across a sample of .py/.yaml/.md/.gitignore that every
staged change is EOL-only (HEAD-blob == staged-blob modulo CR) -- no content
edits. Binaries confirmed absent from the staged set.

runtests.cmd NOT run -- normalisation is line-ending-only and Python/YAML are
LF-native, but the breadth (50 .py restaged) warrants a suite run before the
next feature commit. Flagged.

## 2026-06-22 (21:43) — Line-ending fix: log.cmd writer + targeted .gitattributes

The activity-log head-edit kept fouling on CRLF/LF mismatch. Root cause: the
repo had no line-ending policy (core.autocrlf=false, no .gitattributes), so a
whole-file rewrite in Windows text mode silently flipped completed.md LF->CRLF
and the next exact-match prepend failed. Measured the repo: 76% LF blobs
(majority LF in every text type, incl. .cmd), so LF is the de-facto convention;
CRLF-everywhere would churn ~600 files and fight the LF-emitting tooling.

Fix (A), two layers:
- `.gitattributes` pins ONLY the files we prepend/edit -- workflow/completed.md
  and workflow/findings/*.md -- to `text eol=lf`. Both already LF in blob, so
  zero churn; the 27 intentionally-CRLF docs are left alone.
- `workflow/tools/log.py` + `log.cmd`: a newline-preserving prepend writer
  (mirrors todo.cmd). Reads bytes, detects the file's EOL, inserts the entry
  under the `# Completed` anchor, copies the tail verbatim -- nothing below the
  new entry is ever rewritten. Body on stdin (no shell-quoting); stamp auto.
- log_test.py: falsifiable checks (preserves LF, preserves CRLF, byte-verbatim
  tail, reflows a pasted LF body to the file EOL, rejects a non-anchor head).
- CLAUDE.md updated to make `log.cmd` the canonical path (this entry was
  written with it).

A repo-wide LF normalisation (B) follows as its own commit.

## 2026-06-22 (23:30) — Prelude S3c: the bass becomes a walking line

Operator: "just speeding up the bass is naive, it's just repeated notes over
the bar. After the minim bass run the bass should break into a real tune of
its own — one that if I listen to the bass solo, it would be meaningful. I
think this is walking bass?" Yes.

Built the walking bass (`_walking_bass`): from the crotchet section onward
(`FIGURATION_WALKING_BASS_SECTION`), the bass stops repeating one pitch and
becomes an independent line — one note per beat, departing the bar's anchor
and approaching the NEXT bar's anchor by step (lookahead to the next anchor).
**Strong beats take a chord tone** (consonant with the chord-tone figure, no
R015 strong-beat dissonance); **weak beats take a passing step** between them;
the final beat is the step approach, chosen so the figure-close-over-bass
vertical stays imperfect (the bar-line seam invariant). This is genuine
2-voice counterpoint, so every beat is generated **parallel-clean at source**
(`_walk_parallel` refuses any beat that would make a parallel perfect with the
figure — prevention, never a repair pass, per D008/D010), and kept inside the
no-crossing / spacing window below the figure.

The bass progression now caps at crotchets (semibreve → minim → crotchet
WALK): a quaver walk outran the available scale steps and stalled into the
repeated notes the operator rejected, so the walk lives at crotchet pace where
it stays melodic.

Pipeline (42, 3331): **0 errors / 0 warnings**. The bass walks real lines
(seed 42 bars 14-19: G F#-G-F#-E E-C-C-B C-D-E F#-G-A). harm_q 0.76 (the
walking texture's passing tones, not a fault). figuration + periodic green
(29). Residual: a bar too constrained for a clean step still repeats a note
(rare). Ear verdict PENDING. Remaining: the climax (dominant pedal + closing
cadenza) and S4 (applied dominants + ornaments).

## 2026-06-22 (22:45) — Prelude S3b: the bass gathers pace

Operator: "both bass lines are boring, no rhythm… the bass needs to gather
pace. Starting with semibreves, move on with minims, then crotchets and so
on so that the piece enrichens." Also: 3331 sounded like it repeated its
rhythm after the first cadence (the patterns don't repeat — flowing→running
— but both are busy semiquaver figures, so the change was inaudible).

Built the accelerating bass:
- `FIGURATION_BASS_RHYTHMS` — an ORDERED progression slow→fast: semibreve,
  minims, crotchets, quavers — replacing the single two-minim bass rhythm.
- Selected by the global section index, **clamped to the fastest** so the
  bass accelerates monotonically across the piece and never resets. The bass
  holds one voice-led pitch per bar (re-articulated faster), so the texture
  still parallel-clean (constant pitch → oblique against the figure).

This also differentiates the sections by BASS PACE, so the bar after each
cadence now sounds distinct even when the adjacent figure rhythms are
similar — the 3331 "repeat" perception.

Pipeline (42, 3331): **0 errors / 0 warnings**, harm_q 0.83. Bass attacks/bar
accelerate 1→2→4→8 across the sections (seed 42: semibreve 1-6, minims 7-11,
crotchets 14-19, quavers 20-30). figuration + periodic tests green (29). Ear
verdict PENDING. Remaining: the climax gestures (dominant pedal + closing
cadenza) and S4 colour (applied dominants + ornaments).

## 2026-06-22 (22:15) — Prelude S3a: a different figure rhythm per section

Operator audition of S1+S2 ("both quite good"), with a precise note: 3331's
6-bar opening span on one rhythm was "just right"; seed 42's 11-bar span on
one rhythm "had me nodding off"; and both restarted the SAME rhythm after the
cadence — "I was begging for a different rhythm after each cadence". Then:
"make sure each rhythm only appears once."

Built the sectional-rhythm half of S3:
- `FIGURATION_FIGURE_RHYTHMS` — a vocabulary of 8 distinct broken-chord bar
  rhythms (flowing / running semiquavers / dotted gallop / broad song /
  patter / sigh / rocking / Lombard snap), each opening on the peak and
  closing on role 0 (so the imperfect-endpoint parallel invariant holds for
  every pattern).
- `FIGURATION_PHRASE_BARS = 6`: a section holds one rhythm for at most 6 bars
  — a short span stays one rhythm, a long span changes partway (seed 42's
  11-bar span 1 now switches at bar 7).
- A **strictly-increasing global cursor** (`span_phrase_count` advances it
  between spans; within a span, `+ phrase_index`) so **no rhythm repeats in a
  piece** — hence a different rhythm after every cadence. Asserts (clear
  message) if a piece has more sections than the vocabulary.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings**, harm_q 0.83. Both use
5 distinct rhythms, none repeated; seed 42 spans: flowing→running |cad|
dotted→broad |cad| patter; 3331's 6-bar span stays one rhythm. 8 patterns
give margin against longer preludes. figuration + periodic + harmonic +
progression tests green (54 + 29). Full suite via runtests.cmd (not yet run).
Ear verdict PENDING; remaining S3 (dominant pedal + closing cadenza) and S4
(applied dominants + ornaments) still queued.

## 2026-06-22 (21:30) — Prelude S2: the bass becomes a voice-led line

Operator ratified S1 ("it's excellent") and said proceed with S2-S4. S2:
the bass is no longer a re-articulated root — per bar it takes the chord
root or its 3rd (root / first inversion; the 6-4 second inversion is
excluded as an unstable special-function sonority), in the octave nearest
the previous bass, so it walks instead of leaping. A root bias
(`FIGURATION_BASS_ROOT_BIAS`) keeps the harmony's foundation — the bass
inverts only when an inversion is materially closer than the root —
so the line still clearly outlines the circle of fifths (seed 42:
C F B E A D G …) while smoothing where a root would lurch.

The S1 imperfect-endpoint parallel invariant is **generalised to the
inverted bass**: the figure's closing/low anchor is re-chosen each bar as
the lowest chord tone IMPERFECT above that bar's (possibly inverted) bass,
and a span's first bar brute-forces an imperfect, spacing-safe opening
voicing (`_span_open_voicing`) — so no bar boundary and no span<->cadence
seam can be a parallel perfect, and the >30-st spacing warnings an early
greedy bass produced are gone.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings**; harm_q back to
0.85/0.86 (an early inversion-happy bass dropped it to 0.65 via 6-4 chords
— fixed by excluding 2nd inversion + the root bias). figuration_test +
periodic_test green (29). Ear verdict PENDING; S3 (arc: dominant pedal +
cadenza + sections) and S4 (applied dominants + ornaments) next.

## 2026-06-22 (20:30) — Prelude S1: the figure breathes (rhythm + emergent melody)

Operator, after the harmonic engine: *"the harmony moves nicely but it's
still just runs of arpeggios, not a prelude… I want a full prelude that Bach
would be proud of, all the bells and whistles — and rhythm, not just
semibreves and quavers."* Grounded the verdict in the notes: the figure
spelled each chord as a root-position arpeggio, identical shape every bar;
the bass leaped with the root (no line); no melody emerged (top = octave-
above-root, leaping with the harmony); two rhythmic values in the whole
piece. That is chord-spelling, not a prelude.

Opened design note **docs/Tier3_Design/prelude_full.md**: the figuration
model graduating from "spell each chord" to "compose a prelude", staged —
**S1 rhythm + emergent melody** (this), S2 voice-led moving bass, S3 arc
(dominant pedal + cadenza + sections), S4 colour (applied dominants) +
ornaments. Reuse inventory recorded (diminution vocabulary, episode
voice-leading solver, harmony helpers).

**S1 shipped.** `figuration_renderer._render_arpeggio_span` rewritten:
- Mixed-rhythm figure (`FIGURATION_FIGURE_RHYTHM`: quavers + semiquavers, a
  recurring broken-chord cell), replacing the uniform-quaver moto.
- Emergent stepwise melody: the figure's PEAK is the chord tone nearest the
  previous bar's peak (a top line that sings, vs the old octave-above-root).
- Bass re-articulates (`FIGURATION_BASS_RHYTHM`, two minims) instead of one
  semibreve.
- Parallel-clean by an IMPERFECT-ENDPOINT invariant (no per-bar guard): the
  figure opens a span on the 10th and closes EVERY bar on the THIRD — both
  imperfect above the bass — so no bar boundary and no span<->cadence seam
  can be a parallel PERFECT, whatever the (separately rendered) cadence
  notes are. Replaced an earlier boundary-guard attempt that could not see
  the cadence seam.
- `FIGURATION_FIGURE_OFFSETS` (the old uniform arpeggio) deleted.

Pipeline (seeds 42, 3331): **0 errors / 0 warnings** both. Five distinct
note values now (was two); the emergent melody steps (e.g. seed 42 peaks
E5→F5→…). harm_q 0.833/0.837. The chromatic family (Probe 2) path is
unchanged this stage.

**Bob:** the texture finally moves — a top line that steps and sings over a
pulsing bass and a mixed-rhythm broken chord, not one shape hammered in
even eighths. **Chaz:** still figure-over-bass with a per-bar-anchored bass
(no LINE yet) and one figure pattern; S2 (voice-led walking bass) and S3
(arc/pedal/cadenza) are where it becomes a real prelude. The
imperfect-endpoint invariant is the load-bearing idea — it makes a moving
top parallel-safe without threading the cadence into the renderer.

Tests: figuration_test + periodic_test green (29). Ear verdict on S1 PENDING;
S2-S4 queued. Full suite + validate.py: validate OK; full suite to run.

## 2026-06-22 (19:00) — Prelude: the through-composed harmonic engine (PD-5 answered)

Operator revisited the prelude: *"a nice series of arpeggios, but nowhere
near a real prelude."* Grounded the verdict in the trace — the harmonic
spine was `FIGURATION_PROGRESSION_DEGREES = (1,4,5,1)` cycled one chord per
bar, i.e. an I–IV–V–I ostinato. A loop is not a progression; a prelude's
identity is that its harmony is a journey. Operator ruling: build the
through-composed harmonic engine on the prelude (depth-first in appearance,
breadth-first in effect — it is the shared substrate the minuet and ground
both need; the prelude isolates it under the cleanest texture).

**Built (the deferred PD-5 decision, now answered).** The progression
source is a real composed functional progression, not a bar-loop:

- `planner/progression_planner.py` (new, shared): `plan_figuration_progression(span_bars)`
  emits a DESCENDING CIRCLE OF FIFTHS from the tonic (I IV vii iii vi ii V,
  wrapping to I) — the canonical prelude backbone — sized to the span and
  tonic-anchored at both ends (final bar → I; penultimate → V) so the
  sequence resolves home before the cadence stamp, with no V→IV
  retrogression into a self-prepared cadence (#0053). Pure function of span
  length (A005).
- `DESCENDING_FIFTHS_DEGREE_CYCLE = (1,4,7,3,6,2,5)` replaces the deleted
  `FIGURATION_PROGRESSION_DEGREES` in constants.py.
- `FigurationSpec.progression: tuple[int,...]` (one root degree per bar) —
  the model supplies the shape; `_figuration_spans` (shared by prelude AND
  the periodic/minuet model) fills it via `_span`.
- `harmonic_planner._figuration_bar_proto` reads `figuration.progression[idx]`
  instead of the loop; the `_resolve` dominant-upgrade gives the cycle's
  interior V→I arrivals their leading tones for free.

**Pipeline run (output/prelude_revisit/, seeds 42 & 3331, mechanical+humanised).**
Bar-by-bar harmony now moves every bar: span 1 (C) = I IV vii iii vi ii V I
IV V I (was I IV V I ×). Both seeds **0 errors / 0 warnings**. harm_q
0.803→0.772 (the cycle visits vii°/iii — the metric registering real motion,
not a fault); key_corr up 0.827→0.856. Handoff verified: bar 11 I (T) →
cadence bar 12 IV (PD), no retrogression.

**Bob:** the figure is unchanged but the floor now walks downhill through
the whole ring of chords and lands home, instead of rocking between three;
the piece travels. Two internal arrivals in the long span (bars 8, 11) may
read slightly sectional — flagged for the ear. **Chaz:** spine is now
model-supplied and through-composed, lives in the shared span builder so the
minuet inherits it; determinism and the #0053 contract preserved.

Sent both humanised .mid for audition. **Ear verdict pending.** Follow-on
levers if the ear wants more (not built): applied/secondary dominants inside
the sequence, voice-led inversions for a stepwise bass, a closing flourish
(prelude-only). Side-note filed: #0071 (cadences have no perceptible
variety — cross-cutting, medium).

Tests: figuration_test grows 3 falsifiable progression tests (rejects
0-bar span; asserts tonic-anchoring/resolution across 1–39 bars; asserts
descending-fifths body visiting degrees the old {I,IV,V} loop never reached
and not the tiled loop). figuration_test + periodic_test green (29 passed).
Full suite + validate.py: TO RUN (runtests.cmd).

## 2026-06-22 18:25 — Chromatic-planner generalisation: investigated, ruled premature

Operator question: could the four-layer chromatic_planner.md ideas (Rohrmeier
grammar, Tymoczko geometry, Schmidhuber/IDyOM selector, Farbood arc) be
generalised to improve the diatonic music? Ran three cheap deterministic
probes against the Bach sample corpus before committing to anything.

**Findings (diagnostic only, no engine change):**
- The Schmidhuber **learning-progress selector** has no discriminating power on
  surface note streams (interval/pc/duration) — it only means something on the
  grammar's T/PD/D *derivation* stream, which the diatonic models don't emit.
  So that idea is coupled to building the grammar, not a standalone win.
- A **Bach-distribution ruler** (per-piece KL to corpus) works and is stable:
  our diatonic inventions sit *inside* Bach's own leave-one-out spread on
  interval/pc (pitch surface is already in-idiom); the rtsf fantasias correctly
  read OUTSIDE.
- The monoculture (#0070) is an **inter-piece variety** question, not a
  per-piece one. Mean pairwise JS within our set vs within Bach (transposition-
  invariant features, so de-confounded): melodic-interval variety 0.64x Bach
  (mild), **rhythmic variety 0.13x Bach (severe)** — our pieces are nearly
  rhythmically identical to each other, and per-piece rhythm also diverges most
  from Bach. The measurable deficit is rhythm/figuration, which NONE of the
  chromatic-planner layers (all pitch/harmony) addresses.

**Operator ruling: premature optimisation.** No ear has called rhythm a defect;
the ratified next step (M2 Probe 2, the minuet gait) is itself the rhythmic-
identity work; and driving a generator toward a distributional target is the
project's named failure mode (chromatic_planner.md A.3/A.4). The ruler is kept
as a DIAGNOSTIC to confirm a heard defect later — never as an objective. No
target set, #0070 left as-is.

**Committed:** `tools/bach_ruler.py` (the consolidated ruler; per-piece KL +
inter-piece JS over interval/pc/duration vs the bachsamples corpus). The two
working probes were merged into this one self-contained tool; the
selector-falsification probe was a one-shot and discarded (its negative result
is recorded above). Tests: none touched (analysis tool, no engine change);
runtests.cmd not run this session — flag for the next engine-touching commit.

## 2026-06-22 — M2 Probe 1 fairness fix: binary repeats (the masked form, made audible)

Operator audition of the first Probe-1 render: minuet and prelude sounded
**identical**. Diagnosis (confirmed): the two share their first 54 notes
(bars 1–6 byte-identical) and both cadence at bar 8 — I held the figuration
surface *too* constant, the exact false-negative trap prelude_probe §3 warns
of ("the thing held constant must be the thing under test, and only that").
A continuous figuration surface has no phrasing/repeats, so the binary form
was masked: the medial cadence just read as one of the prelude's interior
cadences. The fix is the missing fairness ingredient, not a re-aim.

**Binary repeats (A004 performance).** The defining audible marker of binary
form is ‖: A :‖: B :‖ — each half heard twice. Added:
- `reprise_bars` model hook on the ABC (default `[]` = perform once; the
  through-composed imitative/figuration models inherit it). The periodic
  model returns its two halves `[(1, mid), (mid+1, N)]`.
- `_expand_reprises` in the driver: realises the repeats at MIDI-write time
  only. The .note (the composition), the checker and the scorer stay
  each-half-once; only the .mid sounds A A B B. Empty reprises = no-op, so
  the existing genres are byte-identical (hash unchanged) and their .mid is
  untouched.

Re-render (output/m2_probe1/): minuet .mid is now **32 performed bars** (16
composed × the two repeats), prelude unchanged at 30. The minuet is now
heard as 8 bars + the same 8 bars + a contrasting 8 + the same 8 — the
binary frame the prelude lacks. Awaiting re-audition.

Tests: periodic_test grows the reprise checks (expander realises A A B B,
periodic returns the halves, imitative/figuration return none, .mid is 2×
the .note span); suite green; existing-genre note hashes unchanged.

## 2026-06-22 — M2 Probe 1: the periodic (binary dance) model — the minuet form

Built the **periodic** composition_model on the registry rails, staged as
M1 was (one thing at a time). **Probe 1 introduces the binary symmetric
FORM only**, surface and metre held constant (4/4 figure-over-bass, the
prelude's texture) so the one audible variable is the form. See
`docs/Tier3_Design/periodic_probe.md`.

**Delivered:**
- `PeriodicModel` (`src/composition_model/periodic.py`), registered with no
  orchestrator edits — the refactor's dividend.
- A new `plan_spine` strategy seam (concrete default on the ABC =
  the shared `allocate_key_bars` + arc-driven `plan_cadences`, verified
  byte-identical for invention/full/fugue_2/prelude). The periodic model
  OVERRIDES it for binary motion: key journey `I → V(midpoint) → I` + two
  structural cadences (medial PAC in the dominant at `total_bars//2`, final
  PAC in the tonic). This is the genre_pluralism R1 model-defined-sections
  seam at the spine — the thing the M1 refactor did not yet expose.
- `validate_periodic_invariants` (falsifiable: rejects a medial cadence in
  the tonic, off-midpoint, or absent).
- `data/genres/minuet.genre.yaml` (periodic, 4/4, 16 bars even → symmetric
  halves). `minuet` bar geometry added to formal_planner.
- Tests: `periodic_test` (8) + the suite above (91 total in the touched set)
  green. validate.py clean.

**Pipeline run** (output/m2_probe1/, seed 3331, C): minuet vs prelude vs
full, all fault-free. minuet = 16 bars, medial PAC in **G** at bar 8, final
PAC in **C** at bar 16. The harmonic trace shows bars 7–8 are a real IV–V–I
in G (the dominant genuinely tonicised — a half-close, not a passing V),
bar 9 returns to C, final IV–V–I in C.

**Bob (perceptual):** The binary form has a clear audible spine. The piece
divides cleanly in two at bar 8 by a firm authentic cadence in the
dominant — the ear hears an arrival and a half-way "comma", then a restart
that works home to a final full stop in the tonic. That midpoint dominant
arrival + symmetric return is exactly the gesture that separates a dance's
binary frame from the prelude's open-ended wandering, which never strongly
arrives until the end. Caveat by ear: the SURFACE is still the prelude's
running figuration, so this will read as "a binary-framed figuration piece,"
not yet a minuet — there is no triple-time lilt and no phrased tune. Whether
the binary frame alone reads as a distinct *genre* (Probe 1's question) is
the operator's audition to rule; the structural ingredient is unambiguously
present. Hard-correctness: clean (0 errors), cadences land where the form
demands.

**Chaz (architectural):** The periodic model is a true peer of imitative
and figuration — registered by data, dispatched by the registry, zero
`if composition_model` in any orchestrator. The one real structural addition
is the `plan_spine` seam: the M1 refactor generalised resolve/plan/render
but left the *spine* (key allocation + cadence placement) computed upstream
of the strategy, which the binary midpoint cadence cannot express. Exposing
it as a default-preserving override is the correct, minimal generalisation
(R1 model-defined sections), and the byte-identical hash across the four
existing genres proves the default path is untouched. The surface reuse
(figuration renderer) is deliberate Probe-1 scope control, not coupling: the
periodic render_body is a separate method, free to diverge in Probe 2. Debt
surfaced and recorded, not hidden: 3/4 cadence templates are absent (the
cadence library is 4/4-only), which is why triple metre is Probe 2 — a
genuine gap the gait work must close.

## 2026-06-22 — composition_model strategy refactor (M2 step 1: clean rails before periodic)

genre_pluralism.md §11 staged the strategy refactor as the prerequisite to
model #2: the M1 prelude was wired branch-in-place (`is_imitative` /
`is_figuration` booleans through brief_resolver, formal_planner, driver),
which is the A001 violation §11 names. Converted it to **registry dispatch**
on `composition_model` before touching periodic, so the dividend (freeze the
working invention path behind the interface) lands once, not four times.

**Delivered** (see `docs/Tier3_Design/composition_model_registry.md`):
- New `src/composition_model/` package: `CompositionModel` ABC +
  `ModelKnobs` / `PlanSections` carriers (base.py), `ImitativeModel`,
  `FigurationModel`, and the `MODELS` registry + `get_model`.
- The three seams now dispatch: resolve (`resolve_knobs`,
  `prepare_exordium`, `journey_labels`, `emit_warnings`), plan
  (`build_sections`), render (`generate_pair`, `render_body`).
- Relocations to keep the import graph acyclic: plan invariants →
  `planner/plan_invariants.py` (formal_planner re-exports); `render_exordium`
  → `exordium/exordium_section.py`; L021 warning + imitative knob-vocabulary
  constants → `common/constants.py`. Three CLI-only `from brief.brief_resolver
  import resolve` imports (exordium_writer, subject_writer) made lazy.

**Verified behaviour-preserving by construction *and* by hash**: the composed
note stream (onset, pitch, duration, voice) is byte-identical pre/post across
`invention`, `full`, `fugue_2`, `prelude` (sha256 match, git-stash A/B). The
moved code is verbatim; render order is non-output-bearing because compose
re-sorts before writing and episodes still render last.

Tests: brief_resolver / formal_planner / figuration / driver (80) green;
new `composition_model_test` (4) pins the dispatch contract (unknown-model
rejection, keys==names, full-interface implementation). Full suite pending
out-of-band (runtests.cmd). validate.py: 70 findings valid.

Next: M2 proper — the periodic model + the minuet genre, landing as a third
strategy with no orchestrator edits.

## 2026-06-22 16:01 — chromatic planner: stasis veto (verbatim-bar fix)

Operator ear caught verbatim bar repetition (e.g. fantasia_C_42 bars 2-4 all
I/C). Cause: the grammar's prolongation bottoms into runs of identical adjacent
tonic regions, and the figure renderer draws the same arpeggio for the same
chord+key+octave -> byte-identical bars. Fix (planner-side; the shipped figure
renderer is untouched, D004): a dominating stasis penalty in the panel score
(`SELECTOR_STASIS_WEIGHT = 100`, effectively a lexicographic veto) counts
adjacent regions identical in (numeral, function, key); candidate pool widened
to 48 draws. All eight panels now render stasis-free (harmonic motion every
bar). Regression guard added (compose_test). rtsf/tests: 28 pass.

## 2026-06-22 15:53 — chromatic harmonic planner IMPLEMENTED (rtsf/, listenable .mid)

Implemented `docs/Tier3_Design/chromatic_planner.md` as a self-contained
package under `rtsf/` (operator instruction: "create a folder rtsf in the
root, put everything there"). The deliverable is a set of eight listenable
`.mid` fantasia panels in `rtsf/out/` (30-36 s each, harpsichord, 2 voices),
each with a mechanical `.note`, a `.trace`, and a `.json` provenance record
(seed + chosen derivation + score breakdown).

All four layers built as pure, typed modules, data-driven (A003), seeded in
the planner / deterministic in the executor (A005), reusing the shipped engine
through narrow seams (A007) and adding **nothing** to `src/`:

- **L1 Rohrmeier grammar** (`chromatic/grammar.py` + YAML productions): a
  seeded PCFG over T/PD/D within a key. Recursive tonicization is the chromatic
  engine — remoteness reached by stacked, individually-licensed local
  key-transforms (the chromaticism is the key journey; each chord is diatonic
  in its own key). Budget = exact bar span (every candidate fills the panel, so
  the reducibility comparison is fair and triviality cannot win). A locked
  `CAD` frame forces the home-key cadential close. Ships a falsifiable tree
  validator (rejects an unlicensed remote key jump).
- **L2 Tymoczko geometry** (`chromatic/geometry.py`): minimal-displacement
  orbifold voicer + per-adjacency `vl_cost`. Hard cap = impossibility guard
  (D008); the graded smoothness preference feeds the selector (§4.3).
  Falsifiable: a tritone leap (cost 6) is pruned at a tight cap, a fifth
  (cost 3) accepted.
- **L3 Schmidhuber selector** (`chromatic/selector.py`): `R(tree) = -log P`
  under the PCFG + `I(seq)`, an online variable-order IDyOM predictor measuring
  learning-progress. Falsifiable: cliché (constant) and noise (uniform) streams
  both score below a coherent-novel exemplar.
- **L4 Farbood arc** (`chromatic/arc.py`): realised harmonic-tension curve
  (remoteness + function, leaky-integrated) vs a planned dual-tension arch,
  scored by DTW. Falsifiable: a climax-aligned remoteness peak beats an
  early peak. Dual-tension arc kept local (`PlannedArc`), not retrofitted onto
  `DramaturgicArc` (§8: that widening is an architecture gap to file).
- **§7 compose** (`chromatic/compose.py`): generate-and-select over K seeded
  coherent candidates; `score = -αR + βI - λ·arc - γ·vl`.
- **render** (`chromatic/panel_render.py`): the chosen skeleton → `HarmonicGrid`
  + `FigurationSpec` spans → `.mid` through the shipped figure-over-bass
  renderer (D004) + humanisation + MIDI writer. Nothing downstream changed.

Weights calibrated (the probe-loop / ear role, §5.2/§10) so the arc dramaturgy
leads: the selected panels leave home, reach a remote region (Ab, Db, Gb, Eb,
chromatic mediants) at the climax, and return home to a clean IV-V-I.

Tests: `rtsf/tests/` — 27 pass, including the four §10 falsifiable fixtures.
The package is isolated from `src/`, so the main suite is unaffected by
construction (full suite flagged for the operator, not run here).

**Bob → Chaz checkpoint:** Bob — the harmonic journey reads as intentional
(leaves home, darkens to the flat side, returns and cadences); the surface is
rhythmically uniform (unbroken eighths, one figure/chord per bar, static bass),
the gait of a study not a free fantasia. Chaz — the journey is the planner
(grammar + arc-fit + locked home cadence), working as designed; the uniformity
is the shipped figuration renderer (one region = one bar in `build_grid`; fixed
arpeggio at a constant subdivision), a surface concern the design explicitly
hands to the figure renderer (D004), not a planner defect.

## 2026-06-22 — chromatic harmonic planner design note (the M4 fantasia synthesis)

Filed `docs/Tier3_Design/chromatic_planner.md` — an exploratory,
non-normative design note for the chromatic harmonic planner, the hardest
component of the M4 sectional/fantasia model (fantasia_notes.md §3.1).

The note's spine is a **paradigm flip**: stop trying to *detect*
intentionality in a chord succession (bottom-up search + post-hoc score,
which is unsolved) and instead *guarantee* it by **top-down derivation**.
Intentional ⟺ reduces ⟺ admits a short derivation. Four published layers
compose: **Rohrmeier grammar** (coherence by construction — and it
sidesteps the corpus postmortem because the grammar is authored, not
learned), **Tymoczko orbifold geometry** (transition smoothness as a
measurable path length), **Schmidhuber compression-progress** (which
derivation is *interesting* — the inverted-U, operationalised via the
IDyOM information-content proxy), and **Farbood tension** (the validated
arc the derivation must hit, via DTW fit).

Records the explored-and-dropped path (Appendix A): free graph walk,
TPS-as-objective, max-structure, the learned reward model, corpus
structure-learning — all bottom-up. Ships implementation-grade schemas
(Appendix B). The two curated chromatic edges sketched in discussion
(`cm_flat6`, `dim7_pivot_tritone`) reappear as grammar **leaf
productions**, now licensed by a structural parent so they cannot fire
context-free. No code; design only. Sits downstream of the genre order
(GP-2): figuration → periodic → variation/ground → **sectional (M4)**.

## 2026-06-22 18:30 WEST — #0070 re-aimed (wontfix): chromatic character lives in the figuration model, not invention episodes

The "finish #0070" branch (prelude_probe.md §9, PD-3) was built end to end —
the head→family episode figure steer, a chromatic figure family, and finally a
solver chromatic-passing channel — and auditioned A/B (chromatic-head vs
triadic-head invention, A minor / Klage, same seed). **The operator's ear ruled
it does not change character; #0070 is wontfix, re-aimed.** All experimental
code was reverted (working tree clean); only the finding, this log, and
prelude_probe.md §9 record the outcome.

**What was tried (and why each failed):**
1. Family descriptor + `archetype → family` steer (laws-clean, A005). Inert on
   the scalar/triadic axis: figure family is gap-GEOMETRY-bound (short gaps ⇒
   leaps, long gaps ⇒ runs), so a scalar head and a triadic head render
   identically — the head cannot override geometry.
2. The chromatic axis is the only geometry-independent one. Post-solve
   inflection produced WRONG notes (the chromatic tone leaps to the arrival
   instead of resolving by step; and verticals it never priced). Step-resolving
   neighbours only → clean but ≈1 chromatic tone per piece (too faint).
3. A real solver change (chromatic-passing channel exempting the anti-stasis
   veto so a passing tone may share a neighbour's pitch level, priced as a
   step) placed dense passing tones — but they leap in/out in the bass and at
   register boundaries (co-equal counterpoint moves both voices), reading as
   wrong notes; gated to the upper voice it went sparse again.

**The architectural finding (the re-aim).** Probe 2 proved figure-idiom drives
character — but in the prelude's **figure-over-bass** texture, where a held bass
keeps the chromatic upper line clean by construction (oblique motion, no leap,
no clash). It does NOT transplant to the invention's two co-equal moving
voices. So audible chromatic character is a property of the figuration
`composition_model`, not of invention episodes; invention blandness is a
genre-pluralism question (a chromatic-charactered keyboard piece *is* a
prelude), pursued via genre_pluralism.md — not by chromaticising episodes.

**Bob (perceptual — the only verdict that mattered):** chromatic-head and
triadic-head inventions did not sound different in character; the chromatic
inflections read as occasional wrong/harsh notes (a leaning tone that leaps
away, a clash against the moving partner), not as colour. The prelude's
chromatic family, by contrast, sounds like character — that texture is the
difference. Operator ear, decisive.

**Chaz (architectural — diagnosis only):** the seam was clean to build (a data
descriptor, one ranking key, an optional solver channel threaded planner→
executor, no RNG, non-chromatic pieces byte-identical). The wall is not the
wiring but the texture: a chromatic passing tone requires stepwise approach AND
departure AND an undisturbed vertical; co-equal two-voice counterpoint supplies
none reliably, whereas figure-over-bass supplies all three. The constraint is
in the composition_model, exactly where genre_pluralism.md places it.

**Disposition:** #0070 → `wontfix` with `## Resolution`. Working tree reverted
to master state; no code shipped. validate.py clean.

## 2026-06-22 13:01 WEST — Probe 2: the #0070 idiom test (chromatic vs arpeggio figure families)

Probe 1 having passed (the prelude reads as a distinct genre), the gate
(prelude_probe.md §9, PD-3) fired Probe 2: hold the prelude form constant,
vary ONLY the figure family, and ask by ear whether figure-idiom drives
character. Operator ruled (2026-06-22) for the spec-faithful **chromatic vs
arpeggio** contrast (§5.2), which required amending a Tier-1 law.

**Built:**
- **Figure-family lock (A005-clean).** `figure_family` brief/genre field
  ("arpeggio" | "chromatic"), validated in `brief_resolver`, on
  `ResolvedBrief`, threaded driver → `render_figuration`. A static per-piece
  choice replayed in the executor — no RNG in realisation. Default "arpeggio"
  (Probe-1 output byte-identical).
- **The chromatic family** (`figuration_renderer._render_chromatic_span`):
  each weak eighth is the chromatic LOWER NEIGHBOUR of the next chord tone
  (a semitone below, resolving up), chord tones on strong/landing beats.
  Final MIDI computed inline (`_spell_chord_tone` for warranted leading tones)
  so the explicit chromatic neighbours bypass spell_lines. The fifth's
  neighbour is reliably out-of-key (F# under G in C, C# under D in G), so the
  surface is genuinely chromatic, not scalar-vs-triadic.
- **Tier-1 warrant amendment (L010, figural).** `piece_checker.
  _check_chromatic_warrant` now licenses a BRIEF chromatic tone
  (≤ FIGURAL_CHROMATIC_MAX_DURATION = 1/4) that steps by a semitone to a
  harmonically-licit pitch in the adjacent same-voice note (a chromatic
  passing tone / neighbour). A sustained chromatic note still needs the
  harmonic warrant. laws.md L010 amended in the same commit.

**Tests:** `tests/figuration_test.py` now 16 (added: warrant licenses a
figural passing tone; REJECTS a leap-isolated chromatic; REJECTS a sustained
chromatic — the duration cap bites; figure_family validated; chromatic
prelude faultless AND sounds out-of-key pcs the arpeggio never does; default
== arpeggio). Regression: piece_checker + brief_resolver + formal/harmonic
125/125 green. validate.py clean. **Full suite (`runtests.cmd`) NOT run —
left for the operator.**

**Pipeline A/B (same brief Full/3331, C, 34 bars, harpsichord/baroque):**
`output/prelude_probe2/{arpeggio,chromatic}/prelude_C_3331.{note,mid,trace}`.
Both **0 errors, 0 warnings**, 286 notes. Deterministic.

### Bob → Chaz checkpoint

**Bob (perceptual, .note/.trace — high confidence on the visible data; the
character verdict is the operator's ear):**
Same skeleton in both: a hand spinning a figure each bar over a slow tread of
bass, I–IV–V–I, out to the dominant and home. But the surface is repainted.
The arpeggio version steps cleanly through the chord — E, G, C, G — open air
between the notes. The chromatic version slides into every arrival from a
semitone below: E, *F‑sharp*, G, then *B*, C; in the dominant bars it leans
through *C‑sharp* onto D and *F‑sharp* onto G. Every chord tone is now
approached by a little half‑step sigh, so the line reads as oiled, sinuous,
faintly aching where the plain arpeggio read as bright and square. It is the
same harmony and the same shape wearing a different skin. Whether the ear
hears that skin as a *different character* — enough to say figure‑idiom drives
the affect, and so settle #0070 — is the call I leave to the audition. What I
can report: the chromatic inflections are real out‑of‑key notes, not a busier
diatonic line, and the close is as clean as the arpeggio (no clashes).

**Chaz (architectural, disjoint vocabulary):**
Bob says "the chromatic version slides in from a semitone below every arrival."
Cause: `_render_chromatic_span` emits `FIGURATION_CHROMATIC_PATTERN` — weak
eighths carry `chord_tone - 1` semitone, strong/landing eighths the chord tone;
the family is selected by `brief.figure_family` (the deterministic lock) routed
driver → `render_figuration`. Bob says "real out-of-key notes, but the close is
clean (no faults)." Cause: each neighbour resolves by +1 semitone to a licit
chord tone, so `_check_chromatic_warrant`'s amended figural clause licenses it
(brief + semitone-to-licit); neighbours sit on weak beats, so the strong-beat
dissonance check never fires — 0 errors, 0 warnings. Bob says "same harmony and
shape." Cause: identical grid and `FigurationSpec` placement; only the upper
voice's per-eighth pitch generation differs by family. The arpeggio path is
untouched (still spell_lines) — `default == arpeggio` byte-identical, so Probe 1
is preserved. No unwired mechanism reused; the chromatic family + the L010
figural warrant are the new #0070 machinery the spec named.

**OPERATOR VERDICT (2026-06-22): PROBE 2 PASSES.** Audition: "probe 2 is
perfect, anna magdalena would love it" — the chromatic and arpeggio preludes
sound *different in character* (and idiomatic). **Figure-idiom drives
perceived character.**

**#0070 IS RATIFIED AND UNBLOCKED.** The blandness thesis is confirmed: the
audible character lives in the figure idiom, so steering the invention's
episode figuration by the head's archetype is worth building. Most of the
machinery now exists and is proven (the figure-family descriptor concept, a
chromatic exemplar, the deterministic family lock, the L010 figural-chromatic
warrant). **Next: finish #0070** — the head→family figure steer in the
invention episodes (the subject's head archetype biases the episode figure
family so distinctive heads become audible). The genre_pluralism §11.2
strategy refactor is the other now-unblocked path (before model #2, periodic).

## 2026-06-22 12:20 WEST — Probe 1: the figuration (prelude) composition_model, branch-in-place

First non-imitative `composition_model` shipped (prelude_probe.md, PD-1 GO).
Form-only probe: an all-figuration prelude (ZERO subject entries) on the same
brief/seed as a `full` invention, for an A/B by the operator's ear. **Not the
#0070 idiom test (Probe 2); #0070 untouched and still gated.**

**Built (branch-in-place, the three coupled seams + one new generator):**
- `composition_model` plumbed: `ResolvedBrief.composition_model` (default
  "imitative"), read + validated in `brief_resolver`. New
  `data/genres/prelude.genre.yaml` (`figuration`, 2-voice, 4/4, I→V→I plan).
- `brief_resolver`: imitative knobs (subject_length_bars / inversion_distances
  / stretto / opening_degree / codetta / archetype_bias / development_journey_*)
  gated on the model — figuration omits them, gets inert defaults; the
  exposition/answer journey framing is replaced by a tonic-framed plan; the
  exordium recipe is not loaded.
- `domain`: new `FigurationSpec` (placement only — no skeleton) +
  `FormalPlan.figurations`.
- `formal_planner`: figuration branch (no pair, no entries) — `_figuration_spans`
  (non-cadence runs, split at key boundaries) + `validate_figuration_invariants`
  (coverage / non-overlap / last-PAC; entry-coverage family dropped). Shared
  cadence checks factored into `_validate_cadence_invariants`.
- `harmonic_planner` (FAIRNESS FIX §4.4): `_figuration_bar_proto` builds the
  grid from a fixed cadential progression (`FIGURATION_PROGRESSION_DEGREES`
  = I-IV-V-I, cycled) — NOT `_episode_bar_proto`'s transposition sequence
  (#0061). `_apply_dominant_prep` extended to figuration owners (V before
  cadences, V/V→V at the close). `pair` made optional.
- NEW `figuration/figuration_renderer.py` (FAIRNESS FIX §4.5): figure-over-bass
  texture — upper voice arpeggiates one generic broken chord per bar
  (`FIGURATION_FIGURE_OFFSETS`, opens on the third), lower voice holds the
  chord root. RNG-free (A005); grid-spelled like the other renderers.
- `driver.compose()`: figuration branch — skip generate/exordium/entries,
  render cadences + figuration body. `_plan_sections` + `tracer` learn the
  figuration section.

**Tests:** `tests/figuration_test.py` (10, all green) — falsifiable: the
figuration invariants reject gap/overlap/non-PAC; the *imitative* invariants
reject an entry-less plan (the figuration model genuinely needs its own set);
the knob gate relaxes for figuration AND still bites for imitative (tmp-genre
fixtures). Targeted regression: brief_resolver/formal_planner/harmonic_planner
77/77 green. `validate.py` clean. **Full suite (`runtests.cmd`) NOT run — left
for the operator per standing preference.**

**Pipeline run (A/B, same brief Full/3331, C, 34 bars, harpsichord/baroque):**
`output/prelude_probe/{prelude,full}_C_3331.{note,mid,trace}`. prelude: 286
notes, **0 errors, 0 warnings**. full: 345 notes, 0 errors, 7 warnings.
Deterministic (recompose byte-identical).

### Bob → Chaz checkpoint

**Bob (perceptual, .note/.trace data — high confidence on the visible data;
the genre verdict is the operator's ear, not mine):**
The prelude opens with a single hand spinning a broken chord — E G C G, up
and back, in unbroken quavers — while the other hand sets down one low note a
bar and lets it ring: C, then F, then G beneath it. There is no tune to speak
of and nothing answers anything; it is one continuous figured surface over a
slow tread of bass. The harmony walks somewhere and comes home — I, IV, V, I
each four bars, out to the dominant for a central stretch (the figure simply
re-spells onto G), then back — and it leans hard onto a dominant just before
each close. Set beside the `full` on the same seed, that one states a shaped
melodic idea up front and hands it between the voices with answers and busy
counterpoint. The two surfaces could not be more unalike to the eye: a
moto-perpetuo arpeggiation versus a subject-and-answer weave. Whether the ear
hears *two genres* and not merely "the same machine with the tune deleted" is
the one call I will not make for you — that is the audition. What I can say
with confidence: this is NOT the aimless ascending sequence the fairness
argument warned of; the bass has direction and a home. Clean throughout — no
clashes, no flagged faults in the figured body.

**Chaz (architectural, disjoint vocabulary):**
Bob says "one continuous figured surface, no answering." Cause: the driver
takes the `composition_model == "figuration"` branch — `generate()` and the
exordium/entry renderers are not called; `plan.entries`/`plan.episodes` are
empty by construction (`formal_planner` figuration branch). Location:
`driver.compose`, `formal_planner.plan`. Bob says "the harmony walks and comes
home, not an aimless climb." Cause: the figuration bars draw their root from
`FIGURATION_PROGRESSION_DEGREES` via `harmonic_planner._figuration_bar_proto`,
not from `_episode_bar_proto`'s `transposition_interval * repetition` sequence;
`_apply_dominant_prep` supplies the pre-cadence V. This is the §4.4 fairness
fix — the form-test cannot return a false negative on the harmony's account.
Bob says "broken chord, opens E G C — the third, not the root." Cause:
`figuration_renderer` arpeggiates `FIGURATION_FIGURE_OFFSETS = (2,4,7,4)` above
the slot root; the held bass is a single per-bar root note. The third-opening
keeps consecutive downbeats parallel thirds and the static bass forces oblique
motion — the parallel-perfect count is 0 by construction, confirmed by the
checker (0 faults). No unwired mechanism reused; the new content generator is
the one genuinely new capability the §11 audit named.

**OPERATOR VERDICT (2026-06-22): PROBE 1 PASSES.** Audition: `prelude_C_3331`
is "wildly different" to `full_C_3331` — reads as a different genre, not merely
different notes — and "faultless, a little repetitive." The repetition is the
two deliberately-minimal Probe-1 choices held constant to isolate form: one
generic figure shape per bar (figure-family variety = Probe 2 / most of #0070)
and the identical I-IV-V-I cycle (harmonic monotony = #0061). Both are
downstream targets, not Probe-1 defects.

**GATE OPENS (prelude_probe.md §9, PD-3): Probe 2 fires** — the #0070 idiom
adjudicator (hold the Probe-1 prelude form constant; vary ONLY the figure
family: a chromatic exemplar vs an arpeggio family, same brief). A Probe-2
pass ratifies the #0070 fix as worth building; a fail re-aims #0070.

## 2026-06-22 13:25 — #0058: diagnosis corrected (stale seam framing); recommend deferral to #0070

Re-ran the seed-200 repro: fault 10.4 (parallel octaves 79/67->76/64) is now
at offsets 9.375->9.75 INSIDE "Episode bars 7-12 C" (mid-episode), NOT at a
last-rep -> free-tail seam as the 2026-06-19 re-scope assumed (the episode
structure drifted under it). Built a seam veto to that spec; it never fired
(wrong location) and was reverted uncommitted. The offending E5 is a sub-beat
figuration fill across a voice-0 rest — the same #0023/#0028 / #0062-episode
realised-pitch leak; the only true prevention is rest-aware previous-attack
tracking in the core joint-solve parallel guard, a risky change to the hot
path for a LOW-severity single non-accepted seed that is already DETECTED
(error 10.4). Recommend deferring the prevention into the #0070 figuration
rebuild (as #0062-episode was). Finding diagnosis updated; disposition left
`open` pending operator decision (defer/wontfix). No code committed.

## 2026-06-22 13:20 — #0068: lab knob help derived from MANUAL.md (one source of truth)

The lab hover-help (`desc`) was hand-duplicated in `manifest.yaml` and had
drifted — six knobs wrong/blank against `MANUAL.md`. Now derived at
manifest-build time from the manual (A007).

- `MANUAL.md`: 120 invisible `<!-- knob: <file>::<key> -->` anchors, one per
  template id, each before the paragraph it documents; templated affect/genre
  ids use `{affect}`/`{genre}`; per-element lists (step_costs.N, *_weights.N,
  .points) anchor every element to the one list paragraph.
- `lab_core.py`: `parse_manual()` + `resolve_desc()` (+ `_template_id`,
  `_strip_markdown`); all three `desc` emit sites in `build_manifest` (curated,
  scan, curve) resolve from the manual; dead `scan_docs` plumbing removed.
- `manifest.yaml`: removed 61 `desc:`, 2 `scan_desc:`, 5 `scan_docs:`;
  structure (labels/ranges/scan flags/`note`/cross-file `file:`) kept.
- `tests/lab_manual_help_test.py`: the four required validators + parser-level
  negative fixtures (missing anchor, duplicate anchor, empty paragraph,
  placeholder/blank, and the four-mislabel "weight vector" guard).

Built by a subagent against the finding spec; I independently verified:
across all 9 affects × 3 genres (178 unique ids) every emitted knob resolves
to exactly one non-empty paragraph; the four mislabels
(`reject_crossed_minor_second`, three `line_span_*`) and the two previously
blank (`leading_tone_bonus`, `figure_target_cost`) now read correctly. Two
knobs had NO manual prose at all (`melodic_tritone_penalty` — migrated from its
retired manifest desc; `gesture_mode_congruence_weight` — a latent fifth
mislabel, paragraph authored from sg_constants/kopfmotiv); both flagged for
operator copy review.

## 2026-06-22 12:10 — #0062: WONTFIX the prevention; detection is the standing contract

After Bob validated the melodic-tritone lever (armed 100/200 over the three M0
seeds), the operator ruled "fix or wontfix." Bob's finding: the lever is
correct and safe (only seed 42 moves, only bar 8, a real exposed-tritone
smoothed `B3-F4-C4`->`B3-C4-B3`; 13/3331 byte-identical) but it is the WRONG
tool for the originating clang — bar 16's `C5->F#5` tritone resolves by step
(idiomatic, term correctly silent), and the bar-17 clang the ear caught is an
octave-displaced fill, a separate unbuilt lever. "Fixing" means a THIRD
mechanism for a single seed-specific weak-beat clang that is already DETECTED
(`exposed_second` warns -> reject the seed). With the operator no longer able
to fault the music by ear, the only driver for the third lever is gone, and
the octave-displaced fill belongs to the #0070 figuration rebuild anyway.
Flipped #0062 to `wontfix`. Kept (not reverted): the detection guard and the
zeroed melodic-tritone lever.

## 2026-06-22 11:30 — #0062/#0063: exposed-melodic-tritone lever, wire-but-zeroed in both cost paths

Built the melodic-tritone lever the #0062 (2026-06-20) update specified.
`melodic_tritone_penalty(...)` in `episode_solver.py` surcharges an EXPOSED
melodic tritone — a direct 4<->7 (major) / 2<->6 (minor) leap of a fourth or
fifth left by leap, not resolved by step; filled / step-resolved / compound
tritones pay nothing. Wired into BOTH melodic-cost paths (`_find_path` solo
DP, guarded on the hoisted weight; `_voice_melodic_cost` pair/follower, with
`pp_deg`/`pv_deg`/`mode` threaded in). This is the fix for the
single-cost-path inertness that got the prior attempts reverted.

**Files:** `src/episode/episode_solver.py` (shared helper; both paths; config
field), `data/episode/solver_config.yaml` (`melodic_tritone_penalty: 0.0`,
wire-but-zeroed), `tools/lab/manifest.yaml` (lab knob in `solver · melody`),
`tests/episode_melodic_tritone_test.py` (7 falsifiable fixtures).

**Pipeline (armability proof, the bar the prior attempts failed):** armed at
100 in both paths, `full` seed 42 re-composes with 6 changed note lines (the
leader-only attempt was byte-identical at weight 200). At the shipped 0.0 the
output is byte-identical to the pre-wiring `full` seed 42 — inert when off,
liked seeds untouched.

**Bob (perceptual):** nothing to audition yet — the term ships at 0.0, so the
corpus sounds exactly as before. The lever exists for the operator to arm in
the lab and listen for the exposed-tritone clang (seed 42's weak-beat seconds)
softening without the liked seeds (13/3331) going stiff.

**Chaz (architectural):** the term lives in the layer that owns the realised
melodic surface, in BOTH cost paths, so it is no longer single-path-inert
(the diagnosed failure of the two prior reverts). Determinism holds (A005);
the hot DP loop is unaffected when zeroed (weight-guarded). DRY: one shared
helper, not two copies. Stays wire-but-zeroed per the no-default-without-
audition rule — disposition `open`, closes only on a lab audition. The second
lever (octave-displacement figure-target pull) is not yet built.

## 2026-06-22 10:51 — #0069: episode joint solve no longer aborts on an episode-infeasible subject

The episode renderer treated an infeasible joint pair solve as a fatal
`assert` (`episode_renderer.py:1858` and the sibling free-tail assert) — a
D015 violation: a statement-clean but episode-infeasible subject (e.g. legacy
`v1_freude_c` seed 13 after the #0027 allow-list removal) aborted the whole
compose instead of producing output for diagnosis.

**Fix (canonical, D015/D008/D010/A005):** when no transform pair admits a
clean JOINT solve against the pinned leader, fall back to the dormant v1.3
leader-aware *organum* mode — `solve_episode_voice(hard_constraints=False,
existing_voice=<leader>)` — which was documented at `episode_solver.py:1407`
but no longer called since the #0057 joint solve. No new mechanism; the
follower is single-voice-feasible by construction and any residual vertical is
left to the checker (D010 detects, D008 no downstream repair). The repro
turned out to fail at the LEADER solo solve (not the follower), so the leader
is likewise relaxed to its guaranteed-feasible single-voice solve when its
hard solve fails; a relaxed (faulty) leader can never win the clean joint
solve, so it only ever contributes the fallback. The same fix is applied to
the free-tail joint solve (identical pathology). The assert now fires only for
a genuinely unstable single-voice solve, never a feasibility fault. The
fallback is non-silent: `logger.warning` + `trace_decision`.

**Files:** `src/episode/episode_renderer.py` (new `_organum_follower` helper;
rep-loop leader relaxation + organum fallback; free-tail leader relaxation +
organum fallback). Test: `tests/episode_infeasible_fallback_test.py` (forces
every `solve_episode_pair` → None, asserts render completes + logs the #0069
organum warning; falsifiable — the pre-fix assert raises).

**Pipeline (composes, not the suite — tests deferred to the operator per the
new no-suite policy):**
- `v1_freude_c` seed 13 (repro): now 33 bars, 400 notes, 0 errors, organum at
  bars 7/8/11/12/21/22 (`harm_q` 0.607 — the diagnostic roughness D015 wants).
- Acceptance corpus `full` 42/3331, `v1_2_klage_am` 99/2026: all render,
  0 errors, **no** organum fallback fired — clean-solving pieces unchanged.

**Bob (perceptual):** the seed-13 piece now exists as audio. Its three
fallback stretches (bars 7–8, 11–12, 21–22) carry the unprepared dissonances
and the persistent voice-crossing the checker logged, so those passages will
read as harsher / more clashing than a clean episode — a degraded-but-present
realisation. Whether that is tolerable or the seed should be rejected is an
audition call, the operator's by ear. The acceptance-corpus pieces are
perceptually untouched (no fallback engaged).

**Chaz (architectural):** the renderer is now D015-compliant — it never aborts
on a feasibility fault; the full output is produced for diagnosis. The fix
reuses an existing solver mode rather than inventing a repair (A007), is not a
downstream fix (the layer that owns episode realisation produces a
guaranteed-feasible surface and leaves residual verticals to the checker,
D008/D010), and stays deterministic (A005). The open policy question — reject
an episode-infeasible subject upstream so no rough piece is produced — is
deliberately not taken here: subject generation cannot cheaply test episode
feasibility, and D015 prefers the rendered-for-diagnosis output. #0070 (the
blandness lever) is the larger episode-surface item and remains open.

## 2026-06-22 — Genre-pluralism thesis + prelude probe spec (design only; #0070 gated)

Design cycle, no code. Triggered by the operator's observation that every
output is "an invention of one flavour or another" (the #0070 blandness
finding seen at form scale).

**Filed two design docs (`docs/Tier3_Design/`):**
- `genre_pluralism.md` — the thesis. `composition_model` is the Form axis
  of a (Form × Texture × Idiom) space; a model is a grammar (code,
  data-parameterised), a genre is a point (data). Five in-scope keyboard
  models (charter GP-1..4, ruled 2026-06-22): imitative (built), figuration,
  periodic, variation/ground, sectional — order ratified. Outer ring
  (text/forces/borrowed tunes) OOS. §11 coupling audit + staged refactor
  verdict; §12 portability rules (R1 section-neutral `FormalPlan`, R2
  swappable tonal harmony provider) to keep future Classical/Renaissance
  ports unblocked.
- `prelude_probe.md` — first instance (the `figuration` model). Staged:
  Probe 1 (form only) → Probe 2 (idiom only = the #0070 adjudicator).

**Coupling audit (code review, three parallel reviewers):** engine is
invention-coupled at the top, already model-neutral at the bottom. Spine
(arc/key/cadence/harmonic planners, episode+cadence renderers, checker,
humanisation) is genre-agnostic — `episode_renderer`'s `pair` arg is dead;
`composition_model` field is inert. Cost concentrates in three seams
(brief_resolver/generate, formal_planner invariants, driver) + a new
figure-over-grid content generator.

**GATE: #0070 is blocked on the prelude probe (Probe 2)** and must not be
implemented/closed until then (see `prelude_probe.md` §9). The #0070
finding is left UNEDITED per operator instruction, so `todo.cmd` still
lists it READY — the gate is recorded in the docs, not the finding's
`blocked_by`. Next concrete step: Probe 1, branch-in-place, in a fresh
session.

