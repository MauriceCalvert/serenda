# The contrapuntal-function model — roles, schedule, and realisation

Status: RETIRED 2026-06-28 — the contrapuntal-function model was the road2
direction the operator ruled a failure; excised (branch `s/excise-3voice`).
The render-mix lead now reads the subject/entry rotation directly (closes
#0108). Kept as a historical design record. Originally DESIGN (not yet built),
authored 2026-06-25. This is the
**function/role layer of the Texture axis**. It extends
`voice_instrument_model.md` §2 (Texture) and follows Phase 4
(`LeadSchedule`) and Phase 5 (the joint-N solve). It is the design that
makes a consort *sing* instead of merely being correct — it is the
direct answer to the standing diagnosis that the joint-3 consort is
"technically correct but lifeless noodling": correct verticals, no roles,
no conversation.

Read first, in this order, if you are picking this up cold:
1. `voice_instrument_model.md` — the four-axis model and OD-1 (the joint
   solve over co-equal contenders; frozen context for prior voices).
2. `v1_7_plan.md` Phase 4 (lead schedule) and Phase 5 (joint solve,
   tractability spike).
3. This doc.

**Literature grounding (what the roles ARE):**
`docs/Tier6_Reference/contrapuntal_role_taxonomy.md` — the citation-grounded
taxonomy of textural/contrapuntal voice-roles (Rimsky-Korsakov, Forsyth, Wallace
Berry, the fugal Satzlehre, the Algomus/ISMIR M/H/S work). The road-2 build
(`#0113`) expands this doc's original four-function vocabulary toward that fuller
set — countersubject / countermelody / free / pedal as distinct generative paths,
one figure at a time. Read the taxonomy for *what the roles are* and *why*.

---

## 0. The problem in one paragraph

During an episode every free voice is solved by the **same** cost. The
joint solver says so in its own comment — `solve_episode_joint`
([`src/episode/solver_pair.py:892`](../../src/episode/solver_pair.py),
the model: *"the SAME follower-path cost every voice now pays"*). That
sameness is the lifelessness. The cure is to give each voice, over each
phrase, a **contrapuntal function** — lead / follower / walking / filler —
that shapes both *what rhythm it attacks on* and *what melodic cost it
pays*, and to let those functions **hand off between voices** over the
piece so the texture reads as direction and conversation rather than
N co-equal lines.

This is **not** the timbre binding (Forces, `voice_instrument_model.md`
§3) and **not** OD-2's time-varying *instrument* binding (the
concertante case, deferred). It is a time-varying **function** binding,
which is a new, separate object.

---

## 1. Decisions made, and why

These were ruled by the operator in design discussion (2026-06-25).
Recorded here so they are not re-litigated. (Promote to `OD-n` entries in
`v1_7_plan.md` if the operator wants them in the master decision log.)

- **FD-1 — Voices are the SATB ladder, capped at 4.** `voice_count ∈
  {1..4}`; roles are fixed slots on the S–A–T–B ladder; a 3-voice piece
  uses a subset (the sinfonia is A–T–B). *Why:* bounds the problem and
  the combinatorics; aligns with Phase 5 (SATB).

- **FD-2 — The operator binds instrument → slot by `forces:` order; the
  engine never reorders.** `forces[i]` is the operator's assignment of
  SATB slot `i`, top-to-bottom. The engine must **not** sort instruments
  by compass. *Why:* brief is sovereign. If the operator puts a bassoon
  on the soprano slot, that is their call. (This confirms the *existing*
  positional behaviour of `scoring_from_forces`
  [`src/driver.py:203`](../../src/driver.py) as correct **by design** — it
  is not a bug to "fix" by auto-sorting.)

- **FD-3 — Compose each voice *within its slot-instrument's capability*;
  do not compose abstractly and then fit.** The earlier candidate model
  ("compose against an abstract SATB frame, then have the planner place it
  onto the instrument by intersecting composed ∧ playable") was rejected:
  it can produce a note that does not fit even after octave placement, a
  failure with no clean resolution. Instead the instrument's compass
  **bounds composition up front** (the existing `_monophonic_instrument`
  direction, [`src/driver.py:158`](../../src/driver.py), and #0079
  prevention). Nothing unplayable is ever produced. *Why:* removes the
  unplayable-residual failure by construction.

- **FD-4 — Two senses of "role" are split and must stay split.**
  - **Slot** (S/A/T/B) — *operator*-owned, *static*, = the instrument
    (FD-2).
  - **Function** (lead / follower / walking / filler) — *engine*-owned,
    *dynamic*, handed off over time.
  *Why:* conflating them forces "the highest instrument always leads" or
  "the foreground voice always plays the theme," neither of which is true.
  Function is **not pinned to slot** — the engine may hand the lead to the
  bass instrument or a walking figure to the tenor. That decoupling is the
  source of the conversation the lifeless-consort note was asking for, and
  it depends on register crossing being legal for a consort (FD-10).

- **FD-5 — The function vocabulary is the core four:** `lead`,
  `follower`, `walking`, `filler`. `pedal` and `free` are deferred; for
  now a **static-harmony low filler** *is* the pedal behaviour. The set is
  declarative and bounded (A003), extensible later without touching the
  solver (FD-9). *Why:* short, covers the cases, "whatever" is unbuildable.
    - `lead` — foreground, carries thematic material.
    - `follower` — defers to the lead: imitative answer / countersubject /
      dialogue partner (carries thematic material **referentially** — it
      needs the lead's recent motif as input, see §3.4).
    - `walking` — steady harmonic-rate motion, the moving harmonic floor.
    - `filler` — inner harmonic completion: sustained tones or light
      figuration, stays out of the way.

- **FD-6 — No feasibility-veto gate; any pitched instrument can hold any
  function.** What differs between instruments is **idiomatic
  realisation**, not feasibility (a harpsichord "pedal" is a trill/re-strike
  because it cannot sustain; a recorder "pedal" is a held breath). That
  lives in the Idiom layer, not in a gate. (Percussion is excluded — it is
  unpitched and off the SATB ladder.) *Why:* the operator could not name a
  pitched instrument that cannot take a function; the gate had nothing to
  veto.

- **FD-7 — Span unit = the phrase; assignment per-voice; changes
  staggered.** Function is constant per voice per phrase (`PhraseSpan`,
  already in the engine). Phrase boundaries are the only change-eligible
  boundaries; voices change **independently** across them — no global
  re-deal. *Why:* a phrase is long enough that a function reads as a role
  and short enough to converse; reuses the existing phrase segmentation and
  the #0008 seam contract; staggering keeps handoffs from clumping into
  blocky, sectional changes. (Options considered and rejected: harmonic-cell
  = thrashing; section = too coarse, *is* the lifelessness; entry-to-entry =
  goes dark inside episodes; fixed N-bar = mechanical.)

- **FD-8 — The function schedule lives in the planner.** It generalises
  `LeadSchedule` ([`src/common/domain.py:237`](../../src/common/domain.py),
  drawn by `plan_lead_schedule`,
  [`src/planner/entry_planner.py:512`](../../src/planner/entry_planner.py)).
  *Why:* choosing among legal tables is the *decision* (A005, RNG-eligible);
  realising them is the *execution* (deterministic). Every input the choice
  conditions on — harmonic grid, harmonic rhythm, tension arc, phrases,
  entries, slot order — is already a plan-time artifact. The executor cannot
  see them. So it can only live in the planner.

- **FD-9 — Realisers are (grid + cost) *contributors* to one joint solve,
  behind a registry; not standalone line solvers.** `_find_path` (a whole-
  line solver) and `_voice_melodic_cost` (a per-transition cost oracle) sit
  at different altitudes today; the function family unifies them at the
  **contributor** altitude. *Why:* four lines realised independently will
  not form valid counterpoint — the pairwise vetoes (parallels, dissonance,
  spacing, crossing) must be enforced *jointly*, which is exactly what the
  joint solve centralises. Registry dispatch (no if-chain over function
  names, A001/A003 — the `composition_model` registry pattern) means adding
  `_make_pedal` later is a new producer + a YAML profile, **zero edits to the
  joint solve**.

- **FD-10 — Heterogeneous per-voice attack grids (walking/filler get their
  own computed rhythm).** A walking bass is defined by its *rhythm*, not a
  pitch-cost tweak; filler by *sustaining*. So the function schedule drives
  per-voice attack-grid selection, computed from the harmonic rhythm (D005:
  compute, don't predefine). This forces the joint DP from **column-
  synchronous to merged-timeline-with-sustains** (§3.5) — the one structural
  commitment everything rests on. *Why:* differentiating by pitch-cost alone
  cannot make a walking bass actually walk; the rhythm axis is where
  walking/filler are born.

- **FD-11 — The preference rules are declarative data + a deterministic
  constrained DP; the seed tiebreaks.** Hard constraints (one lead per
  phrase; a harmonic foundation present every phrase — the #0081/#0079
  guard) gate legality; soft weighted rules score which legal table is
  musical; the seed selects among optimal/near-optimal survivors (where
  cross-performance variety lives). *Why:* A003 (rules as data), A005
  (variety in the planner), and it mirrors the existing round_robin/woven
  split.

Two defects found en route (filed as findings **#0103** and **#0104**; one
is a hard prerequisite):

- **FD-12 (prerequisite) — `voice_crossing` is topology-blind. → finding
  [#0103](../../workflow/findings/0103-voice-crossing-check-topology-blind.md).**
  `_check_voice_crossing` ([`src/checker/piece_checker.py:223`](../../src/checker/piece_checker.py))
  fires the keyboard rationale ("hand identity lost, #0015", L004) for
  every piece, including a consort where each voice rides an independent
  body. For independent bodies, register inversion is idiomatic, not a
  fault. This whole model relies on crossing being legal (function handoff
  *creates* crossing), so this **must land before the function layer** or
  the new output drowns in false warnings. Scope the check per-pair to
  *shared-body* voice pairs only (derive from `Scoring`); consort → silent,
  keyboard → unchanged. (Severity: today `voice_crossing` is a *warning*,
  not in `PIECE_ERROR_KINDS` — so it does not gate or score, but it floods
  the trace and the operator's review.)

- **FD-13 (audition unblocker) — the lab re-humanise render drops the
  consort's GM programs. → finding
  [#0104](../../workflow/findings/0104-rehumanise-drops-consort-gm-programs.md).**
  `rehumanise_wav`
  ([`tools/lab/lab_core.py:760`](../../tools/lab/lab_core.py))
  calls `_write_mid` without `programs=`, so the intensity-slider mids
  render as harpsichord (program 6) instead of the recorder consort
  (program 74). The base `.mid` from `compose()` is correct; only the lab
  re-render is wrong. Persist the per-voice programs in the humanise sidecar
  (`build_humanise_sidecar`, [`src/driver.py:320`](../../src/driver.py)) and
  pass them through. Needed to **audition** consort work by ear.

---

## 2. High-level design

The spine, planner → executor:

```
  slots (operator, FD-2)            static: Scoring.assignments, voice i = forces[i]
        │
  harmonic grid + arc + entries     existing planner (harmonic_planner, arc, entry_planner)
        │
  FunctionSchedule (FD-8, FD-11)    voice × phrase → function   ── PLANNER, seed-varied (A005)
        │                            (legality DP + preference rules + seed tiebreak)
  tessitura targets (FD-4)          voice × phrase → register target, DERIVED from the schedule
        │                            (foreground / inner-gap / low; ties #0079)
  ─────────────────────────────────  engraving boundary
        │
  realisers (FD-9, registry)        _make_{lead,follower,walking,filler}
        │                            each → VoiceContribution(grid, domain, cost)
  merged-timeline joint solve       consumes K contributions; enforces vertical validity
   (FD-10)                          ── EXECUTOR, deterministic
        │
  notes → .note / .mid
```

Ownership split (the load-bearing separation):

- **Per-voice horizontal identity** (the attack grid + the melodic cost
  shape) is owned by the **function realiser**, data-driven.
- **Cross-voice vertical validity** (parallels, dissonance, spacing,
  crossing, the hard vetoes) is owned by the **joint solve**, shared and
  function-agnostic.

This is what makes the model extensible: a new function is a new
contributor; the validity machinery never changes.

**Frozen prior voices are not functions.** A voice stating the canonical
subject, a continuo bass, or a ground bass is **frozen context** (OD-1's
`FrozenNeighbour`), supplied to the joint solve as fixed input — it is not
one of the four functions. `_make_lead` is the *episode* lead (co-equal
motivic foreground), distinct from "states the subject" (prior/frozen).

**The byte-identity rail (non-negotiable).** The keyboard corpus (2-voice
and chordal) must hash identically (the engraved-`.note` guard and the
CP-SAT model-snapshot). Therefore:
- The new `FunctionSchedule` strategies are **opt-in**; the *default*
  strategy reproduces today's assignment exactly (lead = the historic
  primary voice, the rest follower) → keyboard byte-identical.
- The merged-timeline joint solve must **degenerate to the current
  column-synchronous DP when all grids are homogeneous** (today's case) →
  byte-identical.
- The function layer **activates only on the consort / co-equal-episode
  path**. Run both guards at every phase (see §4, Verification).

---

## 3. Detailed design

### 3.1 The function vocabulary (data)

`data/texture/functions.yaml` (new) — the bounded set (FD-5), each with a
realiser key and a cost/grid **profile**:

```yaml
functions:
  lead:     { realiser: lead,     thematic: true }
  follower: { realiser: follower, thematic: true }   # referential — needs lead motif
  walking:  { realiser: walking,  thematic: false }
  filler:   { realiser: filler,   thematic: false }
# pedal, free: deferred (FD-5). A static-harmony low filler is the pedal today.
```

A function enum lives in `common/constants.py` (normative, cross-module):
`FUNCTIONS: frozenset[str] = {"lead","follower","walking","filler"}`.

### 3.2 The FunctionSchedule object (planner)

Generalises `LeadSchedule`. New frozen dataclass in `common/domain.py`:

```python
@dataclass(frozen=True)
class FunctionSchedule:
    """voice × phrase → contrapuntal function. Drawn once in the planner
    from the seed (A005), replayed deterministically in the executor.
    Distinct from OD-2's instrument-binding schedule (timbre), and from
    LeadSchedule (which it subsumes: the lead voice in phrase p is the
    voice whose function is 'lead')."""
    table: tuple[tuple[str, ...], ...]   # table[phrase_index][voice] -> function name

    def function_for(self, *, voice: int, phrase_index: int) -> str: ...
    def lead_for(self, *, phrase_index: int) -> int:                 # LeadSchedule compat
        """The voice with function == 'lead' in this phrase (exactly one)."""
```

`LeadSchedule.lead_for(entry_index)` becomes a derived view — keep the old
type as a thin adapter during migration so Phase 4 callers are untouched
until F1 rewires them.

**Hard constraints (legality)** — enforced when building `table`:
- **exactly one `lead`** per phrase (no headless texture);
- **a foundation present** every phrase: at least one of `walking` /
  low-slot `filler` in the **lowest active slot** (FD-2 gives "lowest
  slot" statically). This is the structural **#0081/#0079 guard** —
  the consort can never again lose its bass floor;
- **one function per (voice, phrase)**;
- `voice_count == len(forces)` (bijection, FD-1/FD-2).

**Staggered (cross-phrase) constraint** (FD-7): between adjacent phrase
columns, forbid a **global re-deal**. A coordinated *handoff* (the lead
dropping while another rises; the foundation passing walking→low-filler)
is **one sanctioned event** at a boundary; outside a handoff, at most one
*additional* voice changes per boundary.

### 3.3 The preference rule set (planner — the "brain")

`data/texture/function_preferences.yaml` (new). Signals are read off the
plan; rules add weighted deltas to `(voice, phrase, function)` cells; the
planner solves the constrained sequence-assignment that maximises total
preference subject to §3.2, seed-tiebroken. **Weights are first-guess,
ear-tuned** (§4 F6).

Signal vocabulary (all plan-time):

| signal | source | per |
|---|---|---|
| `harmonic_motion ∈ {high,mid,low}` | chord-change rate over the phrase | phrase |
| `harmony_static` | one sustained harmony across the phrase | phrase |
| `is_cadential` | `PhraseSpan.is_cadential` | phrase |
| `tension ∈ [0,1]` | `DramaturgicArc` over the phrase | phrase |
| `entry_begins` | `entry_planner` entry here | voice×phrase |
| `slot_rank` / `lowest_active` / `inner` / `foreground` | static slot order | voice |
| `led_prev` / `lead_tenure` | the table's own prior columns | voice (sequential) |
| `adjacent_to_lead` | slot adjacency to the lead voice | voice (relational) |

```yaml
constraints:                 # hard — see §3.2
  exactly_one: lead
  foundation_required: true  # walking OR low-filler in the lowest active slot, every phrase

rules:                       # soft — weighted deltas
  # ── correctness-leaning: put each function where it belongs ──
  - when: {harmonic_motion: high, lowest_active: true}  prefer: {walking: +2.5}
  - when: {harmonic_motion: low}                        prefer: {walking: -2.0}   # nothing to walk
  - when: {harmony_static: true, lowest_active: true}   prefer: {filler:  +2.0}   # low sustain = pedal/foundation
  - when: {inner: true}                                 prefer: {filler:  +1.0}   # inner glue, the default
  - when: {entry_begins: true}                          prefer: {lead:    +3.0}   # an entry IS the lead taking the subject
  # ── life-leaning: direction + conversation ──
  - when: {led_prev: true}            prefer: {lead: -2.5, follower: +2.0}  # anti-camp: release, then ANSWER
  - when: {adjacent_to_lead: true}    prefer: {follower: +1.0}             # the imitative pair
  - when: {tension: high, foreground: true}  prefer: {lead: +1.5}         # the peak wants a clear singer
  - when: {tension: high}             prefer: {walking: +1.0}             # drive under the climax
  - when: {tension: low}             prefer: {filler: +1.2}               # relax: voices tuck in (density arc)

sequence:                    # scored on changes between columns (FD-7)
  global_redeal_penalty: -4.0
  lead_tenure_target: 2      # phrases; camping beyond → handoff pressure. THE chattiness knob.
  handoff_is_free: true      # a coordinated lead drop+rise at one boundary is ONE event
```

Because intrinsic + per-phrase signals precompute but relational signals
(`led_prev`, `adjacent_to_lead`, change-count) couple phrases, the solve
is a **constrained DP across phrases** (states = legal per-phrase
assignments; transition cost = the `sequence` layer). This is the Viterbi
shape already in the codebase (`viterbi_design.md`). Deterministic given
weights; seed tiebreaks.

### 3.4 The realiser contract (executor)

One signature in, one structure out, for all four (and any future
function). New module `src/episode/function_realisers.py` (or fold into
the episode package), with a registry `{function_name: realiser}`.

```python
def realise(
    *,
    span: HarmonicSpan,        # chords + harmonic rhythm + key over [phrase.start, phrase.end)
    slot: SlotContext,         # instrument compass/idiom (FD-3) + tessitura target (§3.6)
    phrase: PhraseContext,     # position, is_cadential, tension
    anchors: tuple[int, int],  # (entry_pl, exit_pl) — seam continuity with this voice's neighbours
    params: FunctionProfile,   # the function's YAML profile (subdivision rule, cost weights, register bias)
    frozen: dict[int, list],   # prior voices as fixed context (OD-1)
    lead_material: object | None,  # the lead's recent motif — REQUIRED for follower (FD-5)
) -> "VoiceContribution": ...

@dataclass(frozen=True)
class VoiceContribution:
    grid:   list  # computed attack cells (onset,duration) — the rhythm axis (FD-10)
    domain: list  # legal pitch-levels + soft anchors per cell (within compass, FD-3)
    cost:   object  # pv->cc transition-cost closure over solver_costs bricks, weighted by params
```

The four realisers, built from the existing `solver_costs` terms
([`src/episode/solver_costs.py`](../../src/episode/solver_costs.py)):

- **`_make_lead`** — the *episode* lead. Subject/figure-driven grid;
  `figure_target` active; widest melodic freedom; tessitura = foreground.
  Reuses `_find_path`'s DP technique for its inner per-voice solve.
- **`_make_follower`** — today's `_voice_melodic_cost` shape (imitate +
  defer), **plus** `lead_material` so it actually echoes (not just yields).
  Without `lead_material` it degrades to inert deference — the lifeless
  case — so the contract requires it.
- **`_make_walking`** — **even subdivision grid computed from the
  harmonic-change rate** (D005); cost rewards a chord tone on every attack
  + directed step motion; tessitura = low.
- **`_make_filler`** — **sparse/sustained grid** (hold through the chord
  span, re-articulate on chord change); cost minimises motion + completes
  the chord; tessitura = the inner gap. A low filler under static harmony
  is the pedal (FD-5).

Determinism (A005): realisers are **pure** functions of (frozen schedule +
grid + params). All seed variation is in the schedule (§3.2/3.3). No RNG
in a realiser → executor stays byte-reproducible.

Migration note: refactor `_find_path` → `_make_lead` and
`_voice_melodic_cost` → `_make_follower` **first, reproducing current
output byte-identically**, then add `_make_walking` / `_make_filler`. The
refactor lands behind the byte-identity guard before any new function
exists.

### 3.5 The merged-timeline joint solve (executor — the structural change)

Today `solve_episode_joint` steps every voice together per shared grid
index (`JointState = (pp0,pv0,pp1,pv1,...)` on a common column structure).
Heterogeneous per-voice grids (FD-10) mean voices attack at different
times, so the DP must walk a **merged event timeline**: at each event,
only the **attacking** voice(s) transition; **sustaining** voices hold
(D013 already models sustain-vs-attack at common offsets — the
representation exists). At each merged column, evaluate:

- each sounding voice's per-transition `cost` (from its
  `VoiceContribution`, i.e. its function's cost shape);
- every pairwise vertical term over the realised-register pairs (motion,
  direct-perfect, dissonance, voice-crossing *for shared bodies only*
  after FD-12, spacing between adjacent voices);
- the hard vetoes (parallel-perfect, similar-leap-into-perfect, pre-
  cadential strong-beat dissonance — cadence-scoped per D012).

**Degeneracy requirement (byte-identity):** when all `VoiceContribution`
grids are identical (the homogeneous case = today), the merged timeline
*is* the shared column structure and the solve must produce **bit-identical
output** to the current `solve_episode_joint`. Build the generalisation so
the homogeneous path is provably the old path (guard it).

**Tractability:** the production solver is already a beam search
(`beam_width = 500`); the Phase-5 spike showed joint-3 feasible. Hetero-
geneous grids change the *column count* (more merged events) and the legal-
state fan-out; re-measure with `joint_tractability.py` /
`tools/tractability_spike.py` on real episodes once `_make_walking` /
`_make_filler` exist, and let the ear set `beam_width` (the prior: K=2 sings
at ~9 % coverage). Treat a blow-up as a beam-adequacy question, not a
redesign.

### 3.6 The tessitura / register pass (planner, derived)

Per `(voice, phrase)`, derive a register target **from the assigned
function** (FD-4): `lead` → foreground/prominent; `walking` → low; `filler`
→ the inner gap between the outer voices ("proportionate middle"); follower
→ near the lead. This is downstream of the schedule (function determines
tessitura, not the reverse — there is no chicken-and-egg because "lowest
slot" is static, FD-2). It is the same machinery as #0079
(`Scoring.voice_planning_band()` / register anchors) and feeds each
realiser's `tessitura_target`, which the realiser adds as an **independent
register-pull term** — `weight * |base_pos + curr_pl - target|` per
transition, inert (and so byte-identical) when no target is set (see the F5
Build note). This is where the "the three recorders should be further
apart" complaint is actually resolved.

---

## 4. Implementation plan

Build order honours dependencies; every phase ends green
(`runtests.cmd`) and `validate.py`-clean, runs **both** byte-identity
guards, and is one commit. Findings get the next free id (scan
`workflow/findings/` + archive). Each validator ships a fixture it must
reject.

**Verification (run at every phase):**
- Engraved-`.note` guard: `pytest tests/byte_identity_guard_test.py`
  (`-k "not sinfonia"` for the fast subset). The keyboard corpus must hash
  identically through every phase until F6 intentionally changes consort
  output.
- CP-SAT model-snapshot: `SERENDA_MODEL_SNAPSHOT=1 pytest -k snapshot`
  (catches constraint re-ordering even when `.note` is unchanged).
- Audition (consort) needs **F0.b** landed first.

### F0 — Prerequisites (unblock the build)
- **F0.a — `voice_crossing` topology scoping — finding
  [#0103](../../workflow/findings/0103-voice-crossing-check-topology-blind.md)
  (FD-12).** Thread a "shared-body?" predicate (from
  `Scoring.assignments`/`Instrument.body`) into `check_piece` →
  `_check_voice_crossing`. Crossing is a fault only for shared-body pairs;
  consort pairs are silent. *Fixtures it must reject:* a keyboard fixture with
  a persistent hand-cross (still flagged); *and* a consort fixture with a
  persistent cross (now silent — assert no `voice_crossing` fault). Flip the
  finding to `implemented` + `## Resolution` on landing.
- **F0.b — re-humanise program restore — finding
  [#0104](../../workflow/findings/0104-rehumanise-drops-consort-gm-programs.md)
  (FD-13).** Add `programs` to the humanise sidecar
  (`build_humanise_sidecar`), read+coerce it in `rehumanise_wav`, pass to
  `_write_mid`. *Fixture:* re-humanise a consort sidecar, assert the emitted
  `.mid` carries program 74 per channel (today emits 6 → fails). Keyboard
  sidecars unaffected (their program *is* 6). Flip the finding to
  `implemented` + `## Resolution` on landing.
- *Gate:* both guards still byte-identical (F0 touches checker-severity and
  lab render only — no engraved-layer change).

### F1 — FunctionSchedule object, inert (planner)
- Add `FUNCTIONS` to `common/constants.py`; `data/texture/functions.yaml`.
- Add `FunctionSchedule` to `common/domain.py`; make `LeadSchedule` a thin
  adapter (`lead_for` derived).
- Build the table with a **default strategy that reproduces today's
  assignment exactly** (lead = current primary; rest = follower) and wire
  the legality constraints (§3.2). No realisation change yet — the executor
  still only reads the lead.
- *Tests:* well-formedness (one lead, foundation present, bijection);
  staggered legality; **keyboard byte-identical** (default strategy ≡ old
  `LeadSchedule` output). *Falsifiable fixture:* a table with two leads /
  no foundation / a global re-deal must be rejected by `validate`/builder.
- *Gate:* both guards byte-identical.

### F2 — Preference rules + the schedule "brain" (planner)
- `data/texture/function_preferences.yaml`; signal extraction off the plan;
  the constrained sequence-DP (§3.3); seed tiebreak.
- Consort path uses it; keyboard keeps the F1 default → still byte-identical.
- *Tests / falsifiable fixtures (one per rule family):* a moving-harmony
  phrase that assigns the bass to `filler` instead of `walking` must score
  worse than the `walking` table (rule fires); a static-harmony phrase that
  walks the bass must score worse than the low-`filler` table; a table where
  the lead camps past `lead_tenure_target` must score worse than a handoff
  table. (A validator that never rejects proves nothing.)
- *Gate:* both guards byte-identical (keyboard).

### F3 — Realiser family + contract (executor)
- `VoiceContribution`, the `realise` signature, the registry (§3.4).
- Refactor `_find_path` → `_make_lead`, `_voice_melodic_cost` →
  `_make_follower`, **byte-identically** (the refactor lands before any new
  behaviour). Add `lead_material` threading for `_make_follower`.
- Add `_make_walking`, `_make_filler` with their YAML cost profiles (grids
  still homogeneous at this point — they emit the shared grid until F4, so
  the solve is unchanged; this isolates the cost-shape change from the
  grid-shape change).
- *Tests:* `_make_lead`/`_make_follower` reproduce current per-voice output;
  walking/filler cost profiles load and apply. *Fixture:* a walking profile
  that fails to prefer chord tones on attacks must be rejected by a unit
  assertion.
- *Gate:* both guards byte-identical (homogeneous grids, refactor only).

**Build note (F3, 2026-06-25 — built, byte-identical).** Implemented as
`src/episode/function_realisers.py`: `VoiceContribution` / `DomainCell`, the
`RealiseRequest` + `realise()` contract, the `{function: realiser}` registry
(A001/A003), and `_make_{lead,follower,walking,filler}`. Per the F1/F2 staging
precedent (each built off the live path and consumed by a later phase), F3
builds and unit-tests the family but does **not** rewire the live
`solve_episode_joint` / `solve_episode_pair` / `_find_path` bodies — that wiring
is **F4**, under the degeneracy guard, so all live-path surgery is confined to
one phase. Consequently lead/follower do not *replace* `_voice_melodic_cost`;
their `ThematicCost` oracle **delegates** to it (A007, no re-derivation),
reproducing the joint solve's exact per-voice call — figure target honoured,
anti-planing pull omitted — proven term-for-term over a swept input space by
`tests/function_realisers_test.py`. walking/filler carry a YAML `cost` profile
(`data/texture/functions.yaml`, first-guess magnitudes, ear-tuned in F6) and emit
the homogeneous shared grid; the computed even-subdivision / sustained grids
(FD-10) and the schedule→realiser wiring are F4. Because no engraving-layer file
changed, both byte-identity guards are trivially unchanged.

### F4 — Merged-timeline joint solve (executor — structural)
- Rework `solve_episode_joint` to walk a merged event timeline with
  sustains (§3.5), consuming K `VoiceContribution`s with **heterogeneous**
  grids. Turn on walking/filler computed grids (FD-10).
- **Degeneracy guard:** assert/prove the homogeneous-grid path is bit-
  identical to the pre-F4 solve (a test that feeds identical grids and
  diffs the output).
- Re-run the tractability spike on real episodes; let the ear set
  `beam_width`.
- *Tests:* heterogeneous-grid solve produces valid counterpoint (checker
  clean on the vertical rules); homogeneous degeneracy byte-identical.
- *Gate:* keyboard byte-identical; consort output now legitimately changes.

**Build note (F4a, 2026-06-25 — done, byte-identical).** Split into F4a
(refactor, byte-identical) and F4b (behaviour, output-changing), mirroring the
F3 split. **F4a (landed):** `solve_episode_joint` now re-sources each co-equal
voice's attack *domain* and *melodic cost* from a function realiser
(`function_realisers`) instead of open-coding them. With no schedule
(`functions=None`, the default) every contender realises as `lead` — the
unrestricted `ThematicCost` that delegates to `_voice_melodic_cost` — so the
merged-timeline DP, the hard vetoes, the pairwise terms, the soft-knot pull, the
per-column memo, the beam prune and the termination are all unchanged and the
output is byte-identical. A `functions: list[str] | None` param is the F4b seam.
The degeneracy guard (`tests/joint_degeneracy_test.py`) pins the pre-rework
output on four fixtures (k=2/3, chord tones, leading tones, figures, soft-knot
windows, register offsets) and passes. The realiser↔`solver_pair` import cycle is
broken with a local import. **F4b (remaining):** (1) switch the joint solve's
merged-onset source from the per-voice `rhythm_grid` to `contribution.grid` so
the computed heterogeneous grids (FD-10) actually take effect rather than being
silently dropped; (2) thread `lead_material` to follower realisers (FD-5);
(3) the F2 live wiring (FormalPlan `FunctionSchedule` field, phrase-grid
sourcing, seed via `SEED_FORM_FUNCTION_SALT`); (4) re-run the tractability spike.
Consort output changes only at F4b.

**Build note (F4b, 2026-06-26 — done; consort output changes, keyboard
byte-identical).** Hardened against a find-the-holes design pass (4 blockers
caught before coding). The executor structural turn-on + the F2 live wiring:

- **The realiser owns one grid build.** `VoiceContribution` now carries
  `grid_positions` (the realiser's own `GridPosition` list); `solve_episode_joint`
  reads `grids[i]` from it instead of calling `_build_grid` a second time, so the
  realiser's domain / cost and the solve's grid are provably the same
  object-graph, indexed identically (A007) — mandatory once a grid is
  heterogeneous. For lead / follower this IS the voice's `rhythm_grid`, so the
  homogeneous path is the strict identity (the degeneracy invariant; the
  `functions=None` guard stays green).
- **Computed grids (FD-10).** `_make_walking` computes a steady pulse at the
  metre beat unit; `_make_filler` re-articulates only on a harmonic change
  (sustained between — a static-harmony low filler is the pedal, FD-5). The grid
  onset set unions in EVERY knot onset + the boundaries, with a hard coverage
  assert (episode voices carry interior structural knots — `_build_grid` would
  silently un-knot any the coarse grid dropped). Per-cell chord / leading-tone
  context is read from the `harmonic_grid` at the computed onsets
  (`chord_context_at_onsets` / `leading_tone_context_at_onsets`, shared with
  `render_knots` via the onset-addressable helpers) — NOT re-sampled from the
  voice's own arrays, which would inherit a stale chord across an in-gap change.
  Lead / follower stay pinned to `rhythm_grid` (their figure / contour arrays are
  index-aligned); the figure-driven lead grid is deferred to F6.
- **The realised grid flows back.** A foundation voice's grid differs from its
  input, so `SolverResult` carries the realised `grid`; the renderer
  (`render_repetition`, `_solve_three_voice_joint`) zips degrees / pitch_levels
  against it. `None` on the pair path and the homogeneous joint path → the input
  grid → byte-identical.
- **`lead_material` + tessitura threading.** `solve_episode_joint` finds the lead
  and hands its input to every follower (FD-5: the follower realiser asserts it
  present), and applies `tessitura_targets[i]` per voice. `functions=None` → no
  follower, no targets consulted → byte-identical.
- **F2 live wiring.** `FormalPlan.function_schedule` (defaulted) is populated by
  the driver: a CONSORT (voices on distinct bodies) draws `plan_function_schedule`
  over the exact phrase grid (`_phrase_bounds`, the Fraction core factored out of
  `_humanisation_phrases`) seeded by `SEED_FORM_FUNCTION_SALT`; a keyboard gets
  the inert default and is NEVER wired into the joint solve (`function_plan`
  stays `None`), so the keyboard corpus is byte-identical *structurally*. The
  per-rep function row is resolved at the rep's onset (`ScheduledFunctions.row_at`)
  and passed, with the F5 tessitura targets, into the joint solve.
- **Slot↔register.** A consort crosses voices freely (FD-12/#0103), so in a live
  rep the bottom slot's band can ride above an inner one's — the F5 tessitura
  derivation's slot-ladder precondition was too strict and crashed the live
  sinfonia. Generalised: the inner-gap maths key on the realised register rank
  (the actual highest / lowest sounding bands), not the static slot. The F5
  ladder-rejection fixture became a crossing-robustness fixture (see the §3.6
  note below).
- *Verification:* `joint_degeneracy_test` byte-identical; new
  `tests/function_realisers_f4b_test.py` (computed grids; knot-coverage union;
  feasible heterogeneous solve returning realised grids). Pipeline run: the
  sinfonia consort composes with **0 checker errors on seed 42**, and an A/B
  (schedule on vs forced `functions=None`) confirms the consort output
  legitimately changes; crucially the hard-error COUNT is **identical** ON vs
  OFF on every audition seed (42: 0/0, 13: 2/2, 3331: 21/21) — F4b adds no
  correctness regression, and the consort's pre-existing non-42 errors (range /
  parallel) are an F6 ear-tuning target, not introduced here. Invention / minuet
  / chaconne (keyboard) compose clean. The tractability spike
  re-run and `beam_width` are F6 ear questions. The cross-rep walking/filler seam
  (a foundation final could form a parallel into the next rep that the joint
  solve's in-rep veto does not see across the boundary) is flagged for the F6 ear
  — the consort path is outside the byte-identity guard.

### F5 — Tessitura pass (planner, derived)
- Derive per-`(voice,phrase)` register targets from the function table
  (§3.6), via the #0079 register-anchor machinery; feed
  `slot.tessitura_target` to the realisers.
- *Tests:* foreground lead sits above inner filler; the inner voice sits in
  the gap between the outer voices (assert tessitura ordering matches
  function on a fixture). *Fixture:* a filler placed in the lead's register
  must be corrected to the gap.

**Build note (F5, 2026-06-25 — built, byte-identical).** Two pieces, both off
the live path (the live wiring is F4b, with the rest of the consort turn-on):

- **Planner derivation** (`planner/function_schedule.derive_tessitura_targets`):
  pure `(FunctionSchedule, per-voice bands) -> {(voice, phrase): target}`. The
  target is a REALISED diatonic position (`base_pos + pl`, #0059 — the frame the
  executor realises spacing/crossing in, so tessitura and counterpoint are
  commensurate), derived from the assigned function: `lead` → high in its band
  (foreground); `walking` → low; `filler` → the proportionate inner gap between
  the outer voices' band centres (a voice at REGISTER rank r sits `r/(V-1)` of
  the way down, clamped to its own band — so a filler overlapping the lead's
  register is pulled DOWN into the gap, the #0079 "recorders sit too close"
  resolution); `follower` → the lead's target clamped to its own band (near the
  lead). **(F4b generalisation):** the gap keys on the realised REGISTER rank
  (the actual highest / lowest sounding bands), not the static slot — F5 first
  asserted a slot ladder, but a consort crosses voices freely (FD-12/#0103) and
  the live sinfonia legitimately rides a bottom slot above an inner one, so the
  ladder precondition was wrong and is gone. "The lead sits above the inner
  filler" therefore holds for the common lead-at-top, register-ordered layout but
  is not a universal invariant under FD-4. Dispatch is a per-function deriver
  registry (A001/A003, mirroring the executor `REALISERS`), so a future function
  is a new deriver, not a branch. The bands come from each voice's #0079-anchored
  `base_pos` + legal pl range (`tessitura_bands_from_anchors`). The falsifiable
  gates it ships: every voice banded (coverage) and each band valid (lo <= hi);
  a crossed-band fixture proves the gap is by register, not slot.
  Tests: `tests/function_tessitura_test.py` (ordering, the
  filler-into-gap pull, follower-near-lead, registry coverage, crossing
  robustness,
  the band bridge).
- **Executor register-pull** (`episode/function_realisers.py`): a new optional
  `RealiseRequest.tessitura_target` (defaults `None`) and a `RegisterPull` on the
  shared `_VoiceCostBase`, so all four oracles add `weight * |base_pos + curr_pl
  - target|` per transition. With no target — every F3/F4a call, and the whole
  keyboard/unscheduled path — `register_pull` is `None`, the term is `0.0`, and
  the contribution is BYTE-IDENTICAL (0.0 is the float additive identity; the
  thematic-equivalence sweep and `joint_degeneracy_test` stay green). The
  per-step weight and the lead/walking placement fractions are module-private
  first-guess constants (the constant-scoping ruling), ear-tuned in F6 (§6).
  Tests added to `tests/function_realisers_test.py`: the pull is inert without a
  target; with one it adds exactly the weighted distance and vanishes at the
  target; it tilts a filler toward a low gap target. Since no engraving-layer
  file changed and the live path passes no target, both byte-identity guards are
  unchanged.

### F6 — Integration, audition, tuning
- Wire schedule → tessitura → realisers → merged joint solve end-to-end for
  the consort. Run the pipeline (read the generated `.note`/`.mid`/trace).
- **Bob → Chaz checkpoint** (perceptual then architectural, never mixed).
- **Ear-tune** the preference weights and `lead_tenure_target` (FD-11) in
  the lab — this is the only place defaults move, and only after audition.
- Acceptance: the consort reads as direction + conversation (operator ear),
  Bob high-confidence clean, keyboard corpus still hashes identically.
- `log.cmd` the cycle; flip any closed findings to `implemented` with a
  `## Resolution`.

### Dependency graph
```
F0.a ─┐
F0.b ─┤
      └─> F1 ──> F2 ──┐
                      ├─> (F3 ─> F4) ──> F6
                      └─> F5 ──────────┘     (F5 feeds F3's realisers; can develop ∥ F3, must precede F4 turn-on)
```

---

## 5. Laws & decisions touched

- **A001 / A003** — function vocabulary, profiles, and preference rules are
  data; dispatch is registry, not an if-chain.
- **A005** — the FunctionSchedule and its seed tiebreak are drawn in the
  planner; realisers and the joint solve are deterministic.
- **A006 / D011** — realisers reach the instrument through the scoring
  model; generation stays voice-agnostic (a voice is its function and its
  pair, not its register name).
- **D005** — walking/filler rhythm is computed from the harmonic budget,
  not a predefined pattern.
- **D009** — the schedule is `phrase_index`-driven.
- **D010 / D013** — the foundation/one-lead constraints prevent at
  generation; the checker's common-offset guards detect; heterogeneous
  grids rely on D013's sustain-vs-attack handling.
- **OD-1** — the joint solve is over co-equal contenders; frozen prior
  voices (subject entry, continuo, ground) are `FrozenNeighbour`, **not** a
  fifth function.
- **OD-2** — distinct from this model: that is the time-varying *instrument*
  binding (timbre/concertante), deferred. This is the time-varying
  *function* binding.
- **FD-1 … FD-13** — §1.

## 6. What this design requires that it does not yet settle

- **Weights and `lead_tenure_target` are unproven** — first-guess
  magnitudes, ear-tuned in F6. The architecture is fixed; the numbers are
  not.
- **Beam adequacy under heterogeneous grids** is an ear question, measured
  in F4, not decided here.
- **`follower` referentiality depth** — how literally `_make_follower`
  echoes `lead_material` (strict imitation vs motivic allusion) is left to
  F3/F6; the contract guarantees the *input* is available, not the dialect.
- **Idiomatic function realisation** (FD-6) — how a function reads on each
  instrument (harpsichord pedal = trill) is an Idiom-layer concern, named
  but not built this design.
