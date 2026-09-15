# DCP subject library — the subject-generator (sg) pipeline

This directory is the **committed source of every subject** the compose pipeline draws
(`DcpSubjectSource`). It is produced entirely by the three-stage sg pipeline below; nothing
here is hand-authored. A subject is key/mode-free invertible double counterpoint tied to a
**frame** (metre · bars · harmonic rhythm · voice count); each frame keeps its own subfolder.

## Layout — one subfolder per frame

```
<metre>_<bars>bar_<harmonic_rhythm>_<N>v[_line]/
    subject_prizes.yaml     the ONE manifest: the --manifest-limit best-ranked subjects + the
                            full prize span. COMPOSE reads it, and the layered CS2 sweep
                            (--voices 3) reads it too, unioning the prize and subject spans;
                            browsably small.
    _readme.csv             one row per prize, the browsable index.
    provenance.json         git rev, sweep tallies and `subject_source` of the run that produced
                            the frame.
    prize_<key>_<seed>_<NN>.{mid,note,pdf,yaml}    rendered prize demos.
    subject_<key>_<seed>_<NN>.{…}                  rendered non-prize demos (top --demos).
```

**Every manifest row is named** (operator ruling 2026-09-15). Its `stem` is `prize_`/`subject_`
+ the canonical key (C or Am) + the sweep seed + its rank `NN` (its position in the ranking). A
compose names the row it drew in the `.trace` (`L1 Subject`) and the `.brief` (`drawn_subject`),
and `--subject <stem>` pins any row. A name does not promise demo files: only the prizes and the
top `--demos` are rendered, and `tools\dcp_render_entry.py --stem` renders any other row on
demand.

**Which composer built a frame** (2026-09-15). The manifest header, and `provenance.json` after
promotion, carry `subject_source`: `{product: joint, head_source: …}` for the head-first joint solve;
`{product: complex, archetype: …, rhythm_source: …, head_rhythms: …}` for subjects COMPOSED gesture-first
and each frozen against a solved countersubject (`--product complex`), whose rows also carry the subject's
`gesture` recipe. `head_rhythms` is how the composed heads drew their opening rhythm: `corpus` (Bach's
counts, uniform 8th/16th openings included) on a 1-bar frame since 2026-09-15, `distinctive` otherwise; a
complex frame stamped without it drew distinctive heads. A manifest written before the stamp reads `product: unrecorded`; every frame committed before
2026-09-15 was built by the joint path. A composed subject arrives on a chord tone of the frame's final
slot (the tonic triad on a 1-bar frame, the dominant triad under the 2-bar I→V skeleton). It has at
least six notes, and its notes before the close use at least two values (operator ruling 2026-09-15).

**Invertible and line frames** (operator rulings 2026-09-15, `docs/Tier3_Design/sg_engaging_subjects_solution.md`
§4.6). A genre's `invertible:` flag names the frame its countersubject is drawn from. The invertible frame is the
default: every invertibility mode solved, the rung-first order below. A LINE frame (a `_line` folder) holds a
countersubject chosen for its line, still required to invert at the octave because the exposition sounds it
above the answer, with no rung in its listed order. No line frame exists yet. A plain-mode solve was measured to
make plunging, one-way countersubjects (listed: 13.4 diatonic steps, 77% moving one way; Bach's counter-lines span
5.8 and move one way 14% of the time), so the line countersubject is to be constructed, and `--invertible false`
refuses until that composer is built. The manifest `frame:` header records `invertible`. Every shipped genre
draws the invertible frame.

**The listed order is the reachable library.** A compose draws only from the `subjects:` span, so an
invertible frame's sweep ranks by intricacy RUNG (grail > tour_de_force > rich > ordinary). Inside a rung it alternates
HEAD CLASSES at the Bach class shares, so the top `--manifest-limit` rows keep the class mix instead of
the stretto-quality order (which favours run-shaped heads); inside a class it alternates NOTE COUNTS at
the survivors' own shares, so they keep the density the composer made instead of the capability order's
(which favours thin subjects: ranked by it, the complex 1-bar frame listed 6.8 notes from a 7.9-note
survivor pool, a fifth of it five notes or fewer). Joint stretto quality, capability and CS life order
the rows within one note count of one class; head memorability (`subject_interest`) is reported, not
ranked. A frame keeps the order it was swept with: one swept before 2026-09-15 is grail-first, then
capability, then head memorability.

The voice count is **always** suffixed, so 2-voice and 3-voice frames are symmetric and
self-labelling:

- `4-4_1bar_bar_2v/`  — the 2-voice invention frame (subject + CS1). Since 2026-09-15 the COMPLEX
  product (`subject_source.product: complex`): composed subjects, each frozen against a solved
  countersubject — first promoted after the operator's blind ranking of prize demos put it ahead of
  the joint frame it replaced (13 of 20 winners against 0), then re-swept the same day with 1-bar
  heads drawn on Bach's opening rhythms (`head_rhythms: corpus`) and the density-neutral listed
  order, which a blind ranking of rows drawn from each frame's listed span put ahead of the first
  complex frame (10 of 20 winners against 7), then swept once more under the operator's subject rule
  (at least six notes, two note values before the close) and promoted: its listed rows average 8.68
  notes against 6.79 in the first complex frame.
- `4-4_1bar_bar_3v/`  — the 3-voice sinfonia frame (subject + CS1 + CS2), design S8. Layered
  2026-08-29 onto an EARLIER joint 1-bar frame and deliberately **not** re-layered since (operator,
  2026-09-15): none of the three weaver anchor subjects (`prize_Am_1013_08`, `prize_C_1010_13`,
  `prize_C_1022_24`) survives in the current 1-bar frame, so a re-layer would delete the approved
  anchors. Its rows predate stage D and carry no `answer_clean` stamp (recomputed at
  draw; see *Answer-clean* below).
- `4-4_2bar_bar_2v/`  — the 2-bar invention frame (joint; the canon genres pin from it).
- `4-4_2bar_bar_3v/`  — the 3-voice layer over the 2-bar frame (joint; 76 prizes). Committed without a
  `provenance.json`, so its product is read from history, not a stamp.
- `3-4_1bar_bar_2v/`  — the 3/4 1-bar 2-voice frame (joint; 74 prizes from 800 pairs). Committed without
  a `provenance.json`, like the frame above.

`cs2_reference/` is a hand-kept reference, not a swept frame.

## One manifest — the CS2 layerer unions its two spans

A sweep writes a single `subject_prizes.yaml` (operator ruling 2026-09-01; the retired
complete `subject_all.yaml` is gone — the complete set OOMs structurally). It carries two
spans: the full **prize** stratum and the `--manifest-limit` ranked **subjects** top.
`subject_dcp_layered` (the CS2 sweep) lays a third line onto **every octave-invertible
survivor**, so it reads this file and **unions** the two spans (deduped by subject identity),
which recovers every prize even when `--manifest-limit` truncates the subject span — the joint
1-bar frame listed the top 500 of its 2,216 prizes. `--manifest-limit` therefore bounds only
the non-prize tail the layerer sees; the prize span is always full.

## The pipeline — search → (finalize) → promote

Run everything with the checkout's own venv python. All commands are PowerShell, from the
worktree/checkout root.

### 1 · search — `tools\dcp_subject_search.py`

Sweeps a frame, certifies invertibility in double counterpoint, ranks, and writes the two
manifests + demos into a scratch `--out` folder. The sweep has **two modes**, and choosing the
wrong one is the classic *"no prizes"* surprise — read the next block before running.

#### Two sweep modes — `--skeletons` vs the seed sweep

Once the frame is fixed, generation has exactly **two axes**:

1. **The harmonic skeleton** — the chord-per-slot progression. Every skeleton opens on the tonic
   and closes on `V`, so only the *interior* slots vary. Its size is therefore **fixed by the
   frame**, not a knob:

   | harmonic slots | interior slots | skeletons / mode |
   |---|---|---|
   | 1 (`1-bar` @ `bar`) | 0 | **1** (tonic only) |
   | 2 (`2-bar` @ `bar`, `1-bar` @ `half_bar`) | 0 | **1** (I→V) |
   | 3 | 1 | several |
   | 4+ | 2+ | many |

   (`slots = slots_per_bar(harmonic_rhythm) × bars`; `bar`→1/bar, `half_bar`→2/bar.)

2. **The head × rhythm realization** — which memorable head (`kopfmotiv_min_pool` = **20** per
   unit, tie-broken on the unit's RNG) clothed in which km-template rhythm (`--per-mode-limit`
   templates per invertibility mode, divided across the heads). **This is where prizes live.**

`--skeletons` enumerates axis 1 exhaustively and runs **one unit per (skeleton, opening degree)**
at a single realization depth — deterministic, complete over skeletons, zero redundancy. The
**seed sweep** (the default; `--seeds N`, no `--skeletons`) re-runs those units under N seeds,
and each seed draws a **different head pool and different rhythm templates** — i.e. it samples
axis 2 deeply. The two modes are not rivals; they cover different axes:

- **Many skeletons (≥3 slots)** → `--skeletons` is right: enumerate every progression exactly
  once instead of re-hitting the common ones by luck.
- **Few skeletons (the 1- and 2-bar bar-rate invention frames = 1 skeleton) → the seed sweep is
  right.** `--skeletons` there runs just **4 units** (2 modes × 2 opening degrees × 1 skeleton) at
  depth 40 → ≈800 pairs, and finds **essentially no prizes**. All prize variety on these frames
  lives in axis 2, which only seeds (or a large `--per-mode-limit`) reach.

**Both committed 2-voice libraries were built by seed SWEEPS, not `--skeletons`** — the 1-bar by a
COMPLEX sweep (100 seeds, 2026-09-15), the 2-bar by a joint one (≈500 seeds / ≈400k pairs,
2026-09-01) — and prize density depends on the frame AND the product:

| frame | product | pairs | with self-stretto | prizes | prize rate |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v` | complex, 100 seeds | 75,896 | 134 | **70** | 0.09 %/pair |
| `4-4_2bar_bar_2v` | joint, ≈500 seeds | 398,762 | 1,082 | **161** | 0.04 %/pair |

(The first complex 1-bar frame, on distinctive-only heads and with no note floor, held 134 prizes from
77,866 pairs: denser subjects stretto less often. The joint 1-bar frame before it
held 2,216 prizes from 398,600 pairs, 0.56 %/pair. Joint pairs
are many countersubjects of few subjects, and a joint subject is bent until it strettos; a complex
subject is composed first and never bent, so fewer of them stretto, but the listed rows are
distinct composed subjects. Distinct prizes saturate with depth, and a sweep since stage D also
refuses every pair that is not answer-clean — see below.)

**Answer-clean (stage D, 2026-09-02).** The sweep refuses a pair whose countersubject, transported
to sound against the answer, carries a hard fault there, and stamps `answer_clean` on every row it
writes. A frame swept before 2026-09-02 carries no stamp: the composer recomputes the verdict per
row, skips a non-clean row in a draw, and refuses a pin on one wherever the exposition sounds the
countersubject against the answer (`subject_source_dcp_select`).

A 1-bar subject self-strettos trivially; a 2-bar subject rarely — so the **2-bar frame is ≈14×
prize-poorer** at equal depth (≈400k pairs each). "Lots of 2-bar prizes" therefore needs a **large seed budget** (distinct-prize
yield scales ~linearly with pairs until the finite head×rhythm space saturates), and, if that
ceiling is too low, a **wider head pool** — `kopfmotiv_min_pool` in `data/rules/sg_tunables.yaml`,
a *global* tunable that lifts the whole prize space (touches all generation, so a deliberate
decision). Skeletons cannot help a 2-slot frame — it admits exactly one.

#### Commands

**2-voice invention library — PRIZE-mining (low-slot frame → seed sweep, NOT `--skeletons`):**
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --seeds 500 --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_2bar_bar_2v
```
Raise `--seeds` for more distinct prizes (and/or `--per-mode-limit` for deeper rhythm sampling
per unit); watch the prize count flatten (saturation) in the live tallies.

**The committed 1-bar library — the complex product** (≈10 min at `--workers 32`, which needs ≈12 GB of
free commit memory; 70 prizes):
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --product complex --seeds 100 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --out output\subjects_complex_v3\4-4_1bar_bar_2v
```
**Multi-skeleton frame (≥3 slots) — complete skeleton coverage via `--skeletons`:**
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --skeletons --length-bars 4 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_4bar_bar_2v
```

**3-voice sinfonia frame** (layers CS2 onto the committed 2-voice frame — reads its
`subject_prizes.yaml`, unioning the prize and subject spans; the 2-voice sibling must be
swept + promoted first). `--out` is the **parent**: the layered sweep names its own
`4-4_1bar_bar_3v` subfolder under it (it knows its frame), so a 3-voice run can never land in
a 2-voice-named folder:
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --voices 3 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp
```

Add `--max-units 20` for a quick sanity slice before the full run.

### 2 · finalize (after a killed run, or to name an older frame) — `tools\dcp_finalize_manifest.py`

A run killed before its final stage leaves `subject_prizes.yaml` with null stems and no demos.
Finalize renders the prize demos and stamps their stems, then names every row of the
`subjects:` span by its rank, from the manifest alone — no re-solve. Naming renders nothing. On
a frame whose prizes are already finalized (one promoted before every row was named) it skips
the render and only names the rows, refusing any named row whose name disagrees with its rank.
Promote refuses an unnamed row, so run this first.
```
.venv\Scripts\python.exe tools\dcp_finalize_manifest.py output\subjects_dcp\4-4_1bar_bar_2v
```

### 3 · promote — `tools\dcp_promote_subjects.py`

Copies the manifest + the demos + a provenance stamp verbatim from the scratch `--src` into
the committed library here, keyed by each manifest's frame header. `--src` is the **parent**
of the frame folder(s).
```
.venv\Scripts\python.exe tools\dcp_promote_subjects.py --src output\subjects_dcp
```

### Re-render one row — `tools\dcp_render_entry.py`

Every manifest row is a lossless render source (pitch levels + skeleton + frame header), so any
row rebuilds its demo family without re-solving:
```
.venv\Scripts\python.exe tools\dcp_render_entry.py data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --stem prize_C_1000_00
```

### Re-rank a committed frame — `tools\dcp_rerank_manifest.py`

Read-then-report: re-gate and re-rank a committed frame's rows through the CURRENT rules
(without re-solving) and print the diff — how many rows re-evaluate clean vs are lost to a
gate the sweep predated, and the prize count before vs after. It writes nothing; promoting a
re-ranked manifest is a separate operator decision, and only a **re-sweep** recovers pairs the
old dedup discarded (they are not in the manifest to recover):
```
.venv\Scripts\python.exe tools\dcp_rerank_manifest.py data\counterpoint\subjects\4-4_1bar_bar_2v
```

## The knobs — each controls exactly one thing

| flag | controls |
|---|---|
| `--seeds` | **seed-sweep depth**: number of random units per (mode, opening degree) — each seed a fresh head pool + rhythm draw. The prize lever on low-skeleton frames. Default `24`; the committed libraries used ≈100. **Ignored under `--skeletons`** |
| `--seed-base` | first seed of the sweep (default `0`); shift it to extend an existing sweep with fresh, non-overlapping draws |
| `--skeletons` | enumerate every harmonic skeleton **once** (deterministic, complete, no redundancy) instead of the seed sweep. Right only for **≥3-slot** frames; on a 1-skeleton frame it runs 4 units and finds ~no prizes (see *Two sweep modes*) |
| `--per-mode-limit` | rhythm-template draw budget per invertibility mode per unit (divided across the ~20-head pool). The *other* realization-depth lever; raise to hunt prizes deeper. Cost ~linear |
| `--max-units` | how much of the sweep space actually runs (cost / coverage; `0` = all) |
| `--manifest-limit` | how many top-ranked subjects `subject_prizes.yaml` lists in full beside the always-full prize span (`0` = all; default 500). Bounds only the non-prize tail the CS2 layerer sees |
| `--demos` | how many top-ranked survivors are **rendered** as demo files (every prize is rendered on top regardless). Affects neither manifest: every listed row is named either way |
| `--voices` | `2` = fresh S+CS1 sweep; `3` = layer CS2 onto the committed 2-voice frame |
| `--product` | `joint` (default) = the head-first joint S+CS solve; `complex` = compose each subject gesture-first and solve a countersubject against it frozen (12 subjects × 4 CS draws per mode per unit; `--per-mode-limit` and `--head-source` are inert). Stamped as `subject_source`. EAR-gated |
| `--head-source` | joint only: `enumerated` (default) or `gesture` (the resolved-leap head pool). Stamped as `subject_source.head_source` |
| `--invertible` | `true` (default) = the invertible frame; `false` names its LINE frame (the `_line` folder) and is refused until the line countersubject's composer exists (see *Invertible and line frames*). Recorded in the manifest `frame:` header; a campaign frame sets `invertible:` in its config instead |

The head-pool size (`kopfmotiv_min_pool`, default **20**, in `data/rules/sg_tunables.yaml`) is the
**prize-space ceiling** for a fixed skeleton: no seed count exceeds the distinct subjects the top
heads × their rhythms can form. Widen it to raise the ceiling — but it is a *global* tunable that
reshapes all generation, so change it deliberately, not to chase one frame.

A **prize** (GRAIL) is a survivor invertible at BOTH the tenth AND twelfth, **and** strettable
against BOTH a delayed copy of itself (**self-stretto**) AND its melodic inversion
(**mirror-stretto**) — the rarest find, always rendered and listed regardless of the curated cap.
Self-stretto is the binding rarity on longer frames: a 2-bar subject seldom self-strettos, which
is why the 2-bar frame yields ≈30× fewer prizes than the 1-bar (table above).
