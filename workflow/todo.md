# TODO

Loose work items without a single repro. A concrete defect goes to
`workflow/findings/` only when it is a separate problem worth its own session
(`way_of_working.md` § *When you find an issue*); a bug in the work at hand is
fixed at the next clean state instead. Run `todo.cmd` at the repo root for the
queue.

**Project-wide inventory (2026-09-14):** `survey_2026-09-14_uncompleted_work.md` holds 116
catalogued items -- 104 adversarially verified, 12 unverified leads -- grouped by kind
(unreachable code, doc-status drift, dead knobs, test gaps, open ear gates). It is a
one-off survey to triage FROM, not a queue: nothing in it is a finding, and it is not
maintained. Re-run the sweep rather than trusting it once the tree has moved on. Actioned so
far: the six Tier-1 doc-status repairs (2026-09-14); the prune of 14 dead items and this
file's own triage -- 10 stale sections deleted, 2 promoted to #0372/#0373 (2026-09-15).

## Gather the generators' COST terms into one unit (operator, 2026-10-07: "note this 'gathering' as a todo for later")

Follows the out-of-the-rut rulings (CLAUDE.md § *Out of the rut*): every checker WARNING is a cost in a generator's
search. **First user built (2026-10-07):** the spun solve's weighted sum (`planner/spun_line_weights.py`) -- the unit
"one warning", a checker-equivalent term at the unit, every other term at Bach's rate against a parallel perfect's
(`tools/mine_spun_cost_rates.py`), plan facts at the unit's per-move rate. The shared module waits for the second. Which faults are HARD is already one reader, `checker/fault_cost.py`. Each generator still prices its soft
terms in a scale of its own:
- ~~the spun solve's 65536^k tiers~~ (converted 2026-10-07, above);
- the weave's rank keys;
- the toccata's units (`planner/support_inner.head_cost`, `realizer/support_beats`).
So a parallel fifth weighs differently in each.

**The proposal** (designed when the second generator converts -- the walk, then the weave -- so two real users
shape it):
- **one cost UNIT**, "one checker warning";
- **one shared module beside `fault_cost`** for the terms more than one generator needs, each stating its corpus
  basis:
  - an inner part under the bass, one unit a beat (toccata S6f.6);
  - an inner leap beyond a fourth (Bach 44/47 within it, S6f);
  - a note above the planning ceiling;
  - a crossing between one player's parts (L004 as amended);
- **a catalogue** listing every cost term in the engine, with its weight, where it is used and its basis, so a term
  added "because Bob named one bar" shows up on review.

**Leave local** the technique-specific terms: the toccata runner's hollow dominant and the walk's re-strike.

**The guard:** a weight is the unit or a corpus measurement, never tuned by ear to make one fault vanish. A central
knob table is whack-a-mole by another name.

## FRAGEN episodes for the TWO-VOICE genres (inventions, duetto) -- a second integration (operator, 2026-10-05)

The FRAGEN-chain episodes (prototype `serenda-wt\nvoice-remaining\output\fortspinnung\proto\fragen_proto*.py`; his
ear on organ_trio C 1: "very much closer to bach", then "quite bach-like") are being proven on the WOVEN genres, whose
episodes all pass through the weave's gap (`weave_gap_stream`, the hook on `s/fortspinnung-s1-record`). The two-voice
genres render their episodes elsewhere (`src/episode`, the invention / duetto episode renderer), so the chains carry
over but need their own integration there. His reminder: do it once the woven engine lands.

## MASTER IS RED: two `compose_brief_output_test` checks fail on a clean master tree (surfaced 2026-09-21)

Not a finding and not mine to fix -- recorded here so it is not lost. On `8e049d95` with a CLEAN
tree in the MAIN checkout:

```
.venv/Scripts/python.exe -m pytest -q tests/compose_brief_output_test.py   ->  2 failed, 2 passed
```

`check_a_compose_the_body_refuses_leaves_its_brief_and_its_trace` and
`check_a_compose_the_body_refuses_still_names_its_drawn_subject` both die BEFORE their own
fixture refusal, on a D008 monophony assertion raised from `theory/voice_line.py:30` through
`driver_refusal.py:44`:

> *voice 0 has co-onset notes of unequal duration at onset 465/16 -- that is a partial overlap,
> not a chord; a voice is monophonic apart from an equal-duration double-stop; fix the renderer
> (D008)*

So the renderer now emits a partial overlap in one voice and the refusal test reports the
symptom rather than its own subject. Bisect not taken, but the window is narrow and the
territory is named: `791a48f7` (#0500, *the stretto follower completes, and its leader carries
cs1's tail under it*) is the only commit between the last green run in this session and the
first red one, and it touches `entry_renderer*`, `entry_planner*` and `episode_renderer` -- a
leader carrying a tail UNDER a follower is exactly the shape that produces co-onset notes of
unequal duration in one voice. The woven path is unaffected: sinfonia C/1002 is byte-identical
across the same boundary.

Left for the session that owns #0500/#0496: it is their live feature, it is ear-gated, and
repairing another session's in-flight renderer blind is how two sessions collide. Nothing here
is a knob -- the assertion is a design law (D008), so the fix is in the renderer that emits the
overlap, never in the guard.

**RESOLVED 2026-09-21 by the session that owned #0500 — kept, not deleted, because the diagnosis
above was right on every point and that is worth having on the record.** The attribution to
`791a48f7` was exact, the reasoning from "a leader carrying a tail UNDER a follower" to co-onset
notes of unequal duration was the correct mechanism, and declining to repair another session's
in-flight renderer blind was the right call rather than a cautious one.

Fixed at `84b38847`: `grant_overhangs` was a pass over the FINISHED entry list, but the seat
search renders each candidate and judges it against `context` — the adjoining stamps' own notes.
So candidates were rendered with an overhang they would not be granted, and where the neighbour
was another stamp the continuation overlapped it. The decision moved into
`entry_planner_build._search_anchor_grid`, which now takes `claimed_bars` and grants or zeroes the
overhang per candidate, so the candidate is judged in the shape it will be planned in.
`grant_overhangs` is deleted — the same rule in two places, one of them too late, was the defect.

`tests/compose_brief_output_test.py` is **4 passed** on master. `duetto G/1005` recomposes
byte-identical to the file Bob had already read, so #0500's ear evidence survived the repair.


## scarlatti: the next stages after G3 (2026-10-09, `docs/Tier3_Design/scarlatti_genre.md` S4)

G3 (the keyboard texture) is built and on `s/scarlatti-g3`, awaiting his ear (`d:\downloads\serenda\scarlatti_g3c\`).
Two inputs are carried, both recorded in the design: **G2** owns the minor home's harmony (the dominant on 15% of
home-minor bars against Scarlatti's 30%, and no raised ascending seventh -- the leading tone sounds in 3-6 of ~70 bars
against the corpus's 55%); and the texture's next design is **more than one figure per piece, the lower part imitating
the head, and a planned climax** -- what every Bob read since G3 names ("a texture going round in circles").

## Surface algebra — generalise the realizer to all genres (kept from the Tier3 cull, 2026-08-13)

`docs/Tier3_Design/surface_algebra.md`. `src/surface/` is built, wired and dormant; the design
makes `render_body` ONE recipe-driven dispatch over shared primitives (rhythm / deployment /
accompaniment / voicing / register) — the same strangler-fig the VM migration runs, and the home
for the primitive-authoring discipline (construction contract + isolation harness) that answers the
tractability lesson. Fold genres onto `render_surface` one at a time, ear-gated. It is also where
the melody-led capability the figuration VM lacks lives: the arioso primitives (`cantabile`,
`voice_led_cantabile`, `pulsing_triad`, `voice_led_veto`) are already its table entries.

**TRIGGER — the DANCE family (operator ruling 2026-09-14): unshelving the dances must
resuscitate the surface algebra in the same breath.** The dance family is `render_surface`'s
natural and only remaining user — the melody-led genres that exercised it were excised under
D3, so no shipping genre declares a `surface:` block and the design's §8 "minutes" acceptance
test is unproven on a live genre. `src/surface/` (18 modules, ~1400 lines) is BUILT, wired and
dormant behind the opt-in at [`periodic.py:335`](../src/composition_model/periodic.py). The failure
to avoid: unshelving the dances onto a bespoke `render_gait` path and leaving the algebra
dormant a second time, which is how it got here.

**The opt-in cannot be taken as it stands (2026-09-15; measured 2026-09-21, #0372):** the blanket
precondition is GONE — `render_surface` demanded a GaitVariant head and an AriosoPlan though four of
the five families read neither, and each precondition now sits on the primitive that reads it. What
that measurement showed is that the dance's blocker was never the assertion: `voice_led_cantabile` is
the ONLY registered deployment and it SINGS a head no periodic planner draws, while the dance's own
designed deployment (`sequence_head`, wrapping the callerless `melody_fill.fill_line`) was never
registered. So the unshelving owes a decision — where a dance's lead line comes from — before the
`surface:` block on ONE dance and its audition. #0372 carries it, `assignee: operator`.

**Revived WITHOUT the dances (operator ruling 2026-10-09):** the `scarlatti` genre is the algebra's first live user
(`docs/Tier3_Design/scarlatti_genre.md` S4 G3) -- `SHELVED_PRESETS` untouched. The tune-source question is answered
for that genre (HEAD-DERIVED: the subject generator's Kopfmotiv, `sequence_head` registered over a measured figure
plan), which leaves the dances a deployment they can use; their own `surface:` block and audition still wait on the
unshelving.

**Also parked on the unshelving (operator ruling 2026-09-15):** the unified close's block-genre ear
gate (does a 16-bar dance period read better than the 18/19 bars the appended close gives,
`unified_close.md`), and realising the hemiola cadence tell, which is planned, stamped and traced
but never sounds (`data/cadences/policy.yaml`: "WIRED, realisation pending"); it gets its own
audition.

## Chord-quality layering Phase B — planner-owned secondary dominants (queued 2026-09-15)

`docs/Tier3_Design/quality_layering.md`. Phase A (the locally-complete draw) is live and its ear gate
was closed as overtaken; Phase B is its own session when chosen. Distinct from #0384, which extends
the mined quality draw beyond the prelude.

## Kern-derived key + metre lookup for the corpus (operator ruling 2026-07-31)

`bach_catalogue.yaml` is **canonical for key and metre** (ENT E13). It cannot serve that
role yet, so E13 ships an interim -- catalogue where it speaks, MIDI elsewhere, with
`tMovement.metre_authority` recording which. This job is what makes the rule true.

**What is missing.** `time_sig` is on 33.2% of work records and 49.4% of movement records;
only 190 movement records join a corpus movement at all, and just **24 of those carry a
`time_sig` -- 2% of the 1226 canonical movements**. Worse, the values are *aggregates*, as
the catalogue's own header says ("aggregated over every digitised movement of the BWV"):
29 of 38 distinct work-level `time_sig` strings hold more than one metre (`3/4; 4/4`,
`12/8; 4/4`), and so do 40 of 216 at movement level. `score_keys` is worse -- 83 of 216.

**What is wanted.** Movement-level, SINGLE-VALUED `key` and `time_sig` on the catalogue's
movement records, sourced from Humdrum kern editions. The work-level summaries already carry an
`_aggregate` suffix in `bach_catalogue.yaml`, so nobody reads one as a movement's metre.

**Scope honestly.** The kern collections the catalogue already cites -- chorales-370,
chorales-185, wtc, inventions, brandenburg, art-of-the-fugue, musical-offering -- cover
**166 of 1226 movements (14%)**: WTC 97, inventions 30, Brandenburg 17, Art of Fugue 11,
Musical Offering 6, chorales 5. They include **no suite, partita, lute or organ work** --
i.e. none of English/French suites (86 movements), other keyboard suites (100), partitas
(40), lute (22), organ (183). Mining what is already cited takes coverage from 2% to 14%
and stops. Reaching the suites needs sources beyond those, and finding them is part of the
job, not a detail of it.

**Order.** Establish the source before writing any parser: what kern exists for the suites
and organ works, under what licence, and whether its movement segmentation agrees with
`tMovement`. A parser written before that question is answered will be rewritten.

**Blocked by nothing**; independent of the ENT rebuild, which is why it is a separate job.
The interim stands until this lands, so nothing waits on it.

## Canon: the shipped treatment's knowingly-RED invariant test, and what `compose --genre canon` is a target FOR (operator note 2026-08-28, from #0340)

**Re-based again 2026-09-05 by the breathing build** (`canon_breathing_solution.md` §6). "Are some
subjects impossible for a canon?" is now answered and the engine treats it as a fact to REFUSE on,
never to bend around (L021): `canon_admit.refusal` tests the subject against its own image at the
draw, and where the images do not overlap (a 2-bar subject at a 2-bar lag) the burden moves to the
CONTINUATION — the solver returns `None` within its node budget and the draw takes the next subject,
up to 40 times, then refuses naming the fix. What makes a subject hard is dense unbroken sixteenths
(many verticals, few gate-clean continuations); what makes one easy is long values and rests. The
engine genres now COMPOSE their subject with both, so a refusal after this is a surprise to analyse,
not a budget to raise.

`compose --genre canon` is a supported target only for its **dux/comes invariant**, not whole-piece
counterpoint cleanliness (operator ruling 2026-08-28). Now that the S13.7 crash is fixed (#0340),
canon composes end to end but carries hard realization faults (`voice_unison`, `parallel_perfect` --
a #0325-class unison collapse in `canon_line`, independent of the register plan). Root cause per the
operator: a strict canon needs a **subject stricter than a stretto subject** -- the lock
`comes(t) == dux(t - distance) + interval` makes the line answer ITSELF at the whole-ground offset,
a harder self-consonance constraint than stretto. Fixing whole-piece canon cleanliness is therefore
**subject_generator work, deferred**. Until then `tests/canon_invariant_test.py::
check_composed_canon_is_strict_and_clean` is knowingly RED (operator directed no test change); the
dux/comes invariant checks stay green. No finding (canon is not a full-piece publish target).

**Re-based 2026-09-02 by the canon-engine audit** (`docs/Tier3_Design/canon_engine.md` §1): the
`voice_unison` faults are the *band* (an inclusive 12-semitone band seated on the tonic puts the tonic
on both edges, so the dux at the floor meets the comes derived from an earlier ceiling note -- CI-5),
and the seed-13 `parallel_perfect` is the hard-coded 2-bar coda template (CI-7). Neither is a subject
defect, so this is not subject_generator work. The general engine design (`canon_engine.md`
§3-§11, spec `docs/Tier4_Specs/canon_engine_specs.md`) removes both; the RED test stays red until
that engine's Stage 2 turns it green by design (ruling R-2 requested there).

## Final close: how often should a piece end on the third? (operator ruling owed, from #0402, 2026-09-16)

#0402's corpus measurement: a two-voice Bach final lands its top voice on a third 8.1% of the time
(21 of 258), and an interior cadence 9.0%. The engine's `final_family.yaml` `voicing_weights` send a
minor authentic final to `land_3` far more often -- the tenth close alone for 20 of seeds 1000-1099,
before the 9-8 close, which also lands on 3. Bob heard the minor-third ending as "a question, not a
full stop". Ruling: calibrate the voicing weights against the corpus, or keep the tenth as an
authored lighter final (sec 6.2) at its current weight. The readers are kept (gitignored) in the main
checkout at `output\f0402_measure\` (deleted 2026-10-06) -- `measure_third_clausula.py` is the one to reuse: arrival pitch
as the cut, never `tCadence.type`, and `tCadence.key` read with `PITCH_CLASS_NAMES`.

## Shelved (tried hard, failed)

Directions the operator abandoned by ear. Recorded so they are not re-proposed
as ready work; revive only on a fresh, sharper goal.

- **Chromatic idiom** — shelved 2026-07-12 ("tried hard but failed"). The
  chromatic figuration idiom never reached the ear bar: a free chromatic melodic
  line just clashes, and the harmonised descending-chromatic-bass (passus
  duriusculus) was analysed but never landed as a distinct, approved idiom. Kept
  in the taxonomy as a figure family; not pursued.
- **Ricercar** — shelved 2026-07-12 ("tried hard but failed"). See findings
  #0159 (wontfix) and #0160 (reopened and implemented 2026-07-17 for the imitative gigue):
  the episode rep-seam reseat shipped, but the deeper voice-0 register bug and the genre as
  a whole are off the publish path.

## Parked Rameau clavecin form (gated on imitative-model development, 2026-07-11)

The `rameau_clavecin` analysis found four textural poles. The two that were built —
`rameau_moto` (figuration/carrier-swap) and `rameau_musette` (pastoral drone) — were culled
with the genre roster at ca21c0b0 (2026-08-06, M010), and the analysis document is no longer in
`docs/`. The homophonic pole (La Gracieuse — an RH tune doubled in parallel sixths over a tonic
pedal) was set aside under the strict-2-voice rule of 2026-07-17, which no longer stands (the
sinfonia and the accompanied canons ship `voice_count: 3`); nothing recorded here blocks it now.
The imitative pole remains parked on capability:

- **L'Écho (rigaudon, imitative pole) — gated on IMITATIVE-MODEL development, not
  voices.** Built then parked by ear (memory `rameau-rigaudon-parked-imitative-spins`;
  `invention` re-key, octave answer, Em): the ImitativeModel SPINS — ~3 subject
  entries in 35 bars, long episodes looping one neighbour cell, static-reading rhythm
  (the "engine spins, Bach travels" wall). Re-attempt a standalone imitative Rameau
  dance only after the imitative episodes RE-ENTER / DEVELOP the subject in the tour
  keys instead of looping (the same block that parked imitative/CS genres). Note: the
  verbatim octave answer (`answer_interval: 8`) also parallel-octaves the two hands
  where they track — a tonal 5th avoids that.

## Loose notes (pre-2026-07; not re-verified in the 2026-09-15 triage)

check_piece should DETECT a crossed minor 2nd (the lower-role voice a
semitone above the upper at a common offset), so composed PIECES are
guarded for it, not just subject generation. #0067 prevents it at the
subject-pair gate (`generate._crossed_minor_seconds`), but the piece
checker still misses it (D010: guards detect, generators prevent). No
current piece repro — file a finding if one surfaces in a composed
episode/entry; until then this is hardening.

#0066 watch item: when the ceiling-aware uncross (`episode_renderer.
_uncrossed_opening_knots`) declines a tessitura-breaching shift and accepts
the soft crossing, the re-pitched joint solve can expose a parallel-perfect
elsewhere on an already-marginal piece. Repro: the `invention`/Freude brief
at seed 18 (`output ... invention_G_18`) gains a parallel at bar ~16 (1 → 2
hard errors) while its range error is removed. Likely a [[0058]]-class
seam parallel surfaced by the register change, not the uncross logic
itself. Promote to a finding (or fold into #0058) if it recurs on a
shipping-corpus piece; the Full/{13,42,3331} corpus is unaffected.

Add Andante's full 28K diminution table to episode_solver.

Audit Andante's 30+ Viterbi cost terms (docs/Tier4_Specs/viterbi_specs.md)
against episode_solver's implemented set; port the terms that matter.
Follows from the 2026-06-10 episode-canon ruling (option A).

In prose for humans, write the project name "sérenda" (front-stressed,
SÉ-ren-da) so it does not read as rhyming with "surrender". Plain
"serenda" is the fallback for URLs, code, file paths, and identifiers
where the accent gets dropped.

## Humanisation layer (ported 2026-06-17; docs/Tier5_Guides/humanisation.md)

Build the validation corpus the design's §"Validation Strategy" calls
for: compare humanised output against transcribed performances. Until then
the profiles are unvalidated hand-tuning. **The raw material this item named is
gone:** `docs/Tier6_Reference/andante/viterbi/bachsamples/` was removed with the retired
andante reference tree at 22d8c337 (2026-08-29), so the item needs a new source of
transcribed performances before it is actionable.

Decide whether to reinstate the stochastic-drift and touch-variation
models as a true render-time RNG draw (fresh seed per render, logged so a
take can be replayed; pinning opt-in). Per the 2026-06-22 operator ruling,
A005 bounds the engraved music, not the performance pass, so live RNG is
legal here -- no planner-seeded replay required. Gated on C2 (add only if
the deterministic layer reads as mechanically regular). Omitted in the port.

**Phrase rubato drifts later voices behind earlier ones (found 2026-09-28, operator: "a todo for
later").** `humanisation/timing_offsets._rubato_offsets` accumulates each phrase's rubato over the
notes in LIST order, and a multi-voice file lists them voice by voice. So the second voice starts
from the first voice's accumulated offset, not from its own position in the phrase: two voices
striking together at one position get different offsets. Measured by the N-voice parts session
while rendering reference excerpts: up to 83 ms on BWV 1039/2 (three voices); its renders worked
around it by humanising each voice first in its own file order. The fix is to compute the rubato
from the note's POSITION, once per position, shared by every voice; it changes every multi-voice
`.human.mid` and FLAC, never a `.note`.

## Performer hints are COMPOSED, not engraved (operator ruling 2026-07-03)

The engraved pages read sterile next to a real Bach urtext because the
composed surface carries no performance speech. Operator ruling: "trills are
either written out or absent; if they should be there, it's the planner's
job" — the notation layer stays faithful to the surface (D008) and never
invents signs. The gap is therefore PLANNER work, in taste order:

1. **Ornament plan — FIRST SLICE BUILT (2026-07-03).** `Note.ornament`
   (planner-owned, VALID_ORNAMENTS) + the cadence renderer realises the
   `cadential-trill` tell as a sign on the soprano's penultimate note when
   the drawn template does not write it out — every final PAC now closes
   with its trill, written out or signed. REMAINING: mordents on long
   opening notes (same mechanism, needs a planner rule for WHERE). **Landmine:**
   `src/output/mx_note.py` and `src/output/ly_note_tokens.py` still assert the ornament
   is a trill although `VALID_ORNAMENTS` admits `mordent`, so the first planner-emitted
   mordent asserts at both writers unless both are extended in the same change.
2. **Sparse articulation slurs.** Bach autographs slur paired sigh figures
   and some triplet groups — a voice-leading statement, so composed, not
   editorial carpet. Needs a slur field on the surface + planner rules.
3. **Final fermata.** Bach closes nearly every piece with one; the planner
   marks the final chord, the writers engrave the sign.
4. Dynamics: NONE for harpsichord (authentic); revisit only for consort.

The writers engrave the trill today, but `src/output/` has no slur or fermata emission at all,
so items 2 and 3 need writer work and a notation-spec element contract as well as the per-note
fields + planner rules (corrected 2026-09-15; this said the writers already engrave them).

## Harmonic phrasing trade — the step-3b proportion the ear owns (from #0265, 2026-08-14)

Campaign §5.1 step-3b: adding phrasing to the root-motion grammar pushed emitted **fifth motion
back up to 0.295** (from 0.166) and **halved thirds** (0.253 → 0.166) — a documented TRADE
"stated so the operator can rule on it". Not a defect (both #0265's fabric cure and the trade
compose cleanly); it is a proportion the ear must judge. Audition a with/without-phrasing pair and
rule on the fifth-vs-third balance before any default moves. Distinct from #0297 (the refused
transition MODEL) — this is a proportion question, that is a model-correctness one.

The figures above were measured on `prelude_fortspinnung`, culled at ca21c0b0: re-baseline on
`prelude` / `prelude_arch` before auditioning. The body has since taken `body_max_root_run: 1`
(prelude, 2026-08-16) and the drawn peer rhythm, both of which move the surface the ear would judge.

## 3/2 beam-unit rows — deferred from #0286 (2026-08-14)

`#0286` fixed the live bare-`KeyError` (rhythm_split via `2bdf6e66`; `beam_units.level_step`
now guards with a named A003 assert like its sibling `primary_span`). What is DEFERRED is
making 3/2 a fully-supported **beamed** metre: add `(3, 2)` to `beam_units._PRIMARY_STARTS`
(`(0, 1/2, 1)` — three minim beats) and `_SECONDARY_STEP` (`1/2`), plus the `notation_output.md`
S3.6 beam-units table row. Not done now because no live 3/2 genre emits beamed eighths (the
`hornpipe` idiom is `chordal`/`harmonic_rhythm: bar`, so the beam path is never reached — 7 seeds
engrave with zero beams), making the rows speculative and unverifiable end-to-end. **Trigger:** a
3/2 genre that produces adjacent beamable eighths; then add the rows + doc and confirm-compose.
(2026-09-17: `[3, 2]` left `prelude.yaml`'s `metre_exclude` with the close's surface redesign, but
no prelude figure is in 3/2, so no prelude draws it -- the trigger is still a figure pool that attests
3/2, or another 3/2 genre with beamable eighths.)

## YAML editor commit-path defects — requirements for the lab rewrite (parked 2026-07-05, was finding #0109)

The lab is being rewritten from scratch (operator 2026-09-03), so this is the list of defects the
rewrite must not reintroduce, not a patch queue for today's tree.

Parked from the findings queue by operator ruling 2026-07-05. The
structure-inferred YAML editor (tools/lab/yaml_editor.py + tools/lab/serve.py
/api/yaml/* routes) is byte-clean on today's corpus, but an adversarial review
found defects on valid YAML scalars the corpus does not yet contain, plus a
Windows scope bypass (rule D010). Deferred, not scheduled. Severity was HIGH.

Root cause of most: a dialect split -- build_model resolves scalars with ruamel
round-trip (YAML 1.2) while the proof gate and the real consumer
(lab_core.load_yaml = yaml.safe_load) use PyYAML (YAML 1.1).

- **A. Silent source corruption** -- _coerce_scalar re-synthesises a plain
  int/float for every surviving scalar, dropping ruamel's Hex/Octal/Binary/
  underscored subtype (0xFF->255, 0o17->15, 1_000_000->1000000) on an unrelated
  structural edit; the proof gate agrees on the wrong bytes and does not abort.
- **B. Spurious abort** -- same split, opposite direction: values PyYAML reads as
  bool/int/float but ruamel reads as string (country: no; ratio: 3:2; exponent
  floats 1e-05) make the gate reject a clean edit with a misleading 500.
- **C. Case-insensitive scope bypass** -- is_editable_rel lower-cases only the
  .yaml suffix test; EXCLUDE_SEGMENTS/PREFIXES stay case-sensitive, so on NTFS
  'Output/secret.yaml' / '.GIT/evil.yaml' resolve into the real excluded trees
  and commit_to_source writes there (reachable over /api/yaml/*).
- **D. .inf/.nan break file load** (read path only; json.dumps emits bare
  Infinity/NaN which the browser's Response.json() rejects).

Canonical fix set: align the model's scalar VALUES to yaml.safe_load (the
consumer) while keeping ruamel's round-trip tree for structure; preserve
representation of unchanged survivors in _coerce_scalar; dot-inject exponent
mantissas + map inf/nan in _fmt_float; casefold the scope predicate (re-derive
the ROOT-relative path from the resolved on-disk Path); assert math.isfinite in
to_widget_model. Each fix ships a falsifiable rejecting fixture. Full write-up
was finding #0109 (recover from git history if reactivated).

## Analysis harness — the one live debt (docs/Tier3_Design/analysis_harness.md, opened 2026-07-10)

The A–D harness + `banalyser` skill landed @507b2d2 (`src/analysis/`). Phase E, the ritornello
re-home into `src/grammar/`, is moot: E1 landed, and the ritornello Form — `src/grammar/` with it —
was cut entire at 76c3e711 (2026-09-02). One debt remains:

- **DRY debt (Phase A).** `src/analysis/io/corpus_reader.py` duplicates the note/meta SQL of
  `src/corpus/tools/build_samples.py` (`_load_notes`/`_load_meta`) -- the `.note` read
  convention -- and re-copies formatting that `src/corpus/tools/note_format.py` already owns.
  Converge both onto ONE reader that lives in `src/corpus/` (so `src/corpus/`
  -> it and `analysis/` -> `src/corpus/` -> it both hold, respecting A009), once the
  harness is proven. Until then the two MUST NOT diverge the ORDER BY
  `(rawOffset, -midiNote, rawDuration)` or the values (quantised Offset/Duration).

## Vocabulary: generate a lookup surface, and make the generator the checker

**Operator suggestion 2026-08-07**, after asking what `currency` means and finding it defined
nowhere: *"vocabulary is a wall of prose. if someone wants to know what we mean by currency, hard
to find."*

**The measurement that produced it.** Audited 26 terms in live use against all six Tier-1 docs and
the composer's guide. **Five are defined**: `occasion`, `form`, `idiom`, `axis`, `imitation`.
**Fourteen are mentioned but never pinned**: `device`, `rule`, `quality`, `ISA`, `broken_chord`,
`passing tone`, `follower`, `window`, `role`, `periodic`, `canon`, `imitative`, `spun`, `seam`.
**Seven have no normative existence at all**: `currency`, `VM`, `ladder`, `runner`, `leader`,
`holder`, `substrate` — which is precisely the vocabulary the VM is written in. `vm_implementation`
T7 is titled "join the two halves" and its entire content is *runner* and *holder*; neither word
exists in the canonical dictionary.

The words have also multiplied. For the voice carrying the figure: `carrier` (54 modules),
`lead_voice` (44), `leader` (42), `lead_role` (26), `runner` (18), `fig_voice` (17), `dux` (14).
For the other voice: `follower` (69), `comes` (64), `drone` (41), `support` (34), `companion` (20),
`peer` (16), `walk_voice` (14). Some are genuinely distinct — `dux`/`comes` are strict-canon terms,
and `drone`/`support`/`peer`/`walk` are *kinds* of companion — **but with nothing defined there is
no way to tell a distinction from drift**, which is the whole defect.

### What NOT to do, and why

- **Do not convert `vocabulary.md` to HTML.** It is Tier-1 normative and wins terminology disputes,
  so "what changed about this definition, and when" needs clean git diffs. All six Tier-1 docs are
  markdown, and it is read on nearly every session — 158 lines of markdown is cheap.
- **Do not hand-write a second `vocabulary_index.html`.** Two sources for the same words is L017,
  and every term edit would need two edits with the second forgotten. That is a doc-drift generator.
- **Do not split into one file per term.** Every section of `vocabulary.md` is a *contrast set*, not
  a list of entries — *compass · ambitus · tessitura · register* is defined by its own distinctions,
  and *material · figure · transform* by "two and only two". Splitting cuts along the axis where the
  meaning lives, and each file would restate its siblings (L017 again). Per-term **anchors** give
  the addressability the split was wanted for, without the loss.

### The build

1. **Keep `vocabulary.md` as the single normative source.** Add per-term explicit anchors
   (`<a id="term-currency"></a>` — heading slugs are unusable here: terms are not headings, and the
   current headings slugify to `#6--pitch-span-...`, embedding a section number that breaks on
   renumbering).
2. **Add the missing terms**, chiefly a new section for the realisation vocabulary — the VM's own
   nouns are a coherent set and fit the file's existing shape.
3. **Generate `vocabulary.html`** — an A-Z index over per-term anchors. Model on
   `tools/composition_guide/build.py`, which is the house precedent: it assembles the guide, links
   glossary terms to `music4dummies/*.html`, and already reports missing slugs. Stamp the output
   GENERATED or gitignore it, so nobody edits the artefact.
4. **Make the generator the CHECKER (E007).** Have it scan `src/` and the design docs for terms in
   use and report those with no definition — the automated form of the audit above, which found 21
   gaps by hand. It ships already rejecting something, which is the point of a falsifiable checker.

### Three rulings needed before the definitions can be written

Each implies renames across 50+ modules, so they are the operator's, not a drafting choice:

- Are `runner` / `leader` / `carrier` / `lead_role` one concept or several?
- Are `holder` / `companion` / `follower` one concept, with `drone`/`support`/`peer`/`walk` as its
  values?
- Does `spun` name a technique, a figure family, or an engine? It is currently all three.

**Sequencing.** Not filed as a finding — no repro, and it is an improvement rather than a defect.
Cheap to defer, and it gets *easier* after `vm_implementation` T7 joins the runner and companion
tables, because the roles become one thing in the code instead of two.

## Register ladder rungs re-draw the WHOLE chain, not the offending field (from #0342, 2026-08-28)

`apply_ladder` (`src/planner/register_ladder.py`) does `del violations` and every rung transforms
the ENTIRE span chain regardless of what actually violated. Coarse but functional (the ladder still
converges), so a deliberate re-SCOPE, not a one-line fix -- it needs the `violations` argument
(already threaded, currently dropped) to be USED to target the failing seam/span before a rung
transforms it. Split from #0342 (whose other riders landed); no repro (nothing mis-composes today),
so a todo, not a finding. Take it with the S5.4 per-voice register rework, since a targeted rung
wants the per-voice plan.

**Corrected 2026-09-15 — the spec does not ask for this; a targeted rung needs a spec amendment
first.** This entry said the spec wants a rung to "re-draw the offending field". That wording in
`register_authority_specs.md` is about FRAME feasibility, not the ladder; the ladder's own contract
there mandates today's behaviour — every rung re-solves the chain, and "the ladder never edits a
placement chain in place". Residual smell for whoever takes it: `violations` is a required keyword
every caller must pass and `apply_ladder` discards.

## Prelude-family residue from the B1b Bob panel (2026-09-16, no repro analysis yet)

Raised blind on `pedal_prelude` seeds 1–5 (master `da1806fe` + B1b; the line was retired by ear the
same day and reverted, so the bar numbers below are that line's). Each lies OUTSIDE the pedal opening,
in machinery `prelude` shares; the opening's own defect is #0415. Re-find each on a `prelude` seed and
measure it before it is a finding.

- **Locked parallel sixths for a whole sequence block.** Eb/5 bars 19–24: 54 consecutive struck
  sixths, the lower voice a note-for-note shadow of a diminished figure ("fauxbourdon wearing an
  invention's clothes"). `spun_parallel` is parallel-clean BY CONSTRUCTION, which is the complaint —
  measure the corpus's longest run of locked imperfect consonance in a two-voice sequence first.
- **The bass copies the upper voice's line.** Bb/3 bars 19–21 in parallel, bar 12 consecutive
  double octaves on the eighth beat (A5/A3 → G5/G3) with a sixteenth between; the same family as the
  already-reported see-saw octave doubling (previous Bb/4), invisible to the consecutive-vertical
  checker.
- **A degenerate walk can become an all-pedal body.** Read, not reproduced: a `motion_preludes` walk
  that closes straight after its first device (`[D.trade, D.close]`, about 1 in 10 at R 0.90) meets
  the #0207 gather deploy (about 1 in 7), which replaces the only body device with `D.pedal`
  (`device_schedule_gather.deploy_pre_cadence_gather` checks `devices[-2]` alone) — a body of
  `MIN_BODY_BARS` on a dominant pedal. Find a seed before filing.
- ~~**The invention's inversion placement is a clock, not a draw (L028 family 2).**~~ **CLOSED
  2026-09-19 by fingerprints W1/W2.** `INVERSION_DEV_PERIOD` is retired with the whole
  tension/index table: the inversion is one combination of the piece's exhibition LEDGER and it
  stands on the FIRST NON-HOME KEY ARRIVAL, whose independently constructed counter-line (#0368)
  can plant the new key's chord root where a stretto cannot. No modulus on an entry index
  survives on the entry path.

## A007 residue the fingerprints S0 session found and did not fix (2026-09-18)

Both are pre-existing duplications outside that session's scope. Neither is a defect in behaviour;
both are a second spelling of one definition, which is how two answers about one thing come to
disagree.

- **`analysis.device.extract_canon_rhythm_table._quantile` is `analysis.form.sample_spread.quantile`.**
  Same rule (nearest-rank, lower-interpolation), written twice. Deliberately NOT repointed: canon
  work is closed by operator ruling (2026-09-14) and a refactor of a canon module is exactly the
  out-of-scope diff that ruling forbids. Fold it in whenever a canon session next opens.
- **`analysis.device.detect_rules._body` duplicates `detect_devices.body_bars`.** The latter was
  made public for `tools/mine_sequence_spans.py`, which must walk the same bars the DETECT pass
  walks; `detect_rules` still carries its own copy. One line to repoint, in a session that is
  already touching the detect pass.


## Findings whose repro has expired under 2026-09-20's geometry (drain observation)

Three findings were opened this drain and none of their recorded repros still fires, on master
`4942bf69`:

- **#0472** (episode last bar crosses the voices): `invention Dm 2-bar seed 1000` -- the row the
  finding calls "reproduces on master" -- composes clean, 0 errors.
- **#0413** (transform reps loop a literal cell): `duetto C/1002` composes clean, 0 errors.
- **#0426** (a rep anchored an octave off its bounds): C/1000's prep zone no longer mismatches, so
  that piece is byte-identical across the fix. The defect was real and was fixed, but only because
  a 40-seed sweep found two OTHER seeds that reach it.

In every case the DEFECT was still there -- #0426's was fixed, #0472's and #0413's mechanisms were
re-read on the tip and stand -- so a dead repro is not evidence of a fix. What it means is that a
finding's seed-and-bar evidence has a short shelf life whenever the entry grid, the episode layout
or the walk changes, and four such changes landed between 2026-09-17 and today (#0481, #0490, W1/W2,
#0505).

Two consequences worth acting on, neither of them this drain's to decide:

- A finding filed on a composed piece should say WHAT makes the repro reproduce (the seed, and the
  plan line it depends on) rather than the seed alone, so a reader can tell expiry from a fix.
- Before working any episode- or entry-shaped finding, sweep for a live case first. Two of the three
  above cost a full sweep to re-evidence, and one (#0426) would have shipped as a silent no-op
  without it.


## The six subject-prize manifests are stale against a certifier that has moved four times

**RESOLVED 2026-09-23 -- all six frames re-swept and promoted (charter §4 W7 Outcome): stored and live certification now agree on every row (0 offsets gained or lost against 1,546). Blind Bob ranked the old and new top demos even in the top half, mean rank leaning about one place to the old.**

Rehomed here 2026-09-21 because it was recorded in exactly ONE open finding, **#0496**, and that
finding is being worked now. A `## Resolution` in an archived finding is a record, not a work
item, so closing #0496 without this entry would have retired a measured, ear-gated obligation by
accident. It has no repro and no id of its own, which is what `workflow/todo.md` is for.

**The state, so the next session need not re-derive it.** All six manifests still date from
`fd28ee68` (2026-09-17) -- verified by `git log` per file, not assumed:

    4-4_{1,2}bar_bar_{2v,2v_line,3v}/subject_prizes.yaml

The certifier they were produced by has changed **four times** since: **#0509** (lockstep),
**#0511** (suspension), **#0519** (contour) and, tonight, **#0500** -- which changes what a
FOLLOWER IS, since a delayed entry's follower now sounds its whole statement instead of two
notes of seven. So the sets those manifests record are certified against a gate that no longer
exists.

**Size of the divergence -- RE-MEASURED 2026-09-21 after #0500, and it is 16x what was in
circulation.** The old figures (49, then 98) counted only the offsets the manifests record that
the live gate now REFUSES. They never counted the far larger half: the offsets the live gate now
ADMITS that no manifest records. Both halves, every row of all six frames, rebuilt through
`pair_from_survivor` and re-run through the sweep's own `viable_stretto_offsets` /
`inversion_stretto_offsets`:

| frame | rows | offsets recorded | offsets live | gained | lost |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v`      | 500 | 172 | 568 | 437 | 41 |
| `4-4_1bar_bar_2v_line` | 512 |  82 | 541 | 482 | 23 |
| `4-4_1bar_bar_3v`      | 391 | 133 | 425 | 322 | 30 |
| `4-4_2bar_bar_2v`      | 500 |   7 | 100 |  95 |  2 |
| `4-4_2bar_bar_2v_line` | 500 |   7 |  79 |  73 |  1 |
| `4-4_2bar_bar_3v`      | 199 |   5 |  43 |  39 |  1 |
| **total**              |     | **406** | **1,756** | **1,448** | **98** |

So the divergence is **1,546 offsets**, not 98. The 98 reproduces exactly -- it is the LOST
column and it has not moved since it was measured -- but it is one sixteenth of the change.

**W7's own projection is also stale, and in the other direction.** `algorithmic_fingerprints.md`
W7 records prizes `33 / 13 / 0 / 0 / 0 -> 94 / 48 / 4 / 1 / 1` on the tail-clause relaxation.
Under the live certifier the five are **73 / 43 / 1 / 0 / 0** (and the sixth frame,
`4-4_1bar_bar_3v`, 26 -> 59). **"Every 2-bar frame is off zero" no longer holds**: two of the
three 2-bar frames are back at zero and the third holds one prize. The mover is #0509's lockstep
class, which did not exist when W7 measured -- 230 lockstep refusals in `4-4_2bar_bar_2v_line`'s
self pass alone. Prizes are a conjunction of four capabilities, so they can fall while offsets
rise; both readings are of the same gate.

**The instrument** is `tools/probe_stretto_gate.py`, verified against the live certifier at 0
disagreements over ~8k offsets.

**One thing the sweep must ALSO gate on, measured here (#0496).** The prize stratum is
developmentally barren far more often than the ordinary one: on `4-4_1bar_bar_2v` **10 of 33
prizes (30 %)** and on `4-4_1bar_bar_2v_line` **8 of 13 (62 %)** give the episode planner ONE
distinct material, against 19 % of the `subjects:` rows -- and it is the self-stretto that
carries it (36.6 % vs 15.2 % one-material with and without a certified self-delay). A re-sweep
that raises self-stretto counts 4x without gating on the zone split will make this worse, not
better. Instrument: `tools/probe_subject_zones.py`. Full analysis in #0496.

**Re-verified 2026-09-22 over all SIX frames; every number above reproduced, and the target is
narrower than it was written.** Barrenness is a 1-bar **TWO-VOICE** property, not a 1-bar one:
`4-4_1bar_bar_3v` gives one material in 1 of 26 prizes (3.8 %) and 5 of 391 subjects (1.3 %), and
every 2-bar frame in 0 -- `4-4_2bar_bar_2v` 0/500, `4-4_2bar_bar_2v_line` 0/500, `4-4_2bar_bar_3v`
0/199. So the gate binds on `4-4_1bar_bar_2v` and `4-4_1bar_bar_2v_line` alone, which are the two
frames the invention and the duetto actually draw from. On the line frame the self-delay effect is
2.7x (7 of 14 against 91 of 486).

**It is EAR-GATED, and the ear cost is to be paid ONCE.** The operator's #0519 ruling folds this
re-sweep into the W7 re-sweep for exactly that reason, so it is not a separate audition. The
sequence is: re-measure the divergence, sweep all six frames, blind Bob on the `.note`, then his
blind ranking. Full analysis: `docs/Tier3_Design/algorithmic_fingerprints.md` section 4, W7.

**The operator ruled the shape of this already** -- *"fix it, and accept re-certification"* -- and
explicitly refused *"fix only if nothing moves"*. So a sweep that moves the certified sets is the
expected outcome, not a reason to stop.


## A SIXTH pre-existing lawcheck violation that the pre-commit hook cannot see

Found 2026-09-21 by an agent whose plain-mode lawcheck exited 1 on a file it had not touched.
Verified directly here before recording.

`src/theory/grid_harmony_spelling.py` carries **five L028b3 hits** -- lines 102, 103 (x2), 230
(x2) -- all byte-identical at master and none introduced by tonight's work. The night's known
list of pre-existing violations had four (`canonical_certify.py` M008 116,
`cadence_planner_octaves.py:135` L029, `entry_planner_octaves.py:139` L025,
`tools/mine_chord_quality.py` M008 109). These five make it nine hits in five files.

**Why nobody had seen them:** the `pre-commit` hook runs `lawcheck_run.py --new-only`, which
baselines against HEAD and therefore subtracts every violation already in the branch's history.
Measured here on the same file, same interpreter:

    lawcheck_run.py src/theory/grid_harmony_spelling.py              -> exit 1, five hits
    lawcheck_run.py --new-only src/theory/grid_harmony_spelling.py   -> exit 0, silent

So a pre-ff gate run in plain mode reports violations a committer never saw, and a session that
edits this file will inherit five hits it did not write. That is not an argument for dropping
`--new-only` -- it exists because filtering by FILE blocked merges on the other parent's
violations -- but the gap should be a known quantity rather than a surprise at the ff.

No repro, no id, and it is nobody's finding: recorded here so the next session that touches
`grid_harmony_spelling.py` is not ambushed, and so the known-violations list is nine, not four.


## Master ships RED TESTS on purpose — know which, or you will think you broke them

**STRUCK 2026-09-25: the solo-line reds are gone with their files.** The cello rewrite deleted the weave, its
S4d cell path and every test that gated them (`docs/Tier3_Design/cello_prelude_passage.md` §5.5, the flip commit):
`tests/solo_line_line_test.py` (the cell path's 11 reds, #0492, which no composed note reached) and
`tests/solo_line_weave_test.py` (the weave's `[1009-F]` strand-slot reds, 2 once #0491's chord branch landed)
no longer exist, and nothing is owed on them. The register's one remaining deliberate-looking red was never
deliberate: `tests/prelude_cell_pool_test.py::check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary`,
the stale figure pool below. The history (16 reds on 2026-09-22, 14 once `s/f0491-chord` landed, the refuted
slot-0 mechanism, the no-adjacency law's trade of 95 -> 12 repeat links) is in the #0491 and #0492 records and
`workflow/completed/`; the lesson stands: **re-run a file before believing any count of its reds.**

**`tests/import_root_test.py` — GREEN at master, and this entry was stale.** Re-measured
2026-09-22 at `cfaab0bf1`: **6 passed**. The block that stood here named seven probe scripts
re-adding `src/` to `sys.path` and asked a future session to fix them. `78b1593da`
(*"fix(tools): eight probes re-added src/ to sys.path, and it is tonight's doing"*) had
already done it — eight, not seven — and this entry was never retired.

Kept as a one-line record of the lesson, which has not expired: a probe script gets written
from the shape of the last probe script, so a bad line propagates by imitation. `pytest.ini`'s
own header records that this was the third dialect of the same mistake, and why the import
root is declared once in `pyproject.toml`. **Re-run the test before believing any claim about
it** — including this one.

## A delayed entry scheduled with no room — NOW #0526, and IMPLEMENTED

The paragraph that lived here from 2026-09-22 measured the defect and could not file it, because
the operator was asleep and no finding is created without him. He granted the id the same
morning. It is **#0526**, it is `implemented`, and the measurement moved into the finding where
it belongs — including the population half this entry never had: **all six denials are the
exhibition's PILE**, `arrival`/`pile`/`trade` in three consecutive bars, never a cadence and
never the recap. Read the finding, not this.

## THE PRELUDE FIGURE POOL IS 81% STALE AGAINST THE REBUILT CORPUS -- and its test is an UNREGISTERED red

Surfaced 2026-09-22 while gating #0404/#0415, and carried rather than filed. **It is not that
session's defect and it is bigger than it.**

`tests/prelude_cell_pool_test.py::check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary`
**fails on master**, and it is NOT one of the deliberate reds. The two solo-line files the register above
named were deleted with the cello weave (2026-09-25), so this is the register's one red; re-run the file rather
than trusting any count.

**What it is reporting is true and load-bearing:**

| | cells | corpus derivation stamp |
|---|---|---|
| `data/grammars/device_schedule/motion_preludes_cells.yaml` (the LIVE pool) | **37** | `2026-08-03T17:58:17` |
| `data/mined/preludes/cell_vocabulary.yaml` (the staged slice it was promoted from) | **21** | `2026-09-21T16:14:30` |

The pool records `population: {slice: preludes, source: cell_vocabulary.yaml, vocabulary_cells: 46}`
-- so the vocabulary held **46** cells when the pool was promoted and holds **21** now. The
re-mine against the rebuilt `canonical.db` more than halved it, and the pool was never re-promoted.

**30 of the pool's 37 cells are not rows of the live vocabulary at all** (checked by
`(intervals, durations, catalog_number, ordinal)`, the test's own key): BWV 999, 850, 872, 939,
855, 865 among them. So **every prelude and prelude_arch composed today draws its figure from a
pool four fifths of which the current corpus mine does not produce.** The music is not thereby
wrong -- those cells were mined from Bach at some point -- but the provenance claim
`motion_preludes_cells.yaml` makes about itself is false, and the pool is not what its slice says.

**Why it is not fixed here.** Re-promoting is `tools/corpus/build_prelude_cells.py --slice
preludes`, and it would change the drawn figure of every prelude. That is ear-gated, and it is a
different change from the one in flight. [Corrected 2026-09-23: this said the promotion runs "from
the main checkout against the corpus DB". It does not -- the tool reads the committed
`data/mined/preludes/cell_vocabulary.yaml` and nothing else ("no RNG, no DB", its own docstring),
so it runs in any worktree; #0508's 2026-09-22 corpus section ran it read-only there and got 8
cells.]

**THE CAUSE OF THE HALVING IS `b5c6baace` (2026-09-19), NOT `924f55268`** [corrected 2026-09-23;
this paragraph said the cause was not established]. `git show <sha>:data/mined/preludes/
cell_vocabulary.yaml` counts **46 rows at `b5c6baace^`, 22 at `b5c6baace`, 21 at `924f55268`**:
fingerprints Step 0 re-mined the four slices on the 2026-09-17 corpus and took the vocabulary 46 ->
22, and #0523's re-mine then took it 22 -> 21. The paragraph below, kept as it was written, is the
check that correctly cleared `924f55268` of the 46 -> 21 and then stopped looking. Checked
2026-09-22 and the obvious hypothesis FAILED. `924f55268` (#0523's re-mine) states its own
falsifiable gate -- *"exactly two classes of number may move: BWV 873 C# major -> C# minor, and the
ruled solo-string exclusion"* -- and its decomposition says the 96-vs-102 diff is **only the six
cello preludes' own files**. Six movements cannot account for a vocabulary going 46 -> 21, which is
a drop of twenty-five, and `cell_vocabulary.yaml` is one row per source movement (21 rows / 21
distinct sources). The excluded cells the pool still carries are BWV 999, 850, 872, 939, 855, 865 --
**keyboard works, not solo strings**, so they did not leave by the ruled exclusion either.

So something besides the ruled change narrowed this vocabulary -- `b5c6baace`'s re-mine, per the
correction above. WHICH rule inside that re-mine dropped the 24 movements is still unread (its own
message records the slice re-mined, not the vocabulary's fall); the file's own `excluded` meta
moved from `{through-composed: 50}` (corpus stamp 2026-08-03) to `{no admissible figure bars: 6,
through-composed: 69}` (2026-09-21), so the new admission floor and the rebuilt corpus are the two
suspects. **Read that before re-promoting**: a re-promotion that silently inherits an
unexplained narrowing is exactly the trap this file keeps recording.

**It bears on #0404/#0415 and on anything that measures the pool.** Every variety and survivor
count taken against `motion_preludes_cells.yaml` -- including this session's -- describes the
live, stale pool. That is the right thing to measure for behaviour, and the wrong thing to quote
as "the preludes slice".

## The six-frame re-sweep now owes a FIELD as well as a gate (#0496 axis 2, 2026-09-22)

**RESOLVED 2026-09-23 -- the re-sweep writes `fortspinnung_notes` on every row; one-material prizes fall 30 % -> 15 % (1-bar) and 62 % -> 12 % (line), so the zone-split gate is not owed (charter §4 W7 Outcome).**

Added to what the ear-gated re-sweep must produce, beside the zone-split gate already recorded
above.

**`fortspinnung_notes` must be WRITTEN.** A manifest row stored `kopfmotiv_notes` and nothing
else, so `subject_dcp_render` re-guessed the spin boundary at `round(n * 0.7)` and the episode
planner spun a proportion instead of the split the subject was composed with. The writer and the
reader are built (`CatalogueEntry.fortspinnung_notes` -> `subject_dcp_format` -> the row;
`pair_export.subject_zones(spin_notes=...)` with the heuristic as the fallback), so every existing
row still renders byte-for-byte. Nothing changes until the sweep writes the field.

**Why it matters more than the refusal that was specified.** In the committed prizes of
`4-4_1bar_bar_2v` the kadenz is viable in 23 of 33 rows and the fortspinnung in only 7 -- the
REVERSE of what the composer produces, which closes on a one-note kadenz in almost every draft.
That inversion is the heuristic, not the subjects. The construction-time refusal that section 6
specified catches 1 draft in 119; the lossy manifest accounts for the rest.

## The six-frame re-sweep now has a SECOND consumer: the invention (#0496 axis 1, 2026-09-22)

**RESOLVED 2026-09-23 -- measured before promotion: 40 of 40 invention seeds (C, G, Am, Dm x 1000-1009) compose on the re-swept library (38 before), same error kinds and counts, 4 mirror strettos as before. The first run's 2 walk refusals (W1's placer, `subject_C_12_247`) did not recur on the final library.**

Recorded here rather than filed. It does not change what the sweep must DO; it changes who pays
when it lands, and that is the half nobody has costed.

Until 2026-09-22 the manifests' certified stretto sets reached only the duetto and the library.
The operator then re-opened exchange and mirror stretto for the INVENTION (reversing 2026-08-16),
so `data/genres/invention.yaml` declares `deploy_exchange: [8]` and `deploy_mirror_stretto: true`
and the invention's ledger reads `inversion_stretto_offsets` off the same stale rows.

**The scale of what the sweep will move under the invention**, from the divergence table above:
`4-4_1bar_bar_2v_line` records **82** offsets and the live gate gives **541**, and #0496 section 7
puts the live mirror-stretto certification on the invention's own frame at **292 of 512 rows
(57 %)** against the manifests' 52 (~10 %). Measured on six composed seeds after the reversal,
exactly one in six carries a mirror stretto today. After the sweep it would be roughly five in
six -- an entry PILE in most invention seeds, not one in ten.

So the re-sweep's ear cost is now a TWO-GENRE cost, and the blind ranking that gates it must hear
inventions as well as duetti. It also raises a plan-feasibility question nobody has measured: a
mirror stretto lands at `far_point_pile`, `pile_floor()` rises with every certified offset, and
`development_placer._blocks` REFUSES a walk whose far point cannot seat the pile [2026-09-23:
since W1's layout settle the conditioned draw (`development_draw`) rejects it: the far point's key
area must seat the owed pile plus an episode beside its panels (`development_spread.panel_caps`,
`development_tiler.lay_out`)]. The duetto
affords that on a 44-50 bar body; the invention has 30-40 (`formal_planner.GENRE_BARS_RANGE`).
**Measure the refusal rate over invention seeds BEFORE promoting the swept frames**, or the sweep
will be judged by the seeds that survived it.

## The stretto certifier admits an offset that PARALLELS once the follower is complete

**RESOLVED 2026-09-23 -- root-caused wider than this entry guessed: the certifier judged only the statements' overlap and never the leader's companion tail over the overhang or its join; it now judges the rendered window (`counterpoint.stretto_tail.lead_line`), fixture `tests/stretto_rendered_window_test.py` (charter §4 W7 Outcome).**

Found 2026-09-22 while gating #0526, and carried rather than filed (no finding without the
operator). **It is not #0526's defect and #0526 must not be blamed for it**, but #0526 is what
made it visible, so it has to be written down before the connection is lost.

`duetto G/1007` bar 23 is a `mirror_stretto@3/8`: leader v1 from offset 22, follower v0 from
22.375. At offsets **22.75 and 23.0 the two sound the SAME PITCH** — B3/B3 then D4/D4 — which
the checker reads as parallel unisons, and which blind Bob named on his own in a two-line
first-pass observation.

**The first of those two unisons is byte-identical at master.** It was always there. What was
NOT there is the second, because the follower was cut dead at 23.0 by the very truncation #0526
repairs — so the parallel needed two consecutive verticals and only ever had one. The fault is
REVEALED, not caused, and the numbers say so: the unison at 22.75 is present in both trees.

**The seat search cannot fix it.** The two voices coincide in PITCH CLASS, so every octave
reseating turns the unison into an octave and `parallel_perfect` fires either way. The search
already ranks on `warning_count` (second term, after errors) and already sees the complete
follower, because the candidate is now rendered with its overhang — so it picked the least-faulty
of its 36 seats with better information than it had before. Do not reach for the seat; that is
the knob the method forbids.

**So the defect is in what the CERTIFIER admitted.** It proved the pair legal at 3/8, and until
#0500 and #0526 the follower's tail never sounded — so no rendering could ever contradict it.
Now one does. The likely shape: the certified window and the rendered window disagree about the
follower's last notes. This is adjacent to the stale-manifest debt already tracked in
#0496/#0497/#0500/#0509/#0511 (all six `subject_prizes.yaml` still date from `fd28ee68`, and the
re-sweep is EAR-GATED and folded into W7) but it is NOT the same thing: that debt is about
offsets going stale, this is about an offset that was wrong when it was certified.

Worth the operator's ruling on whether it earns an id, since the re-sweep it implies is the
ear-gated one that is already owed.

## A Bob BLOCKER on capriccio_fugue Dm/1000 handed to the lane that owns it (2026-10-09)

**Status 2026-10-10:** b22 is FIXED (toccata_implement.md S4q, `113318c40`: SPLIT ornaments one outer line). **b23
remains** -- the top's half bar ends on E6 held over F and no step resolves it: the TOP cause class of S4k (54 of 109
held half bars; the cells fixed before the head search), which S4k records as a wall. It is that lane's.
**Narrowed (2026-10-10): it is a SEAM, not inside the body.** b23 is the chordal body's LAST strike; the approach
starts b24. At the last strike `chordal_heads.ChordalRequest.after(k)` is the approach's first slot, and
`chordal_figure.resolvable` passes E6 because a step resolution (D, in the approach's G minor) EXISTS -- inside the body
`chordal_suspend._resolves` then holds the next head to that step, but across the seam nothing does: the approach's
runner (`realizer.support_beats.candidates`, its first head the triad tone in its WINDOW nearest the arch from
`SupportPlan.lead_from`) takes B-flat5, D6 evidently outside its window, so E6 leaves by a tritone. The fix: the
runner's first head resolves the body's last dissonance by step (S6i.5's hard rule, across the seam), or the body's last
strike refuses a dissonance whose resolution the approach's window cannot sound.
**A wall, measured (2026-10-10):** the runner's window is Bach's mined bound -- 2-18 semitones over its support
(`SupportPlan.window`, S6c.4: 58/58 attacks) -- and over the approach's held inner parts D6 lies above it, so the runner
cannot resolve E6 without leaving a measured Bach rule; and the body is planned BEFORE the approach's support exists, so
its last strike cannot know which resolutions the approach will reach. Either fix needs the planning ORDER changed (the
body's last strike and the approach planned together): S4k's class of wall, the capriccio lane's design.

Recorded in `docs/Tier3_Design/toccata/toccata_implement.md` S4l ("The remaining BLOCKERs, weighed"). It lies in bars
the operator auditioned and approved ("both approved", `capriccio_fugue_Dm_1000_chordal`), so it is not owed against
his ear; it is a cause its lane may want. Compose: `tools\capriccio_fugue.py --home-key Dm --seed 1000
--fugue-seed 1000 --fugue-consort harpsichord4_woven`. (Its companion, b40's CS2 head, was resolved in the weave:
S4p.)

- **The capriccio's chordal body (capriccio lane, S4k/S4n): Dm/1000 b22-23**, named by Bob in four blind reads. b22
  beats 1-2.75: track 0 (C6 D6 C6 Bb5 ...) and track 3 (F3 G3 F3 E3 ...) in identical rhythm a twelfth apart, twelve
  notes of outer-voice parallel twelfths over held C4/A3. b23 beats 3.25-4: E6 held a major seventh over bare F2/F3/F5,
  left by a tritone. A note to the capriccio-cleanup session expired undelivered (its permission mode differs).
  **Still present on master 08a59f12f** (after S6t/S6u), and located: the capriccio trace's `L2s idea bars 21-23:
  COUNTER at 1/16, split ... (BWV 911/2)` -- the chordal search realised that idea's bass as the top's figure a twelfth
  below, and its own checker read logs six `parallel_perfect` warnings in b22 alone (soprano and bass, C6/F3 -> D6/G3
  ...), which the search's costs (`planner/chordal_cost.py`, `chordal_bass.py`) accepted. Bob's focused read (b20-24):
  both BLOCKERs confirmed. **Bob's remedy, in his own words:** b22 *"Put the left hand in tenths"* (contrary or
  tenths, not the top's figure a twelfth down); b23 the E6 prepared and resolved by step, not held over bare Fs and left
  by a tritone. Two cross-session notes to the capriccio sessions were held undelivered (permission modes differ).
  **Narrowed further:** not the answer role (`CellRow.answered` is Bach's exchange) but the idea's rhythm DEVICE,
  `split` (`planner.rhythm_devices`, applied by `idea_plan` to every half bar of the idea): it re-times BOTH outer lines
  alike -- every note becomes note, upper neighbour, note in the top and the bass (C6 D6 C6 over F3 G3 F3) -- so where
  the two lines step in parallel underneath, the device makes identical decorated runs a twelfth apart. The design
  question is the lane's: a device decorating one part against the other's plain line (Bach's diminution against a
  plainer counterpart), never both at once.
