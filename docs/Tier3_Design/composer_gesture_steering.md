# Composer-gesture steering — design spec

- **Status:** design, not yet implemented
- **Date:** 2026-06-21
- **Branch:** `claude/gesture-extraction`
- **Supersedes:** the hard allow-list of `affect_gesture_admission.md` (#0027) —
  the affect-owned `allowed_gestures` mechanism is removed and replaced by a
  computed, *soft* mode/archetype congruence steer (this doc, §4).
- **Does not touch:** the D013 realised-parallel protection
  (`countersubject._cs_realised_clean` / `generate._pair_statement_faults`,
  #0028/#0032). That stays hard and is independent of everything here.

---

## 1. Problem

Two defects in the current head-gesture path:

1. **Admission is a hand-authored hard gate.** Each affect YAML carries an
   `allowed_gestures:` list (`data/rhetoric/affects/*.yaml`); a gesture is
   admitted iff its name is in that list (`kopfmotiv.py:156`,
   `brief_resolver.py:193-207`). The list is a *musical-taste artifact* (#0027)
   that someone maintains by hand, it barely renders anything in practice
   (#0027/#0028 funnels: 1–2 gestures reach output across the batch), and it
   collides with any swapped pool — a mined pool whose names differ trips the
   resolve-time assert (`affect 'Full': allowed_gestures names 'scalar_run_4',
   not a head gesture`).

2. **The mining is Bach-only and asymmetric.** `run_mine_heads.py` scores
   Bach openings against a *pooled* baseline and emits one
   `out/mined_head_gestures.yaml`. Bach is filtered to imitative-genre pieces
   (`BACH_IMITATIVE_LIKE`, a `sourceFile LIKE` filter); every baseline composer
   is mined unfiltered. There is no per-composer vocabulary, and the provenance
   keeps only one example occurrence and no key/mode habitat.

The goal: steer subject generation toward a **chosen composer's** idiom and the
**piece's affect/mode**, using vocabularies *computed from the corpus* rather
than hand-listed — and do it by **steering, never dictating**.

## 2. Principles (binding)

- **Steer, not dictate.** Every affect/mode influence is a *soft bias* that
  re-ranks legal candidates. Nothing here adds a hard gate; the one hard gate
  that exists (the allow-list) is removed. (D010 prevent-not-detect; L003
  no hard reject on a soft property.)
- **Compute from the corpus, don't hand-list.** Admission lean is derived from
  each gesture's mined habitat, not a per-affect name list. (D005.)
- **Affect suggests; operator forces.** The affect proposes a key/mode palette;
  the operator may override to any key/mode. (Mirrors steer-not-dictate at the
  brief level.)
- **Chromaticism is best-effort, not rigour.** Habitat *routes* a chromatic
  gesture toward minor/lament affects; the realisation stays diatonic. The
  *passus duriusculus* itself is NOT reproduced (would require chromatic degrees
  in the seed + CP-SAT model — explicitly out of scope, §8).
- **Determinism.** All steering is deterministic — CP-SAT objective terms /
  selection-time scoring, no RNG in realisation. (A005.)

## 3. Two identity axes

A head is steered on two orthogonal axes:

| Axis | Mechanism | Hard/Soft |
|------|-----------|-----------|
| **Composer** | selects *which* `<composer>_head_gestures.yaml` is the active pool (`SERENDA_HEAD_GESTURES`) | hard *selection* (you compose in one composer's idiom) |
| **Affect + mode** | soft congruence bias *within* the chosen pool, on the existing `GESTURE_POOL_BIAS` channel | soft steer |

Composer is a file choice, not a weighted steer. Affect/mode is the only weighted
term. The tail (§5) follows the chosen head + affect by the same soft logic.

---

## 4. Work items

### Phase 1 — Miner enrichment (data) — `gestures/`

**1.1 Uniform extraction across composers.**
Delete `BACH_IMITATIVE_LIKE` and the Bach-only filter path; mine *every*
composer (Bach included) with the same rule — the opening of every piece
(`like_patterns = None`). Bach loses its privileged genre filter; its
vocabulary will now include non-imitative openings. This is accepted: it makes
all composers comparable by construction and removes the asymmetry.
- Files: `pipeline/constants.py` (remove `BACH_IMITATIVE_LIKE`),
  `run_mine_heads.py` (`collect_scored` / `_mine_db` calls).

**1.2 Per-composer split.**
Emit one file per composer: `out/bach_head_gestures.yaml`,
`out/scarlatti_head_gestures.yaml`, … Each file is *that composer's* openings,
**ranked by distinctiveness vs the pool of all the other composers**. The
distinctiveness score is per-file ranking/provenance only — it does not need to
mean anything across files. Selecting multiple composers in the lab yields the
**union** of their vocabularies.
- Generalise `collect_scored`: loop composers; for each target, baseline =
  pool(all others); score; emit `<composer>_head_gestures.yaml`.
- Entry name prefix becomes `<composer>_<archetype>_<direction>_NN`.
- Files: `run_mine_heads.py`, `pipeline/emit.py` (`write_candidates`).

**1.3 Full provenance: key, mode, all occurrences.**
The miner already *computes* the key per piece (`fastload._key_for` → `Key`,
which carries `tonic: int` and `mode: Mode`) and discards all but the
scale-degree mapping. Carry it through:
- `mine.Occurrence` gains `tonic: str`, `mode: str` ("major"/"minor"), and a
  per-window `chromatic: bool` (count via the `accidental` already returned by
  `key.pitch_to_scale_degree` in `mine._diatonic` — nonzero ⇒ chromatic).
  Thread `(tonic, mode)` from `PieceOpening.key` into each `Occurrence`.
- `mine.MinedFigure` gains aggregates: `mode_distribution` (Counter
  minor/major), `key_distribution` (Counter of tonic), `chromatic_fraction`.
- `emit._entry` **replaces the single `example` with `examples`** — every
  occurrence (bwv, source_file, bars, clean, tonic, mode), sorted by
  (piece_id, first_bar) for reproducible YAML — and adds a `habitat` block
  (`mode_distribution`, `key_distribution`, `chromatic_fraction`).
- Update the emit header comment (it currently references
  `provenance.example`) — doc-drift law.

**1.4 Tests (falsifiable).**
- A figure whose occurrences are all minor-key sources emits a minor-weighted
  `mode_distribution`; a major-only figure, major-weighted. (Reject a fixture
  that mislabels mode.)
- `examples` lists *all* occurrences, not one.
- Per-composer files are emitted and a known Bach-distinctive shape lands in
  `bach_head_gestures.yaml`, not in another composer's file.

**Emitted entry schema (after 1.3).** Provenance keys are composer-agnostic
(`occurrences`, not `bach_occurrences`) because every composer's file uses the
same emitter; entry names carry the composer prefix instead. One file per
composer: `out/<composer>_head_gestures.yaml`.
```yaml
bach_chromatic_descending_07:
  archetype: chromatic            # from real source pitches, pre-reduction
  interval_types: [step, skip]    # diatonic-reduced contour
  rhythm: [1/8, 1/8, 1/8]
  force_direction: descending
  character: null                 # operator may label
  metre_filter: null
  provenance:
    occurrences: 3                # in the target composer
    pieces: 3                     # distinct target-composer pieces
    notated_occurrences: 2        # how many were exact on the 1/32 grid
    rhythm_source: notated        # notated | coarse_fallback
    baseline_occurrences: 0       # in the pooled others
    freq_per_1k: 0.42
    freq_baseline_per_1k: 0.0
    distinctiveness: 1.42
    rank: 4.27
    habitat:
      mode_distribution: {minor: 3, major: 0}
      key_distribution: {Dm: 2, Gm: 1}   # most common first
      chromatic_fraction: 1.0
    examples:                     # ALL occurrences, sorted by (piece, first_bar)
      - {bwv: BWV780, source_file: ..., bars: "1-1", clean: true, tonic: F, mode: minor}
      - ...
```

### Phase 2 — Consumer steering (generation)

**2.1 Remove the allow-list entirely (steer-not-dictate).**
The `allowed_gestures` hard gate is deleted, not regenerated:
- `kopfmotiv.py:156` — remove the `if seed.name not in brief.allowed_gestures:
  continue` gate (+ the docstring at :76). All seeds are admitted, still subject
  to the hard e/f/g legality and the D013 statement walk.
- `brief_resolver.py:193-207` — remove parse/validate; `:356` etc. pass-through.
- `common/domain.py:345` — remove the `allowed_gestures` field.
- `generate.py:744`, `sg_constants.py` — comments/messages mentioning it.
- 9 affect YAMLs (`freude/full/klage/majestaet/sehnsucht/seufzer/stolz/
  zaertlichkeit/zorn`) — remove the `allowed_gestures:` blocks (Edit, not
  Python — CRLF).
- Tests: `brief_resolver_test.py` (the 4 allow-list checks),
  `sg_gestures_test.py` (the param + membership tests). Update/remove.
- Docs: `affect_gesture_admission.md`, `subject_gestures.md`,
  `data/rules/sg_tunables.yaml:92` comment — update (doc-drift law).
- **Risk (verify):** the allow-list also incidentally *narrowed* what reached
  the D013 walk. Removing it admits more gesture-born pairs → more may drop to
  enumerated subjects (loud WARN already exists, #0028 ask 2) and feasibility
  per seed may shift. This cannot surface a D013 fault in output (that gate is
  hard and downstream). Run the full suite + a compose smoke (seed 13, the old
  `Full` affect) after removal.

**2.2 Composer = pool selection.**
The active pool file is chosen via `SERENDA_HEAD_GESTURES` (already honoured by
`gestures._GESTURES_PATH`). The lab gesture-pool panel selects composer(s);
multiple → union. No weight; it is a selection.

**2.3 Affect/mode congruence — the soft steer.**
Add a congruence term to the gesture seed's score on the existing
`GESTURE_POOL_BIAS` channel (`sg_constants.GESTURE_POOL_BIAS`,
env `SERENDA_GESTURE_POOL_BIAS`). For each admitted gesture seed, compute a
congruence in [0,1] between the **piece's resolved mode** (§6) and the gesture's
mined `habitat.mode_distribution` (+ optionally `archetype` vs the affect's
`archetype_bias_refinement`, and `chromatic_fraction`), and add
`congruence × weight` to the score.
- Signal source = **(a)** piece mode + affect congruence (chosen over the
  distribution-ruler and raw-idiom options). Reads `habitat.mode_distribution`.
- It re-ranks; it never gates. A lament-habitat gesture *can* still surface in a
  joy piece if it wins on everything else — that is steer-not-dictate, and
  acceptance is by ear per piece.
- **The weight is a taste knob**, not in the data — a new tunable, audition-set.

### Phase 2 (tail) — gentle tail congruence

**2.4 Tail steering — soft cost in the continuation close.**
Tail *mining* is ruled intractable (no subject-end segmentation; recurring-
pattern problem; no vocabulary slot). Instead, add a **low-weight soft cost term
to the continuation solve's objective, scoped to the closing region** (the last
few events approaching the cadence), biasing toward a close congruent with the
chosen head + affect (contour-direction / register / mode-character). It
re-ranks only closes the cadence already permits — D012/D013 stay hard — so it
is **subtle by construction** and correctness-safe.
- Pattern precedent: the line-span soft cost (#0027 Move 4, R014 slot) and the
  #0032 selection-time "score-and-pick-best" filter.
- Injection point: the closing region of the continuation/CS solve — **to be
  located precisely during implementation** (`solver.py` /
  `countersubject.py`); it is NOT `episode_renderer.py`'s free tail (a different
  "tail").

### Phase 3 — Key/mode forcing + lab UI

**3.1 Force any key/mode (resolve mode, don't read it).**
Today `mode = affect_data["mode"]` (`brief_resolver.py:168`) and a forced
`home_key` is used verbatim without parsing its mode — so forcing `D#m` on
Freude silently yields D♯ *major* (the `m` is dropped). Change mode to be
**resolved**: when `home_key` is forced, parse its mode from the key string and
override the affect's mode; when `auto`, use the affect's mode and pick a key
from `key_set`. Because every downstream consumer reads the single `mode`
variable (key journey `:273`, cadence labels `:296-297`, and the §2.3 gesture
steer), resolving it once at the top keeps the whole chain coherent.
- Files: `brief_resolver.py` (mode resolution at `:168`/`:249-252`).
- **Accepted consequence:** the affect's melodic knobs are tuned for its native
  mode; forcing the opposite mode runs them uncalibrated — mechanically valid,
  musically the operator's call ("silly but that's the point").

**3.2 Lab key dropdown — full palette with suggestions.**
The `#homekey` dropdown is currently filled from the affect's `key_set` only
(`index.html:271/1131`, `fillSelect(homekey, ["auto"].concat(a.keys))`). Change
to offer **all 24 keys** (both modes), with the affect's `key_set` shown as
*suggested* (highlighted/grouped) and `auto` still picking from `key_set`.

**3.3 Sort knob — audition surface.**
Once provenance carries `mode`/`archetype`/`direction`, let the audition surface
sort/group by them — the mined-YAML emission order and/or the lab gesture-pool
panel. Presentation only; orthogonal to the compose path and to the §2.3 weight.

---

## 5. Mode is already first-class

No new mode *selector* is required for the minor→minor-gesture bias: mode is an
explicit affect field (`mode: minor`) and is encoded in each `key_set` entry
(trailing `m`). §2.3 reads the **resolved** piece mode (§3.1), so forcing a mode
correctly drives the gesture steer. Key (tonic) is **provenance only** — gestures
are scale-degree contours (transposition-invariant), so absolute key never
affects steering; only mode does. Expanding the key palette (§3.2) is an
audition/range feature, not a steering one.

## 6. What this does NOT address (honest limits)

1. **Faithful chromaticism.** A chromatic-habitat gesture realises as its
   diatonic reduction in the target mode — not the actual semitone descent.
   Routing is correct; reproduction is approximate. Out of scope by ruling
   (§2 principle); faithful chromatic realisation = a separate seed/CP-SAT
   project (chromatic degrees), deliberately not taken.
2. **Tail mining.** Off the table (§2.4). The tail steer is a nudge among legal
   closes; its audible reach is bounded by the cadence constraints, not the
   weight.
3. **Coarse affect axis.** Mode + archetype separates minor-lamenty /
   major-bright / neutral, but **not two same-mode affects** (Freude vs Stolz).
   Finer routing needs the hand `character` slot or a richer corpus label.
4. **Per-composer vocabulary quality.** Uniform extraction means non-Bach files
   contain *piece openings of any texture* — accompaniment figures, not
   subjects. Small-corpus composers (pachelbel/corelli) yield thin, shaky files;
   performance-MIDI composers (Scarlatti) get coarse-fallback rhythm. Emit
   piece-counts so the operator knows which files to trust.
5. **Bias weight is taste, not data.** §2.3/§2.4 weights are audition-tuned
   constants.
6. **Soft means incongruent gestures can surface.** By design. Acceptance is by
   ear, per piece — the data gives Bach's propensities, not a guarantee.

## 7. Laws & findings touched

- **Laws:** D005 (compute, don't predefine), D010 (prevent, don't detect),
  D008 (fix at source), L003 (no hard reject on a soft property),
  A005 (determinism in realisation).
- **Supersedes:** #0027 (allow-list admission) — removed, not regenerated.
- **Unaffected (must stay hard):** #0028/#0032 (CS realised-parallel filter,
  the D013 protection). Verify after §2.1.

## 8. Operator-audition gates (not code)

- Promote mined candidates per composer by ear (provenance `examples` give every
  source BWV to play).
- Set the §2.3 affect/mode congruence weight and the §2.4 tail weight by
  audition.
- Rule whether the diatonic approximation of chromatic-habitat gestures is
  "lamenty enough" (if not, §6.1 is the deferred project).
- A/B: `<composer>_head_gestures` mined pool vs the curated
  `data/subject_gestures/head_gestures.yaml`, same weights, by ear.
