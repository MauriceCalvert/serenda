# Three-voice texture — the Texture axis, first instance

Status: RETIRED 2026-06-28 — the three-voice Texture program was ear-rejected
by the operator and excised (the composer is 2-voice again; branch
`s/excise-3voice`). Kept as a historical design record. Originally DESIGN,
opened 2026-06-23; operator rulings TV-1, TV-2 below.
Sibling of `genre_pluralism.md` (the Form axis). This is the **Texture**
axis of the (Form × Texture × Idiom) space: a change of how many voices
sound, orthogonal to which formal grammar plans them.

## Why this, not M4 (sectional)

M4 sectional is the next Form-axis milestone, but it is a **fourth
two-voice form**. The blandness ceiling (#0070, "technically different,
same model") is a *texture* symptom: every output is a harpsichord RH/LH
duet. Another duet form does not move it. A third voice thickens **every**
existing model (imitative, figuration, chaconne) at once — the more direct
hit on the monoculture. Operator chose Texture over Form (TV-1).

## TV-1 / TV-2 / TV-3 (operator rulings, 2026-06-23)

- **TV-1 ADOPTED:** build the third voice before M4 sectional.
- **TV-2 SOLVER = SEQUENTIAL LAYERING (approach B), not a joint N-voice
  DP (approach A).** Reuse the existing single-voice solver
  (`episode_solver._find_path`, which already solves one voice against a
  fixed `ExistingVoiceGrid`); add the middle voice as a layer against the
  frozen outer pair. A (a cubic joint DP) is the eventual purity upgrade,
  gated on the ear (T4 below), not the first cut.
- **TV-3 FORCES = SAT RECORDER CONSORT. This amends charter GP-3.**
  GP-3 (genre_pluralism.md, 2026-06-22) ruled the engine keyboard-only
  ("no expanded Forces; harpsichord RH/LH pair stands"). TV-3 reopens the
  **Forces axis** for the three-voice work: the sinfonia is voiced as three
  monophonic recorders (soprano / alto / tenor), one voice each.
  Rationale: (a) the consort is the cheapest build — each monophonic
  recorder *is* one voice, so **G3 (three voices on two hands) dissolves
  entirely** and no staff reconciliation (#0064) is needed; (b) homogeneous,
  registrally-separable color is the native medium for equal 3-part
  imitation and the most audible hit on #0070, where one-timbre harpsichord
  blurs three equal lines. The instrument data already exists
  (`data/instruments/recorder_{soprano,alto,tenor,bass}.yaml`, all
  `max_simultaneous: 1`). Forces becomes a declarative genre axis (a
  `forces:` list in the genre YAML), not hard-coded scoring (A003).
- **TV-3 amended 2026-06-25 — forces = a stepped wind trio.**
  The operator retargets the three-voice render to the (free) Berlin Free
  Orchestra in Orchestral Tools' SINE player. The forces are a *stepped* trio
  (high / middle / low). A same-register set (flute + plain oboe + bassoon,
  tried first) fails: flute and oboe collide in one register while the bassoon
  sits an octave below, so three imitative voices cannot separate — the lesson
  is that the trio must step like the alto/tenor/bass recorders did. The trio is
  carried by the `bfo_wind_trio` ensemble. (Amended 2026-06-27: the middle voice
  was a clarinet, dropped as not baroque; replaced by the **oboe d'amore**
  `[57,81]`, the baroque alto double-reed that steps between flute_concert
  `[60,91]` and bassoon `[34,69]`.) The architecture is unchanged: all three are
  monophonic single-body winds, so G3 stays dissolved exactly as the recorder
  reading dissolved it. The recorder instrument files remain for any future
  recorder-consort genre.

## The seam (why B is cheap)

`episode_solver._find_path` (episode_solver.py:944) already solves **one**
voice against `existing_voice: ExistingVoiceGrid | None`:
`has_leader = existing_voice is not None`. When `None` it is a solo; when
supplied it is solved against a fixed neighbour with that neighbour's
`pitch_levels`, `opening_degree`, and `is_above` orientation. The DP state
is single-voice and **stays** single-voice — no state-space blow-up.

The bottom of the stack is already N-voice-general:

| Layer | State | Note |
|---|---|---|
| Humanisation (`humanisation/engine.py`) | N-general | indexes by `PerfNote.voice`; no 2 assumed |
| Output writers (MIDI/MusicXML) | N-general | per-note write loop |
| `FormalPlan.voice_count`, `ResolvedBrief.voice_count` | present | already parameters (domain.py:288, :366) |
| `GeneratedSubjectPair.cs2_*` | present | third-voice fields exist, `None` for 2-voice (domain.py:316) |
| `for_simultaneous_pairs` applicator (piece_checker.py:647) | N-general | context-selection separated from rule body; `pair_selector` is parameterised |
| `constants.py` | clean | no hard-coded `VOICE_COUNT`, no `SOPRANO_VOICE`/`BASS_VOICE` |

The cost is concentrated in three seams, all localized:

1. **Episode context is singular.** `ExistingVoiceGrid` describes **one**
   neighbour. A middle voice must be constrained against **both** outer
   voices (dissonance/spacing/parallels on both sides). T1 generalizes the
   *context* to a frozen multi-voice frame; the *DP state* stays
   single-voice.
2. **Cadence renderer hard-asserts two voices.** `cadence_renderer.py:139`
   `assert len(spec.octaves) == 2`; template has named `soprano`/`bass`
   fields, not an indexed list. T2.
3. **Checker rule bodies are pair-oriented.** The applicator is general;
   the parallels/spacing/crossing/dissonance *rules* read
   `VerticalPair(va, vb, …)`. T3 runs them over `_all_voice_pairs`.

## What the goal requires that approach B does not address

Stated up front (CLAUDE.md "Designing"). B buys a three-voice **texture**;
it does not by itself buy three-voice **counterpoint**. Named gaps:

- **G1 — the middle voice is reactive, not co-equal.** Its moment-to-moment
  voice-leading is optimized against the *frozen* outer pair, not
  jointly negotiated. For a strict 3-part sinfonia (three equal imitative
  voices) this is thinner than approach A. Mitigation: subject/CS *placement*
  in the middle voice is separable from content (charter: placement ≠
  content) and still works via the `cs2_*` fields — only the connective
  tissue is reactive. T4 auditions whether the ear hears the middle as
  subordinate; if so, A upgrades exactly one module on rails B has laid.
- **G2 — three-voice exposition is unscoped.** A 3-part exposition states
  the subject in all three voices (S–A–B). The entry/exordium planner lays
  out a *two*-entry exposition today. `ExordiumRecipe.voice_count` is
  already `tuple[int, int]` (min,max) (domain.py:342), so multi-voice
  exordia are anticipated, but the third entry's placement is real planner
  work, tracked as a T1 sub-item, not assumed free.
- **G3 — register budget. DISSOLVED by TV-3.** Under the harpsichord
  reading this was the hard problem (three voices sharing two hands). With
  the SAT consort each voice owns a monophonic instrument with its own
  range (soprano [72–98], alto [65–91], tenor [60–86]), so the register
  frames are the instrument ranges and there is no hand-sharing or staff
  reconciliation. What remains is ensuring the three ranges give the
  outer-pair-plus-middle layering enough room — a calibration, not an
  architecture.

## The new genre

`sinfonia` (Bach's term for his three-part inventions): a clone of
`invention.genre.yaml` with `voice_count: 3`, `composition_model:
imitative`, and (TV-3, amended 2026-06-25/27) the `bfo_wind_trio` ensemble —
flute_concert / oboe_damore / bassoon — voicing it as a stepped wind trio.
Proves the Texture axis is
orthogonal to the Form axis — the *same* imitative grammar, one more voice —
and exercises the new Forces axis. No new model code (that is the charter's
Form axis); this is a Texture + Forces change to shared machinery.

## Staged build (each stage is falsifiable and committable)

- **T0 — plumbing + genre, the cheap reveal.** Add `sinfonia.genre.yaml`
  (`voice_count: 3`). Thread `voice_count = 3` brief_resolver → formal_planner
  → scoring (which already asserts `len(assignments) == voice_count`,
  formal_planner.py:125). Will not render yet — the point is to observe the
  **first** hard break and confirm the break order matches this doc.
  *Falsifiable:* compose a sinfonia brief; the first assert names the next
  stage's seam.
- **T1a — consort scoring (Forces axis).** Make `scoring` declarative
  (A003): read the genre's `forces:` list and assign voice _i_ → instrument
  _i_ (each a monophonic recorder), replacing the hard-coded
  `harpsichord_scoring()`. Two-voice keyboard genres keep the harpsichord
  path when they declare no `forces`. Clears the "scoring has 2 assignments
  for 3 voices" break. *Falsifiable:* a sinfonia composes a `Scoring` with
  three recorder assignments; a `forces` naming an unknown instrument throws.
- **T1b — frozen multi-voice context (episode core).** Introduce a
  `FrozenFrame` (ordered solved voices: grids + register frames + per-neighbour
  `is_above`). Generalize the `_find_path` cost terms (spacing,
  voice-crossing, dissonance, parallel-perfect) to fold over **all** frozen
  neighbours, not one. Solve the middle voice against {soprano, bass}.
  Includes G2 (third entry). G3 is dissolved by the consort. *Falsifiable:*
  fixtures where the middle clashes with the *non-adjacent* outer voice must
  be rejected (the singular-context blind spot).
- **T2 — cadence renderer to N voices.** Replace the `assert len == 2` and
  the named soprano/bass template with an indexed-voice template + renderer
  loop. Add 3-voice cadence templates (middle fills the triad / carries a
  suspension). *Falsifiable:* a 3-octave `spec` must render three voices, not
  assert.
- **T3 — checker 3-voice rules.** Drive the existing applicator with
  `_all_voice_pairs`; adapt parallels/spacing/crossing/dissonance rule bodies
  for three voices. *Falsifiable:* a fixture with parallel fifths between the
  *middle and bass* (a pair invisible to the 2-voice checker) must be flagged.
- **T4 — integration + Bob→Chaz audition + the B→A gate.** Compose sinfonia
  end-to-end, render, audition. Operator rules whether the reactive middle
  (G1) is musically sufficient or whether approach A is warranted.

Order T0 → T1 → T2 → T3 → T4. T0 first because it is the cheapest slice and
its failure mode *validates* the break order this doc predicts before any
expensive work begins.

## T1b episode core — confirmed shape (2026-06-23 trace)

The cheap-reveal walk reached the episode renderer, which is the
critical-path module. Confirmed by reading the code:

- An episode renders a `PairedSkeleton` — **two lines** (`upper_degrees` /
  `lower_degrees`). There is no third skeleton line.
- `render_episode` (episode_renderer.py:1471+) iterates repetitions with
  `leader_voice` and `follower_voice = 1 - leader_voice` — a binary flip
  that only works for voices {0, 1}.
- `EpisodeSpec.register` / `.opening_octave` are `dict[int, …]` keyed by
  voice; the planner currently populates them for the skeleton pair only
  (hence the first `KeyError: 0` when the renderer asked for a voice the
  planner left out).
- Partial N-voice scaffolding already exists: `_registers_for_entry`
  builds registers over `range(voice_count)`; `_octaves_for_skeleton` uses
  `follower = (lead_voice + 1) % voice_count` for 3 voices. So the planner
  half-anticipates three voices; the renderer does not.

**Approach-B realization in episodes:** render the two skeleton lines as the
structural pair (the proven leader/follower path), freeze them, then solve
the **third** voice as a free line across the episode against the frozen
pair — `_find_path` driven by an `ExistingVoiceGrid` generalized from one
neighbour to a frozen multi-voice context (the cost terms fold over both).
The third voice has no skeleton; it is computed, which is correct (D005:
compute from budget, do not predefine) and matches G1 (reactive middle).

**Pairing decision (made, audition at T4):** the two skeleton lines go to
the **outer** voices (soprano = 0 and the lowest voice), which frame the
harmony; the **middle** voice is the layered free line. Rationale: outer
voices define the harmonic envelope, so the reactive inner line is solved
inside a fixed frame — the most stable layering and the most idiomatic
3-part texture. (The alternative — keep the planner's adjacent lead/
follower pair and layer whichever voice is left — is recorded as the
fallback if the ear prefers it.)

**Sub-steps (each run-the-pipeline checkpointed):**
1. **DONE.** `render_episode` + `episode_planner` agree the structural pair
   is the **outer** voices: a `_pair_other(v) = top + bottom - v` abstraction
   replaces every `1 - leader_voice` / `!= 1` / `1 - leader_voices[-1]`, and
   `_figure_targets` takes `bass_voice` instead of testing `voice == 1`. The
   planner alternates `lead_voice` over `{voice_count-1, 0}` and assigns the
   skeleton's two lines to `{lead, (voice_count-1) - lead}`. Byte-identical
   for the five two-voice genres by construction (every form reduces to the
   old literal when `voice_count == 2`) — verified: invention 32/314/1,
   minuet/prelude/chaconne unchanged. The sinfonia now renders the outer
   pair correctly and the break has moved deeper.
1b. **DONE.** The `#0008` seam contract now carries every present voice:
   `driver._seam_vertical_at` (replacing `_split_pair`) anchors the common
   offset on the outer pair and samples all voices that sound there. The
   renderer's seam vetoes (`_start_seam_for`, the end-seam `PairBoundary`,
   the pedal seam, the follower end-seam, the free-tail seam) are now
   defensive: a veto that needs a voice the adjacent section did not sound
   is skipped (no vertical to parallel against). Two stray two-voice idioms
   were also generalized — `_degrees_to_notes`' `follower_v` (derives the
   pair from `spec.opening_octave`) and `entry_planner`'s development-entry
   `cs_voice` (the opposite outer voice, guarded so an interior lead never
   collides). **Result: the sinfonia composes end-to-end as a three-voice
   piece** (32 bars, 234 notes across voices 0/1/2, playable .note/.mid).
   All five two-voice genres byte-identical (invention 32/314/1/4,
   minuet 16/86/0, prelude 32/434/0, chaconne 32/161/0). The 12 remaining
   errors are the un-layered middle voice clashing with the outer pair
   (parallel/dissonance/spacing) — resolved by sub-step 3.
2. **DONE.** `episode_solver._find_path` now solves one voice against a
   FROZEN MULTI-VOICE CONTEXT — an ordered `tuple[FrozenNeighbour, ...]`
   replacing the single `existing_voice: ExistingVoiceGrid | None`. Every
   hard veto (spacing ceiling, parallel-perfect HC3, similar-leap HC6) and
   every soft pairwise term (motion, direct-perfect, dissonance, spacing,
   interval-quality, voice-crossing) folds over all neighbours: a hard veto
   fires if ANY neighbour forbids the move; the soft costs sum each
   neighbour's contribution in tuple order. `FrozenNeighbour` adds `reg_off`
   (`neighbour.base_pos - solved.base_pos`, #0059) so register costs are
   measured in the solved voice's realised frame while pitch-class costs stay
   anchor-independent. `solve_episode_voice` keeps `existing_voice` (lifted to
   one `reg_off == 0` neighbour) and gains a mutually-exclusive
   `frozen_neighbours`. **Two-voice byte-identical** (all 5 genres + sinfonia
   unchanged to the byte; 59 solver unit tests green). Falsifiable fixture
   (`CheckFrozenMultiVoiceContext`): a middle line clean against the oblique
   outer voice but paralleling the OTHER outer voice is REJECTED only when the
   fold consults both — the singular-context blind spot, closed. Building this
   surfaced and fixed a parallel-check-previous indexing slip the
   solo-only suite could not see (the #0023 `pre`-attack fallback). No caller
   uses the multi-voice path yet, so composition output is unchanged; sub-step
   3 wires it into the renderer.
3. **DONE.** The interior voice is layered against the frozen outer pair in
   `render_episode` (`_layer_middle_voice`) and assembled in `_degrees_to_notes`.
   It rides the MERGED grid of the two outer voices (the sorted union of their
   attack onsets), so every realised vertical with either outer voice is a
   middle grid position — closing the #0023 realised-parallel leak the
   per-voice grid left open (the same reason solve_episode_pair merges). The
   solve uses oriented interval classes (an outer voice a fifth ABOVE the
   middle must read as a fifth, not a fourth — the unoriented legacy convention
   missed the upper-voice parallels) and soft-last-knot window escalation
   (2 -> 4 -> 7), so the hard-constrained solve closes cleanly rather than
   relaxing into a parallel; the D015 guaranteed-feasible relaxation is the
   never-yet-fired backstop. The middle ALWAYS sounds (no rest, no
   single-neighbour fallback — either reintroduces the dropped voice's clash).
   *Result:* the sinfonia gains 50 clean episode-middle notes (voice 1:
   26 -> 76) with ZERO new errors; the outer pair is byte-identical to before
   and the five two-voice genres are unchanged to the byte. The 12 remaining
   errors are the pre-existing ENTRY-placed middle's range breaches (bars 4-6),
   untouched here — that is the entry side, item 4/the T1b-entry work. The new
   warnings are the reactive middle's soft flaws (G1): strong-beat dissonances
   the solver prices but does not veto, an occasional 1-2 voice crossing, an
   exposed 2nd — the material the T4 audition weighs for the B->A gate.
4. Planner completeness: the middle voice's own `register`/`opening_octave`
   (NOW anchored on the tonic in its register, _compute_octaves) and its
   rhythm/figuration budget (today it rides the merged outer grid). The
   ENTRY-placed middle's register breach (the 12 sinfonia errors) is the
   matching entry-side fix.

This is the 1–2 week critical path; built and pipeline-checked in the
sub-steps above, not one shot. Sub-step 1 landed @<commit>.
