# Cadence design notes — the catalogue build spec (finding #0071, extended)

The research reference is `docs/Tier6_Reference/cadences.md` (the function ×
realisation × decoration × strength catalogue, §8 grid). **This doc is the
locked build spec**: which catalogue cells ship, by what mechanism, with what
checkers, and what is deferred and why. The renderer/planner contracts are
`docs/Tier4_Specs/cadence_renderer.md` and `cadence_planner.md`.

## The defect this build fixes

Operator audition (`D:/Downloads/serenda_audition`, minuet/periodic, seeds
13/42/3331): *"the interior cadences are all the same and seem a bit
heavy-handed whilst the final cadences seem a bit weak."* Both are real and
share a root — the three cadence axes (function / realisation / decoration) are
collapsed, so decoration does not taper with position and the final has no
stronger landing than an interior joint. Grounded in code
(`cadences.md` §9 + the subsystem map):

1. **Interiors heavy + same.** `cadence_tells` is a total, seed-free function of
   `(type, strength, is_triple)`: any authentic cadence at strength ≥4 fires
   `suspension-4-3` **and** `cadential-trill` (+ `hemiola` in triple). The
   interior `double-bar`/`section-end` slots are strength 4 — so an interior
   close wears the **same full ornament stack as the final** (strength 5). The
   realisation `variant % len` lever has tiny divisors, so it barely varies.
2. **Finals weak.** No PAC template lands the tonic on a downbeat as a full-bar
   note (in 4/4 *none* do; in 3/4 only `composta`/`grande`, which are not the
   preferred final draws) — finals land a half-note on beat 2/3. And
   `_octaves_for` seats the final bass relative to the soprano (`sop_min - 16`),
   in the arc's *raised* final-bar register (`end_centre = centre - span/8`), so
   the close grounds around middle C, not a low root.

The cure is the catalogue's core principle: **decoration tapers with strength;
the final lands grounded on a downbeat; interiors breathe.** (`cadences.md`
§2 punctuation hierarchy, §6 decoration grading.)

## Scope — what ships, staged

The catalogue is large; shipping unplaced types is the PLAGAL anti-pattern
(`cadences.md` §9 — a type carried in the policy that no model places and the
renderer cannot spell). So this build ships the cells that (a) fix the audited
defect and (b) are placeable + renderable + spellable **without** a harmonic-grid
change or a form-length change. The rest is staged with explicit reasons.

### P1 — must ship (fixes the audited defect; all within the existing 2-bar span)

**P1.1 — Taper the decoration (de-heavy + de-same interiors).**
- `cadential-trill`: `min_strength` 4 → **5** (final-only). Interior authentic
  cadences lose the trill → lighter.
- `hemiola`: `min_strength` 4 → **5** (final-only). Stays *wired-but-inert*
  (realisation still deferred, see P3) — it only *tags* the final now.
- `suspension-4-3`: unchanged (`min_strength` 3) — the gentle 4-3 suspension is
  tasteful at interiors, not heavy.
- Net taper: interior authentic close = **4-3 suspension only**; final =
  **4-3 + trill** (+ hemiola tag). Pure `policy.yaml` change.

**P1.2 — A grounded, downbeat final (fix weak finals).**
- New template **`cadenza_finale`** (2 bars, both `3/4` and `4/4`): the tonic
  lands on the **downbeat of the resolution bar** for a **full bar**
  (dotted-minim in 3/4, semibreve in 4/4), with the cadential trill on the
  approach (over the dominant), not on the tonic. It opens on its pre-dominant
  (bass degree 4) → added to `CADENCE_TEMPLATES_SELF_PREPARED` so it inherits
  the #0053 no-double-prep guard.
- Wired first in the PAC `realisation` menu gated `requires_tell:
  cadential-trill` + `min_strength: 5` → reachable **only at the final** (the
  only strength-5 slot). Interiors never see it; the final prefers it. This is
  what makes the final differ from — and outweigh — every interior joint.

**P1.3 — Ground the final bass low.**
- `_octaves_for` gains an `is_final` flag (threaded from `build_cadence_spec`'s
  `slot == CADENCE_SLOT_FINAL`). For the final only: lower the bass register
  floor toward `bass_inst.sounding_low` and set `bass_target` toward the bottom
  of the bass compass, **keeping** the no-crossing cap (`sop_min - 1`) and
  treating the #0038 spacing ceiling as the warning it is (a grounded low root
  under a resolving soprano is idiomatic). Pure planner, deterministic (A005);
  no renderer change. New module-private constant in `cadence_planner.py`
  (minimal scope by reach — single function).

**P1 outcome:** interior = `composta`/`doppia` (4-3 suspension, **no trill**),
varying across seed and type (IAC/PAC); final = `cadenza_finale` (downbeat,
full-bar tonic, grounded low bass, trill on approach). The audited inversion is
corrected.

### P2 — breadth, this build *iff* P1 verifies clean (still 2-bar span) — IMPLEMENTED

**P2.1 — Cross-seed final variety. DONE.** A second strength-5 final realisation,
`cadenza_piana` — the mi-re-do plain scalar descent (`4-3-2-1`, opened on 4 so the
first note is a consonant octave over the bass's pre-dominant degree-4 downbeat)
vs `cadenza_finale`'s do-ti-do trill-turn (`cadences.md` §5.8 names exactly these
two stock final soprano clausulae). Both are `requires_final: true,
min_strength: 5`; when both are available `realise` picks `variant % 2`, so the
final varies across seeds (confirmed: minuet seed 13 → piana, seeds 42/3331 →
finale). Both land downbeat + full-bar + grounded.
- **As-built deviation: `requires_major` gate (new declarative policy field).** A
  pure 2-voice scalar descent carries no raised leading tone, so in minor it would
  sound a hollow aeolian dominant (#0045). `cadenza_piana` is therefore gated
  major-only; minor finals keep `cadenza_finale` (whose 2-7-1 turn voices the
  cantizans). Confirmed: chaconne_Am (all seeds) → `cadenza_finale`, byte-identical
  to pre-P2. `realise(...)` gained an `is_minor` param; no new RNG draw (A005 draw
  count/order preserved — minuet_42/chaconne_Am goldens + the CP-SAT model snapshot
  are byte-identical; only major finals whose `variant` is odd changed).
- **Open observation (operator ear): the high-tonic registral leap.** Both finals
  seat the final tonic high (C5) because the arc's raised final-bar soprano register
  floor excludes C4; `cadenza_finale` fills the ascent with the cantizans turn,
  `cadenza_piana` leaps up a m7 (D4→C5). The 4-3-2 descent is stepwise but the
  resolution is a registral lift, not a step down. Seating the final tonic lower
  (a smoother, more grounded close, applies to *both* finals) is a shared-register
  question beyond P2's second-clausula scope — deferred to the operator's ear.

**P2.2 — Interior realisation breadth. CONFIRMED (composta/doppia); IAC-on-5
DEFERRED.** The post-taper interior authentic menu already yields ≥2 genuinely
distinct light gestures across seeds: `cadenza_composta`/`cadenza_doppia` × IAC/PAC,
all trill-free (confirmed in the audition traces — every interior carries
`tells=suspension-4-3` only). The optional soprano-on-5 IAC degree variant
(`cadences.md` §4.2b) is **deferred**: it is a renderer degree substitution, but
varying it by seed needs either a new RNG draw (forbidden — A005 draw-order must be
preserved) or a new `CadenceSpec` field driven off the existing `real_variant`,
plus golden churn. The composta/doppia pair already meets the "≥2 distinct light
interior gestures" bar, so the IAC-on-5 is a P3-adjacent nicety, authored when
needed.

P2 stays span-2: no `_bars_for_type` refactor, no `_cadence_bar_protos` change,
no form-math change — so periodic/variation invariants are untouched.

### P3 — partly shipped (the grand final); the rest deferred, with reasons

- **Template-driven span + `cadenza_grande` (3-bar final). DONE (operator chose
  this slice).** `_bars_for_type` is gone: span now follows `template.bars`
  (`build_cadence_spec`), so 1/2/3-bar cadences flow through one path. The grande
  is wired as a THIRD final clausula (finale/piana/**grande**, `variant % N`),
  `requires_final: true, requires_major: true` (its pure 6-5-4-3-2-1 descent has
  no raised leading tone, so minor keeps `cadenza_finale`; the all-minor
  variation/chaconne therefore stays 2-bar without a model gate). As-built notes:
  - The shipped `cadenza_grande` template was **re-authored** (the old placeholder
    didn't land the tonic on the downbeat and carried strong-beat dissonances).
    New shape: the bass shadows the descent in parallel thirds (4-3-2 under
    6-5-4), then holds the dominant under 3-2; tonic full-bar on the resolution
    downbeat; every strong beat consonant in both metres.
  - New `_cadence_bar_protos` branch for `cadence.bars == 3` (PD build | held
    dominant | tonic — the dominant resolves AT the barline, not held into the
    resolution bar as the 2-bar shapes do).
  - Grande renders **without** the added suspension (`_NO_SUSPENSION_TEMPLATES`):
    a 4-3 over its degree-3-on-the-dominant would re-attack a strong-beat 7th
    (the 727ea56 trap).
  - **Descent seating** (`_DESCENT_FINAL_TEMPLATES`): the grande floors its
    soprano register at the instrument bottom and anchors the top at the band
    apex, so the long descent flows unbroken to a low-mid grounded tonic instead
    of folding the tail up an octave when the arc's raised final register cuts off
    the bottom. (piana keeps its operator-approved P2 seating.)
  - Form asserts relaxed: periodic FINAL may span 2 or 3 (medial stays 2);
    variation stays 2 (message explains the major-only grande can't reach the
    all-minor grounds). `validate_cadence_invariants` / `formal_plan.als` split
    the old `PAC_IAC_DC_SpanTwo` into `PAC_SpanTwoOrThree` + `IAC_DC_SpanTwo`.
- **`cadenza_semplice` / `comma` (1-bar light interior). STILL DEFERRED** (the P3
  slice shipped was grande-only). The 1-bar V|I grid already exists (the
  resolution proto), but it still needs a *placement* design — which slot a light
  authentic breath fills in a binary minuet / a prelude (the CS fugue is OOS) — and
  its own audition. Author next.
- **Hemiola realisation** (the metric 2+2+2 reshape) — crosses the cadence's
  harmonic-grid half-bar split; its own audition (kept tagged, P1.1).
- **Suspension-type differentiation** (7-6 / 9-8 distinct preparation) — the
  renderer collapses all suspension types to a +1-step prep; the distinction
  needs the post-v1 harmonic grid.
- **Plagal coda** — extends the piece past the final close (a form-length
  change). `PLAGAL` is *removed from the policy comment cruft* this build (it is
  unrenderable today — see Cleanup) and re-introduced only with placement.
- **Evaded / abandoned as stamps** — already realised as the budget's
  passing-modulation demotion; a true evaded stamp needs progression-restart
  logic, not a template.
- **Converging HC, contrapuntal/inverted IAC, compound & duple metres** —
  converging (#4→5) and inverted IAC carry chromatic-warrant / inversion risk in
  `_cadence_bar_protos` + `raised_from_chord`; compound metres (6/8, 9/8, 12/8,
  2/4, 3/8) are not emitted by any current genre (and `is_triple = metre[0]==3`
  is wrong for them — fix when a dance genre lands). Author when needed.

### Cleanup (this build, with the change)

- Remove the dead `coda`/`PLAGAL` entry from `policy.yaml` `by_position` (it is
  unrenderable: not in `CADENCE_TYPES`, no template, no `_cadence_bar_protos`
  branch — it survives load only because no model places it). Re-add with P3.
- Fix the `cadence_budget` docstring drift: divisor is **14**
  (`CADENCE_BUDGET_BARS_PER`), not 10 (`cadence_planner.py`).
- The vestigial constants `CADENCE_DOPPIA_MIN_TENSION`,
  `CADENCE_TRILLATA_MIN_TENSION`, `CADENCE_STRENGTH_FINAL`, and the three
  `CADENCE_TELL_*` name-mirrors have **no non-test src consumer** (the live tell
  names are the YAML keys). Leave them (tests import the tell names); do not
  extend them — type/tell selection lives in `policy.yaml`.

## Mechanism — the three axes (unchanged shape, retuned)

The policy is data (`data/cadences/policy.yaml`, `templates.yaml`), loaded +
validated by `src/cadence/cadence_policy.py`. Three orthogonal axes:

1. **structure → slot** (`assign_slot`, by `is_final`/`is_medial`/tension).
2. **slot → (strength, type)** (`cadence_for_slot`; a seeded `variant` picks the
   type; PHRYGIAN filtered out in major).
3. **type + strength + metre → tells → realisation** (`cadence_tells` then
   `realise`; a second seeded `variant` picks the template). **This build retunes
   the tell gates (P1.1) and the PAC realisation menu (P1.2/P2.1) so the
   decoration tapers and the final outweighs the interior.**

Placement is owned by each model's `plan_spine` (the `slots_by_model` table is
parsed + cross-validated but `slots_for_model` is never called — placement is
hardcoded per model). Periodic places `double-bar` (medial, str 4) + `final`
(str 5); imitative/figuration place `final` + tension-mapped interior slots;
variation places only `final`.

## Determinism, guard, and the audition gate

- **A005.** All variation is the planner's two `cadence_rng.randint(0,
  _VARIANT_MAX)` draws per cadence (type, then realisation), in bar order then
  the final. **Preserve the draw count and order** — `_octaves_for` and the
  renderer stay RNG-free. P1.3/P3 are pure deterministic octave changes. P3 adds
  no draw: a third final candidate only widens the existing realisation draw's
  modulus (`variant % 2` -> `variant % 3`), which remaps some major finals (e.g.
  `minuet_C_42` finale -> piana) -- intentional.
- **Intentional musical change.** P1/P2/P3 change the engraved `.note` of the
  in-scope guard inputs (P3: `minuet_C_42`; `prelude_C_42`/`chaconne_Am_42`
  unchanged by P3). This is intentional. Regenerate the goldens **in the same
  commit**:
  `SERENDA_REGEN_GOLDENS=1 python -m pytest tests/byte_identity_guard_test.py`.
- **CS/CP-SAT is OUT OF SCOPE (operator ruling 2026-06-30).** The shared cadence
  engine also moves the imitative/`full` `.note`, but those genres run on the
  CP-SAT countersubject solver and are parked: their byte-identity goldens, the
  `cs_byte_identity_guard_test`, and the `cs_solver_model_snapshot` golden +
  test are **deleted and not regenerated**. The main guard pins only the three
  non-CS composition models (periodic/variation/figuration). Re-add an imitative
  input when CS returns.
- **Ear-gate (operator).** This is an ear-gated texture change: finish on the
  `s/cadence-catalogue` branch, **render the audition set to `D:/Downloads`, do
  NOT merge** until the operator auditions. The audition set is the **non-CS**
  genres: `briefs/minuet_probe.yaml` (periodic, the audited defect),
  `briefs/prelude_probe.yaml` (figuration, the 4/4 span cross-check — replaces
  the now-OOS invention/full), and `briefs/chaconne_am.yaml` (variation, the
  final-grounding + minor-gate check), seeds 13/42/3331 to
  `D:/Downloads/serenda_audition`. Render against the baseline (melody-core gate
  off) to isolate the cadence change.

## Falsifiable checkers (every validator ships a fixture it must reject — E007)

1. **Template internal-parallel sweep** (extend `check_no_template_carries_
   internal_parallels` in `tests/cadence_renderer_test.py`): auto-covers
   `cadenza_finale` (both metres, ±suspension, major/minor). **Reject fixture:**
   a `cadenza_finale` variant whose bass doubles the soprano (parallel octaves)
   → `_stamp_parallel_faults` non-empty.
2. **Final-landing checker** (new, `tests/cadence_renderer_test.py`): render a
   FINAL `cadenza_finale` and assert the tonic note's `onset` is the resolution
   bar's downbeat (`onset == bl*(bar-1)`) and its `duration == bar_length`.
   **Reject fixture:** a template whose final tonic lands off the downbeat → the
   assertion fails.
3. **Tell-taper checker** (new/extend `tests/cadence_policy_test.py`): assert
   `cadence_tells` returns **no** `cadential-trill` at strength 4 and **does** at
   strength 5 (authentic, triple + duple). **Reject fixture:** a `_VALID`
   mutation setting `cadential-trill.min_strength: 4` → the "no trill at
   interior" assertion fails.
4. **Final-bass-grounding checker** (new, `tests/cadence_planner_test.py` or
   periodic test): build a FINAL spec and assert the final bass MIDI is within a
   small margin of `bass_inst.sounding_low` (grounded), and a non-final
   (`double-bar`) bass is not. **Reject fixture:** disable the is_final branch →
   the grounded assertion fails. Also assert no `voice_crossing`/`range` error
   from `check_piece` on the grounded stamp.
5. **Self-prepared-registration checker** (new static test): every template
   whose bass `degrees[0] == 4` is in `CADENCE_TEMPLATES_SELF_PREPARED`. **Reject
   fixture:** a pre-dominant-opening template omitted from the set.
6. **Byte-identity guard** falsifiability self-test is already present
   (`check_guard_rejects_one_byte_mutation`); the regen step above is the
   intentional-change path.

## Acceptance

Bob (perceptual, from the rendered `.note`/`.mid`): interior medial reads
lighter than before (no trill turn) and varies across the three seeds; the final
lands on the downbeat, sustained, on a low-grounded bass, audibly stronger than
the medial. Chaz (architectural): the taper + final differentiation come from
the policy tables + a single planner octave branch, no new RNG, A005 preserved,
guard regenerated in-commit, every new validator ships a reject fixture. The
operator auditions the rendered set before any merge.
