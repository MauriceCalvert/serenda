# Spec: planner_authority — the planner / close-engine / renderer authority split

**Status:** Specification, partly built (corrected 2026-09-15: this read "Nothing here is built"; see the build-state list below and the AS BUILT notes at §4.7, §5.1b, §5.10). Derived mechanically from
`docs/Tier3_Design/planner_authority.md` (the live design, operator-ruled 2026-08-05) and its two
companions. Where this spec states a number, §16 says whether it is MINED or AUTHORED.

**Responsibility:** Give the five build steps of `planner_authority.md` §8 a contract precise enough
to transcribe into code without a further decision: exact module paths, exact frozen dataclasses,
exact keyword-only signatures, exact constants with values and homes, exact deterministic
algorithms, exact assertions with their messages' content, exact data-file grammars, and exact
`check_` fixtures including the ones each checker must reject.

**Design:** `docs/Tier3_Design/planner_authority.md` (architecture) ·
`planner_authority_measurements.md` (every number) · `planner_authority_rejected.md` (what must not
be re-proposed).

**New packages:** `src/close/` (the close engine) · `src/axis_draw/` (the mined-rate draw machinery).

**New modules in existing packages:** `src/planner/body_length.py`, `src/planner/rhythm_plan.py`,
`src/planner/rhythm_plan_context.py`, `src/planner/rhythm_plan_counts.py`,
`src/common/domain_rhythm_plan.py`, `src/common/constants_planner_axes.py`,
`workflow/tools/lawcheck/r1_units.py`, `workflow/tools/lawcheck/r1_positions.py`,
`workflow/tools/lawcheck/r1_rules.py`, `workflow/tools/lawcheck/check_l028.py`,
`workflow/tools/lawcheck/check_a005.py`, `tools/mine_planner_axes.py`, `tools/research/mine_close_shape.py`,
`tools/distribution_check.py`. The full manifest, with every module's contents, is §12.

**Build state of the paths above (checked 2026-09-15).** *In the tree:* `src/close/` (`close_append`, `close_length`, `close_shape`, `close_statistics`); `src/axis_draw/` (`axis_artefact`, `axis_distribution`, `axis_hull`, `axis_quote`, `axis_streams`); `src/planner/body_length.py` (tests are its only importers); `src/common/constants_planner_axes.py`; `workflow/tools/lawcheck/r1_units.py`, `r1_positions.py`, `r1_rules.py`, `check_l028.py`; `tools/research/mine_close_shape.py`; `data/lawcheck/r1_units.yaml`; `data/grammars/close_shape.yaml`. *Never committed:* `src/close/close_engine.py`, `close_handover.py`, `close_harmony.py`; `src/planner/rhythm_plan.py`, `rhythm_plan_counts.py`; `src/common/domain_rhythm_plan.py`; `workflow/tools/lawcheck/check_a005.py`; `tools/mine_planner_axes.py`; `tools/distribution_check.py`; no `planner_axes.yaml` under `data/mined/` or `data/grammars/planner_axes/`. *Refused 2026-09-15 and deleted or never to be built* (`planner_authority_rejected.md` §9): the per-slice artefact (its mine, file, parser and loader), `axis_resolve`, `axis_walk`, `blend_conditioned`, `close_context`, `rhythm_plan_context`, and all of step 5.

**Data:** `data/lawcheck/r1_units.yaml` · `data/grammars/close_shape.yaml` (corpus-wide) ·
`data/mined/<slice>/planner_axes.yaml` (mine output) · `data/grammars/planner_axes/<slice>.yaml`
(promoted, compose-time).

**Depends on:** `common.domain` (`FormalPlan`, `HarmonicGrid`, `HarmonicSlot`, `CadenceSpec`,
`FigurationSpec`, `ResolvedBrief`, `Scoring`, `DramaturgicArc`), `common.constants`,
`theory.grid_harmony.slot_at`, `theory.metre.bar_length`, `planner.key_planner.tonic_midi_class`,
`planner.cadence_planner.build_cadence_spec`, `planner.plan_invariants`. Stdlib only beyond that
(`ast`, `fnmatch`, `math`, `random`, `pathlib`, `yaml` — `yaml` is already a project dependency); no
new third-party dependency. `analysis.io.paths` and `analysis.io.corpus_provenance` are imported by
`tools/mine_planner_axes.py` only, never from `src/` (§6.2 rule 3, A006/A009).

**Build order (`planner_authority.md` §8), and what each section here specifies:**

| step | section | may begin |
|---|---|---|
| 1 · the R1 lawcheck | §3 | now |
| 2 · length as an output | §4, §4.3b | after the genre-length mining run |
| 3 · the close engine | §5 | after §4 — **except §5.3, which step 2 needs**: §4.3 step 2 calls `plan_close_length(shape=load_close_shape())`, so `close_shape.py`, `close_statistics.py` and `close_length.py` are pulled forward into step 2 and the dependency runs both ways over exactly those three modules. Nothing else in §5 moves |
| 4 · the draw machinery | §6, and §9's pure half | hull blend, streams and quote gate built and live; the artefact half **REFUSED** 2026-09-15 |
| 5 · the rhythm plan | §7 | **REFUSED** 2026-09-15 (`planner_authority_rejected.md` §9) |

---

## 1. Scope

### 1.1 In scope

The five build steps above, the layer prohibitions of `planner_authority.md` §6 and their checkers
(§8), the distribution test of §7 of that document (here §9), the data-file grammars (§11), the
module manifest (§12), and the caller preconditions (§13).

### 1.2 Out of scope, deliberately

Each is named so its absence is a decision, not an omission (D014). None is deferred into prose
without a pointer.

1. The 139-site illegal-formula conversion. §3 stops the tree getting worse; converting the
   existing sites is per-step work inside §4, §5 and §7, and 60 of the 139 cannot convert until §7
   unblocks (`planner_authority_measurements.md` §6).
2. The register-constant split, the within-bar slot elements, the 1-7-1 cantizans and the
   chromaticism gates. Recorded in `harmonic_grammar_campaign.md`; not contradicted by this spec and
   not specified by it (`planner_authority.md` §9).
3. Wiring the drawn register curve (§6.8) into `GaitVariant.register_targets`. That field is keyed
   by ROLE rather than by voice; the obvious fix was built, measured and REVERTED. §6.8 specifies
   the walk and stops at the field boundary.
4. Voice separation, phase 3, learning structure from a corpus, `BaroqueGrammarModel`, byte-identity
   guards, and row A3's root-motion transition table — all standing refusals
   (`planner_authority_rejected.md` §4).
5. Anything that reaches back into a bar the body committed (`planner_authority_rejected.md` §2, the
   `reseat_cadence_seams` generalisation).
6. **The exordium.** R3 is *exordium, body, close*, and this spec specifies the body's length (§4), the
   close (§5) and the rhythm across both (§7) — but no exordium engine. `OPENING_BARS` is a rate
   multiplier on the first four bars, not a formal section, and the two must not be confused. The
   opening is `vocabulary.md` §1's Phase 1 and today lives in the exordium recipes
   (`data/exordia/`, `ResolvedBrief.exordium`, `docs/Tier4_Specs/exordium_recipe.md`), which R3 does
   not disturb: it names the three parts to place the close, not to re-architect the opening. Nothing
   here changes the exordium and nothing here specifies it. Its pointer is
   `docs/Tier4_Specs/exordium_recipe.md`.

### 1.3 The one thing this spec's approach does not address

`planner_authority.md` R2 gives the planner rhythm and harmony *totally*. §7 specifies that plan
completely, and it cannot ship: the run-length structure of the density class (R4d) is unmeasured,
and without it a per-bar draw at the right marginal rate produces the right histogram with the wrong
arrangement — the failure R4d exists to forbid. §7.9 states the missing measurement, its procedure,
and the throw that makes the gap loud rather than silent (L021).

---

## 2. Conventions this spec uses

Binding, and stated once so no later section has to repeat them.

### 2.1 Bar indexing

Bars are **1-based absolute piece bars** (`definitions.md` §4.2, §17). A per-bar plan tuple is
**0-based over the whole piece**, so bar `b` reads index `b - 1`, and a span at 1-based `start_bar`
reads its `i`-th (0-based) bar at `start_bar - 1 + i`. This is the `AriosoPlan.bar_class` /
`GaitVariant.register_targets` convention (`planner_authority.md` §3) and every new structure here
copies it.

**Which of the two existing read contracts:** the ASSERTING one. `figuration_span_frame.py`
asserts `1 <= bar <= len(targets)` and calls a hole a planner bug; `melody_core`'s frame builder
silently substitutes a constant when the tuple is short. Every read in this spec asserts. A short
plan is a planner defect, never a render-time substitution (L021, D008). *(Both named modules are
the 2026-08 tree's: `src/figuration/` was deleted with the VM migration, and the substituting
reader was made to assert at the parts core's K11 (§17 item 5). The asserting contract is the
only one left.)*

### 2.2 Voice index, and the word "actuator"

`planner_authority.md` R2 says the planner defines the note density "for each *actuator* at each
*bar*". **Actuator** is the corpus-side read unit (`tNote.actuator`, `axes.md` §9). Its engine-side
counterpart is the **voice index**: 0-based, voice 0 = highest, voice `voice_count - 1` = lowest
(`definitions.md` §10). Every plan in this spec is keyed by voice index. `upper` means voice 0 and
`lower` means voice `voice_count - 1`; under the standing 2-voice rule (`vocabulary.md` §4) those are
voices 0 and 1.

There is no existing per-bar **and** per-voice structure in the plan domain to copy:
`register_targets` and `bass_targets` are two single-voice fields, not a voice-indexed dimension.
§7.2 therefore adds a **voice-keyed container**, not one field per voice, because `for each
actuator` does not generalise as a field pair.

### 2.3 Units

Whole-note durations as `Fraction` (`definitions.md` §1). `bar_length = Fraction(metre[0],
metre[1])` — **per `theory.metre.bar_length`, which returns `Fraction(metre[0], metre[1])` with no
factor of 4** — never stored independently. `definitions.md` §2 and §3 state the formula as
`Fraction(numerator, denominator) * 4`, which is four times the value the function returns and
disagrees with §2's own table (4/4 gives `Fraction(1)`, and `Fraction(4, 4) * 4` is 4). The code is
right and the Tier-1 doc is wrong; §17 carries it. Pitches are concert MIDI ints (§8). Degrees are
1-based (§6). Two distinct quantities, in R1's own unit terms, and they must not be conflated:

* a **note density** is a RATE in attacks per bar — R1's `density` unit — carried as a `float` by the
  `density_centre` curve axis and by `walk_curve`'s return (§6.8, §10.2);
* an **attack count** is R1's `number of notes` unit, an `int`, and is what `SlotRhythmPlan.counts`
  holds.

The single conversion between them is §7.6 step 2, and it is R2's sanctioned L028 crossing (L028 sanctions one other since 2026-10-01: the breath clock, `theory.tempo_seconds.seconds_of`). Surface rhythm is **events per notated
beat**, a `Fraction`.

### 2.4 Naming

No roman numerals in this document (CLAUDE.md). The tonic is "degree 1", the dominant "degree 5".
`HarmonicSlot.numeral` remains the internal string encoding and is read, never printed here. Code is
ASCII (L019). All dataclasses are `frozen=True` (L022).

**All calls are keyword (L020), with one stated carve-out:** a `tools/` CLI entry point is
`def main(argv: list[str]) -> int` positionally, matching the since-retired `tools/plagiarism_scan.py`, because the
tests call it in-process and the house form is already established. Every other signature in this spec
is keyword-only.

New modules are
at most 80 SLOC and new functions at most 30 SLOC (M008); the manifest in §12 is decomposed to
respect that. **`tests/` is exempt from M008 entirely** (operator ruling 2026-08-06, now in
`laws.md` M008 and enforced by `check_m008._is_test`), so §14's test modules are laid out by what
they test and never by a statement count — §14.3 is one file because the machinery it exercises is
one package, not because it fits under a cap.

---

## 3. Step 1 — L028 and its checker

The R1 lawcheck. It converts nothing; it stops the tree acquiring a 140th illegal formula, and it
makes every later step measurable.

### 3.1 The law entry

Added to `docs/Tier1_Normative/laws.md` under `## Language`, after L027, as a single physical
markdown list item — the shape `findings_lib.LAW_ID_RE` (`^- \*\*([A-Z]\d{3})\*\*`) requires.
L028 is the next free id: L001–L027 exist, L012 and L024 are in the Revoked appendix, and L023 is
absent from the file entirely.

> - **L028** No arithmetic across disjoint musical units (operator ruling 2026-08-05, R1 of
>   `planner_authority.md`). The five units are *number of notes · time · metre · tempo · note
>   density*, and a musical quantity of one unit may not be derived from another. Three FAMILIES of
>   construction are forbidden outright: a multiplicative or modular combination of two different
>   units; a modulus on a bar or slot index, or by a literal period, used to select a musical value;
>   and a musical quantity scaled by, or interpolated over, a fraction of a total. Coordinate
>   conversions between two quantities of the SAME unit (`onset // bar_length`,
>   `bar_length / min_duration`) and dimensionless conversion factors (`TICKS_PER_QUARTER`,
>   `Fraction(n, d) * 4`) are not combinations and are legal, as are pitch-class and diatonic-degree
>   wraps, which are identities rather than clocks. The one sanctioned unit crossing is R2's own: the
>   planner converts its planned note density into a note count at exactly one site, which declares
>   itself. Enforced by `workflow/tools/lawcheck/check_l028.py` (nine rules over the three families)
>   against the unit registry `data/lawcheck/r1_units.yaml`; a legitimate site declares itself with a
>   `# lawcheck: L028 <reason>` comment on **any line of the offending expression**, the L001
>   convention widened to a multi-line expression. Whether the registry classifies a name CORRECTLY is
>   a named review-gate — no checker can judge it (E007).

**The quoted block is the entry as first added (2026-08-05).** The live text in `laws.md` L028
has since grown in two places, and `laws.md` is authoritative: it sanctions TWO unit crossings, R2's
density-to-count site and the breath clock `theory.tempo_seconds.seconds_of` (2026-10-01, amended by
the operator ruling of 2026-11-21), and it exempts test code at the `pathroot.is_test` boundary it
shares with M008 (operator ruling 2026-08-13; §3.5 step 0).

### 3.2 The unit registry

```yaml
# data/lawcheck/r1_units.yaml
# The L028 name classifier. Two independent lookups per identifier: a UNIT and a ROLE.
# Patterns are matched against the identifier's LAST dotted segment, lowercased, in
# declaration order; the first match wins; no match means `none` / `plain`.
# A pattern is a shell-style glob (fnmatch), never a regex.
schema_version: 1

# --- UNIT: one of notes | time | metre | tempo | density. Unmatched -> none. -----------
# ORDER IS LOAD-BEARING: most specific span first, `time` LAST as the catch-all. A
# density identifier is almost always ALSO a bar identifier (notes_per_bar), so `density`
# must be consulted before `time` or its patterns are dead entries.
dimensionless:            # conversion factors and declared ratios, not quantities
  - ticks_per_quarter
  - numerator
  - denominator
  - "*_ratio"
  - "*_fraction"
  - "*_frac"
  - "*_share"
  - "*_pct"
  - "*_weight"
  - "*_scale"
  - "*_pos"               # arc_pos and its family: a normalised position IS a ratio
  - "*_position"
  - "*_at"                # swap_halves_at: a declared fraction of a span
  - "*_point"
density:
  - density
  - "*_density"
  - notes_per_bar
  - "*notes_per_bar"      # reference_notes_per_bar, notes_per_bar_mid
  - "notes_per_bar*"
tempo:
  - bpm
  - "*_bpm"
  - "*_bpm_per_*"         # _DENSITY_BPM_PER_NOTE: a bpm-per-note gradient IS a tempo
  - tempo
  - "*_tempo"
notes:
  - "*note_count"
  - "*_notes"
  - "*_attacks"
  - "*_onsets"
  - note_count
  - attack_count
  - onset_count
  - count
  - slots
  - period               # R1 outlaws `period / 2.27` by name; the bare name must classify
  - "*_period"
  - cycle
  - "*_cycle"
metre:
  - metre
  - time_num
  - time_den
  - metre_authority
time:                     # LAST: the broadest span, so nothing above it is shadowed
  - bar_length
  - "*_bar_length"
  - bar
  - bars
  - "*_bars"
  - "*_bar"
  - abs_bar
  - onset
  - "*_onset"
  - offset
  - "*_offset"
  - duration
  - "*_duration"
  - span
  - "*_span"
  - beat
  - beats
  - "*_beat"
  - start
  - "*_start"
  - end
  - "*_end"

# --- ROLE: one of index | total. Unmatched -> plain. -----------------------------------
# NOTE the bare loop names i / j / k are DELIBERATELY ABSENT: `if i % 2 == 0` over a list
# position is ordinary code (src/theory/rhythm_order.py:23), and making it a violation
# would drown the rule. A genuine slot clock spelled with a bare `i` is caught by L028b3
# instead, which does not consult the role span at all.
index:
  - bar
  - abs_bar
  - keyed_bar
  - bar_idx
  - bar_index
  - "*_index"
  - "*_idx"
  - variant
  - seed
total:
  - total_bars
  - "*_total"
  - total_*
  - body_end
  - piece_end
  - n_bars
```

**Ordering is load-bearing in both directions.** `dimensionless` precedes every unit span, so
`*_ratio` beats `*_bar`. `density` and `tempo` precede `time`, so `notes_per_bar` classifies `density`
rather than being shadowed by `time`'s `*_bar`. `time` is last because it is the broadest.
`*_period` and `*_cycle` sit under `notes` because a period is a count of bars used as a divisor,
which is exactly what R1 outlaws.

**`total` matches `total_*`, not the bare `total`.** A local named `total` holding a count of attacks
is ordinary code (§7.6 uses one, renamed `attacks` for exactly this reason); a name like `total_bars`
or `total_span` is a piece total. The prefix form is the distinction, and it is the review-gate half of
L028.

### 3.3 The classifier

### 3.3a Four modules, because M008 forces two seams — and both are real

The registry, the classifier, the position sets and the nine rule predicates come to 208 counted
statements together. **M008's 80-statement module cap admits no exception**, so this is not one module,
and the split is stated here rather than left for the implementer to invent under a size cap:

```
workflow/tools/lawcheck/
    r1_units.py      # WHAT DOES THIS NAME MEAN -- UnitRegistry, lookup, is_dimensionless,
                     #   load_unit_registry, classify, _callee_name.  72 statements
    r1_positions.py  # WHERE DOES IT SIT -- _MOD_OPS, _SCALE_OPS, _COMBINE_OPS, ModPositions,
                     #   _binop_ids, _test_roots, mod_positions.  30
    r1_rules.py      # IS THIS EXPRESSION ILLEGAL -- _RATIO_CALLS, the nine rule
                     #   predicates, _RULES, first_matching_rule.  68
    check_l028.py    # the walk, the opt-out and the message.  38
```

*Re-measured 2026-12-07 with `check_m008._statement_lines`: `r1_units.py` 73, `r1_positions.py` 31,
`r1_rules.py` 68, `check_l028.py` 40 (it has since gained the test-path exemption and a `_scope`
helper). All four remain under the cap; the figures in the block above are the as-transcribed
counts.*

**These counts are MEASURED, not estimated, and the distinction is load-bearing.** This spec's first
revision put `mod_positions` in `r1_rules.py` under a "~55 SLOC" estimate; the transcription came out
at **98 statements, 18 over the cap** — and M008 said nothing, because `gitdate.is_new` then FAILED
OPEN on any file git did not yet track. **Since #0279 it does not**: a path present on disk but absent
from `HEAD`'s tree is classified NEW, and only genuinely unknown provenance (git unavailable, no
resolvable `HEAD`, a dateless shallow clone) still fails open — so the gate would catch that
98-statement module today, while it is being written. It is still not proof. A green lawcheck run does
not on its own establish that a new or edited module obeys M006/M008: `--new-only` reports an
already-over-cap module only when it grows, and the hook lints the working tree, not the index. A SLOC
estimate in a spec therefore remains a number nobody should trust. Anyone re-splitting these modules
re-measures with `check_m008._statement_lines`; nobody re-estimates.

The cap is a forcing function for cohesion, and here it forces two right seams: **classification is a
question about a NAME, position is a question about WHERE an expression sits, judgement is a question
about WHAT it does.** The three change for different reasons — the registry moves when the tree gains a
naming convention, the position sets move when Python gains a test context, the rules move when R1 is
re-read — so they were always three things. The local import chain is one-way and acyclic:
`r1_positions.py` imports nothing local; `r1_rules.py` imports `r1_units` and `r1_positions`;
`check_l028.py` imports all three, by bare module name, the flat-script convention the suite already
uses for `mainguard.py` and `pathroot.py`. None of the three exposes a `check`, so
`check_every_per_file_checker_is_wired` (which globs `check_*.py`) ignores all three correctly.

**`first_matching_rule` is a table, not an if-chain** (A001: if-chains forbidden, use declarative
rules). The nine predicates are module-level functions of one uniform signature, and the dispatch is
an ordered tuple walked in §3.4's table order:

```python
_Predicate = Callable[..., bool]

_RULES: tuple[tuple[str, _Predicate], ...] = (
    ("L028a",  _mixed_units),
    ("L028b1", _index_modulus),
    ("L028b2", _index_modulus_in_subscript),
    ("L028b3", _literal_period_in_test),
    ("L028c1", _fraction_of_total),
    ("L028c2", _total_over_count),
    ("L028c3", _position_over_total),
    ("L028c4", _position_over_total_via_call),
    ("L028d",  _scaled_by_float_literal),
)


def first_matching_rule(*, node: ast.AST, registry: UnitRegistry, positions: ModPositions) -> str:
    """The first rule id matching *node* in S3.4's table order, or "" for none."""
    for rule_id, predicate in _RULES:
        if predicate(node=node, registry=registry, positions=positions):
            return rule_id
    return ""
```

The tuple's ORDER is the precedence §3.4 specifies, and it is the only place that order exists — so
changing precedence is a line move, not a re-read of nine nested branches. Each predicate is a single
boolean expression over §3.4's stated condition, well inside M008's 30-statement function cap.
`UnitRegistry` and `classify` come from `r1_units`; `ModPositions` and the operator sets come from
`r1_positions`.

```python
# workflow/tools/lawcheck/r1_units.py
def classify(*, node: ast.AST, registry: UnitRegistry) -> tuple[str, str]:
```

Returns `(unit, role)` for one expression node. Pure, total, no recursion beyond the cases below.

| node | result |
|---|---|
| `ast.Name` | `registry.lookup(name=node.id)` |
| `ast.Attribute` | `registry.lookup(name=node.attr)` |
| `ast.Call`, callee in `_CLAMP_CALLS` | see THROUGH the clamp: the first non-`"none"` unit over `node.args` and the first non-`"plain"` role over `node.args`, taken independently; `("none", "plain")` for a call with no arguments |
| `ast.Call`, any other callee | `registry.lookup(name=_callee_name(node=node))`; `_callee_name` is the callee's `id` for a `Name` and its `attr` for an `Attribute`, else `""` |
| `ast.Constant` | `("none", "plain")` |
| `ast.Subscript` | `classify(node=node.value, registry=registry)` |
| `ast.UnaryOp` | `classify(node=node.operand, registry=registry)` |
| `ast.BinOp` | unit and role propagate **INDEPENDENTLY**: the unit is the LEFT operand's when it is not `"none"`, else the RIGHT operand's; the role is the LEFT operand's when it is not `"plain"`, else the RIGHT operand's |
| anything else | `("none", "plain")` |

**Unit and role propagate independently, and the coupling this replaces was a real defect.** §3.2's own
header states the registry performs "two independent lookups per identifier: a UNIT and a ROLE", and a
`BinOp` must honour that. Coupling them — taking the role from whichever side supplied the unit —
silently discards the index role from every offset bar clock whose index name carries no unit of its
own: `(bar_index - span_start)` classifies `(time, plain)` under the coupled rule and `(time, index)`
under this one. That is the commonest spelling of a bar clock in the tree, and under the coupled rule
neither `c3`, `c4` nor the `b` family could see it. Measured on the transcription, decoupling moves no
fixture except the two it was written to fix, and takes `src/` from 264 to 270 flagged sites
(`b1` +5, `c2` +2, `b3` −1 by re-attribution to `b1`).

**`_CLAMP_CALLS = frozenset({"min", "max"})`, module-private in `r1_units.py`** beside `classify`, its
only consumer. Without it `c4` cannot see either of the two real sites it exists for: both spell the
denominator `max(1, spec.bars - 1)` (`figuration/figuration_arpeggio_voicing.py:267`,
`figuration/figuration_pedal_scale.py:68`), `classify` reads a `Call` by its CALLEE NAME, `max`
classifies `("none", "plain")`, and c4's second-argument test dies there. Seeing through the clamp is
the same look-through-the-wrapper rule already applied to `Subscript` and `UnaryOp`, applied to the one
wrapper the tree actually puts in that position. It is deliberately a NAMED two-element set and not a
general "an unclassified call propagates from its arguments": that generality would make
`round(density * beats)` classify as `density` and cascade through rules a and d, which is a different
change with a different blast radius and is not made here. With the clamp, `src/` goes 270 → 273:
`c4` 0 → 2 and `c3` 0 → 1, the first real sites either rule has ever caught.

```python
@dataclass(frozen=True)
class UnitRegistry:
    """The parsed r1_units.yaml. Span order is the declaration order and is load-bearing."""
    unit_spans: tuple[tuple[str, tuple[str, ...]], ...]   # ("dimensionless"|unit, patterns)
    role_spans: tuple[tuple[str, tuple[str, ...]], ...]   # ("index"|"total", patterns)

    def lookup(self, *, name: str) -> tuple[str, str]:
        low: str = name.lower()
        unit: str = "none"
        for span, patterns in self.unit_spans:
            if any(fnmatch.fnmatchcase(low, p) for p in patterns):
                unit = "none" if span == "dimensionless" else span
                break
        role: str = "plain"
        for span, patterns in self.role_spans:
            if any(fnmatch.fnmatchcase(low, p) for p in patterns):
                role = span
                break
        return (unit, role)

    def is_dimensionless(self, *, name: str) -> bool:
        """True only for a name the `dimensionless` span claims -- NOT for an unmatched
        name. Both classify as unit "none", and rule L028c1 must tell them apart: a
        declared ratio scaling a total is illegal, an unknown identifier is not."""
        low: str = name.lower()
        patterns = dict(self.unit_spans)["dimensionless"]
        return any(fnmatch.fnmatchcase(low, p) for p in patterns)


def load_unit_registry(*, path: Path = R1_UNITS_PATH) -> UnitRegistry:
    """Parse data/lawcheck/r1_units.yaml. Module-level cached by path."""
```

`load_unit_registry` asserts the file exists, that `schema_version == 1`, that every one of the eight
spans is present and non-empty, and that no pattern appears in two unit spans (a name classified
twice is the review-gate failing silently). `R1_UNITS_PATH` is derived from `__file__` —
`Path(__file__).resolve().parents[3] / "data" / "lawcheck" / "r1_units.yaml"` — never a config value,
the same idiom `grammar_recipes._BASE_RECIPES_PATH` uses. **`parents[3]`, not `[2]`**: the module lives
at `workflow/tools/lawcheck/r1_units.py`, three directories down from the root, where
`grammar_recipes.py` lives two down at `src/device_schedule/`. Copying the exponent rather than
recounting the depth is how that idiom goes wrong.

Matching is `fnmatch.fnmatchcase` against the already-lowercased name, so patterns are
case-insensitive in effect and a pattern with an upper-case letter can never match. `dimensionless`
resolves to unit `"none"` while still consuming the name, which is what makes rule L028c1's
"came from the `dimensionless` span" test distinguishable from "matched nothing".

### 3.4 The nine rules, over R1's three families

Every rule is purely syntactic. The three operator sets live in `r1_positions.py`, because
`mod_positions` needs `_COMBINE_OPS` for the `AugAssign` normalisation and the local import chain runs
one way (§3.3a): `_MOD_OPS = (ast.Mod,)`, `_SCALE_OPS = (ast.Mult, ast.Div, ast.FloorDiv)`,
`_COMBINE_OPS = _SCALE_OPS + _MOD_OPS`. `_RATIO_CALLS = frozenset({"Fraction", "float", "Decimal"})`
is c4's alone and lives in `r1_rules.py`.

`positions` (§3.5 step 4) is the frozen `ModPositions` that `r1_positions.mod_positions` returns from
ONE walk, and it carries **three** fields, not two: `subscript_mods` — every `ast.BinOp` in the subtree
of an `ast.Subscript.slice` — `test_mods` — every `ast.BinOp` in the subtree of an `ast.If.test`, an
`ast.IfExp.test`, a `comprehension.ifs` entry, an `ast.Assert.test`, or an `ast.Return.value` — and
`synthetic: tuple[ast.BinOp, ...]`, the `AugAssign` normalisation §3.5 describes. The first two are
`frozenset[int]` of `id()`s because an `ast` node is not hashable by value; the third is the nodes
themselves, because they do not exist in the tree and the walk has to be handed them. **Subtree
containment, not identity**, so a modulus inside a `BoolOp` test qualifies; this is stated once here and
§3.5 does not restate it differently.

| ID | Name | Condition (on one `ast.BinOp` unless stated) |
|---|---|---|
| L028a | mixed-unit arithmetic | `type(node.op) in _COMBINE_OPS` and both operands' unit is not `"none"` and the two units differ |
| L028b1 | bar-or-slot index modulus | `type(node.op) in _MOD_OPS` and the left operand's role is `"index"` and the right operand's unit is `"none"` or `"notes"` |
| L028b2 | index modulus in a subscript | `type(node.op) in _MOD_OPS` and `id(node) in positions.subscript_mods` **and the left operand's role is `"index"`** |
| L028b3 | modulus by a literal period in a test | `type(node.op) in _MOD_OPS` and `id(node) in positions.test_mods` and the **right operand** is an int `ast.Constant` or a `len(...)` `ast.Call` |
| L028c1 | fraction of a total | `type(node.op) in _SCALE_OPS` and one operand's role is `"total"` and the other operand is a float `ast.Constant` strictly between 0 and 1, **or** a `Name`/`Attribute` for which `registry.is_dimensionless(name=...)` is true |
| L028c2 | total divided by a count | `type(node.op) in (ast.Div, ast.FloorDiv)` and the left operand's role is `"total"` and the right operand's unit is `"none"` or `"notes"` and the right operand's role is not `"total"` |
| L028c3 | position over a total | `type(node.op) is ast.Div` and the left operand's role is `"index"` and the right operand's role is `"total"` |
| L028c4 | position over a total, via a call | not a `BinOp`: an `ast.Call` whose callee's last segment is in `_RATIO_CALLS` with exactly two positional arguments and no keyword arguments, where `classify` of the first gives role `"index"` and of the second gives role `"total"` or unit `"time"` |
| L028d | musical quantity scaled by a bare float literal | `type(node.op) in _SCALE_OPS` and one operand's unit is not `"none"` and the other is a **float** `ast.Constant` (any value). An **int** constant is exempt: `duration * 4` and `Fraction(n, d) * 4` are unit-preserving conversions, while a bare float ratio is a magic number (L002) hiding a unit crossing. This is the rule that catches R1's named `period / 2.27` |

**Why b2 and b3 carry the qualifiers they do.** L028's law text forbids "a modulus on a bar **or slot
index** used to select a musical value", and without the qualifier b2 would flag every pitch-class and
diatonic-degree wrap in the tree — `pcs[pc % 12]`, `scale[deg % 7]`, `wrap_degree`'s own body — because
those are subscripted moduli too. Requiring `role == "index"` keeps b2 on bar and slot indices, which
is what the law says. b3 needs no role at all: it is the net for a clock spelled with a name the
registry does not know (a bare `i`), and its guard is instead that the divisor is a **literal period** —
which is exactly what distinguishes `i % 8 in shape` from `onset % bar_length == 0`.

**b1 SUBSUMES b2 whenever the divisor is unitless or a count, and that is the precedence working, not a
defect.** b1 is `left role index` and `right unit in {none, notes}`; b2 is `left role index` and `in a
subscript`. Any `xs[bar_index % len(xs)]` satisfies both, b1 precedes, and b1 is therefore what gets
reported — which is what §3.7's `shape_cycle_subscript`, `form_by_seed_modulus` and `variant_modulus`
rows already say. **b2's own territory is a subscripted modulus whose DIVISOR CARRIES A MUSICAL UNIT**:
`cells[bar_index % phrase_bars]` or `cells[abs_bar % phrase_bars]`, where b1's right-operand test
declines and rule a does not fire because the left operand's unit is `none` or equals the right's. A
fixture claiming to witness b2 must sit in that territory; one written with a `len(...)` divisor
witnesses b1, whatever its `reports` column says.

**c4 exists because the tree spells the same ratio as a call.** Its two real sites, quoted verbatim,
are `Fraction(bar - spec.start_bar, max(1, spec.bars - 1))` —
`figuration/figuration_arpeggio_voicing.py:267` and `figuration/figuration_pedal_scale.py:68` — which is
`bar_index / total_bars` written so that no `ast.BinOp` division exists to catch. (Both sites were in
the 2026-08 tree; `src/figuration/` was deleted with the VM migration, and the fixture keeps their
verbatim text as the shape c4 guards.) Without c4 the whole
interpolation family is invisible to a BinOp-only walk, and without `_CLAMP_CALLS` (§3.3) c4 is
invisible to the family: an earlier revision of this spec quoted the site as
`Fraction(bar - spec.start_bar, spec.bars)`, dropping the `max(1, ...)` that is actually there, and that
misquotation is the entire reason the rule was first written in a form that caught nothing. **Quote a
real site verbatim or do not cite it.**

A node may violate more than one rule; the checker emits **one** `Violation` per node, reporting the
first rule in the table order above that matched, so the count is a count of sites. `L028d` is last on
purpose: it overlaps `c1` on `total_bars * 0.65`, and the more specific rule is the more useful
message.

**All five constructions R1 names by name are covered.** `bar_length / figure_note_count` is rule a;
`bar % 3` deciding a musical event is a (`bar` is `time`, a period is `notes`) with b1 and b3 as
backstops; `press_bar = 0.65 x total_bars` is c1; `period / 2.27` is d; and interpolating over
`bar_index / total_bars` is c3, or c4 when spelled `Fraction(bar_index, total_bars)`.

**The opt-out is anchored to the whole expression, not to one line.** `_justification` accepts the
marker on any line in `range(node.lineno, node.end_lineno + 1)`, because the tree's real violations are
parenthesised across lines — `planner/tempo.py:102-104` (the 2026-08 tree; that construction has
since left `tempo.py` for the tempo-word data) opens its bracket on 102 and carries the
operator on 104, so a marker on the operator's line would be missed by a `node.lineno`-only read. L001
never needed this (a `try:` is one line); L028 does, and §3.1's law text says "on any line of the
offending expression" for that reason.

**Why b3's condition is on the MODULUS's right operand, not on the comparison's.** The distinguishing
fact between `i % 8 in shape` (a slot clock, illegal) and `onset % bar_length == 0` (a metrical
position, legal) is what the modulus divides BY — a bare integer period versus a duration. Testing the
comparison's right-hand side instead would let `i % 8 in shape` through, because `shape` is a name.

**b3 is deliberately the broadest rule** and it is the only one that fires on a name the registry does
not classify. That is its purpose: an unclassified index is exactly where the review-gate half of L028
fails, and a rule that only catches names already in the registry would catch nothing the registry
did not already know about. The cost is that a genuinely non-musical parity check needs a
`# lawcheck: L028 <reason>` comment, and `--new-only` means no existing one blocks a commit.

### 3.5 The checker module

```python
# workflow/tools/lawcheck/check_l028.py
def check(*, path: str, source: str) -> list[Violation]:
```

The required per-file checker signature. Flat script module in
`workflow/tools/lawcheck/`, no package `__init__`, sibling imports by bare module name, itself at
most 80 statements (the suite obeys the laws it enforces) — which is why `r1_units.py` carries the
registry and the classifier, `r1_positions.py` the operator sets and the position walk, `r1_rules.py`
the nine predicates, and this module only the walk, the opt-out and the message (§3.3a).

```python
_LAW = "L028"
_MARKER = "# lawcheck: L028"
```

Body, in order:

0. `if pathroot.is_test(path=path): return []` — test code is exempt (operator ruling 2026-08-13,
   `laws.md` L028), the boundary M008 shares; `pathroot` is imported by bare module name.
1. `tree = ast.parse(source, filename=path)`; a `SyntaxError` propagates (malformed input is
   unrecoverable, D015 — and no `try` here either, L001).
2. `lines: list[str] = source.splitlines()`.
3. `registry = r1_units.load_unit_registry()` — module-level cached by path.
4. `positions = r1_positions.mod_positions(tree=tree)` — one `ast.walk` returning the `ModPositions`
   §3.4 defines: the two containment sets, by subtree containment, plus `synthetic`. Computed once so
   the rule loop is a single pass, and the containment sets are node identities because an `ast` node
   is not hashable by value.
5. For each node in `ast.walk(tree)` that is an `ast.BinOp` **or** an `ast.Call` (c4 is the only
   `Call` rule), **followed by every node in `positions.synthetic`**: skip when
   `_justification(lines=lines, node=node)` is truthy; otherwise
   `rule = r1_rules.first_matching_rule(node=node, registry=registry, positions=positions)` and append
   one `Violation` when `rule` is not `""`.
6. `return out`.

`r1_rules.first_matching_rule` walks the `_RULES` tuple (§3.3a) in §3.4's table order and returns the
first matching rule id, or `""`. One rule id per node, so a violation count is a count of sites.

**`ast.AugAssign` is normalised into the walk.** `arc_pos /= total_bars` carries an `op` and a
`target`/`value` pair but no `BinOp` node, so `r1_positions.mod_positions` also builds, for each
`ast.AugAssign` whose `op` is in `_COMBINE_OPS`, a synthetic `ast.BinOp(left=node.target, op=node.op,
right=node.value, lineno=node.lineno, end_lineno=node.end_lineno)`. Without it the augmented spelling
of every rule is legal, which is a hole an author finds by accident.

**Those synthetic nodes are CARRIED, not appended by `mod_positions` itself.** `mod_positions` returns a
value; it has no access to the caller's walk. They ride home on `ModPositions.synthetic` (§3.4) and step
5 above appends them — one walk, one return value, and the opt-out still applies because the synthetic
node inherits the `AugAssign`'s own line span.

`_justification` is copied verbatim from `check_no_try.py` with `_MARKER` swapped:

```python
def _justification(*, lines: list[str], node: ast.AST) -> str:
    """The reason text on any line of *node*'s own source span, or "" when absent or empty.

    L001's checker reads one line because a `try:` IS one line. An L028 violation is an
    expression, and the tree's real ones are parenthesised across several -- so the marker
    is accepted anywhere in [node.lineno, node.end_lineno], and the law text says so.
    """
    last: int = getattr(node, "end_lineno", None) or node.lineno
    for n in range(node.lineno, min(last, len(lines)) + 1):
        _, marker, reason = lines[n - 1].partition(_MARKER)
        if marker and reason.strip():
            return reason.strip()
    return ""
```

`str.partition` on the marker; the middle element gates it; the tail is stripped, so a **bare marker
with no reason is still a violation** — and a bare marker on one line does not suppress a justified
sibling on another, because the loop keeps looking.

The `Violation` fields: `law=_LAW`, `path=path`, `line=node.lineno`, `message` naming the matched
rule id, the two classifications, and the fix; `scope` is the enclosing function name (`""` at module
level) and `magnitude` is `None` — L028 is a categorical law, not a size law.

### 3.6 Registration

Two edits, and nothing else:

1. `import check_l028` in `workflow/tools/lawcheck/lawcheck_run.py`, alphabetically among the
   existing checker imports.
2. `check_l028.check,` appended to the `_CHECKERS` tuple in the same file.

`check_every_per_file_checker_is_wired` in `lawcheck_test.py` fails immediately if the module exists
and the tuple entry does not, which is how `check_l025` once sat dead. L028 is **not** a cross-file
law, so it must not use the `check_paths` seam.

**Retroactivity.** L028 is not gated by `gitdate.is_new`. The 139 pre-existing sites do not block a
commit because the pre-commit hook runs `lawcheck_run.py --new-only`, which lints the same paths at
`HEAD`/`MERGE_HEAD` and subtracts via `baseline.introduced`. A commit that touches an existing
illegal site without fixing it still passes; a commit that adds one does not.

### 3.7 Fixtures — what the checker must reject

Every fixture is an inline Python source string in `workflow/tools/lawcheck/lawcheck_test.py`, under
a `# ---- L028: no arithmetic across disjoint units ----` banner, following the house naming
`check_l028_rejects_<what>` / `check_l028_passes_<what>`. There is no fixture directory.

Every reject fixture is a real site from the inventory (`planner_authority_measurements.md` §6),
**QUOTED VERBATIM**, with exactly one declared exception (the b2 row, marked CONSTRUCTED and justified
below the table). A paraphrase is not a fixture: the first revision of this table paraphrased two real
sites, and both paraphrases silently substituted a name of a different unit — `bar_index` for
`(bar - 1)`, `total_span` for `max(1, spec.bars - 1)` — which changed the classification, changed the
rule that fires, and made both rows unwitnessable. **If a real site cannot be quoted verbatim into a
fixture, it is not yet understood.**

The `rule` column is the rule the checker **reports** -- the first match in S3.4's table order -- and
each was hand-executed against S3.2's declared span order. A test asserts the reported id, so a wrong
attribution here is a failing test, not a comment.

**The `real site` column is the 2026-08 inventory.** It records where each fixture's text was quoted
from when the table was written. `src/figuration/` was deleted with the VM migration, so the
`figuration/...` sites (and `planner/tempo.py:102`) no longer exist; the fixture strings stay as the
shapes the rules guard. The surviving sites have moved (re-checked 2026-12-07):
`planner/arc_planner.py:146` is now `:176`, `cadence/cadence_policy_select.py:78`/`:169`/`:174` are now
`:69`/`:159`/`:164`, and `surface/surface_rhythm.py:43` is now `:51`.

> ### STOP RULE — read this before making a failing fixture pass
>
> Three things were derived by hand and must agree: the **registry** (S3.2's span order), the **rules**
> (S3.4's conditions and their precedence), and the **attribution** (this table's `reports` column).
> **If the checker disagrees with a fixture, one of those three is wrong, and WHICH ONE IS A JUDGEMENT.**
>
> Do not edit the rule table to make the test pass. Do not edit the fixture's expected id to match what
> the checker emitted. Do not reorder `_RULES`. Any of those silently rewrites the law to match a
> transcription slip, and the law is the thing being built.
>
> **Stop and report**, naming the fixture, the id expected, the id emitted, and the classification each
> operand received. This is `way_of_working.md`'s hard stop — *a surprising result is a full stop; a
> surprise means you did not understand, and the cure is understanding, not another run* — and it
> applies here with no supervision to invoke it, which is exactly why it is written down.
>
> The same applies to a must-PASS fixture that the checker rejects: that is a false positive on real,
> legal code, and narrowing a rule to silence it is how a checker becomes decorative.

| fixture | source string | reports | real site |
|---|---|---|---|
| `check_l028_rejects_time_over_count` | `x = bar_length / figure_note_count` | a (time / notes) | R1's named example |
| `check_l028_rejects_density_times_beats` | `count = round(density * beats)` | a (density x time) | `figuration/rhythm_budget.py:167` |
| `check_l028_rejects_density_driving_tempo` | `raw = (reference_notes_per_bar - notes_per_bar_mid) * density_bpm_per_note` | a (density x tempo -- the left BinOp propagates `reference_notes_per_bar`, which the `density` span claims before `time` sees it) | `planner/tempo.py:102` |
| `check_l028_rejects_relief_modulus` | `if bar % relief_period != 0:
    pass` | a (time % notes: `bar` is `time`, `relief_period` is `notes`, and `Mod` is in `_COMBINE_OPS`, so a fires before b1) | `figuration/spun_elaboration.py:28` |
| `check_l028_rejects_shape_cycle_subscript` | `shape = peer_shape_cycle[bar_index % len(peer_shape_cycle)]` | b1 (`bar_index` role index, `len(...)` unit none; b1 precedes b2 and both hold) | `figuration/figuration_spun_peer.py:167` |
| `check_l028_rejects_form_by_seed_modulus` | `form = prelude_forms[seed % len(prelude_forms)]` | b1 (`seed` role index) | the form-by-seed pick |
| `check_l028_rejects_variant_modulus` | `ctype = allowed[variant % len(allowed)]` | b1 (`variant` role index) | `cadence/cadence_policy_select.py:78`, `:169`, `:174` |
| `check_l028_rejects_a_table_lookup_on_a_bar_clock` | `cell = cells[((bar - 1) + cycle) % len(cells)]` | b1 (`(bar - 1)` carries unit `time` and role `index` and propagates both; `len(...)` is unit `none`, so b1 fires and b2 is never asked) | `canon/canon_cells.py:55`, **quoted verbatim** |
| `check_l028_rejects_a_bar_clock_indexing_a_cell_table` | `cell = cells[bar_index % phrase_bars]` | b2 -- **the fixture that reaches b2**: `phrase_bars` is unit `time`, so b1's right-operand test declines; a does not fire because `bar_index` is unit `none`; the subscript position is all that is left | CONSTRUCTED, not a real site -- see below |
| `check_l028_rejects_slot_modulus_in_a_test` | `xs = [i for i in range(slots) if i % 8 in shape]` | b3 -- **the fixture that reaches b3**: `i` is deliberately absent from the `index` role span, so only the literal-period-in-a-test rule fires | `figuration/figuration_spun_peer.py:170` |
| `check_l028_rejects_an_unclassified_parity_clock` | `if repeat % 2 == 0:
    pass` | b3 | the class of site the review-gate would otherwise miss |
| `check_l028_rejects_siciliano_clock` | `if (abs_bar + 1) % 4 == 0:
    pass` | b1 (the BinOp propagates `abs_bar`: unit `time`, role `index`; `4` is unit none, so a does not fire) | `surface/surface_rhythm.py:43` |
| `check_l028_rejects_press_bar_fraction` | `press_bar = round(total_bars * 0.65)` | c1 | the press bar |
| `check_l028_rejects_named_fraction_of_total` | `first = total_span * first_area_fraction` | c1 | the key journey's two fractions |
| `check_l028_rejects_coda_fraction` | `coda = round(body_end * 0.18)` | c1 (`body_end` is role total and unit `time` via `*_end`; `0.18` is unit none, so a does not fire) | the coda |
| `check_l028_rejects_budget_division` | `budget = total_bars // cadence_budget_bars_per` | c2 | the cadence budget |
| `check_l028_rejects_arc_position` | `arc_pos = bar_index / total_bars` | c3 | R1's named construction (§3.4), in its minimal form |
| `check_l028_rejects_arc_position_past_the_climax` | `frac = (bar - climax_bar) / max(1, total_bars - climax_bar)` | c3 -- the left operand propagates role `index` from `bar`; `_CLAMP_CALLS` lets the right reach `total_bars` through the `max`; a declines because both sides are unit `time` | `planner/arc_planner.py:146`, **quoted verbatim** -- the ONLY c3 site in the 2026-08 `src/` sweep (not re-swept since), and it needs both §3.3 repairs to be seen at all |
| `check_l028_rejects_arc_position_via_a_fraction_call` | `arc_pos = Fraction(bar - spec.start_bar, max(1, spec.bars - 1))` | c4 -- **the fixture that reaches c4**: the first argument propagates role `index` from `bar`, and `_CLAMP_CALLS` (§3.3) lets the second reach `spec.bars` through the `max` | `figuration/figuration_arpeggio_voicing.py:267` and `figuration/figuration_pedal_scale.py:68`, **quoted verbatim** |
| `check_l028_rejects_an_augmented_scaling` | `bar_length *= 0.65` | d, via the `AugAssign` normalisation -- **the fixture that proves AugAssign is walked** | the augmented spelling of any rule |
| `check_l028_rejects_a_period_over_a_ratio` | `swap = period / 2.27` | d | R1 names this construction outright |
| `check_l028_rejects_a_duration_over_a_ratio` | `step = bar_length * 0.65` | d | the same shape on a duration |
| `check_l028_rejects_a_bare_marker_with_no_reason` | `x = bar_length / figure_note_count  # lawcheck: L028` | a | the opt-out's own guard |

**The b2 fixture is CONSTRUCTED, and b2 currently guards a shape the tree does not contain.** Swept
over `src/` with both §3.3 repairs in place, b2 fires **zero** times: every subscripted bar-clock modulus
in the tree divides by `len(...)` or by a count, which is b1's territory (see §3.4 on the subsumption).
That is stated rather than hidden, because it is the honest argument for and against the rule. b2 stays
for two reasons: L028's own law text names "a modulus on a bar **or slot index** used to select a
musical value" as one of the three forbidden families, and b2 is the only rule that reaches that shape
when the divisor is itself a musical quantity — the spelling `cells[bar_index % phrase_bars]`, which a
future genre grammar reaches for the moment a cell table is keyed by a phrase length rather than by its
own length. A rule with no current site is a rule that stops the 140th, which is what step 1 is for
(§3). If b2 is ever deleted, this row is the measurement that says what is being given up.

**The audit that produced this table's corrections is reproducible.** Sweep `src/` with the checker and
compare per-rule counts: as first transcribed 264 sites (`a` 8, `b1` 25, `b3` 205, `c1` 10, `c2` 12,
`d` 4, and **zero** for `b2`, `c3`, `c4`); with independent role propagation 270; with `_CLAMP_CALLS`
as well 273, `c3` reaching its one real site and `c4` its two. (These tallies are the 2026-08 tree's;
with `src/figuration/` deleted they are no longer reproducible against today's `src/`. Re-swept
2026-12-07 with the built checker, unjustified sites only: **96** — `a` 3, `b1` 6, `b3` 76, `c1` 1,
`c2` 4, `c3` 1, `d` 5, and zero for `b2` and `c4`. `c4` is at zero because both its real sites left
with `src/figuration/`; its fixture keeps the rule honest, and it now guards a future shape exactly
as `b2` does.) A rule family at zero across the whole
tree is either guarding a future shape — say so, as b2 does above — or is broken. `c3` and `c4` were
broken, and nothing in the fixture table said so, because both fixtures were paraphrases that agreed
with the broken rule.

### 3.8 Fixtures — what the checker must pass

The coordinate conversions and feasibility bounds the design's sweep deliberately skipped. Each is a
verbatim `definitions.md` or `rhythm_budget.py` construction.

| fixture | source string | why it is legal |
|---|---|---|
| `check_l028_passes_bar_from_onset` | `bar_number = int(onset // bar_length) + 1` | a: time // time, same unit (`definitions.md` S4.2) |
| `check_l028_passes_tick_conversion` | `ticks = duration * 4 * ticks_per_quarter` | time x dimensionless; the `4` is an **int**, so d is exempt (S15) |
| `check_l028_passes_bar_length_from_metre` | `bl = Fraction(metre[0], metre[1]) * 4` | c4 needs role index over role total; `metre[0]` is neither. x int (S2) |
| `check_l028_passes_template_duration` | `duration_beats = Fraction(template_string) * bar_length` | one-argument `Fraction`, so c4's two-positional-argument test fails; unclassified x time (S13) |
| `check_l028_passes_onset_from_bar` | `onset = (bar - 1) * bar_length + beat_offset` | time x time, same unit; no float literal (S4.1) |
| `check_l028_passes_max_attacks` | `n = bar_length / min_duration` | time / time, a feasibility bound. `rhythm_budget.py:90`, the body of `_max_attacks` — `_min_attacks` at `:83` divides by `_LONGEST`, which is why the fixture is named for the function it is actually quoting |
| `check_l028_passes_fraction_parts` | `floor_n = n.numerator // n.denominator` | both `dimensionless` (`rhythm_budget.py:84`) |
| `check_l028_passes_metrical_position_test` | `if onset % bar_length == 0:
    pass` | b3 tests the MODULUS's right operand, and `bar_length` is neither an int literal nor `len(...)`; a sees time % time; b1 needs role index, and `onset` has none |
| `check_l028_passes_a_pitch_class_wrap` | `pc = pcs[(root + interval) % 12]` | b2's role test: neither `root` nor `interval` is an index, so a subscripted modulus over pitch classes is untouched. **This is the fixture that keeps L028 off the theory layer** |
| `check_l028_passes_a_degree_wrap_in_a_test` | `if (degree - 1) % 7 == 0:
    pass` | b3 would fire on the literal `7` — so this fixture is the one that must carry `# lawcheck: L028 diatonic degrees wrap at 7; this is a pitch-class identity, not a bar clock` and it asserts the opt-out is honoured on a real, legitimate shape |
| `check_l028_passes_a_list_position_parity` | `if i % 2 == 0:
    pass` | `i` is absent from the `index` role span, but b3 fires on the literal `2` — so this fixture also carries the opt-out comment. Together with the previous row it is the honest statement of b3's breadth: it is a net, and legitimate catches declare themselves (`src/theory/rhythm_order.py:23`) |
| `check_l028_passes_a_justified_site` | `x = bar_length / figure_note_count  # lawcheck: L028 the corpus reads the IOI this way` | the opt-out honoured |
| `check_l028_passes_a_justified_multiline_expression` | a parenthesised three-line violation whose marker sits on the operator's line, not the opening bracket's | the S3.5 anchor spans `[node.lineno, node.end_lineno]`; this fixture fails under a `node.lineno`-only read |
| `check_l028_justification_does_not_leak_to_the_next_statement` | a justified violation followed by an unjustified sibling on the next line; asserts exactly one violation | the marker is scoped to its own expression's line span |
| `check_l028_exempts_test_code` | `x = bar_length / figure_note_count`, checked at `src/foo.py` (one violation), `tests/fixtures.py` and a `*_test.py` path (none) | §3.5 step 0, the `pathroot.is_test` exemption (operator ruling 2026-08-13) |

The last three are the three fixtures any new opt-out needs: honoured, bare-marker rejected (S3.7's
last row), and does not leak.

**Two of the pass fixtures carry opt-out comments, and that is the honest shape of b3.** A rule broad
enough to catch a clock spelled with an unclassified name is broad enough to catch a diatonic wrap and
a list-position parity. The alternative — narrowing b3 until it only fires on names the registry
already knows — makes it catch nothing the registry did not already catch, which is the hole R1 exists
to close. The cost is two comments in the tree, and `--new-only` means no existing site blocks a
commit.

---

## 4. Step 2 — length is an output

The common root of eleven proportion sites: `planner/formal_planner.py:197` (the 2026-08 tree; the
draw now lives in `planner/genre_length.draw_debt_body_bars`) draws the piece's length up front, and
every planner downstream carves that number.

### 4.1 What changes, and what deliberately does not

**Changes:** where the total comes from. **Does not change:** that `total_bars: int` is an input to
everything below the planner. `plan_spine`, `build_spans`, `plan_harmonic_grid`, `tiled_blocks`,
`plan_arc`, `plan_cadences` and the roughly ninety `total_bars=total_bars` forwarding sites all keep
their signatures. This is what keeps the blast radius of step 2 at one function.

### 4.2 The new seam

```python
# src/composition_model/base.py, on CompositionModel
def body_bars(self, *, brief: ResolvedBrief) -> int:
```

The number of bars the model's own harmonic journey takes, derived by summing the spans it will
compose. It is **abstract**: `CompositionModel.body_bars` raises `NotImplementedError` naming the
model, because a default would silently re-introduce a magic length.

**Step 2 lands model by model, and this spec does not pretend otherwise.** The derivation must not
depend on the total, or it is circular: `build_spans` takes `total_bars` as an input and always will
(§4.1). Three positions exist today.

**(a) Two models already have the derivation and only move it.**

| model | derivation | existing code |
|---|---|---|
| `device_schedule` | `sum(bars_of(dev) for dev in plan_devices(brief=brief))`, `bars_of = span_bars_of(brief=brief)` — the slice's mined `span_bars` where mined, else the authored base recipe | `composition_model/device_schedule_model.py:141-143` *(as built: `max(MIN_BODY_BARS, sum(bars_of(dev) for dev in body_devices(brief=brief)))`, `:160-175`; the walk's terminal close is appended, not body)* |

Both are already length-as-output: the walk and the program are derived from the seed alone, so the
sum exists before any span is laid out. `canon` is the same shape — its length is a consequence of a
cycle count — and its `body_bars` is a move, not an authoring.

**`fortspinnung` is EXCISED (#0280, VM migration).** Both classes once named `FortspinnungModel` — the
self-sizing tour delegate and the registry N-bar Form — are gone, and `data/genres/fortspinnung.yaml`
with them. The distinction this section once agonised over (which of the two a `fortspinnung` string
named) no longer exists, and neither does §4.2a's authority machinery that resolved it.

**(b) The remaining models need a derivation authored, one at a time.** The registry now holds five
models (`composition_model/__init__.py`); case (a) covers three (`device_schedule`, `ritornello`,
`canon`), so **two** remain: `imitative` and `periodic` — the two live entries of
`_LENGTH_DEBT_MODELS`. *(Corrected 2026-09-15: the registry holds six models and case (a) is
`device_schedule`, `canon` and `canon_engine` — `ritornello` was cut at `76c3e711` — so **three**
remain: `imitative`, `periodic` and `prelude_arch`, which returned at `31649c63` as debt by
construction, `formal_planner.py:105-110`. The code block and the paragraph after it predate that.)*
*(Re-checked 2026-12-07: `MODELS` in `composition_model/__init__.py` holds **thirteen** models. Ten
derive their length through `body_bars` — `device_schedule`, `canon`, `canon_engine`,
`cantus_variation`, `solo_line`, `sectional`, `manual_pedal`, `ground_variation`,
`sectional_itinerary` and `phrase_exchange` — and the same three are debt: `imitative`, `periodic`,
`prelude_arch`, the entries of `_LENGTH_DEBT_MODELS` at `formal_planner.py:114`.)* Both lay their
spans over a known total today. For each, `body_bars` must come
from its own grammar and not from the total — for the imitative model, for instance, the exordium's
own bar count plus one development entry per development key area plus the peroration's, each from the
entry grammar rather than from a share of the piece. **Authoring those derivations is per-model work
and is not specified here**: each is its own analysis with its own confirming compose. (The seven
genre-less Forms this list once named — `figuration`, `variation`, `sectional`, `prelude_arch`,
`prelude_derivation`, `line_engine`, `fortspinnung` — were deleted in the VM migration; §17 no longer
carries their derivations. Two names have since returned as new, genre-backed Forms: `prelude_arch`
(`data/genres/prelude_arch.yaml`, debt by construction) and `sectional`
(`data/genres/capriccio.yaml`, deriving through `body_bars`).)

**(c) Until a model is in (a), it keeps its seed draw, explicitly.** The transitional set is a named
constant, not a fallback:

```python
# src/planner/formal_planner.py
# Models that do NOT yet derive their length from their spans (S4.2 case (b)). Each entry
# is a debt: it keeps the SEED_FORM_BARS_SALT draw over GENRE_BARS_RANGE until its
# body_bars derivation is authored. Removing an entry is the step that converts it.
# A model in NEITHER this set nor the body_bars implementers is a hard error -- there is
# no third state and no default length.
_LENGTH_DEBT_MODELS: frozenset[str] = frozenset({"imitative", "periodic", "prelude_arch"})
```

The seven genre-less Form families of the VM migration — `figuration`, `variation`, `sectional`,
`prelude_arch`, `prelude_derivation`, `line_engine`, `fortspinnung` — left this set with their models
(#0280 residual sweep). Three live debt Forms remain: `imitative`, `periodic`, and the returned
`prelude_arch`, whose phase bank lets the spin take the remainder, so a `body_bars` derivation would
have to author a spin-circuit count (`formal_planner.py:110-114`). The `fortspinnung` tower/delegate
distinction that once justified a ninth entry is gone with both classes.

### 4.2a The length authority is the (model, IDIOM) pair — EXCISED (#0280, VM migration)

> **This subsection described migration scaffolding and named its own deletion trigger; the trigger
> fired.** The retired self-sizing TOWER, the figuration Form it rode as `idiom: fortspinnung`, and the
> `FortspinnungModel`/`FigurationModel` delegation are all GONE — the VM migration (commit 2bf281de)
> deleted the audible engines and #0280's residual sweep removed the scaffolding. `length_authority`
> is **deleted** from `CompositionModel` (base override and every override together): there is no
> longer a model that delegates its length, so every model IS its own authority and the classification
> collapses to `model` directly. §4.2's two routes — a `body_bars` deriver, or an enumerated
> `_LENGTH_DEBT_MODELS` entry — are unchanged, which is the property that made this scaffolding rather
> than design. Operator ruling 2026-07-06 ("fortspinnung has a natural N bars") is moot: no fortspinnung
> engine survives to honour or ignore N. §17 item 17 records the resolution.

> **RESOLVED (re-checked 2026-12-07).** `resolve_total_bars`, `length_authority` and the
> `prelude_derivation` model are gone from `src/`: the model, its module and its three planner-table
> entries were deleted with the VM migration (vm_implementation.md D3, T1), and the driver applies
> `--bars` through `schedule_length` (§4.4). The three paragraphs below are the record of what the
> deletion had to account for.

`resolve_total_bars` is **deleted** from the `CompositionModel` protocol and from every override.
`driver.py:216` (`total_bars = model.resolve_total_bars(...)`) is deleted with it: an authority in (a)
answers through `body_bars`, and one in (c) reaches the surviving draw branch of §4.3.

**Two overrides carry behaviour that the deletion would otherwise drop silently, and both are named
here so neither is discovered in a compose.** The first is fortspinnung's, which §4.2a resolves. The
second is `prelude_derivation.resolve_total_bars` (`prelude_derivation.py:106`), which returns
`_DERIVATION_DEFAULT_BARS = 40` whenever nothing is requested. That is not a derivation — it is one
authored constant, so every `prelude_derivation` piece is 40 bars at every seed. Deleting it moves the
model onto the debt draw, and the change is an improvement rather than a regression: a fixed length
for all seeds is exactly what the seed-variance ruling forbids, and the drawn length is per-seed and,
once the genre is mined, corpus-backed (§4.3b). `_DERIVATION_DEFAULT_BARS` is deleted with the method
— leaving it behind would be a magic length with no reader (L002).

**Its reach is smaller than it looks, and the reason is a defect in its own right.** No
`data/genres/*.yaml` carries `form: prelude_derivation`, so the model is reachable only by an explicit
`--form prelude_derivation`; nothing composed by genre touches it, and no test constructs the model
class (`tests/prelude_derivation_test.py` exercises `planner.derivation_scheduler` and
`planner.material_ledger`, not the model; that test and both modules were deleted at the parts
core's K3, address-or-delete). It is nevertheless registered
(`composition_model/__init__.py:36`) and carries three planner constants — `_FORM_DEFAULT_MIN_BARS`
16, `_FORM_DEFAULT_BARS_RANGE` (36, 44), and its debt-set entry — plus a comment recording that the
operator wants ~40 bars. A model implementing the 2026-07-21 derivation-ledger ruling with no route
in is either an unfinished genre or a retirement, and neither is step 2's business: §17 carries it.

### 4.3 The planner's new order

`planner.formal_planner.plan` loses its `total_bars: int | None = None` parameter. Lines 190-201 —
the pin branch, the `bars_range` lookup and the conditional `jitter_rng` construction — are replaced
by:

**The planner plans the BODY. It does not plan the close, and its `total_bars` is the body's.** This is
the design's own diagram — the close engine reads the body's *realised* tail (§5.4) and appends — and
realised notes do not exist until after the renderer runs. So `plan_close` cannot be called from
`formal_planner.plan`, and nothing here pretends otherwise. §5.10 states the driver-level order that
follows.

1. `min_bars, bars_range = _genre_length_bounds(genre=genre, form=brief.composition_model)`. The
   function keeps both elements while `_LENGTH_DEBT_MODELS` is non-empty; its call becomes keyword
   (L020), which the live positional call is not. *(As built: the call is keyword and takes a third
   argument, `authored=brief.body_bars_range` — the range a genre file states under
   `body_bars_range:`. An authored range wins over both tables, and a genre carrying one AND a
   `GENRE_BARS_RANGE` entry is refused: a length has one home. `formal_planner.py:181-198`.)*
2. **The close length is drawn here ONLY IF the body's length depends on it**, and otherwise not at
   all:

   ```python
   lengths = load_genre_lengths()
   needs_close = brief.schedule_bars is not None or (
       authority.name in _LENGTH_DEBT_MODELS and genre in lengths.cdfs
   )
   close: ClosePlan | None = (
       plan_close_length(seed=brief.seed, shape=load_close_shape()) if needs_close else None
   )
   ```

   Those are exactly the two consumers: `--bars` targets the piece total, so the body walk must
   subtract `close.span_bars` before it walks (§4.4); and §4.3b step 3 subtracts it from the **mined**
   PIECE total. **A model that declares its own body length and was given no `--bars` needs nothing
   from the close**, and drawing one for it is eager evaluation of a step-3 artefact.
   *(Superseded 2026-09-15, #0346 — see §4.4 AS BUILT: both consumers now subtract the FINAL
   cadence's own span, so this `ClosePlan` draw is gone from `formal_planner`; only the mined route
   draws the final's span at length time.)*

   `brief.schedule_bars`, not `total_bars`: `plan` loses that parameter at the head of this section,
   and §4.4 stamps `--bars` onto the brief, which is the surviving carrier.

   **`and genre in lengths.cdfs` is load-bearing, and the measurement is 32 of 50 genres**
   (2026-08-06, over `data/genres/*.yaml` against `data/grammars/genre_length.yaml`). Nine genres
   resolve to an authority that derives and never reach the debt draw at all. Of the 41 that do, **9
   are mined** — `allemande`, `aria`, `courante`, `fantasia`, `fugue`, `gigue`, `prelude`,
   `sarabande`, `toccata` — and are blocked on #0283 until `close_shape.yaml` exists; the remaining
   **32 take the authored route and compose with no close artefact at all.** Without the conjunct
   every debt genre would need the close, and the tree would compose 9 genres out of 50.

   **That census is against a 50-genre roster, and the roster was culled to 7 later the same day**
   (`laws.md` M010, on branch `s/genres`; it had not reached `master` when this section was
   written). Against the survivors — `bourree`, `canon`, `hornpipe`, `invention`, `minuet`,
   `prelude`, `sarabande` — the same arithmetic gives **5 clearing the length gate** (`canon`
   derives; `invention` and `minuet` from `GENRE_BARS_RANGE`; `bourree` and `hornpipe` from
   `_FORM_DEFAULT_BARS_RANGE`) and **2 blocked on #0283** (`prelude` and `sarabande`, both mined).
   The conjunct is worth 4 genres of 7 rather than 32 of 50 — a smaller number for the same
   structural reason, and the two `_FORM_DEFAULT_BARS_RANGE` genres are exactly the ones the
   deleted assert would have killed. Both figures are kept: the first is what the mechanism does,
   the second is what the 2026-08-06 roster exercised. *(Both censuses are dated snapshots. The
   roster has since regrown: `data/genres/` holds 29 genre files at 2026-12-07, most of them on
   Forms that derive their own length through `body_bars`; neither census has been re-run.)*

   The debt draw has two routes (§4.3b step 2) and only the mined one yields a piece total: the CDF
   is measured over whole Bach movements, which contain their own closes, so it must subtract.
   **The authored ranges — `GENRE_BARS_RANGE` and `_FORM_DEFAULT_BARS_RANGE` alike — are BODY
   ranges**, declared here, and free to declare because §4.3b already records that their tuples are
   "authored numbers nobody measured", so there is no measurement to contradict. A debt model on the
   authored route therefore needs no close either.

   That reading is also the one that keeps step 2 length-NEUTRAL. Under the alternative — treating
   `GENRE_BARS_RANGE` as a piece range — step 2 would make every authored-route genre 5 to 26 bars
   *shorter* than today and step 3 would give the bars back, so a step-2-only tree would compose
   pieces nobody wants to hear and the confirming compose would be judging an artefact of the
   half-migration. As a body range, step 2 changes those genres' lengths not at all and step 3 appends
   the close as new music, which is what "the close APPENDS, it never rewrites a bar the body
   committed" says everywhere else.

   **This was an unconditional draw, and that was wrong** — not merely inconvenient. It put
   `load_close_shape()` on the critical path of *every plan in the tree*, so a corpus artefact
   belonging to step 3 became a hard prerequisite of step 2, and every existing test that plans
   anything failed on a missing file. The coupling was invisible in the spec because §4.3 justified
   the *timing* (before the walk) and never asked whether the walk always needed it.

   When drawn, it is carried on the plan as `FormalPlan.close_plan: object | None = None` — the
   drawn-once-and-stamped pattern `AriosoPlan` follows. **`object`, not `"ClosePlan | None"`, and
   the annotation this section first gave was an A009 violation** (corrected 2026-08-06): `common/`
   sits below `close/`, so naming the type — even as a string annotation under `TYPE_CHECKING` —
   points an import the wrong way. The loose type is the layering law being obeyed, not laziness,
   and the field carries a comment saying so. **When not drawn, `close_plan` stays `None`
   and §5.10 step 3 draws it instead.** That is one function with two possible call sites, never two
   implementations, and `plan_close_length(seed=brief.seed, ...)` is seeded, so both sites yield the
   same close for the same piece. §5.10's `assert plan.close_plan is not None` becomes *draw it if
   absent*.

   `CloseShape` is the corpus-wide file, **not** the step-4 slice artefact, so step 2 needs nothing
   from step 4. It does need the file whenever `needs_close` — see #0283, which blocks the mine that
   produces it.
3. The body length, by exactly one of the two routes of §4.2, with no third state, decided on the
   **model** (the `length_authority` (model, idiom) indirection of §4.2a is EXCISED — no model delegates
   its length; see the §4.2a note):
   * `body: int = model.body_bars(brief=brief)` when `type(model)` OVERRIDES `body_bars`;
   * `body: int = draw_debt_body_bars(genre=genre, seed=brief.seed, close=close,
     lengths=load_genre_lengths(), bars_range=bars_range)` (§4.3b) otherwise, the model then
     being in `_LENGTH_DEBT_MODELS`.
4. `assert body >= MIN_BODY_BARS`, naming the model and the floor.
5. `bars: int = body` — **the plan's `total_bars` is the BODY's length.** The close's bars do not exist
   yet and reserving them here would be the very carve-out step 2 removes. `close.span_bars` enters the
   total in §5.10 step 4, once the close engine has actually appended. The plan is built with
   **`total_bars=bars` AND `body_bars=bars`** (§4.7): they are equal here and diverge at §5.10 step 4,
   which extends `total_bars` and leaves `body_bars` untouched. `body_bars` is the model's DECLARATION,
   kept so the post-close gate has a term that is not derived from `total_bars` — without it §4.7's
   second assertion is a tautology.
6. **The genre floor check moves to the post-close gate** (§5.10 step 5), because it is a statement
   about the length the piece will actually have and that length does not exist until the close has
   appended: `if plan.total_bars < min_bars: raise ValueError(...)`, naming `body_bars`,
   `len(close_bars)` and the floor. It cannot stay here — under step 2's conditional draw
   `close.span_bars` is unknown at plan time for exactly the models that need no close draw, and a
   floor check that silently skips the close's contribution is worse than one that runs later.
   `assert body >= MIN_BODY_BARS` (step 4) is close-independent and stays put, so a body too short to
   be a body still fails at source.

   **AS BUILT (re-checked 2026-12-07): steps 3 and 4 live in `formal_planner._resolve_body_length`
   and `_draw_body_length`, with four additions to the two routes.** (a) A genre file's
   `body_bars_range:` is a length authority of its own: `_genre_length_bounds` takes it as `authored`,
   and the mined route is taken only when the genre states none (`brief.body_bars_range is None`),
   so a genre file outranks a mined population that merely shares its name. (b) When the brief names
   `duration_seconds`, the debt route sizes the body from the duration target
   (`planner.duration_target.duration_body_bars`, less the final cadence's span) clamped into
   `bars_range`, in place of the seed draw. (c) After either route, the model's own floor
   `model.minimum_body_bars(brief=brief, pair=pair)` raises a shorter length to the bars its spans
   need for this subject, with a logged warning (zero for every model that states no span
   arithmetic). (d) Step 4's assert reads `model.body_floor(brief=brief)`, which is `MIN_BODY_BARS`
   by default and the Form's own floor where it states one (the sectional Form).
7. `jitter_rng = random.Random(brief.seed + SEED_FORM_JITTER_SALT)`, now unconditional: there is no
   pinned-geometry branch left to suppress it, so a pinned length no longer silently disables the
   key-arrival jitter.

`GENRE_BARS_RANGE`'s tuned entries survive **only** for `_LENGTH_DEBT_MODELS` and are deleted entry by
entry as each debt converts. `GENRE_MIN_BARS` and `_FORM_DEFAULT_MIN_BARS` **survive permanently** as
the floor.

**`_FORM_DEFAULT_BARS_RANGE` also survives permanently, and the claim that it does not was wrong**
(corrected 2026-08-06). It is a **required per-form registry**, not a debt table: `_genre_length_bounds`
is called unconditionally, before the authority is resolved, and asserts `form in
_FORM_DEFAULT_MIN_BARS` for every form — so `device_schedule` and `canon` carry
entries today *while deriving their own lengths*, each with a comment saying so in as many words
("this range is the required registry entry, not the sizer"). This section also promised that
`_genre_length_bounds` "asserts that a model outside the debt set has no `bars_range` entry left".
**That assert is unimplemented and cannot be implemented there**: it would fire immediately on
`bwv1054`, `canon` and `invention_schedule`, and the function is handed a `(genre, form)` pair and
cannot tell a deriving form from a debt form when two genres share a form — the standing shape even
though the `fortspinnung`/`figuration` example that once illustrated it is gone (both models deleted in
the VM migration). The anti-regrowth guard belongs to the conversion step that removes a model from
`_LENGTH_DEBT_MODELS`, which is where the model's derivation status is known; it is not a property
`_genre_length_bounds` can check.

`SEED_FORM_BARS_SALT` **survives** with two consumers: the debt branch above, and
`composition_model/canon_model.py:78` (the canon's ground-cycle count, a structure draw whose length
is a consequence). When the debt set empties, the planner's use goes and the canon's remains.

**The total reads `close.span_bars` and never spells the sum.** The close engine appends three parts —
lead-in, departure, resolution (§5.1) — and the lead-in is new music, not a relabelling of the body's
last three bars. `ClosePlan.span_bars` (§5.3) is the single home for that arithmetic; §4.7 asserts the
declared total against it. *(Retired 2026-09-15, #0346: the field is gone. No built code appends the
lead-in engine's three parts; the total reads the range the close engine actually appended, the final
cadence's own span — §4.7 AS BUILT.)*

### 4.3b The debt draw: a MINED genre length, not an authored range

Operator ruling 2026-08-05, on the eight models of §4.2 case (c). `GENRE_BARS_RANGE`'s tuples —
invention `(30, 40)`, prelude `(30, 40)`, fugue `(44, 52)` — are **authored numbers nobody measured**.
The corpus can supply real ones: the same canonical population that gave the close its length carries a
bar count per movement per genre. Replacing the authored range with a mined distribution makes every
piece's length a corpus fact for the first time.

**What this is, and is not.** It is a better INPUT. It is **not** the conversion: a length drawn up
front is still a number decided before the music, which every planner downstream still carves, and the
proportion sites still have a `total_bars` to take fractions of. R1's statement is *piece length is an
OUTPUT*, and this does not deliver that. It is the transitional route for a model that has not yet
converted, and `_LENGTH_DEBT_MODELS` remains the list of who still owes the real thing — so the better
number cannot be mistaken for the conversion.

**Inverse-CDF, not mean-plus-jitter.** A mean with randomness around it is a symmetric model laid over a
skewed distribution — R4b's exact objection, and the reason the close length is drawn the way it is (its
p10 is 1 and 62% of its mass sits on the minimum; a Gaussian around its mean of 1.67 would produce
neither). Bar
counts are skewed the same way: a long tail upward, a hard floor below. The machinery already exists.

```python
# src/planner/genre_length.py
@dataclass(frozen=True)
class GenreLengths:
    """Per-genre empirical distributions of PIECE total bars, from the canonical corpus."""
    corpus: CorpusStampFields
    cdfs:   dict[str, tuple[tuple[int, float], ...]]   # genre -> (bars, cumulative), ascending
    counts: dict[str, int]                             # genre -> movements behind its CDF


def parse_genre_lengths(*, data: object, source: str) -> GenreLengths:
def load_genre_lengths(*, path: Path = GENRE_LENGTH_PATH) -> GenreLengths:


def draw_debt_body_bars(
    *,
    genre: str,
    seed: int,
    final_bars: int | None,       # None on the authored route; asserted present on the mined one
    lengths: GenreLengths,
    bars_range: tuple[int, int],  # already resolved through every authored source (step 2)
    authored: bool,               # the genre FILE states `body_bars_range:`
) -> int:
```

*(The signature above is the live one, `planner/genre_length.py:102-103`, re-checked 2026-12-07. As
first specified it took `close: ClosePlan | None` and no `authored`; #0346 replaced the first and
the genre-file length authority restored the second — see route two below.)*

`draw_debt_body_bars`, in order:

1. `rng = random.Random(seed + SEED_FORM_BARS_SALT)` — the existing length salt; §4.3b adds no new one.
2. **Two routes, no third state, neither a fallback — and they yield DIFFERENT quantities:**
   * `if genre in lengths.cdfs and not authored:` → `total = inverse_cdf(cdf=lengths.cdfs[genre], u=rng.random())`,
     a **PIECE** total, then `assert close is not None` (§4.3's `needs_close` guarantees it on this
     route, and the assert is what makes that coupling loud if it ever stops being true) and
     `body = total - close.span_bars`. The mined CDF is over whole Bach movements, which contain their
     own closes, so the close's bars come off it — the same meaning `--bars` carries (§4.4).
     *(As built since #0346, 2026-09-15: `assert final_bars is not None` and
     `body = total - final_bars`, the FINAL cadence's own span — the close the engine appends — so the
     piece comes out at exactly the drawn total; see §4.4 AS BUILT.)*
   * `else:` → `body = rng.randint(*bars_range)` **directly — no subtraction.** The authored range
     is a BODY range (§4.3 step 2), so there is nothing to take off it, and `close` is `None` on
     this route.

     **This route asserted `genre in GENRE_BARS_RANGE`, and that was wrong — corrected 2026-08-06
     after measuring it.** The authored route has **two** tables, not one:
     `GENRE_BARS_RANGE` (**3** tuned genre entries — `invention`, `prelude`, `minuet`; it held 7
     when this correction was written, and the four naming culled genres were deleted under #0285's
     M010 ruling) and `_FORM_DEFAULT_BARS_RANGE` (12 per-form defaults then, 13 at 2026-12-07 — it is
     keyed by form, which M010 does not reach), and `_genre_length_bounds` already resolves `bars_range`
     through both —
     `GENRE_BARS_RANGE.get(genre, _FORM_DEFAULT_BARS_RANGE[form])`. §4.3's own closing paragraph
     says both survive for the debt set. An assert naming only the first re-asks a question that
     function has already answered, and answers it differently: **28 of the 50 genres in
     `data/genres/` composed through the form default and would have hard-errored** (measured
     2026-08-06, against the 50-genre roster this argument was made on), among them `wtc_prelude`,
     `ricercar`, `pedal`, `dialogue`, `overture`, `folia` and `fortspinnung_form`. Every one of the
     28 had a valid form-default range sitting unread. **The roster was culled to 7 hours later and
     the argument survives it intact** — `bourree` and `hornpipe` reach their length through
     `_FORM_DEFAULT_BARS_RANGE` and nothing else, so the deleted assert would today kill 2 genres of
     7 rather than 28 of 50. A smaller number for exactly the same defect.

     It also breaks a stated design property. `_FORM_DEFAULT_BARS_RANGE` is what makes *"adding an
     occasion is a YAML"* true (`genre_taxonomy.md` §8 economics): a new occasion over a built Form
     composes at a form-appropriate length **without a `formal_planner` edit**. The assert makes
     every new occasion a `formal_planner` edit.

     **The "no third state" gate already exists, one level up and at the right granularity.**
     `_genre_length_bounds` asserts `form in _FORM_DEFAULT_MIN_BARS` — fatal, with the fix named,
     before any draw. The question is *does this FORM declare a geometry*, not *does this GENRE
     tune one*, because a genre declining to tune is the normal case and the whole point of the
     form default. So route two carries **no genre-level assert**, and `authored` is **deleted from
     the signature**: it was a parameter threaded solely to feed that assert, and an unused
     argument passed to dodge an import cycle is pure cost. *(Superseded: `authored` is back, with a
     different meaning. Since 2026-10-03 a genre file may state its own body range under
     `body_bars_range:` (read through `ResolvedBrief.body_bars_range`), and `authored=True` sends that
     genre down the authored route even when the mined table carries a population of the same
     name — the four-voice fugue had drawn 155-182 bars from all of Bach's fugues. The genre file is
     the authority on its own length; `genre_length.py:105-123`. Route two still carries no
     genre-level assert.)*

     What this does *not* weaken: a length is still never defaulted silently. The two enumerated
     tables are declarations with a reason beside each entry, the planner separately asserts
     `derives or authority_name in _LENGTH_DEBT_MODELS`, and `MIN_BODY_BARS` still floors the
     result. The forbidden shape is a model in *neither* state, and that is asserted where it lives.

   **The asymmetry is the whole point** and it is why the close draw can be conditional: the mined
   number is a measurement of finished pieces, the authored number is a declaration about bodies.
   Subtracting from both would be treating an authored guess as though it had a close inside it.
3. `assert body >= MIN_BODY_BARS`, naming `genre`, the drawn number, the route taken, and the floor.
4. `return body`.

**Why step 2 is not the degrading fallback L021 forbids.** A forbidden fallback silently produces worse
output *to avoid failing*. Here both routes are declared, enumerated and equally valid transitional
states; neither repairs the other's failure, the assertion makes "neither" fatal with the fix named, and
the authored table shrinks entry by entry as genres are mined. It is the same two-route-no-third-state
shape as `_LENGTH_DEBT_MODELS` itself (§4.2 case (c)).

**A genre with too few movements is not mined at all.** `parse_genre_lengths` asserts
`counts[g] >= HULL_MIN_POPULATION` for every genre it carries, so a thin genre is absent from the file
rather than present with a distribution nobody should trust — and absent means route two, explicitly.

```yaml
# data/grammars/genre_length.yaml
# Per-genre PIECE bar counts from canonical.db. Regenerable:
#   python tools/research/mine_genre_length.py
# A genre appears here only when at least HULL_MIN_POPULATION movements back it; a genre
# absent from this file draws from the authored GENRE_BARS_RANGE instead, and that table
# shrinks as this one grows. Corpus-wide, NOT per slice.
corpus:
  schema:      canonical
  db_label:    canonical.db
  derivations: [decorate@2.0.0@2026-08-03T17:58:17, load@2.0.0@2026-08-03T17:58:17, pin@2.0.0@2026-08-03T17:58:17, quantise@2.0.0@2026-08-03T17:58:17, select@2.0.0@2026-08-03T17:58:17]
counts:
  invention: 15          # BELOW the floor -- shown to make the rule visible; the mine
                         # would omit invention entirely and it would take route two
  prelude:   96
lengths:
  prelude:               # (bars, cumulative), ascending, last cumulative == 1
    - [12, 0.031]
    - [16, 0.094]
    # ... one row per distinct bar count the genre exhibits
```

The mine honours the same corpus traps as §10.1 — dedup on (catalog, base number, ordinal, title), and
the 92 movements that carry no bar numbers at all are excluded rather than counted as zero.

### 4.4 `--bars` becomes a request, not a pin

`driver.compose`'s `total_bars: int | None` parameter and `--bars` / `--total-bars` survive with a
narrowed meaning: a **length-targeted walk request**, stamped onto the brief as `brief.schedule_bars`
(as built, by `planner.duration_target.schedule_length(...)`, called at `driver.py:341`).

**`--bars N` means the PIECE TOTAL, N bars end to end**, which is what it has always meant and what a
user typing it expects. It does **not** mean the body. That has one mechanical consequence, and it is
why §4.3 draws the close length at step 2 before the body at step 3:

```python
brief = replace(brief, schedule_bars=total_bars - close.span_bars)
```

The walk aims at the body's share, the close appends its own bars on top, and the piece comes out at
exactly `N`. Getting this backwards — aiming the walk at `N` — would produce `N + 3 + close.bars`, i.e.
between `N + 5` and `N + 26` bars, and `--bars 32` would silently mean something between 37 and 58.

`assert total_bars - close.span_bars >= MIN_BODY_BARS`, naming `N`, `close.span_bars` and the floor: a
request so short that the close eats the body is an authoring error and throws at source (L021).

**AS BUILT (finding #0346, landed on principle by operator ruling 2026-09-15) —
`close.span_bars` is no longer a length term, here or in §4.3/§4.3b/§13/§14.1b, and the field itself is
retired (§5.3).** The close the engine
appends is the final cadence's own span (`close_append`, §5.10 as built), not the S5.3 budget, so
narrowing by `span_bars` left `--bars 32` at 29. The request is now narrowed by that span:
`schedule_bars = total_bars - appended_close_bars(model.final_cadence_request(brief, scoring))`
(`planner/cadence_final_draw.py`), and `genre_length.draw_debt_body_bars(final_bars=...)` takes the
same span off a mined total, so both routes yield exactly the piece length they name. That needs the
final's span BEFORE the body, which the final could not give while it drew its variant off the
interiors' shared stream (its position depended on the interior count, which depends on the body
length): the final now draws off its OWN stream (`SEED_CADENCE_FINAL_SALT`), from the model's one
statement of its inputs, and `formal_planner.plan` asserts the spine appended exactly that span
(`assert_final_span_agrees`). `ClosePlan` is no longer drawn at plan time (both its consumers are
gone; `FormalPlan.close_plan` stays None). The device_schedule and canon_engine models walk to
`schedule_bars`; the sectional, sectional_itinerary, manual_pedal, ground_variation and
phrase_exchange models throw on it at source ("drop --bars"), which is the paragraph below built
per model; the debt-route models and `canon` ignore it (re-checked 2026-12-07).

A model with no length-targeted walk **throws** (L021):

> `--bars is a length TARGET for the whole piece, and the <name> model has no length-targeted walk to
> aim: its length is the sum of its composed spans plus the close (planner_authority.md R1, build
> step 2). Drop --bars, or compose a genre whose model walks to a target.`

### 4.5 The completion contract

`planner_authority.md` §2: the body ends **ON the tonic chord of the home key**, not merely in the
home key. Ending in the key is a key statement; the close engine needs a chord statement. Landing
buys the seam outright — the handover is then always tonic-to-something, so a retrogression across
it is impossible by construction and only voice leading remains to check.

```python
# src/planner/body_length.py
def assert_body_lands_on_tonic(
    *,
    grid: HarmonicGrid,
    body_bars: int,
    bar_length: Fraction,
    home_key: str,
) -> None:
```

1. `end: Fraction = body_bars * bar_length` — the exclusive end of the body's last bar.
2. `last: HarmonicSlot = max((s for s in grid.slots if s.start < end), key=lambda s: s.start)`.
3. `assert last.local_key == home_key`, naming both keys.
4. `assert last.function == "T"`, naming the function found.
5. `assert last.root_pc == key_planner.tonic_midi_class(key=home_key)`, naming both pitch classes.
   `tonic_midi_class(key: str) -> int` returns the chromatic pitch class 0-11 of the tonic and is
   positional-or-keyword (`src/planner/key_planner.py:158`).

Specified to be called from `formal_planner.plan` immediately after `spans = model.build_spans(...)`
and before `FormalPlan` is constructed. A failure is a planner defect and aborts (D015: unrecoverable
state, not a musical fault).

**AS BUILT: DORMANT (noted 2026-09-15, `body_length.py`'s own docstring).** The function is in the
tree and only tests call it. Under the retrieved Bach close the body deliberately ends on the
dominant preparation (`_apply_dominant_prep` stamps the preparation before a final that is not
self-prepared), so this contract would refuse every piece; it belongs to the unbuilt three-bar
lead-in engine and is wired with that engine.

### 4.6 Coverage

> **SUPERSEDED BY THE AS-BUILT CLOSE (§5.10).** Neither `build_plan_owners` nor `plan_invariants.py`
> carries a `close_bars` parameter or a `Close@` owner: the built close appends the final cadence's
> own span, which the cadence loop already owns, so no new participant was needed. The one
> `close_bars: range` reader is `plan_invariants.assert_declared_total_matches_spans` (§4.7). The
> text below is the original specification, kept as the record.

The gap/overlap check is `planner.plan_invariants_checks.assert_coverage` (`:51`) — **not** in
`plan_invariants.py`, and it takes a finished owner map rather than building one, so nothing about the
close belongs in it and its signature is unchanged. The registration goes where the map is BUILT:

* `plan_invariants_checks.build_plan_owners` (`:27`) — the imitative path;
* the inline cadence loop in `plan_invariants.py` (`:112-115`) — the figuration path.

Each gains one keyword-only parameter, `close_bars: range`, defaulting to `range(0)` so the existing
call sites still compile, and registers every bar of it under the owner label
`f"Close@{close_bars.start}"` **before** its own `for c in cadences:` loop. The close's own
`CadenceSpec` bars fall inside `close_bars`, so the cadence loop then skips any bar already owned by
`Close@` rather than double-registering. Ordering "before" is executable here precisely because both
sites build the map themselves; it was not when the instruction sat on `assert_coverage`.

`plan_harmonic_grid`'s own ownership map (`harmonic_planner.py:179-194`) gains the same participant, in
the same writer order (entries, episodes, figurations, close, cadences — later writers overwrite, so a
cadence bar still wins).

### 4.7 The two totals

`composition_model/device_schedule_geometry.py:146 piece_total_bars(*, plan)` re-derives the total
from `plan.figurations` plus the cadence bars and is what the tiling re-derive reads (the solo bars were
re-derived here too until prelude_voices S1.0 C21 moved them onto the owner schedule's `solo` turns).
Nothing today checks that it equals `plan.total_bars`. Step 2 adds that check, because with length as
an output the two derivations must agree or one of them is wrong:

**`FormalPlan` therefore carries BOTH totals, and this section's title is meant literally.**
`body_bars: int` is added as a REQUIRED field — there are exactly two construction sites,
`planner/formal_planner.py:275` and `common/testing/dto_builders.py:344`, so requiring it costs two
edits and a plan with no declared body length is not a plan under R1. It is stamped once, at §4.3
step 3, from the model's own declaration, and **`dataclasses.replace` never touches it**: §5.10 step 4
extends `total_bars` and leaves `body_bars` alone, which is exactly what makes the two numbers
comparable afterwards.

```python
# src/planner/plan_invariants.py
def assert_declared_total_matches_spans(*, plan: FormalPlan, close_bars: range) -> None:
```

Asserts two things. **Neither term may be derived from `total_bars`**, and that is a sharper
constraint than it looks — deriving the body's length as `plan.total_bars - len(close_bars)` would
make assertion 2 read `plan.total_bars == plan.total_bars`, a check that passes on every input
including a wrong one. The independent source is the model's declaration, which is why it is stamped:

1. `body_reach == plan.body_bars`, where
   `body_reach = max([f.start_bar + f.bars - 1 for f in plan.figurations]
   + [e.start_bar + e.bars - 1 for e in plan.episodes]
   + [c.bar for c in plan.cadences if c.bar <= plan.body_bars] or [0])` — the body's own spans must
   reach exactly the length its model declared. An undershoot here is the failure
   `output/rest_fill.py:81` otherwise engraves as silence.
2. `plan.total_bars == plan.body_bars + len(close_bars)`. `len(close_bars)` and not
   `close.span_bars`: no `close` is in scope, and reading the length off the range the close engine
   actually returned (§5.10 step 4 passes `close_bars=closed.bars`) is what stops the check agreeing
   with a draw the engine did not honour.

Both messages name the two numbers.

**Called from the post-close gate (§5.10 step 5), never from `formal_planner.plan`.** At plan time
`plan.total_bars` IS the body's length (§4.3 step 5) and `close.span_bars` is at least
`3 + 1 + 1 = 5`, so assertion 2 cannot hold there — it is a statement about the extended plan, and
§5.10 has always listed it in that gate. An earlier revision of this section closed with "called from
`formal_planner.plan` after `validate_plan_invariants`", which contradicted §4.3 step 5, §5.10 step 1
and §5.10 step 5, and contradicted itself besides: §5.10 moves `validate_cadence_invariants` out of
`formal_planner.plan`, so the sentence named a call site relative to a check that is no longer there.

This closes the silent failure at `output/rest_fill.py:81`, which fills bars 1..`total_bars` with
rests, so a total that overshoots the produced music engraves as silence rather than failing.

**AS BUILT (Stage 3, 2026-09-01, `unified_close.md` §3.3).** The gate IS called at the end of
`formal_planner.plan`, and that is not the contradiction the paragraph above guards against: the
close engine as built (`close/close_append.py`) appends the final cadence AT PLAN TIME, inside
each model's spine, so by the end of `plan` the post-close state exists — `total_bars` is the
piece (`piece_total_bars`) and `body_bars` the declared body, genuinely different numbers. The
reach counts imitative ENTRIES beside figurations, episodes and body cadences (it did not, and
an imitative plan whose last body span is the peroration entry could never have passed).
`close_bars` is `close_append.close_bars` — the range the engine appended, read off the appended
final, never off `ClosePlan.span_bars`.

---

## 5. Step 3 — the close engine

It **appends**. It never rewrites a bar the body committed.

### 5.1 Reconciling the two close measurements

`planner_authority.md` §5 states a roughly four-bar close in two parts and calls the two measurements
that look contradictory. They are not, once "the close" is read as `planner_authority_measurements.md`
§2 defines it — *the terminal run of non-tonic-function bars before the final cadence bar*, i.e. the
harmonic departure only:

* **the departure** = that terminal run of non-tonic bars. Median **1**, 62% of movements at one (the 433-movement re-mine of 2026-08-06; this read median 2,
  42% over the retired 752-movement population).
  This is the drawn quantity (§5.3), and it is what `ClosePlan.bars` counts.
* **the resolution** = the final cadence bar itself, which the measurement's own definition puts
  OUTSIDE the departure ("the terminal run of non-tonic-function bars **before the final cadence
  bar**"). It is always exactly one bar. Missing it would make the appended span one bar short of the
  music, so it is a separate, explicit term rather than folded into either neighbour.
* **the lead-in** = the band measured as "2-4 bars from the close" in
  `planner_authority_measurements.md` §3, i.e. the **3 bars immediately preceding the departure**,
  still harmonically at home, where the texture gathers. "5-8 bars from the close" measures nothing
  (all three classes non-significant), which is the band's outer edge.

So the appended span is `CLOSE_LEAD_IN_BARS + ClosePlan.bars + 1` — **3 + 1 + 1 = 5 bars at the
median, which is ALSO the modal case**, and 6 at a two-bar departure. **This read "6 at the median, 5
at the modal one-bar departure" until the 2026-08-06 re-mine, and the two are now the other way
round**: the median departure is 1 bar, not 2, and 62.4% of closes take it (#0283, §5.3). The 5-bar
append is no longer the edge the arithmetic bends to accommodate — it is the ordinary piece.

The design says "about four bars, in two parts (lead-in roughly 2-3, cadence proper 1-2)"; read as
lead-in plus departure that is 4-5, and the resolution bar is the third term the design's phrasing
folds into "the cadence". The arithmetic is stated once, in `ClosePlan.span_bars`, and every other
section reads it from there. *(Retired 2026-09-15, #0346 — see the note under §5.3.)*

**This is a judgement about what "the close" means, and §17 carries it for the operator**: the spec
takes the measurement's own definition literally (departure excludes the resolution bar) because that is
what the 433-movement figures were computed against. Folding the resolution into `ClosePlan.bars`
instead would shorten every piece by one bar and make the drawn distribution mean something the
measurement did not measure.

### 5.1b The final cadence moves out of the planner

**AS BUILT (Stage 3, 2026-09-01, `unified_close.md` §3.3): the planner still BUILDS the final and
the close engine PLACES it.** `plan_cadences` (and the periodic/ritornello spines) build the final
spec at the body's last bar — they hold the arc, the family draw and the seeded variant stream
positioned after the interiors, which edit (2) would have had to reconstruct (since #0346 the final
draws off its OWN stream from the model's `final_cadence_request`, not after the interiors) — and
`close_append.append_final_cadence` moves it to resolve at `body_bars + final.bars`. No body path
reserves a body bar for it (the reservations the nine sites below carry now fall PAST the body, so
the body fills `1..body_bars`), and `validate_cadence_invariants` stays at plan time because the
final exists there. The nine-site deletion list below is therefore not needed: the sites are
correct as written once the final sits past the body.

**This section quoted `planner_authority.md` §2 as saying the planner "plans no cadence at all —
neither interior (the standing no-interior-cadence ruling) nor final". That quotation is RETIRED and
was corrected 2026-08-06**: §2 now reads *"Interior cadences: laws.md D017 governs, and it PERMITS
them"* (operator ruling 2026-08-05, §17 item 2), and the no-interior-cadence parenthetical was struck
from it. Quoting a document for a sentence it no longer contains is worse than paraphrasing it — the
quotation marks assert that someone can go and read it there.

**Only the FINAL cadence moves. Interior cadences stay in the planner**, and this section's own edit
(1) below says so: `plan_cadences` "keeps its interior-arrival loop, its `continuous` flag and its
budget". What §2 requires is that the planner reserves no bars for the final and does not emit it:
anything." Three edits carry that, and without them the piece gets two final cadences:

1. **`cadence_planner.plan_cadences` stops emitting the final.** Two constructs are deleted, named
   rather than given a line range because the range also contains code that must survive: `cadence_planner.py:213-219`, the
   `build_cadence_spec(bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key, ...)` call, and
   `:229-234`, the `assert specs[-1].bar == total_bars and specs[-1].cadence_type in CADENCE_TYPES`
   that closes the function. **Two ranges, not one**: the lines between them are the interior-arrival
   overlap resolution and the trace, and both stay. It keeps its interior-arrival loop, its `continuous` flag and its budget, all
   governed by D017. It gains an assertion that it emitted no `CADENCE_SLOT_FINAL` spec.
2. **The close engine owns the final** (§5.9 step 4), calling the same
   `cadence_planner.build_cadence_spec` with `slot=CADENCE_SLOT_FINAL` at the new last bar. The
   pipeline is unchanged; only the caller moves.
3. **`formal_planner` merges and re-asserts.** `FormalPlan.cadences` is built as
   `list(interior_specs) + [close_planned.spec]`, and the invariant that survived deletion in (1)
   moves here verbatim: `assert plan.cadences[-1].bar == total_bars and
   plan.cadences[-1].cadence_type in CADENCE_TYPES`. D017's `LastCadenceIsAudible` still holds, and it
   now holds over the merged list rather than over a list the planner built alone.

**`reserves no bars` is what §4.6 makes true.** The body's spans stop at `body_bars`; the close's bars
are registered by the close's own owner label; and no body path pulls back from a cadence bar any
more. **Nine sites in five files** reserve the close inside the total today —
`figuration.py:159`, `device_schedule_model.py:165` and `:177`,
`device_schedule_geometry.py:149` and `:156`, `prelude_derivation.py:141` and `:157`,
`entry_planner_spans.py:107` and `:248`. Each is the per-model half of step 3 and is deleted with that
model's `body_bars` conversion (§4.2 case (b)) — including the two `device_schedule_geometry` sites,
whose `cadence_bars` set becomes empty once the close is appended, so `tiled_blocks` tiles the whole
body rather than carving it. Until a model converts, it keeps reserving and its
close is the old one; the close engine is opt-in per model, exactly like `body_bars`.

**`interior_cadence_bars` (§5.5) is therefore unambiguous:** `frozenset(c.bar for c in plan.cadences
if c.bar < total_bars)`. After the merge the only spec at `total_bars` is the close's own, so the set is
the interior cadences and nothing else — and it is empty for a `continuous=True` genre, which is what
D017 means by a genre that calls for none getting none.

### 5.2 `cadence_bars` is not `CadenceSpec.bars`

Two different quantities, and conflating them is the trap:

* `ClosePlan.bars` — the drawn number of bars the harmony spends away from home. 1 is normal (62%).
* `CadenceSpec.bars` — the realisation **template's** span, governed by
  `plan_invariants.py:38-50`: 2 or 3 bars for a PAC (3 only for `cadenza_grande`), exactly 2 for an
  IAC or DC, 1 or 2 for a half or Phrygian close.

A one-bar harmonic departure is realised **within one bar at half-bar harmonic rhythm** — normal
Bach, since 58.2% of bars carry at least two distinct chord labels. The invariant that ties them:

```
assert close.span_bars >= final_spec.bars
```

so the template always fits inside the appended span. With `CLOSE_LEAD_IN_BARS = 3` the span is at
least 5 and every legal template is 1, 2 or 3 bars, so it always holds — the assertion exists to fail
loudly if either constant moves.

### 5.3 The drawn length

**Free per-piece draw, conditioned on nothing.** Measured over 433 movements selected by the #0283
criterion: nothing predicts it — total bars Spearman -0.044, key areas +0.008, density -0.100, note
count -0.107 — and it is not a proportion: close-as-share-of-piece against total bars is
rho = -0.859 -- but that figure is an ARTEFACT (`share = close / bars` correlated against `bars`)
and sits inside its own shuffle null; the kill on a percentage reserve is the INDEPENDENCE above,
not this. See `planner_authority_measurements.md` S2.

Empirical quantiles, not a fitted curve (R4b): p10 = 1 and 62% of the mass at 1 mean a Beta or a
copula is wrong at the low end.

```python
# src/close/close_length.py
@dataclass(frozen=True)
class ClosePlan:
    """How long the close is: the drawn DEPARTURE, in whole bars."""
    bars: int              # the drawn non-tonic DEPARTURE (S5.2); 1 .. CLOSE_LENGTH_MAX

    def __post_init__(self) -> None:
        assert 1 <= self.bars <= CLOSE_LENGTH_MAX


def inverse_cdf(*, cdf: tuple[tuple[int, float], ...], u: float) -> int:
    """The smallest value whose cumulative mass is at least *u*.

    Linear scan over the ascending (value, cumulative) pairs; the caller has already
    validated that the last cumulative is 1, so the loop always returns.
    """
    assert 0.0 <= u < 1.0
    for value, cumulative in cdf:
        if u < cumulative:
            return value
    assert False, f"cdf does not reach u={u}; its last cumulative is {cdf[-1][1]}"


def plan_close_length(*, seed: int, shape: CloseShape) -> ClosePlan:
```

1. `rng = axis_rng(seed=seed, salt=SEED_AXIS_CLOSE_LENGTH_SALT)` (§6.3).
2. `u: float = rng.random()` — `random.Random.random` returns `[0.0, 1.0)`, which is why
   `inverse_cdf` compares with `<` and not `<=`.
3. `bars: int = inverse_cdf(cdf=shape.length_cdf, u=u)`.
4. `return ClosePlan(bars=bars)` — the bound is the dataclass's own `__post_init__`, so it cannot
   be bypassed by another construction site.

**`ClosePlan.span_bars` RETIRED (2026-09-15, finding #0346).** This section specified a `span_bars`
property — lead-in + departure + resolution — as the one home of the appended-span arithmetic. The
lead-in engine that would append those three parts (§5.4–§5.9) was never built; the close the engine
appends as built is the final cadence's own span (`close_append`, §5.10 as built), and its two length
consumers (`--bars`, §4.4; the mined route, §4.3b) now narrow a piece by that span. Its last named
consumer, the bar-context multipliers, was deleted with the refused rhythm plan
(`planner_authority_rejected.md` §9). With no consumer left the property was removed from the code and
from the block above. Every `close.span_bars` still written in §5.2, §5.9 (steps 1 and 5), §5.10 step 4
and §13 item 2 names that unbuilt engine's arithmetic, `lead_in_bars + bars + 1`, not a field: the
engine restates it when it is built. **`ClosePlan` itself is no longer constructed by any production
code** (`plan_close_length` has only its tests; `FormalPlan.close_plan` is always None; the register
gather reads the `CLOSE_LEAD_IN_BARS` constant, and since #0386 `ClosePlan.lead_in_bars` is gone:
it was always that constant, asserted to equal it, and read by nothing — a constant wearing the
costume of a drawn axis, which is what made the lead-in read as undrawn D018 debt. The unbuilt
lead-in engine restates `lead_in_bars + bars + 1` from the constant when it is built.)

**`CloseShape` is a CORPUS-WIDE file, not a slice artefact, and that is what keeps steps 2 and 3
independent of step 4.** The close-length measurement is over 433 movements across 22 genres, genre
"barely moves it" (medians 1.0 to 3.0), and nothing predicts it — so there is nothing per-slice to
mine, and asserting a 433-movement mass against a 31-movement slice file would be arithmetically
unsatisfiable. It lives in its own file with its own population stamp:

```python
# src/close/close_shape.py
@dataclass(frozen=True)
class CloseShape:
    """The corpus-wide close: how long it is, and what sounds over the dominant bass."""
    population:      int                              # 433
    corpus:          CorpusStampFields                # the same three-key structural check as S6.2
    length_cdf:      tuple[tuple[int, float], ...]    # (bars, cumulative), ascending, last == 1
    dominant_upper:  tuple[tuple[str, float], ...]    # (interval name, mass), sums to 1

def load_close_shape(*, path: Path = CLOSE_SHAPE_PATH) -> CloseShape:
def parse_close_shape(*, data: object, source: str) -> CloseShape:
```

`CLOSE_SHAPE_PATH = Path(__file__).resolve().parents[2] / "data" / "grammars" / "close_shape.yaml"`.
The pure/impure split is the house idiom, and both functions are keyword-only (L020).

`parse_close_shape` asserts the mined CDF reproduces every published statistic of the 433-movement
population — the file's own falsifiability gate, checked against its own `population`, never against a
slice's:

**RE-BASED 2026-08-06 onto the mined population (#0283 resolved).** The 752-movement figures this
table used to carry could not be reproduced by any filter, and `assert population == 752` made that
permanent. `tools/research/mine_close_shape.py` now derives the population from an authored, recorded criterion
(`planner_authority_measurements.md` §2), so these values are regenerable rather than remembered.

| assertion | value | was (unreproducible) |
|---|---|---|
| `cdf` is ascending in value and in cumulative mass, last cumulative == 1 | structural | structural |
| mass at 1 | 0.6236 +/- 0.005 (270 of 433) | 0.4229 |
| mass at 2 | 0.1986 +/- 0.005 | 0.24 |
| mass at 3 | 0.1178 +/- 0.005 | 0.14 |
| median (first value with cumulative >= 0.50) | **1** | 2 |
| p10 / p25 / p75 | 1 / 1 / 2 | 1 / 1 / 3 |
| p90 / p95 / p99 | 3 / 4 / 5 | 5 / 6 / 10 |
| min / max | 1 / **15** | 1 / 22 |
| mean, sd | **1.6741** +/- 0.02, **1.2006** +/- 0.02 | 2.44, 2.03 |

Plus `assert population == 433` and the structural corpus-stamp check. **`CLOSE_LENGTH_MAX = 15.`** A
file that fails any of these is rejected at load with a message naming the statistic, the expected
value and the value found. That gate now does its real job — stopping drift from a recorded baseline —
instead of gatekeeping a number nobody could re-derive.

**The mean and sd are computed from the ROUNDED cdf**, because `_moments` reads the file's own 4-dp
masses. The mine's raw figures are 1.6744 / 1.2015; the values above are what
`close_statistics._moments` returns and therefore what the gate compares against. Copying the raw
numbers here would fail the assertion on the first load.

**Two consequences the design must absorb, not just the constants.**

* **The single-bar close is the COMMON case at 62%, not the 42% minority this spec was written
  against.** §5.2's template invariant at `close.bars = 1` is the ordinary path now, and
  `CLOSE_LEAD_IN_BARS = 3` was chosen partly so that invariant would hold at that edge — it is not an
  edge any more. *(#0386, 2026-09-21: the invariant is no longer why 3 is 3 either — 3 is the width of
  the measured "2-4 bars from the close" band, and the invariant is a feasibility bound on it.)*
* **`CLOSE_LENGTH_MAX = 15` rests on a single movement, and it is LIVE, not a guard.** The cdf runs
  0.9977 at 6 bars then jumps straight to 1.0 at 15: one close in 433 sets the ceiling and **bars 7
  to 14 carry zero mass**. An earlier revision of this bullet called 15 "a guard against absurdity,
  never a length the draw is expected to reach" — **that is false and was corrected 2026-08-06 by
  measurement**: `inverse_cdf` maps every `u` in (0.9977, 1.0] to 15, so the draw returns it about 1
  time in 430, and 3 of 1000 test draws did. At a close budget of `3 + 15 + 1 = 19` that is a **19-bar
  append onto a body of about 29 bars** — a close nearly two-thirds the length of the piece it
  closes, and reachable at every seed, not a dormant bound. It is faithful to the corpus and it is
  the shape of the empirical CDF that makes it strange: a lone outlier becomes a mass point while its
  entire neighbourhood is impossible. Filed as **#0288**; §5.9's append is where it is judged.

```yaml
# data/grammars/close_shape.yaml
# The corpus-wide close. Regenerable: python tools/research/mine_close_shape.py
# NOT a slice measurement: 433 movements across 22 genres, and genre barely moves it
# (medians 1.0 to 3.0). Nothing predicts the length -- total bars rho -0.044, key areas
# +0.008, density -0.100, note count -0.107 -- and it is NOT a proportion: close-as-share
# against total bars is rho = -0.859 -- an ARTEFACT that sits inside its own shuffle null,
# NOT the kill. The kill is the independence above: a proportional reserve would scale
# something that does not scale.
population: 433
corpus:
  schema:      canonical
  db_label:    canonical.db
  derivations: [decorate@2.0.0@2026-08-03T17:58:17, load@2.0.0@2026-08-03T17:58:17, pin@2.0.0@2026-08-03T17:58:17, quantise@2.0.0@2026-08-03T17:58:17, select@2.0.0@2026-08-03T17:58:17]
length_cdf:                 # (bars, cumulative); the mine emits every observed value 1..15
  - [1, 0.6236]             # 270 of 433
  - [2, 0.8222]
  - [3, 0.9400]
  # ... [4, 0.9700], [5, 0.9908], [6, 0.9977], then the lone outlier [15, 1.0000] -- #0288
dominant_upper:             # the interval sounding over the dominant bass at the close.
                            # A SEPARATE, NARROWER population: 68 of the 78 two-voice closes
                            # yielded a nameable interval; these masses are shares of THAT 68,
                            # not of `population`. Do not read the two as one number.
  - [fifth,               0.3090]   # 21 of 68
  - [minor_seventh,       0.1618]   # 11 of 68
  - [major_third,         0.1176]   # 8 of 68
  - [minor_sixth,         0.1029]   # 7 of 68
  - [unison_octave,       0.0882]   # 6 of 68
  - [unison_octave,    0.065]
  - [minor_third,      0.068]   # the residual 0.136, split by the mine across the
  - [minor_seventh,    0.068]   # remaining attested intervals rather than left unnamed:
                                # an unnamed remainder is an interval the draw cannot emit,
                                # and a fallback interval would be an L021 fallback. The
                                # mine emits whatever the 185 closes actually contain and
                                # the loader asserts the masses sum to 1.
```

**MEASURED 2026-08-06 — the block above is the retired 185-close reading. These are the figures**,
under rules recorded in `planner_authority_measurements.md` §2 and written before the mine ran.

| interval | mass | n | | interval | mass | n |
|---|---|---|---|---|---|---|
| `fifth` | 0.3090 | 21 | | `major_sixth` | 0.0735 | 5 |
| `minor_seventh` | 0.1618 | 11 | | `minor_third` | 0.0588 | 4 |
| `major_third` | 0.1176 | 8 | | `dissonant_fourth` | 0.0588 | 4 |
| `minor_sixth` | 0.1029 | 7 | | `major_seventh` | 0.0294 | 2 |
| `unison_octave` | 0.0882 | 6 | | | | |

**Over 68 two-voice closes, not 185** — of 78 two-actuator movements in the 433-movement close
population, 2 had no dominant in the close, 2 a silent voice, and 6 landed on an interval
`CLOSE_INTERVALS` cannot name (1, 2 or 6 semitones); all excluded and counted, never coerced.

* **`unison_octave` at 0.0882 is the figure this span exists for**, and it is the one that survives
  the re-mine nearly intact (0.065 before). The engine writes unison/octave 5 times out of 5; the
  corpus says about 1 in 11.
* **`dissonant_fourth` collapsed from 0.357 — the old reading's largest — to 0.0588.** Too large a
  swing for sampling noise. The likely cause is the *moment*: this mine reads the last
  dominant-function harmony's **onset**, whereas the old figure behaves like a reading at the cadence
  itself, where a 4-3 suspension is idiomatic and would dominate. A hypothesis, not a finding — the
  old measurement's moment was never recorded either, which is why #0283 exists.
* **68 observations across 9 categories is thin** and four cells hold 4 or fewer. Treat
  `minor_third`, `dissonant_fourth` and `major_seventh` as attested but imprecise.

`parse_close_shape` asserts only that every name is in `CLOSE_INTERVALS` (a closed set in
`constants_planner_axes.py`, spelled per `definitions.md`'s interval table) and that the masses sum to
1 within `RATE_SUM_TOLERANCE`. **An earlier revision of this paragraph also claimed the individual
masses are "asserted individually to +/-0.005". They are not — `_intervals` has no such check, and the
sentence contradicted its own preceding clause.** Only the *length* statistics are individually gated,
in `close_statistics.py`.

### 5.4 The handover object

The close engine reads the body's **tail**, not the whole piece. It **must include the actual notes**:
every `parallel_perfect` this engine emits sits at this seam, because the cadence is seated from
`arc_planner.register_target` and never from the body.

```python
# src/common/domain_rhythm_plan.py
@dataclass(frozen=True)
class BodyTail:
    """What the close engine may read: the body's last bars, per voice, and nothing else.

    The body is finished and immutable by the time this exists. Notes are the REALISED
    notes, because the seam's only remaining risk is voice leading and that cannot be
    judged from a register band (planner_authority.md S5).
    """
    body_bars:    int                              # 1-based; the body's last bar
    bar_length:   Fraction                         # whole-note units
    home_key:     str                              # definitions.md S9 spelling
    notes:        tuple[tuple[Note, ...], ...]     # indexed by voice; ascending onset
    last_pitch:   tuple[int, ...]                  # per voice, concert MIDI
    seat:         tuple[int, ...]                  # per voice, the tail's mean pitch, rounded
    rates:        DrawnRates                       # the piece's own drawn rates (S6.6)

    def __post_init__(self) -> None:
        assert self.body_bars >= 1
        assert len(self.notes) == len(self.last_pitch) == len(self.seat)
        silent: tuple[int, ...] = tuple(
            i for i, v in enumerate(self.notes) if not v
        )
        assert not silent, (
            f"voices {silent} have no notes in the body tail; the close engine cannot "
            f"seat against silence -- fix the body, not here"
        )
```

```python
# src/close/close_handover.py
def build_body_tail(
    *,
    notes: list[Note],
    body_bars: int,
    bar_length: Fraction,
    home_key: str,
    voice_count: int,
    rates: DrawnRates,
) -> BodyTail:
```

1. `kept = [n for n in notes if n.onset >= (body_bars - CLOSE_TAIL_BARS) * bar_length]`.
2. `by_voice: tuple[tuple[Note, ...], ...] = tuple(
   tuple(sorted((n for n in kept if n.voice == v), key=lambda n: (n.onset, -n.pitch)))
   for v in range(voice_count))` — the same ordering contract
   `checker/note_stream_reader.py:83` enforces, so a hand-built tail cannot disagree with a read one.
3. `last_pitch = tuple(by_voice[v][-1].pitch for v in range(voice_count))`.
4. `seat = tuple(round(sum(n.pitch for n in by_voice[v]) / len(by_voice[v])) for v in
   range(voice_count))`.
5. `return BodyTail(notes=by_voice, last_pitch=last_pitch, seat=seat, ...)`.

Steps 3 and 4 index `by_voice`, the grouped result — never the flat `notes` parameter. `CLOSE_TAIL_BARS`
is 4: the 3-bar measured effect band plus the final bar.

### 5.5 The bar-context resolver

> **REFUSED 2026-09-15** with the rhythm plan (`planner_authority_rejected.md` §9); `close/close_context.py`
> was deleted. Kept as the record.

An ordered rule list, first match wins. This is the mechanical form of
`planner_authority_measurements.md` §3, and it is ordered so a short close cannot make two contexts
claim one bar.

```python
# src/close/close_context.py
def resolve_bar_context(
    *,
    bar: int,
    total_bars: int,
    close: ClosePlan,
    interior_cadence_bars: frozenset[int],
) -> str:
```

**The contexts are anchored to the piece's END, not to the drawn `close_start`.** This is the
distinction the measurement forces and it is easy to get wrong. Every figure in
`planner_authority_measurements.md` §3 is a distance from the last bar: the `pre_close` row is *2-4
bars from the close*, `penultimate` is bar N-1, `final` is bar N, and *at 5-8 bars out there is
nothing*. If the band were anchored to `close_start` instead, a drawn `close.bars = 6` — the top decile,
but real — would put the `pre_close` multipliers on bars 7 to 9 from the end, inside the band the
corpus measured as entirely non-significant. Anchoring to the end keeps every multiplier where it was
measured, whatever the close length turns out to be.

The structural span (which bars the close engine *appends*, §5.9) and the positional context (which
multiplier a bar *gets*) are therefore two different things, and the context is named `pre_close` — not
`lead_in` — so the two are not confused.

Let `d = total_bars - bar`, the 0-based distance from the last bar, and
`close_start = total_bars - close.bars + 1`.

| # | condition | context |
|---|---|---|
| 1 | `d == 0` | `"final"` |
| 2 | `d == 1` | `"penultimate"` |
| 3 | `2 <= d <= 4` | `"pre_close"` |
| 4 | `d >= 5 and bar >= close_start` | `"in_cadence"` |
| 5 | `bar in interior_cadence_bars` | `"at_interior_cadence"` |
| 6 | `bar + 1 in interior_cadence_bars or bar + 2 in interior_cadence_bars` | `"pre_interior_cadence"` |
| 7 | `bar <= OPENING_BARS` | `"opening"` |
| 8 | otherwise | `"baseline"` |

`OPENING_BARS = 4`. Asserts `1 <= bar <= total_bars`. Returns one of the eight strings, which are the
closed set `BAR_CONTEXTS` in `common/constants_planner_axes.py`.

**`"in_cadence"` is the unmeasured band, and rule 4 is exactly its definition.** It is reached only by
a bar that is inside the drawn departure *and* more than four bars from the end — i.e. only when
`close.bars >= 6`, the top decile. No multiplier was measured there, so its row is all 1.00 (the
baseline) and is marked UNMEASURED in §5.6 so it cannot be mistaken for a finding. That is a declared
gap with its measurement named (§7.9 item 5), not a loose deferral (D014).

**Rules 1-3 do not care where the departure begins.** At `close.bars = 1` the `pre_close` band is
entirely lead-in bars; at `close.bars = 4` it is entirely departure bars; at `close.bars = 2` — the
median — it is one of each. In every case the bar four from the end gets the multiplier measured for the
bar four from the end, which is the only claim the corpus supports.

**Interior cadences.** `interior_cadence_bars = frozenset(c.bar for c in plan.cadences if c.bar <
total_bars)`. Under D017 a continuous genre plans none and the set is empty, so rows 5 and 6 are
unreachable for it; a genre that marks a modulation with a light interior cadence populates the set
and they fire. The planner itself plans no cadence (`planner_authority.md` §2); this set is *read off*
the plan the cadence machinery already produces.

### 5.6 The context multipliers

> **REFUSED 2026-09-15**: no artefact carries them and nothing applies them (rejected §9).

```yaml
# the `context_multipliers` span of data/grammars/planner_axes/<slice>.yaml
# Multipliers on the piece's OWN drawn rates, applied then renormalised (S5.7).
# Measured 2026-08-05 on 239 two-actuator movements / 13,965 two-voice bars,
# within-movement and PAIRED -- each movement against itself.
context_multipliers:
  opening:              {upper: 1.00, lower: 1.00, equal: 0.83}   # p=0.0012; 49 up, 132 down
  baseline:             {upper: 1.00, lower: 1.00, equal: 1.00}
  pre_interior_cadence: {upper: 1.00, lower: 0.84, equal: 1.00}   # p=0.0036
  at_interior_cadence:  {upper: 1.00, lower: 0.62, equal: 1.00}   # p=1.2e-05; 51 up, 154 down
  pre_close:            {upper: 1.06, lower: 0.76, equal: 1.00}   # p=0.010 / p=6e-06; d in 2..4
  in_cadence:           {upper: 1.00, lower: 1.00, equal: 1.00}   # UNMEASURED -- baseline by default
  penultimate:          {upper: 1.20, lower: 0.57, equal: 1.00}   # p=1.8e-05 / p=1.4e-05
  final:                {upper: 0.81, lower: 1.00, equal: 2.17}   # z=+8.26 (Poisson-binomial, 227 movements)
```

Two facts about this table that a reader must not lose:

* **Harmonic function is not a context.** `P(class | tonic/predominant/dominant)` is REFUTED: every
  dominant contrast is flat within movement, median delta exactly 0.0000 with balanced up/down
  counts. Do not add a function row.
* **The effect switches on inside four bars.** At 5-8 bars out there is nothing, which is why
  `"baseline"` covers everything before `lead_in_start`.

**One rule decides every cell, applied to all eight rows: a measured multiplier with p >= 0.05 is set
to 1.00.** The measurement reports several non-significant values — `equal` 1.20 at 2-4 bars out,
`equal` 0.95 at the penultimate bar, `lower` 0.83 at the final bar, and all three of the 5-8-bar band —
and carrying some while dropping others would be an unstated choice in a table of measured numbers.
Every `ns` value is 1.00 here, and the renormalisation in §5.7 then redistributes across the surviving
ones, so setting a cell to 1.00 is not the same as removing it.

The three cells that survive at the final bar are `equal` 2.17 (z = +8.26 by the Poisson-binomial
across 227 movements — Wilcoxon reports p = 0.17 on a one-bar cell because its tie structure destroys
the power, so the test had to be matched to the cell) and `upper` 0.81 at p = 4e-05.

**A committed fixture disagrees with this table by one cell, and this table is the right one.**
`tests/axis_draw_test.py:52` (committed at `b91caefa`, not mid-edit) carries
`final: {upper: 0.81, lower: 0.83, equal: 2.17}` — `lower` **0.83**, where the table above says
**1.00**. 0.83 is the raw measured value, and it is named three paragraphs up as one of the
non-significant results that the one rule sets to 1.00, so the fixture is carrying a pre-rule number.
It does not fail: `_MULTIPLIERS` is used at one site as well-formed artefact input and nothing asserts
that cell. **That is what makes it worth fixing rather than shrugging at** — it reads as a copy of the
measured table, disagrees with it silently, and is exactly the shape a future mine would be checked
against. Fix the fixture to `1.00`; do not touch this table.

### 5.7 Applying a multiplier

> **REFUSED 2026-09-15**; `planner/rhythm_plan_context.py` was deleted (rejected §9).

```python
# src/planner/rhythm_plan_context.py
def contextual_rates(*, base: DrawnRates, context: str, axes: PlannerAxes) -> DrawnRates:
```

1. `m = axes.context_multipliers[context]`; a missing context is an assertion failure naming the
   context and the legal set.
2. `raw = (base.upper * m.upper, base.lower * m.lower, base.equal * m.equal)`.
3. `total = sum(raw)`; `assert total > 0`.
4. `return DrawnRates(upper=raw[0] / total, lower=raw[1] / total, equal=raw[2] / total)`.

Arithmetic on three dimensionless probabilities: no unit is crossed, so L028 does not fire and no
opt-out comment is needed.

**Caveat, carried from the measurements:** these are multipliers pooled across movements. How much
the multiplier itself varies piece to piece is the same hierarchical question one level down and is
unmeasured (§7.9 item 4).

### 5.8 What the close engine applies

On top of the piece's own drawn rates: the lower voice suppressed through the lead-in, the upper
taking over at the penultimate bar, and the two voices interlocking at the final bar at more than
twice the piece's own rate. That is exactly the table in §5.6 read through §5.5 — the close engine
adds no separate texture rule.

The harmonic shape it appends, from `planner_authority_measurements.md` §1:

| decision | value |
|---|---|
| interval over the dominant bass | drawn from the measured distribution: dissonant 4th 0.357, 5th 0.162, major 6th 0.097, major 3rd 0.097, minor 6th 0.086, unison/octave 0.065, remainder 0.136 |
| who carries degree 7 | the UPPER voice, 0.857-0.916 of movements where it sounds; mode makes no difference |
| the 1-7-1 cantizans with its 4-3 suspension | Bach's commonest two-voice close at 0.208 — and the engine possesses it in no metre. Out of scope here (§1.2 item 2); the interval distribution above is what §5 specifies |

The engine is 5 of 5 on unison/octave against a measured 0.065, which is what the drawn distribution
fixes.

### 5.9 The append

```python
# src/close/close_engine.py
def plan_close(
    *,
    tail: BodyTail,
    close: ClosePlan,
    brief: ResolvedBrief,
    arc: DramaturgicArc,
    scoring: Scoring,
    axes: PlannerAxes,
    templates_path: Path,
    policy: CadencePolicy,
    cadence_rng: RngSource,
    tracer: Tracer = NULL_TRACER,
) -> ClosePlanned:
```

```python
@dataclass(frozen=True)
class ClosePlanned:
    """PLAN ONLY. The close engine emits specs and slots; it emits no notes.

    A009: `src/close/` is planner-side and must not import a renderer. The lead-in bars
    are rendered by the body's own figure engine because they arrive as ordinary
    FigurationSpecs, and the cadence bars by the existing driver_pipeline._render_cadences.
    Nothing new renders anything -- which is the whole point of R2's renderer clause.
    """
    bars:      range                     # the appended 1-based bars, body_bars+1 .. total_bars
    spans:     tuple[FigurationSpec, ...]  # the lead-in bars, as ordinary body spans
    spec:      CadenceSpec               # the final cadence, seated inside `bars`
    slots:     tuple[HarmonicSlot, ...]  # the appended slots, contiguous with the body's last
    rhythm:    "tuple[BarRhythmPlan, ...] | None"   # the APPENDED bars only; None until S7
                                                    # unblocks. NOT a RhythmPlan: that type's
                                                    # __post_init__ requires whole-piece
                                                    # coverage from bar 1 (S7.2), which a
                                                    # close-only plan cannot satisfy. The
                                                    # driver merges these into the piece's
                                                    # RhythmPlan at S5.10 step 4.
```

Steps, in order:

1. `first = tail.body_bars + 1`; `last = tail.body_bars + close.span_bars`;
   `bars = range(first, last + 1)`.
2. Build the appended slots, in `src/close/close_harmony.py`:

   ```python
   def close_slots(
       *,
       first_bar: int,          # 1-based; tail.body_bars + 1
       close: ClosePlan,
       home_key: str,
       bar_length: Fraction,
   ) -> tuple[HarmonicSlot, ...]:
   ```

   One slot per bar, all in `home_key`, with `root_degree` and `function` given exactly by the bar's
   position in the span:

   | bars | degree | function | `is_dominant_prep` |
   |---|---|---|---|
   | the `close.lead_in_bars` lead-in bars | 1 | `"T"` | False |
   | every departure bar except the last two | 4 | `"PD"` | False |
   | the departure's second-to-last bar, when `close.bars >= 2` | 5 | `"D"` | **True** |
   | the departure's last bar | 5 | `"D"` | False |
   | the resolution bar | 1 | `"T"` | False |

   The lead-in is tonic because the design says so outright: the texture gathers while the harmony is
   still at home. The departure's shape is the tree's existing pre-cadential prolongation, not a new
   invention — `DOMINANT_PREP_BARS_FINAL = 2` already declares that the final close takes two bars of
   dominant prolongation, and the table above is that constant read as a rule. A one-bar departure has
   no prolongation bar and is a bare dominant, which is exactly the 62% case.

   Chord pitch classes and numerals come from the same function table the planner path uses, through
   `harmonic_planner_resolve._resolve` over `_Proto` records — the close engine builds `_Proto`s and
   hands them to the existing resolver rather than constructing `HarmonicSlot`s itself. That is what
   guarantees `len(chord_pcs) >= 3`, that `raised_natural_pcs` comes from
   `raised_from_chord(chord_pcs=..., local_key=...)`, and that the numeral grammar matches the body's.
   There is no private shortcut and no second function table (L017).

   Asserts: `slots[0].start == tail.body_bars * tail.bar_length` — contiguity with the body's last
   slot, so the merged grid is gapless — and `slots[-1].end == last * tail.bar_length`.

   **Harmonic rhythm inside the span.** One slot per bar is the floor, not the target: 58.2% of Bach's
   bars carry at least two chord labels, and a one-bar departure must fit degree 5 and the resolution's
   degree 1 into successive halves of a single bar. `close_harmony` therefore emits **two** half-bar
   slots for the departure's last bar when `close.bars == 1`, and one slot per bar otherwise. Anything
   finer is the within-bar slot work of §1.2 item 2.

   **The merge is the planner's, not the close engine's.** `HarmonicGrid` is frozen and carries one
   field, so `formal_planner` constructs
   `HarmonicGrid(slots=spans.harmonic_grid.slots + close_planned.slots)` and passes the merged grid to
   `harmonic_planner._validate(slots=..., total_bars=total_bars, bl=bar_length)`, whose existing
   invariants — non-empty, starts at `Fraction(0)`, ends at `total_bars * bl`, no gap, no overlap, no
   empty slot, `function in HARMONIC_FUNCTIONS`, `len(chord_pcs) >= 3` — are what make the seam
   checkable rather than asserted. The close engine never holds a `HarmonicGrid`; it returns a slot
   tuple.
3. Build `spans`: one `FigurationSpec` covering `range(first, first + close.lead_in_bars)`, carrying
   the same `figure_family`, `gait_variant` and `figure_variant` the body's last span carries, so the
   lead-in is the body's own surface continuing rather than a new texture. Its `start_bar` is `first`
   and its `bars` is `close.lead_in_bars`; when `close.lead_in_bars == 0` — unreachable while
   `CLOSE_LEAD_IN_BARS` is 3, but the assertion is cheap — `spans` is empty.
4. The final cadence, with every one of `build_cadence_spec`'s thirteen arguments named and its source
   given — the function is keyword-only with no defaults but `force_template`, so an elided list is not
   a specification:

   ```python
   spec = cadence_planner.build_cadence_spec(
       bar=last,                                   # the appended span's last bar
       slot=CADENCE_SLOT_FINAL,
       local_key=tail.home_key,
       tension=arc_planner.tension_at(arc=arc, bar=arc_bar),
       arc=arc,
       scoring=scoring,
       total_bars=last,                            # the piece's length AFTER the append
       metre=brief.metre,
       templates_path=templates_path,
       policy=policy,
       inversion_interval=brief.inversion_distances[0],
       cadence_rng=cadence_rng,
   )
   ```

   Three of those need saying out loud:

   * `arc_bar = min(arc_bar_count, last)` where `arc_bar_count = len(arc.tension_curve)`. The arc was
     sampled over the BODY's bars (§5.10 step 1), so `tension_at(bar=last)` would raise `IndexError`.
     Clamping to the arc's last bar is correct rather than convenient: the close is past the arc's
     end by construction, and its tension is the arc's terminal value.
   * `total_bars=last` is the post-append length, which is what the octave seating reads through
     `arc_planner.register_target(..., total_bars=...)`. Passing the body's length would seat the close
     as if it were mid-piece.
   * `cadence_rng` is **passed in**, not re-derived: `plan_close` takes it as a parameter, and
     `formal_planner` hands it the same `random.Random(brief.seed + SEED_CADENCE_VARIANT_SALT)` stream
     the interior cadences drew from, positioned after them. Re-deriving it inside the close engine
     would give the final cadence the interior cadences' first draw and make the close seed-invariant
     across genres — the identical-close defect. No new salt.

   `plan_close`'s signature therefore carries `arc`, `scoring`, `templates_path`, `policy`, `brief` and
   `cadence_rng`, which is what §5.9's parameter list already lists.
5. `assert close.span_bars >= spec.bars` (§5.2).
6. The rhythm over the appended bars, or `None`:

   ```python
   rhythm = (
       plan_rhythm_bars(
           seed=brief.seed, grid=slots, bars=bars, bar_length=tail.bar_length,
           voice_count=len(tail.notes), close=close,
           interior_cadence_bars=frozenset(), axes=axes,
       )
       if "lead_class" in axes.autocorrelation
       else None
   )
   ```

   `plan_rhythm_bars` is `plan_rhythm`'s per-range half (`src/planner/rhythm_plan.py`, returning
   `tuple[BarRhythmPlan, ...]`); `plan_rhythm` is the whole-piece wrapper that calls it over
   `range(1, total_bars + 1)` and wraps the result in a `RhythmPlan`. Splitting it is what lets the
   close plan its own bars without constructing an invalid whole-piece plan.

   `interior_cadence_bars` is empty by construction: the appended span contains no interior cadence.
   The gate is the same key §7.8 throws on, tested here rather than throwing, because a close engine
   that refused to run until step 5 landed would block step 3 — and the design says steps 1-3 can begin
   now.

   **And this is where step 3 depends on step 5.** Until §7 unblocks, `rhythm` is `None`, the close's
   texture is whatever the body's figure engine already does over the appended spans, and §5.6's
   multipliers are measured but not applied. Step 3 ships without them; it does not ship a substitute,
   and it does not ship a modulus in their place.
7. `return ClosePlanned(bars=bars, spans=spans, spec=spec, slots=slots, rhythm=rhythm)`.

`plan_close`'s `axes` and `tail.rates` are unread while `rhythm` is `None`. They are in the signature
from the start because adding them later would change the call at every site, and E002 makes an
interface change a deliberate documented event rather than a drip.

### 5.10 Where the close engine runs, and what extends the plan

**AS BUILT (Stage 3, 2026-09-01, `unified_close.md` §3.2–§3.3).** The append runs INSIDE each model's
spine (`plan_cadences` → `close_append.append_final_cadence`), before the span builder, for EVERY
genre — not between the body render and the cadence render as steps 1–6 below lay it out. It has
to: the device-schedule spine re-derives the tiling `build_spans` uses, and the two tilings must
see the same cadence bars (A005, L017). `formal_planner.plan` then sets `total_bars =
piece_total_bars(body, cadences)`, pads the arc over the close (`pad_arc_to`), hands the span
builder the piece total, and runs the post-close gate (`assert_declared_total_matches_spans`). Of
step 5's four checks, that gate and `validate_cadence_invariants` run; the coverage check needs
no `close_bars` (the appended final's own `CadenceSpec` owns its bars); `assert_body_lands_on_tonic`
stays DORMANT — the tree's dominant preparation (`_apply_dominant_prep`, V/V → V on the two body
bars before a final that is not self-prepared, which a retrieved Bach final is not) means the body
ends on the DOMINANT PREP and the appended final resolves it (a device-schedule gather ending takes
no prep: its V7 … I arc is the approach, and the body walk plans either tail as fixed roots, #0527);
the tonic handover §4.5 describes belongs to the unbuilt lead-in engine (§5.4–§5.9), not to the
2-bar retrieved close. `ClosePlan` was still drawn and still narrowed `--bars`, but the appended range is the final's own span, so the
request was not exact (finding #0346). *(Since #0346, 2026-09-15: `ClosePlan` is not drawn at plan
time; `--bars` and the mined route narrow by the final's own span, drawn off its own seeded stream —
§4.4 AS BUILT.)*

The single call site, and the reason the plan is extended rather than pre-sized. `src/driver.py`'s
render order was body (`:240`), cadences (`:246`), episodes (`:260`), the cadence reseat (`:270`),
one sort (`:275`) when this was written (line numbers of the 2026-08 `driver.py`; the AS BUILT close
above appends at plan time, so this driver-level call site was never built). The close engine goes
between the body and the cadences:

1. `body_notes = model.render_body(brief=brief, plan=plan, ...)` — unchanged. `plan.total_bars` is
   `body_bars`, so every existing renderer sees a piece that ends where the body ends.
2. `tail = build_body_tail(notes=body_notes, body_bars=plan.total_bars, bar_length=plan.bar_length,
   home_key=brief.home_key, voice_count=brief.voice_count, rates=rates)` (§5.4).
3. `closed = plan_close(tail=tail, close=plan.close_plan, ...)` (§5.9). `assert plan.close_plan is not
   None`, naming the planner — a missing draw is a planner bug, not something the close engine
   substitutes for (L021).
4. **The plan is extended, once, by `dataclasses.replace`** — `FormalPlan` is frozen, so this is the
   only legal shape:

   ```python
   plan = replace(
       plan,
       total_bars=plan.total_bars + closed.bars.stop - closed.bars.start,
       figurations=plan.figurations + list(closed.spans),
       cadences=plan.cadences + [closed.spec],
       harmonic_grid=HarmonicGrid(slots=plan.harmonic_grid.slots + closed.slots),
       rhythm_plan=(
           None
           if plan.rhythm_plan is None or closed.rhythm is None
           else RhythmPlan(
               bars=plan.rhythm_plan.bars + closed.rhythm,
               voice_count=plan.rhythm_plan.voice_count,
           )
       ),
   )
   ```

   `closed.bars.stop - closed.bars.start` is `close.span_bars`; it is read off the returned range so the
   extension cannot disagree with what was appended.
5. **The post-close gate**, on the extended plan and nowhere else:
   `assert_body_lands_on_tonic` (§4.5), the coverage check with `close_bars=closed.bars` (§4.6),
   `assert_declared_total_matches_spans` (§4.7), and `validate_cadence_invariants` — which is
   **moved out of `formal_planner.plan`** into this gate. It has to move: `plan_invariants.py:55-56`
   raises `ValueError("plan has no cadences...")` on an empty list, and a body plan legitimately has
   none for a `continuous=True` genre now that the final is the close's. D017's
   `LastCadenceIsAudible` is checked here, where the final cadence exists.
6. Render the appended material: `closed.spans` through the body's own figure engine, and `closed.spec`
   through the existing `_render_cadences`. Then episodes, the reseat and the sort, unchanged.

**Two consequences a reader must not miss.** Every renderer and checker downstream of step 4 sees a
piece whose `total_bars` includes the close — so `driver_spans`, the piece checker, the annotation
builder and `rest_fill` all need no change. And every model that has NOT adopted the close engine keeps
`plan.close_plan is None`, skips steps 2-6 entirely, and composes byte-identically. The close engine is
opt-in per model, exactly like `body_bars` (§4.2).

### 5.11 What the close engine may not do

* **It may not modify a bar the body committed.** `plan_close` receives a `BodyTail`, which carries
  no mutable handle to the body's notes, and returns only appended material. There is no code path
  from `ClosePlanned` back into the body.
* **It must not generalise `reseat_cadence_seams`.** That function is dormant on the one hard fault
  that motivated it (both leaps 9 semitones against a ceiling of 24) and could not fix it if it
  fired: `seam_octave_shift` is whole-octave and interval class is invariant under +/-12, so the only
  way it could silence D013 is by reversing a voice's direction — checker-clean, ear-worse. It stays
  as it is, operating only on the final cadence's own window.
* **It may not re-decide anything the planner already decided** — the key, the drawn rates, the
  metre. It reads them off `BodyTail.rates` and `brief`.

---

## 6. Step 4 — the draw machinery

> **Partly REFUSED 2026-09-15** (`planner_authority_rejected.md` §9).
>
> * **Live:** §6.3's streams, §6.4's `simplex_weights` / `blend_vectors`, §6.7's quote gate, and
>   §6.2's `AxisDecl` / `MovementRow` / `CorpusStampFields` / `PlannerAxes`. The quality draw, the
>   register frame and the close length read them.
> * **Deleted:** the §6.2 parse rules, with `ClassMultiplier` and `PlannerAxes`'s `context_multipliers` /
>   `autocorrelation` / `within_sd`; the parser and loader of §6.2a-§6.2b; §6.4b `blend_conditioned`;
>   §6.6 `axis_resolve`; §6.8 `axis_walk`.
> * `HULL_MAX_WORK_SHARE` (§6.7) is now asserted by `planner.register_frame_load`, the one artefact
>   that reaches the quote gate.

Once per piece, in the planner, from the piece seed. Infrastructure: it converts nothing on its own.

### 6.1 The four type-class resolvers

`axes.md` §2 declares the four type-classes and calls the type-class "the planner/executor seam".
This spec supplies values that seam has always lacked: of 50 genre files, `density`, `surface_rhythm`
and `contour` are declared in **zero**.

Two corrections to the design's own list, which this spec does not inherit:

* the design names `gait` in that list; **there is no `gait` axis.** It was proposed, measured three
  times over eleven months and EXCISED by operator ruling 2026-07-31 — section, axis row, closed set,
  measurement and all — after a third measurement returned a 0.036 aggregate separation with the
  sarabande peaking on the wrong beat. The accent tell is an authored per-dance property. Do not
  re-add it (`axes.md` §3a, and its entry condition for ever reopening it).
* `contour` is a live `distribution` axis and this spec supplies **no** column for it. Its per-piece
  value is already drawn (`figuration_variety`, `melody_skeleton_contour.plan_register_trajectory`)
  from an authored set, and mining it is not one of the five build steps. **Out of scope, with its
  pointer:** it is an unmeasured axis in `axes.md` §9's "still unmeasured" list alongside `idiom`,
  per-voice `density` and `pitch-offset`, and that list's own instruction is *measure before
  asserting*.

| class | resolved as | this spec's instances |
|---|---|---|
| **scalar** | one value, no draw | metre; the upper:lower ratio 2.27 |
| **probability** | the piece's rate from the per-movement distribution, then per-bar coins against it | the density class (which voice leads) |
| **distribution** | a weighted vector drawn once, then sampled per slot | surface-rhythm per metre |
| **curve** | a per-piece centre **and a process** — never a rate | density; the register seat |

**A curve is not a probability.** Flattening one into a per-bar coin is the i.i.d. null the corpus has
already killed: white noise predicts lag-1 -0.018 for register against a measured +0.439. For a curve
the planner draws the centre and walks the trajectory (§6.8).

### 6.2 The artefact

The artefact is **not a distribution**. It is the matrix of **per-movement parameter vectors**,
because that is the only structure that supports all three requirements at once: the hierarchical
draw (R4a — draw the piece's rate from the distribution of per-movement rates), the empirical
quantile draw (R4b), and the hull blend (R4e — a convex blend of whole vectors, which needs the
vectors).

```python
# src/axis_draw/axis_artefact.py
@dataclass(frozen=True)
class AxisDecl:
    """One mined axis: its type-class, how a piece's value is drawn, and what it is
    conditioned on."""
    name:      str     # matches a position in every MovementRow.vector
    kind:      str     # "scalar" | "probability" | "distribution" | "curve" (axes.md S2)
    draw:      str     # "blend" | "quantile" | "fixed"
    condition: str     # "" (unconditioned) | "metre"
    lo:        float   # the mined minimum, the clamp floor
    hi:        float   # the mined maximum, the clamp ceiling

@dataclass(frozen=True)
class MovementRow:
    """One movement's whole parameter vector -- the unit R5 forbids drawing from alone."""
    movement_id: int                    # tMovement.id, corpus-generation-scoped
    work:        str                    # the witness-group key (S6.7)
    metre:       tuple[int, int]        # the movement's own metre; the S6.4b filter key
    vector:      tuple[float, ...]      # one value per PlannerAxes.axes entry, same order

@dataclass(frozen=True)
class CorpusStampFields:
    """The corpus stamp as this package reads it: three fields, checked structurally.

    Deliberately NOT analysis.io.corpus_provenance.CorpusStamp -- A009 points imports one
    way and src/axis_draw/ is planner-layer, so it may not import the corpus-reading
    harness. The deep validation (and the live-corpus comparison) belong to the mine in
    tools/, which is outside src/ and may import anything.
    """
    schema:      str                  # "legacy" | "canonical"
    db_label:    str                  # the DB basename, never its path
    derivations: tuple[str, ...]      # "pass@version@ran_at"; non-empty when canonical

    def __post_init__(self) -> None:
        assert self.schema in ("legacy", "canonical")
        assert self.db_label
        assert self.schema != "canonical" or self.derivations, (
            "a canonical stamp with no derivations records nothing; the artefact cannot be "
            "dated against a corpus generation"
        )

@dataclass(frozen=True)
class ClassMultiplier:
    """One context's three multipliers on the piece's own drawn rates (S5.6)."""
    upper: float
    lower: float
    equal: float

    def __post_init__(self) -> None:
        assert min(self.upper, self.lower, self.equal) > 0.0, (
            "a multiplier of 0 would forbid a class, and a licence is not a rate (R4c)"
        )

@dataclass(frozen=True)
class PlannerAxes:
    slice_name:           str
    population:           int
    corpus:               CorpusStampFields     # this package's own 3-field record; NOT
                                                # analysis.io.corpus_provenance.CorpusStamp
                                                # (A009: axis_draw must not import analysis)
    axes:                 tuple[AxisDecl, ...]
    movements:            tuple[MovementRow, ...]
    context_multipliers:  dict[str, ClassMultiplier]        # keys == BAR_CONTEXTS exactly
    autocorrelation:      dict[str, float]                  # axis name -> lag-1 rho
    within_sd:            dict[str, float]                  # axis name -> within-movement sd

    def column(self, *, name: str) -> int:
        """The index of axis *name* in every MovementRow.vector. Asserts it exists."""
        for i, decl in enumerate(self.axes):
            if decl.name == name:
                return i
        assert False, (
            f"{self.slice_name} declares no axis {name!r}; declared: "
            f"{[d.name for d in self.axes]}"
        )
```

`context_multipliers`, `autocorrelation` and `within_sd` are plain `dict`s on a frozen dataclass —
permitted because they are constructed once inside `parse_planner_axes` and never handed out for
mutation. L022 governs the dataclass, not the container's own type; if a reviewer prefers, they may be
`MappingProxyType`, which changes no behaviour specified here.

`parse_planner_axes(*, data: object, source: str) -> PlannerAxes` is the pure parse-and-validate;
`load_planner_axes(*, path: str | Path) -> PlannerAxes` is the three-line filesystem half. Both are
keyword-only (L020), where the house exemplars `parse_recipes` / `load_recipes` are only half. This is the
house idiom (`grammar_recipes.load_recipes` / `parse_recipes`), and the split is what makes the
validation testable without a filesystem.

### 6.2a Where `parse_planner_axes` lives, and why NOT beside the dataclasses

`parse_planner_axes` lives in **`axis_artefact_parse.py`**, one layer above the two rule modules.
`axis_artefact.py` holds the five dataclasses and **imports nothing else from this package.**

This is a repair, and the defect it repairs is worth stating because the shape recurs. An earlier
revision of §12 gave `axis_artefact.py` both the dataclasses and the dispatcher. That is a cycle, and
not a subtle one: the dispatcher must import the rule modules to call them, and the rule modules must
import the dataclasses to construct them, so the module ends up above and below itself. Confirmed by
execution, not inference — `ImportError: cannot import name 'AxisDecl' from partially initialized
module`.

**The fix is not a fifth module for the types; it is recognising that the module had two jobs.** Types
are vocabulary and belong at the bottom of a package; a dispatcher is orchestration and belongs at the
top. Splitting them is forced. The only remaining question is which half keeps the plain name
`axis_artefact.py`, and that is decided by what the rest of the tree imports: `axis_hull`, `axis_quote`,
`axis_resolve`, `planner` and `close` all import `PlannerAxes` and `MovementRow`, while exactly one
module imports `parse_planner_axes`. **The types keep the name.** So the layering is

```
axis_artefact.py         dataclasses          imports nothing local -- the floor
axis_artefact_axes.py    rules 4-7, 11-13     imports axis_artefact
axis_artefact_stats.py   rules 8-10           imports axis_artefact, axis_artefact_axes
axis_artefact_parse.py   rules 1-3, dispatch  imports all three
axis_artefact_load.py    the filesystem half  imports axis_artefact_parse
```

A bottom-of-file import or a function-level import would also break the cycle and both are **refused**:
they leave the layering error in place and encode it as a convention nobody can check. A module that
imports nothing from its own package cannot participate in a cycle at all, and that is the property
being bought.

### 6.2b How compose-time code gets the artefact

> **REFUSED 2026-09-15**; the loader was deleted and no artefact exists (rejected §9).

```python
# src/axis_draw/axis_artefact_load.py
PLANNER_AXES_DIR: Path = (
    Path(__file__).resolve().parents[2] / "data" / "grammars" / "planner_axes"
)

def axes_for(*, brief: ResolvedBrief) -> PlannerAxes:
```

1. `slice_name: str = brief.schedule_type` — the existing one-line declaration in the genre YAML that
   already names a slice (`data/genres/invention_schedule.yaml:18`,
   `ResolvedBrief.schedule_type`, default `""`). No new brief field: adding one where a declaration
   already exists would create two ways to say the same thing.
2. `if not slice_name: raise ValueError(...)` (L021):

   > `<genre> asks for a mined planner axis but declares no slice. Add `schedule_type: <slice>` to
   > data/genres/<genre>.yaml naming a promoted slice in data/grammars/planner_axes/ (available:
   > <the sorted stems>), or compose a genre that does.`

3. `path = PLANNER_AXES_DIR / f"{slice_name}.yaml"`; `assert path.is_file()` with a message naming the
   mining command **and** the promotion step, the convention
   `device_schedule_cells._load_vocab` already uses.
4. `return load_planner_axes(path)` — cached one entry per path per process, as
   `device_schedule_cells._VOCAB_CACHE` is.

**Where it is called.** Once, in `formal_planner.plan`, immediately after the model is resolved and
before the close length is drawn (§4.3 step 2), and threaded on as an ordinary parameter: `plan_close`
takes it as `axes`, `plan_rhythm` takes it as `axes`. Nothing below the planner loads a file.

**A genre that adopts nothing new never calls it.** `axes_for` is invoked only on the paths §4.3, §5
and §7 introduce, so a genre outside those paths needs no `schedule_type` and is unaffected — which is
what keeps steps 2-4 adoptable per genre instead of all at once.

Validation, in `parse_planner_axes`, every failure naming `source` and the legal shape:

1. top level is a mapping carrying exactly `{meta, axes, movements, context_multipliers,
   autocorrelation, within_sd}` — **no `close_length`**: the close-length CDF is corpus-wide and lives in
   `data/grammars/close_shape.yaml` (§5.3), not in a per-slice file, and rule 1 rejects it here so a
   stale copy cannot creep back; an unknown top-level key is **rejected**, not absorbed — a
   misspelled span would otherwise make the file look mined when it is not.
2. every span is a non-empty map or list.
3. `meta.corpus` is validated **structurally, in this module**: exactly the three keys
   `{schema, db_label, derivations}`; `schema in {"legacy", "canonical"}`; `db_label` a non-empty
   string; `derivations` a non-empty list of non-empty strings. **This is new** — no existing
   mined-YAML loader validates a corpus stamp at all, so a promoted grammar stamped against a dead
   corpus generation loads silently today, and `load_planner_axes` closes that for its own file.

   It does **not** call `analysis.io.corpus_provenance.from_json`, even though that function is the
   fuller validator. A006/A009: `src/axis_draw/` is domain code inside the planner's reach, and
   `src/analysis/` is the corpus-reading harness — the dependency would point the wrong way. The full
   `from_json` validation belongs to `tools/mine_planner_axes.py`, which sits outside `src/` and may
   import the harness freely. The mine validates deeply on write; the loader validates shape on read.
4. every `AxisDecl.kind` is in `AXIS_KINDS`, every `draw` in `AXIS_DRAWS`; the error prints the legal
   set.
5. `len(row.vector) == len(axes)` for every row, with the row's `movement_id` in the message.
6. every `lo <= v <= hi` for the matching axis; a value outside its own mined bounds means the file
   was hand-edited.
7. `population == len(movements)` and `population >= HULL_MIN_POPULATION`.
8. **Every serial statistic is in range**: each `autocorrelation` value satisfies `0.0 <= rho < 1.0`
   and each `within_sd` value satisfies `sd > 0.0`, the axis name and the offending value in the
   message. **This rule was MISSING from an earlier revision of this list** — the numbering ran 1-7
   then 9, while §12 assigned "the serial/curve rules 8-10" to `axis_artefact_stats.py`. The original
   is unrecoverable, so this one is authored now rather than the list renumbered: §6.2 rule 3 is cited
   by name in this document's header, and stable rule numbers are worth more than a tidy sequence.

   It is not redundant against `walk_curve`'s own step-1 asserts (§6.8), and the reason is the half
   nobody walks. `SERIAL_KINDS` is `{probability, curve}`, so `autocorrelation` carries a rho for every
   **probability** axis too — and those rhos never reach `walk_curve`; they feed the density-class
   serial structure of §7. A rho of 1.0 on a probability axis therefore has no consumer-side guard at
   all, and a rho outside `[0, 1)` turns the AR(1) into a random walk or an oscillator. Catching it at
   load names the FILE and the axis; catching it at draw names neither.
9. `set(context_multipliers) == BAR_CONTEXTS`.
10. **The R4d span.** `Y` says how many; it says nothing about arrangement, so every axis whose value
    is realised bar by bar needs a temporal figure alongside its rate — not only the curves. Define

    using `SERIAL_KINDS` (declared once, in §6.5), require
    `set(autocorrelation) >= {a.name for a in axes if a.kind in SERIAL_KINDS}` and
    `set(within_sd) == {a.name for a in axes if a.kind == "curve"}`, and
    `set(autocorrelation) - {a.name for a in axes} <= {"lead_class"}`.

    **`>=` for `autocorrelation`, and `lead_class` PERMITTED but not required — this is load-bearing.**
    An equality that demanded `lead_class` would reject every artefact that lacks it, so the file could
    never load and §7.8's `ValueError` — the whole mechanism by which step 5 is blocked *loudly* rather
    than silently — would be unreachable. The loader's job is to reject a MALFORMED file; announcing a
    missing measurement is §7.8's job, at the point of use, with the measurement named. The third
    clause is what keeps `>=` from admitting arbitrary keys: the only non-axis key permitted is
    `lead_class`.

    `within_sd` is curve-only because it is the AR(1) walk's parameter and only a curve is walked.
    `autocorrelation` covers probabilities too, and `"lead_class"` is named explicitly rather than
    derived: the density class is realised per SLOT from three `probability` columns, so it is one
    serial quantity spanning three axes and cannot be keyed by any single column name. **This is the
    key §7.8 requires**, and requiring it here is what makes a slice either able to drive the rhythm
    plan or unable to load at all — there is no state in between.

    A `scalar` axis needs neither (it does not vary within a piece) and a `distribution` axis needs
    neither at this layer (its per-slot sampling is the within-bar slot work of §1.2 item 2).
11. `len({r.work for r in movements}) >= 2`, naming the slice and the single work. Without it §6.7's
    quote gate could never succeed and its bounded loop would exhaust — the assertion belongs here,
    where the artefact is read, not there, where the draw runs.
12. Every axis name appears exactly once, and `DENSITY_AXIS` is among them when any axis is
    `kind: curve`.
13. **Every `movement_id` appears exactly once**, naming the slice and the repeated id. Found while
    ruling rule 8, and a real gap rather than a tidiness rule: rule 7 checks `population ==
    len(movements)` and rule 5 checks each row's width, so a file carrying one movement twice passes
    both — and a duplicated row silently double-weights that movement in the hull blend (§6.4), in the
    empirical quantile draw (§6.6) and in `HULL_MAX_WORK_SHARE` (§6.7), which is exactly the
    single-point identity R5 forbids, arrived at by arithmetic instead of by declaration. A row rule,
    so it lives with 4-7 in `axis_artefact_axes.py`.

### 6.3 The RNG streams

**Each axis gets its own RNG stream**, derived as `random.Random(seed + <axis salt>)` — plain integer
addition, a fresh throwaway `Random` per draw. That is the canonical construction in the tree
(`formal_planner.py:197` then; `genre_length.py:121` and `canon_model.py:78` now). One shared stream means adding an axis later re-rolls every existing draw
and every seed composes differently.

```python
# src/axis_draw/axis_streams.py
def axis_rng(*, seed: int, salt: int) -> random.Random:
    return random.Random(seed + salt)
```

```python
# src/common/constants_planner_axes.py
# Per-axis salts (A005). Distinct primes, all >= 601 so no stream collides with the
# brief resolver's unsalted Random(seed) / Random(seed + 1) base streams or with the
# eight existing salts (2, 101, 211, 307, 313, 409, 419, 523).
SEED_AXIS_LEAD_SALT:            int = 601
SEED_AXIS_DENSITY_SALT:         int = 607
SEED_AXIS_SURFACE_RHYTHM_SALT:  int = 613
SEED_AXIS_REGISTER_SALT:        int = 617
SEED_AXIS_CLOSE_LENGTH_SALT:    int = 619
SEED_AXIS_HULL_SALT:            int = 631
```

Re-exported through the `common/constants.py` facade, which defines no values of its own. The module
also exports a tuple for the distinctness test:

```python
AXIS_SALTS: tuple[int, ...] = (
    SEED_AXIS_LEAD_SALT, SEED_AXIS_DENSITY_SALT, SEED_AXIS_SURFACE_RHYTHM_SALT,
    SEED_AXIS_REGISTER_SALT, SEED_AXIS_CLOSE_LENGTH_SALT, SEED_AXIS_HULL_SALT,
)
```

Nothing in the tree currently guarantees salt distinctness — no registry, no enum, no fixture. §14
adds one (`check_every_axis_salt_is_distinct`), and it covers the **eight** existing public salts too:
`SEED_FORM_JOURNEY_SALT` 2, `SEED_FORM_BARS_SALT` 101, `SEED_FORM_JITTER_SALT` 211,
`SEED_FORM_TIER2_SALT` 307, `SEED_FORM_EXORDIUM_SALT` 313, `SEED_FORM_LEAD_SALT` 409,
`SEED_CADENCE_VARIANT_SALT` 419, `SEED_CONTENT_VARIANT_SALT` 523. An earlier revision of this section
enumerated seven and omitted 313, which was split out of `TIER2` so the two axes cannot correlate
(`constants_form.py:160`) — no material gap, since every axis salt is `>= 601` and the fixture's range
assertion covers the whole span, but an enumeration that is wrong about the tree is a defect whatever
it fails to catch. **The fixture asserts against the tree, never against this list.** (As built at the
parts core's K10, nvoice_parts.md S10.6 item 124: `SEED_FORM_TIER2_SALT` 307 was deleted with the entry
voice-order draw it alone served, `SEED_FORM_VARIES_VOICE_ORDER`; the fixture reads the tree, so it followed.)

**AS BUILT (re-checked 2026-12-07).** The two code blocks above are the original six-salt
specification. `src/common/constants_planner_axes.py` is the authority and this section no longer
enumerates it: 601, 607 and 613 were retired with the rhythm plan, and `AXIS_SALTS` has grown to
nineteen entries — 617, 619 and 631 from this section, the chord-quality, peer, break-plan,
half-bar-clock, seam-grade and owner-period streams (641-761), the six register-frame bases
(659-709, each offset `+2 * voice`) and the part-home base 769. The fixtures in
`tests/axis_draw_test.py` (`check_every_axis_salt_is_distinct`,
`check_every_non_axis_salt_is_distinct`, `check_register_frame_salts_are_distinct_under_voice_offset`
and a must-reject case) read the tree, including the `+2 * voice` expansion, and the non-axis salt set
has grown past the eight named above (`constants_form.py`, `constants_cadence.py`).

### 6.4 The hull blend (R5, R4e)

**Stay inside the hull of real Bach, never on a point of it.** One rate carries no identity; a vector
of a dozen parameters taken from one movement is that movement's fingerprint.

Draw the piece's parameter vector as a **convex blend of `k` randomly chosen movements' vectors, with
the maximum weight bounded**. Independent marginal draws lose the coherence between parameters; a
single movement's vector is a fingerprint. The bound on the weight is what makes "inside the hull"
mean away from the vertices: uniform simplex weights over `k = 3` give an expected maximum weight of
about 0.61, which is a point on a face near a vertex.

```python
# src/axis_draw/axis_hull.py
def simplex_weights(*, rng: random.Random, k: int, max_weight: float) -> tuple[float, ...]:
```

1. `assert k >= HULL_BLEND_K` and `assert 1.0 / k <= max_weight < 1.0` — a bound below `1/k` is
   unsatisfiable and the assertion says so.
2. Loop at most `HULL_WEIGHT_MAX_ATTEMPTS` times (L011: a guard and a maximum):
   a. draw `k - 1` uniforms in `[0, 1)` from `rng`, sort them ascending, and take the consecutive
      differences of `[0.0] + sorted + [1.0]` — the exact uniform-simplex construction, `k` weights
      summing to 1 by construction;
   b. return them if `max(w) <= max_weight`.
3. On exhaustion, `assert False` with a message naming `k`, `max_weight` and the attempt count.

Rejection sampling is correct here and its cost is known: for `k = 3` and a bound of 0.5, exactly one
weight can exceed the bound and `P(w_i > 0.5) = (1 - 0.5) ** (k - 1) = 0.25`, so `P(accept) = 1 - 3 *
0.25 = 0.25`. Four attempts expected; at 64 the exhaustion probability is `0.75 ** 64`, about 1e-8.

```python
def blend_vectors(
    *,
    rng: random.Random,
    axes: PlannerAxes,
    k: int = HULL_BLEND_K,
) -> tuple[tuple[float, ...], tuple[MovementRow, ...], tuple[float, ...]]:
```

1. `rows = quote_free_sample(rng=rng, axes=axes, k=k)` (§6.7).
2. `w = simplex_weights(rng=rng, k=k, max_weight=HULL_MAX_WEIGHT)`.
3. `vector = tuple(sum(w[j] * rows[j].vector[i] for j in range(k)) if axes.axes[i].draw == "blend"
   else rows[0].vector[i] for i in range(len(axes.axes)))` — a column whose `draw` is not `"blend"` is
   **not blended**: `"fixed"` takes the value verbatim (every row carries the same constant, so row 0
   is the value), and `"quantile"` and `condition: metre` columns are drawn by their own routes and the
   blended position is never read. Without this, `draw` would be documentation rather than behaviour.
4. For each axis, `assert axes.axes[i].lo <= vector[i] <= axes.axes[i].hi` — a convex blend of
   in-bounds values is in bounds, so a failure means a corrupt artefact.
5. Return `(vector, rows, weights)`: the rows travel so the trace can state them (D003), and the
   simplex weights travel because the register frame reuses the same hull point — the same rows
   and weights over the same movements' register parameters — and reads `rows[argmax(weights)]` for
   its categorical shape draw (register_authority_specs.md §12.2 B.1; `axis_hull.py:49-69`).

**Which axes are blended, and which are not.** `AxisDecl.draw` decides, per axis:

* `"blend"` — the continuous, coupled axes: the three lead rates, the density centre, the two
  register centres, the surface-rhythm weights. R4e's coherence argument applies to exactly these.
* `"quantile"` — a discrete count whose shape a convex blend would destroy. The close length is the
  only one: blending three movements' close lengths yields a non-integer and erases both the 62%
  mass at 1 and the p10 = 1. It is drawn by inverse-CDF instead (§5.3).
* `"fixed"` — a scalar with no per-piece variation to draw: the 2.27 upper:lower ratio.

### 6.4b Two blends, because surface rhythm is conditioned on metre

> **REFUSED 2026-09-15**; `blend_conditioned` was deleted (rejected §9).

Surface rhythm is measured **per metre** and only per metre: 4/4 median 0.5833 (p10 0.3889, p90
0.7222, sd 0.1333) over 539 movements, 3/4 0.5216 over 248, 2/2 0.6188 over 70, 3/8 0.4691 over 68,
2/4 0.5948 over 59. Blending it across metres would average a 3/8 movement into a 2/2 one, which is
the one conditioning the corpus actually supports.

Metre is a **scalar** axis, fixed per piece before any draw, so the conditioning is a filter and not a
second model:

```python
def blend_conditioned(
    *,
    rng: random.Random,
    axes: PlannerAxes,
    metre: tuple[int, int],
    k: int = HULL_BLEND_K,
) -> tuple[float, ...]:
```

Its stream is `axis_rng(seed=seed, salt=SEED_AXIS_SURFACE_RHYTHM_SALT)` — the second blend's own
salt, which is why that salt exists. Otherwise identical to `blend_vectors` except that
`quote_free_sample` draws from
`tuple(r for r in axes.movements if r.metre == metre)` and the population floor is asserted against
that **filtered** subset: `assert len(subset) >= HULL_MIN_POPULATION`, with a message naming the
metre, the subset size and the floor. A piece in a metre the slice does not carry at the floor is a
`ValueError` naming the metres available — never a silent fall back to the pooled column (L021).

Only columns whose `AxisDecl.condition == "metre"` are read from `blend_conditioned`; the rest come
from `blend_vectors` over the whole slice. `SEED_AXIS_SURFACE_RHYTHM_SALT` exists precisely so the two
blends are independent streams and adding a metre-conditioned axis does not re-roll the unconditioned
ones.

**What is mined is the RATE, not the vector.** `axes.md` §2 classes surface-rhythm as a
`distribution` — a weighted vector over a value set — and what the corpus measurement gives is a
single events-per-notated-beat rate per movement. Turning that rate into a per-slot choice of note
values is downstream work and is out of scope here (§1.2 item 2, the within-bar slot elements). The
`kind` field records the axis's class; the artefact column is the rate, and the two are not the same
thing.

### 6.5 Constants

> **Amended 2026-09-15:** the constants only the refused chain read are deleted: `BAR_CONTEXTS`,
> `OPENING_BARS`, `MIN_SLOT_ATTACKS`, `DENSITY_AXIS`, `DENSITY_CLASSES`, `AXIS_KINDS`, `AXIS_DRAWS`,
> `SERIAL_KINDS`, `EQUAL_UNISON_SHARE`, `CONTINUO_SHARE`, and the salts 601 / 607 / 613 (rejected §9).

**L002 governs where each of these lives: cross-module or normative in `common/`, single-module
private to that module, single-function local to it.** Putting every constant in one shared file would
be the sprawl L002 names, so the split is explicit.

Cross-module or normative — `src/common/constants_planner_axes.py`:

```python
# src/common/constants_planner_axes.py
HULL_BLEND_K:                int = 3          # R4e "k >= 3", at its floor; read by S6.4 and S6.4b
HULL_MIN_POPULATION:         int = 16         # read by the loader AND the mine
HULL_MAX_WEIGHT:           float = 0.50       # S6.4's weight cap; public since its second reader
HULL_MAX_WORK_SHARE:       float = 0.90       # read by the loader AND the mine (S6.7)
CLOSE_LEAD_IN_BARS:          int = 3          # read by register_events and register_frame_draw
CLOSE_TAIL_BARS:             int = 4          # read by close_handover and the driver
CLOSE_LENGTH_MAX:            int = 15         # read by close_length and close_shape
OPENING_BARS:                int = 4          # read by close_context
MIN_BODY_BARS:               int = 8          # read by formal_planner; matches device_schedule's floor
DENSITY_AXIS:                str = "density_centre"
MIN_SLOT_ATTACKS:            int = 4          # read by rhythm_plan and rhythm_plan_counts
BAR_CONTEXTS: frozenset[str] = frozenset({
    "opening", "baseline", "pre_interior_cadence", "at_interior_cadence",
    "pre_close", "in_cadence", "penultimate", "final",
})
AXIS_KINDS:   frozenset[str] = frozenset({"scalar", "probability", "distribution", "curve"})
AXIS_DRAWS:   frozenset[str] = frozenset({"blend", "quantile", "fixed"})
SERIAL_KINDS: frozenset[str] = frozenset({"probability", "curve"})
DENSITY_CLASSES: frozenset[str] = frozenset({"upper", "lower", "equal"})
CLOSE_INTERVALS: frozenset[str] = frozenset({          # S5.3's dominant_upper names
    "unison_octave", "minor_third", "major_third", "dissonant_fourth", "fifth",
    "minor_sixth", "major_sixth", "minor_seventh", "major_seventh",
})
RATE_SUM_TOLERANCE:        float = 1e-9      # three floats renormalised, not measured data
EQUAL_UNISON_SHARE:        float = 0.520     # 52.0% of equal bars are in full rhythmic unison
CONTINUO_SHARE:            float = 0.25      # AUTHORED: the 3rd voice's share of a continuo slot
```

Module-private, because each has exactly one reader:

| constant | value | its module |
|---|---|---|
| `_HULL_MAX_WEIGHT` | 0.50 | *as built: public `HULL_MAX_WEIGHT` in `common/constants_planner_axes.py`, moved there when `planner.development_links` became its second reader (L002); it is in the block above* |
| `_WEIGHT_MAX_ATTEMPTS` | 64 | `axis_draw/axis_hull.py` — the L011 guard on that one loop |
| `_QUOTE_MAX_ATTEMPTS` | 64 | `axis_draw/axis_quote.py` — the L011 guard on that one loop |
| `_NULL_SHUFFLES` | 200 | *not built: `axis_draw/axis_mine.py` was never committed (the §10.1 R4d mine is unbuilt)* |
| `_KS_C` / `_SD_RATIO_LO` / `_SD_RATIO_HI` / `_SEEDS_DEFAULT` | 1.36 / 0.71 / 1.41 / 60 | `axis_draw/axis_distribution.py` — read only by the S9 comparison, which is its only caller |
| `R1_UNITS_PATH` | derived | `workflow/tools/lawcheck/r1_units.py` — public, not `_`-prefixed: §3.3's `load_unit_registry` takes it as a keyword default, so it is part of that module's surface |
| `_CLAMP_CALLS` | `{"min", "max"}` | `workflow/tools/lawcheck/r1_units.py` — read only by `classify` (§3.3) |
| `CLOSE_SHAPE_PATH` | derived | `close/close_shape.py:44` — public as built: `close_shape`'s loader takes it as a keyword default |
| `_PLANNER_AXES_DIR` | derived | *refused 2026-09-15 with the per-slice artefact; `axis_artefact_load.py` was deleted* |

The §9 statistics are module-private in `src/` rather than in `common/` for the same reason: their only
reader is one function, whose only caller is a `tools/` script. The public-name forms used elsewhere in
this document (`HULL_MAX_WEIGHT`, `DISTRIBUTION_TEST_KS_C`, `NULL_SHUFFLES`, …) name the same values;
this table is where each one lives.

`CONTINUO_SHARE` is authored and is the only number in this spec with no corpus behind it at all:
continuo is the one sanctioned 3-voice texture and the two-actuator population the ratios come from
excludes it by construction. A continuo genre that adopts the rhythm plan must ear-gate this value
before it is trusted; §17 carries it.

`HULL_MIN_POPULATION = 16` is the machinery's own expression of R5's population floor: the design
says a 15-movement census is exactly the size R5 calls unsafe, so 16 is the first size it does not.
The risk of a parameter quote scales inversely with slice size, which is why the machinery is built
on a large slice first.

**Consequence, stated so it is not discovered by surprise: the inventions slice cannot drive the
draw.** It is 15 movements, exactly the size R5 names, so `parse_planner_axes` rejects its artefact at
validation rule 7. The **preludes** slice is 96 movements at `max_actuators: 4`, of which 35 are
two-actuator and 31 pass the two-voice-bar filter — above the floor, and the slice the machinery is
built on first.

### 6.6 The drawn rates

> **REFUSED 2026-09-15**; `axis_resolve` was deleted (rejected §9).

```python
# src/axis_draw/axis_resolve.py
@dataclass(frozen=True)
class DrawnRates:
    """The piece's own three density-class rates. Sums to 1."""
    upper: float
    lower: float
    equal: float

    def __post_init__(self) -> None:
        assert abs(self.upper + self.lower + self.equal - 1.0) < RATE_SUM_TOLERANCE
        assert min(self.upper, self.lower, self.equal) >= 0.0
```

```python
def resolve_blend(
    *, seed: int, axes: PlannerAxes,
) -> tuple[tuple[float, ...], tuple[MovementRow, ...]]:
    """THE piece's blended parameter vector. One call, one vector, every axis.

    R4e's coherence argument is over the whole vector -- the three lead rates, the density
    centre, the register centres -- so every consumer must read the SAME blend or the
    coherence is prose rather than behaviour. This is that single site; `resolve_rates`
    (below) and the density centre (S7.7) both read it, and neither draws its own.
    """
    return blend_vectors(rng=axis_rng(seed=seed, salt=SEED_AXIS_HULL_SALT), axes=axes)


def resolve_rates(*, seed: int, axes: PlannerAxes) -> DrawnRates:
```

1. `vector, _rows = resolve_blend(seed=seed, axes=axes)`. **The hull blend has its own stream**
   (`SEED_AXIS_HULL_SALT`), so the per-slot class draws — which use `SEED_AXIS_LEAD_SALT`, §7.7 — are
   independent of it. Routing both through one salt would make the blend and the draws the same stream,
   which is precisely what §6.3 forbids.
2. `raw = tuple(vector[axes.column(name=n)] for n in ("lead_upper", "lead_lower", "lead_equal"))` —
   `PlannerAxes.column` asserts each axis exists, so a slice missing one fails by name.
4. `total = sum(raw)`; `assert total > 0`.
5. `return DrawnRates(upper=raw[0] / total, lower=raw[1] / total, equal=raw[2] / total)`.

The renormalisation is not cosmetic: the three mined per-movement columns each sum to 1 per row, but a
convex blend of three rows sums to 1 only up to floating-point error, and `DrawnRates.__post_init__`
holds it to `RATE_SUM_TOLERANCE`.

**The hierarchical draw is what step (2) buys.** A single pooled rate reproduces the corpus mean and
no individual piece — the failure that killed row A4's flagship — and the equal-bar class
overdisperses at a chi-squared/df of 11.35 against the ~1 a shared rate would give. The per-movement
distribution the artefact carries is: upper median 0.6094, p10 0.2909, p90 0.9145, sd 0.2448; equal
median 0.0938, **p10 0.0000**, p90 0.3167, sd 0.1850. The p10 of exactly zero is why R4b forbids a
fitted Beta — a tenth of movements never interlock, and a Beta assigns probability zero to zero.

**Realising an equal bar.** 52.0% of equal bars are in FULL rhythmic unison (pooled onset coincidence
0.7377, per-bar median 1.0000, over 1,966 equal bars). `equal` therefore resolves to unison on a coin
at 0.520 against `SEED_AXIS_LEAD_SALT`'s stream, and to interlocked-but-distinct otherwise.

### 6.7 The parameter-quote gate

*(The surface plagiarism gate — `tools/plagiarism_scan.py`, `checker/interval_ngram.py` — was retired
2026-09-15 by operator ruling: it had no caller. Its witness-group reasoning is kept below as the
history this gate's rule descends from.)*

The plagiarism gate was a **surface** check — fully overlapping windows of 8
`(interval, duration-ratio)` pairs, or 12 when every ratio is 1 — and a parameter-copied piece shares
no window with its source. Its own calibration gave the rule to extend one layer up: it failed a
window only when the match set covered **exactly ONE witness group**, because a string recurring
across independent pieces is lingua franca (`checker/interval_ngram.py:195`, calibrated 2026-07-09
and falsified on real output).

**A parameter value shared across the slice is generic; a parameter vector traceable to one movement
is a quote.** The mechanical form mirrors the surface calibration exactly:

```python
# src/axis_draw/axis_quote.py
def quote_free_sample(
    *,
    rng: random.Random,
    axes: PlannerAxes,
    k: int,
) -> tuple[MovementRow, ...]:
```

1. Loop at most `QUOTE_SAMPLE_MAX_ATTEMPTS` times:
   a. `rows = tuple(rng.sample(axes.movements, k))` — `k` **distinct** movements, without
      replacement;
   b. `groups = frozenset(r.work for r in rows)`;
   c. return `rows` if `len(groups) >= 2`.
2. On exhaustion, `assert False` naming the slice, `k`, and the work histogram.

**And the exhaustion is made unreachable at LOAD time, not argued away.** The earlier form claimed
"at least two distinct works" made it unreachable, which is arithmetically false: a slice where one
work holds 30 of 31 movements passes that test and still fails the draw most of the time. The real
condition is a bound on the largest work's share, asserted in `parse_planner_axes`:

```python
HULL_MAX_WORK_SHARE: float = 0.90
```

With the largest work at 0.90 of the population, `P(all k=3 drawn from it) <= 0.729` and
`P(64 consecutive failures) <= 0.729 ** 64`, about 1e-9 — so `assert False` is a guard on a corrupt
artefact, not a path a legal compose can take (D015: abort only on unrecoverable state). A slice that
breaches the bound is rejected at load with its work histogram in the message, which is where an
artefact problem belongs.

`MovementRow.work` is the witness-group key, and it is grouped by **work**, not by movement: two
movements of one work are one group, exactly as the retired gate's `interval_ngram._WITNESS_GROUP_PREFIXES`
collapsed BWV 1042 and its BWV 1054 transcription into one group. `parse_planner_axes` asserts at least two
distinct `work` values, so the exhaustion path is unreachable for a valid artefact and the assertion
is a guard, not a control path.

**A distance-radius test was considered and rejected**: any radius is an uncalibrated number, and the
surface gate's own history shows a threshold invented rather than falsified is worthless (its `>= 2
groups` rule only became correct after being falsified on real output). The group-count rule needs no
threshold.

### 6.8 The curve walk

> **REFUSED 2026-09-15**; `axis_walk` was deleted (rejected §9).

```python
# src/axis_draw/axis_walk.py
def walk_curve(
    *,
    rng: random.Random,
    centre: float,
    rho: float,
    sd: float,
    n: int,
    lo: float,
    hi: float,
) -> tuple[float, ...]:
```

An AR(1) walk about the drawn per-piece centre. `n` values, 0-based over the whole piece, so index 0
is bar 1 (§2.1).

1. `assert 0.0 <= rho < 1.0` and `assert sd > 0.0` and `assert n >= 1` and `assert lo <= centre <= hi`.
2. `out = [centre]`.
3. For `i` in `1 .. n - 1`: `nxt = centre + rho * (out[i - 1] - centre) + rng.gauss(0.0,
   sd * math.sqrt(1.0 - rho * rho))`; append `min(hi, max(lo, nxt))`.
4. `return tuple(out)`.

The innovation's scaling by `sqrt(1 - rho**2)` makes the walk's stationary sd equal `sd`, so the
measured within-movement sd is reproduced rather than inflated.

**Why a Gaussian innovation is not the fitted curve R4b forbids.** R4b's objection is to laying a
parametric marginal over the *per-piece rate* distribution, which the hull blend and the empirical
CDF avoid. The innovation here is the noise term of an **authored process** whose two parameters are
both corpus measurements — which is a corpus fact informing an authored design, the sanctioned side
of the standing refusal on learning structure from a corpus. Resampling real bar-to-bar sequences
instead would be fitting a generative model of structure, which is refused.

The measured parameters:

| curve | rho | within-movement sd | centre distribution |
|---|---|---|---|
| density (attacks per bar) | **+0.18** (shuffled null -0.01; positive in 73.5% of 690 movements) | **4.76** | mean 18.0, between-movement sd 8.02; within-piece CV 0.23, max/min 3.7 |
| register seat, lower voice | **+0.439** (lag-2 +0.154 ~ rho^2, and Var(delta)/Var 1.083 against the 2(1-rho) = 1.122 an AR(1) predicts) | **NOT MEASURED** (§7.9 item 3) | centre 54.0, between-piece sd 3.4 |
| register seat, upper voice | as above | **NOT MEASURED** | centre 71.5, between-piece sd 2.7 |

**Do not encode the register gap.** The two seats are independent, r = 0.081, and the gap falls out at
sd 4.165 — the two seat sds combined at their measured r of 0.081,
`sqrt(3.39**2 + 2.71**2 - 2*0.081*3.39*2.71)`. Encoding the gap as a parameter would double-count it.
(The independence-only form `sqrt(3.39**2 + 2.71**2)` gives 4.340, not 4.165; the measured figure is
the correlation-corrected one, and the source states it as an approximation, not an identity.)

> **Register walk SUPERSEDED 2026-08-27** by `register_authority_specs.md` (frame + events +
> script — `docs/Tier3_Design/register_authority.md`): a generative register walk is a
> REJECTED route (`planner_authority_rejected.md` §8). §7.9 item 3 is retired with it — the
> within-movement register sd is now mined by that spec's M1 and its existence still must
> not declare the register rows (see §10.2's comment). The two register rows in the table
> above stay NOT MEASURED-as-walk-parameters permanently; their centre/sd columns remain
> valid corpus facts the register frame draws on. The density walk is untouched and
> complete.

~~The register walk is therefore specified and **cannot run**~~ (superseded, above; kept for
the record): the mechanism was the artefact's own shape rather than a runtime guard — rule
10 requires a `within_sd` entry for every `kind: curve` axis, §10.2's example does not
declare the register rows, and declaring them with measured sds was the one switch. That
switch is now permanently off by ruling, not by missing data.

### 6.9 Temporal structure is a separate mined parameter (R4d)

`Y` says how many; it says nothing about arrangement. Switching every third bar and switching in two
long stretches are the same `Y`. Each mined axis therefore carries a run-length or autocorrelation
figure alongside its rate, and the i.i.d. null must be **tested**, not assumed. That is the
`autocorrelation` span of the artefact and validation rule 10. The register seat has its figure; the
density class does not, and that is the §7 blocker.

---

## 7. Step 5 — the rhythm plan. BLOCKED.

> **REFUSED 2026-09-15** by operator ruling (`planner_authority_rejected.md` §9). Nothing below is
> built or will be; kept as the record.

**R2: the planner owns rhythm and harmony, totally, no exceptions.** It defines the note density for
each voice at each bar. **There is no such thing as a relief bar.** The renderer realises; it does not
decide.

This section specifies the plan completely so that when the measurement of §7.9 lands, the work is
transcription. It does not ship before then, and §7.8 is the mechanism that makes that a throw rather
than a silent approximation.

### 7.1 Why the plan is per SLOT, not per bar

`BarRhythm(lead, upper, lower)`, one per bar, **cannot express a within-bar slot** — it forecloses
the very within-bar work it was meant to enable (`planner_authority_rejected.md` §2). And the slot is
already measured as musically real: **58.2% of bars carry at least two distinct chord labels** (5,760
of 9,891), and the non-chord-tone rate differs by slot (first slot 27.80%, later slot 29.73%).

The slot is therefore the existing `HarmonicSlot`, not a new subdivision. The plan is indexed
`[bar - 1] -> [slot within bar] -> [voice]`.

### 7.2 The plan structures

```python
# src/common/domain_rhythm_plan.py
@dataclass(frozen=True)
class SlotRhythmPlan:
    """One harmonic slot's realised rhythm, decided by the PLANNER (R2).

    `counts` is indexed by VOICE (definitions.md S10: 0-based, voice 0 highest).
    `lead` names which voice is busier and is drawn, not derived from `counts`, so the
    trace can state the decision that was made rather than one inferred back from it.
    """
    start:  Fraction              # absolute onset, whole-note units; == the slot's own start
    end:    Fraction              # exclusive
    counts: tuple[int, ...]       # attacks per voice in this slot
    lead:   str                   # "upper" | "lower" | "equal"
    unison: bool                  # equal slots only: full rhythmic unison (S6.6)

    def __post_init__(self) -> None:
        assert self.end > self.start
        assert self.counts and all(c >= 0 for c in self.counts)
        assert self.lead in DENSITY_CLASSES
        assert not self.unison or self.lead == "equal", (
            "unison is an equal-class realisation; a lead-class slot cannot be in unison"
        )

@dataclass(frozen=True)
class BarRhythmPlan:
    bar:   int                              # 1-based absolute piece bar
    slots: tuple[SlotRhythmPlan, ...]       # ascending, contiguous, covering the bar

@dataclass(frozen=True)
class RhythmPlan:
    """Per bar, per slot, per voice -- the whole piece, 0-based over bars (S2.1)."""
    bars:        tuple[BarRhythmPlan, ...]
    voice_count: int

    def __post_init__(self) -> None:
        assert self.bars, (
            "an empty rhythm plan; an empty schedule means the planner draw did not run"
        )
        assert all(b.bar == i + 1 for i, b in enumerate(self.bars)), (
            "RhythmPlan.bars must be the whole piece in ascending bar order from bar 1"
        )
        assert all(len(s.counts) == self.voice_count for b in self.bars for s in b.slots)

    def slot_at(self, *, bar: int, onset: Fraction) -> SlotRhythmPlan:
        """The slot plan covering *onset* in 1-based absolute *bar*. Asserts, never substitutes."""
        assert 1 <= bar <= len(self.bars), (
            f"bar {bar} outside the planned piece (1..{len(self.bars)}); a short plan is a "
            f"planner bug, not a render-time substitution"
        )
        for slot in self.bars[bar - 1].slots:
            if slot.start <= onset < slot.end:
                return slot
        assert False, (
            f"onset {onset} is not covered by bar {bar}'s slots "
            f"{[(s.start, s.end) for s in self.bars[bar - 1].slots]}; the bar's slots must "
            f"tile it with no gap"
        )
```

`RhythmPlan` validates its own whole-piece coverage in `__post_init__`. `AriosoPlan` is the only
per-bar plan type in the tree that validates itself and it does not check length; `GaitVariant` has
no `__post_init__` at all. This spec's structures do, and `slot_at` asserts rather than substituting.

`DENSITY_CLASSES` is declared once, in `common/constants_planner_axes.py` (§6.5).

### 7.3 Where it is carried

`RhythmPlan` is a new field on `FormalPlan`:

```python
    rhythm_plan: "RhythmPlan | None" = None
```

defaulted so every genre that has not adopted it composes unchanged.

**And it must actually cross the seam.** `device_schedule_vm_route.render_one_span` receives the whole
`FormalPlan` and passes only `plan.harmonic_grid` onward — lines 95 and 100 are its only two uses of
`plan`. The plan is not missing; it is being discarded at one boundary. Step 5 adds
`rhythm_plan=plan.rhythm_plan` to both those calls and threads it to the two sites that currently
decide rhythm by position:

* `figuration/figuration_spun_bar.py:69` — `bar_rhythm_cell(cell=cell, bar=keyed_bar)`;
* `figuration/figuration_spun_peer.py:167` — `_PEER_SHAPE_CYCLE[bar_index % len(...)]`.

**This is a signature change in three functions, not an in-place edit.** The musical facts are in
scope at `figuration_spun_gesture.py:99` (`slot = slot_at(...)`), five lines above the call at
`:104`; the modulus itself is two frames down, and neither
`figuration_spun_bar._bar_fig_notes` nor `spun_elaboration.bar_rhythm_cell` has a slot, a grid or a
key in its parameter list.

**The other carrier the design names is `planner.phrase_plan.Phrase`, and this spec does not extend
it.** The design says it "is built and consumed only by the tracer"; the tree is more precise than
that — `phrase_plan.py:229-231` projects `p.bars`, `p.key` and `p.close` into `PhraseSpan` for the
harmony walk, `device_schedule_model.py:311` traces all five fields, and `fortspinnung_layout.py:72`
discards them without tracing. Only `start_bar` and `close_name` are literally tracer-exclusive.
`harmonic_grammar.PhraseSpan`'s own docstring states the firewall as deliberate and cites A009: the
walker refuses to see `Phrase` so the grammar stays a pure sampler. **Out of scope, with its pointer:**
the rhythm plan needs the harmonic slot and the bar context, both of which it gets (§7.7), and it needs
no phrase identity — the phrase-position conditional that would need one is §7.9 item 1, unmeasured.
Threading `Phrase` to the renderer would breach that firewall for a conditional the corpus cannot yet
supply.

### 7.4 The per-slot class draw

```python
# src/planner/rhythm_plan.py
def draw_slot_class(
    *,
    rng: random.Random,
    rates: DrawnRates,
    licensed: frozenset[str],
) -> str:
```

1. `assert licensed <= DENSITY_CLASSES and licensed`.
2. `weights = [(c, getattr(rates, c)) for c in sorted(licensed)]` — sorted, so the draw is
   deterministic in the stream regardless of set iteration order.
3. `total = sum(w for _c, w in weights)`; `assert total > 0`.
4. Inverse-CDF over `rng.random() * total`; return the class.

### 7.5 Licensing (R4c)

**The RNG chooses among musically-licensed options; it must never choose whether an option is
musical.** An unconditioned coin is a formula with a random argument — it puts a hand-switch
mid-phrase at exactly the right rate and sounds arbitrary.

```python
def licensed_classes(*, slot: HarmonicSlot, context: str) -> frozenset[str]:
```

The licence predicate is a **named function and the single enforcement point for R4c**. As of this
spec it returns `DENSITY_CLASSES` unchanged for every input, because no measurement has established
that any class is unlicensed anywhere:

* harmonic function is REFUTED as a conditional (§5.6), so `slot.function` licenses nothing;
* position is a *rate* effect, carried by the multipliers, not a licence — the `final` bar's equal
  class runs at 2.17x, which is a weight, not a gate.

Returning the full set is stated here as an explicit, empty socket rather than left as an absent
concept, because an unstated licence is how R4c gets violated by omission. The measurement that would
populate it is §7.9 item 1.

### 7.6 Counts from the density curve

```python
# src/planner/rhythm_plan_counts.py
def slot_counts(
    *,
    density: float,
    lead: str,
    slot_share: Fraction,
    voice_count: int,
    ratio: float = TWO_VOICE_UPPER_LOWER_RATIO,
) -> tuple[int, ...]:
```

`density` is the bar's value off the walked curve (§6.8), in attacks per bar for the **two voices
together** — the mined column is a per-movement total across actuators, which the corpus feature matrix
confirms exactly (`density = density_upper + density_lower`). `slot_share` is the slot's share of its
bar, `(slot.end - slot.start) / bar_length`.

1. `assert voice_count in (2, 3)`, with a message naming the standing strictly-2-voice rule and
   continuo as its one sanctioned exception. There is no fourth branch and no fall-through.
2. The density-to-count conversion, and **R2's sanctioned L028 crossing in the tree** (the other, since 2026-10-01, is the breath clock, `theory.tempo_seconds.seconds_of`). The rounding
   rule is stated as a formula, not as the name `round`: Python's `round` is banker's rounding
   (`round(2.5)` is 2, `round(3.5)` is 4), so a spec that says "round" leaves two implementations
   disagreeing on every half. This spec means **round-half-up**:

   ```python
   def _round_half_up(value: float) -> int:
       return math.floor(value + 0.5)
   ```

   used for every count in this section. `math.floor` on a non-negative sum is exact for the magnitudes
   involved and needs no `Fraction`.

   ```python
   attacks: int = _round_half_up(density * slot_share)  # lawcheck: L028 R2 gives the planner the
   # note density and requires it to state a note COUNT; density -> notes is the single
   # conversion that authority implies, and this is its only site.
   ```

   The local is named `attacks`, not `total`: the registry's `total` role matches `total_*`, and a
   local called `total` holding a count would make every later line of this function a c1/c2
   violation. The name is load-bearing.
3. `assert attacks >= voice_count`, so no voice is planned silent by arithmetic; `walk_curve` already
   clamps `density` into `[lo, hi]` and `lo` is set above `voice_count`.
4. Split by class:
   * `lead == "upper"`: `hi_share = ratio / (ratio + 1.0)`;
   * `lead == "lower"`: `hi_share = 1.0 / (ratio + 1.0)`;
   * `lead == "equal"`: `hi_share = 0.5`.
5. `upper = _round_half_up(attacks * hi_share)`; `lower = attacks - upper`; and for
   `voice_count == 3`, `inner = _round_half_up(attacks * CONTINUO_SHARE)` taken out of `lower` first. Counts times a dimensionless
   share, so no L028 rule fires.
6. `assert min(counts) >= 1`, naming `attacks`, `lead`, `voice_count` and the computed split. **No
   `max(1, ...)` clamp**: a clamp would repair infeasible arithmetic downstream of the decision that
   made it infeasible, which is D008's "nothing downstream repairs it" and L021's degrading fallback in
   one line. If the split silences a voice the DENSITY FLOOR is wrong, and that is fixed at source.
7. The floor that makes step 6 unreachable is stated, not hoped for:

   ```python
   MIN_SLOT_ATTACKS: int = 4   # ceil(voice_count / min(hi_share, 1 - hi_share)) at the
                               # worst legal split: 2 voices at 2.27:1 gives 1/3.27 = 0.306,
                               # so 4 attacks is the fewest that leaves both voices >= 1
   ```

   `plan_rhythm` clamps the walked density so that `round(density * slot_share) >= MIN_SLOT_ATTACKS` for
   the SMALLEST `slot_share` the grid can produce, which for a two-slot bar is 1/2 and for the half-bar
   close slot of §5.9 is also 1/2. The artefact's `density_centre` floor (`lo: 4.0`) is therefore not
   sufficient on its own and `plan_rhythm` asserts the derived floor explicitly — the earlier form
   asserted `attacks >= voice_count`, which a legal two-slot bar at the density floor trips.
8. Return the counts, indexed by voice: `(upper, lower)` for two voices, `(upper, inner, lower)` for
   three — voice 0 highest, voice `voice_count - 1` lowest, per §2.2.

`TWO_VOICE_UPPER_LOWER_RATIO = 2.27` already exists in `common/constants_two_voice_texture.py:50`,
measured over 10,984 two-voice clavier bars. It is a **scalar** axis (`draw: fixed`) and is not
blended.

### 7.7 The builder

```python
def plan_rhythm(
    *,
    seed: int,
    grid: HarmonicGrid,
    total_bars: int,
    bar_length: Fraction,
    voice_count: int,
    close: ClosePlan,
    interior_cadence_bars: frozenset[int],
    axes: PlannerAxes,
) -> RhythmPlan:
```

`grid` and `bar_length` are already in the parameter list above; step 6c reads both, and `total_bars`
bounds the loop. Eight parameters, inside M001(b)'s ten.

1. `assert_rhythm_measurements_present(axes=axes)` (§7.8) — first, so the throw is before any draw.
2. `rates = resolve_rates(seed=seed, axes=axes)` (§6.6).
3. The density centre, off the SAME blend `resolve_rates` read — not a second draw:

   ```python
   vector, _rows = resolve_blend(seed=seed, axes=axes)          # S6.6
   centre: float = vector[axes.column(name=DENSITY_AXIS)]
   ```

   `resolve_blend` re-derives its stream from `(seed, SEED_AXIS_HULL_SALT)` rather than taking one, so
   calling it twice in a piece returns the identical vector — the salted-stream-re-derivation contract
   `grammar/figures/ritornello/plan_builder.py` states for itself. That is what makes R4e's coherence
   mechanical: the lead rates and the density centre are literally components of one drawn vector, not
   two draws that happen to agree.
4. The walk, with every argument named:

   ```python
   decl = axes.axes[axes.column(name=DENSITY_AXIS)]
   floor = MIN_SLOT_ATTACKS * _MAX_SLOTS_PER_BAR        # the S7.6 step 7 derived floor
   curve = walk_curve(
       rng=axis_rng(seed=seed, salt=SEED_AXIS_DENSITY_SALT),
       centre=centre,
       rho=axes.autocorrelation[DENSITY_AXIS],
       sd=axes.within_sd[DENSITY_AXIS],
       n=total_bars,
       lo=max(decl.lo, float(floor)),
       hi=decl.hi,
   )
   ```

   `_MAX_SLOTS_PER_BAR = 2` is module-private to `rhythm_plan.py`: the grid emits at most two slots per
   bar at this layer (§5.9's half-bar case is the only sub-bar split specified), so the smallest
   `slot_share` is `Fraction(1, 2)` and a density of `MIN_SLOT_ATTACKS * 2` guarantees
   `round(density * slot_share) >= MIN_SLOT_ATTACKS` in every slot. The clamp is derived, not chosen.
5. `class_rng = axis_rng(seed=seed, salt=SEED_AXIS_LEAD_SALT)` — one stream for every class draw in
   the piece, consumed in ascending `(bar, slot)` order so the sequence is stable.
6. For each `bar` in `1 .. total_bars`:
   a. `context = resolve_bar_context(bar=bar, total_bars=total_bars, close=close,
      interior_cadence_bars=interior_cadence_bars)`;
   b. `rates_here = contextual_rates(base=rates, context=context, axes=axes)`;
   c. `slots = [s for s in grid.slots if s.start < bar * bar_length and s.end > (bar - 1) *
      bar_length]`, in ascending `start` — the slots overlapping this bar;
   d. for each such `slot`: `licensed = licensed_classes(slot=slot, context=context)`,
      `lead = draw_slot_class(rng=class_rng, rates=rates_here, licensed=licensed)`,
      `share = (min(slot.end, bar * bar_length) - max(slot.start, (bar - 1) * bar_length)) /
      bar_length`, `counts = slot_counts(density=curve[bar - 1], lead=lead, slot_share=share,
      voice_count=voice_count)`, and `unison = lead == "equal" and class_rng.random() <
      EQUAL_UNISON_SHARE`. The `min`/`max` clamp is what makes a slot that straddles a barline
      contribute only its own bar's share, so the shares within a bar sum to 1.
7. `return RhythmPlan(bars=tuple(built), voice_count=voice_count)`, where `built` is the
   `BarRhythmPlan` list accumulated in step 6 in ascending bar order.

`EQUAL_UNISON_SHARE` is declared in §6.5. The `class_rng` stream is consumed in a fixed order — for
each bar in ascending order, for each of that bar's slots in ascending `start`, first the class draw
and then (only when the class is `equal`) the unison coin — so the whole plan is reproducible from the
seed and adding a bar changes nothing before it.

### 7.8 The throw that makes the block loud

```python
def assert_rhythm_measurements_present(*, axes: PlannerAxes) -> None:
```

Raises `ValueError` — not an assertion, because this is config-time infeasibility (L021) — when
`"lead_class" not in axes.autocorrelation`. It is REACHABLE precisely because §6.2 rule 10 permits the
key without requiring it:

> `the rhythm plan needs the density class's run-length structure (planner_authority.md R4d) and
> <slice> does not carry it. Y says how many; it says nothing about arrangement, and a per-bar coin
> at the right rate produces the right histogram with the wrong music. Measure lag-1 and lag-2
> autocorrelation of the per-bar busier-voice label within each movement against the i.i.d. null at
> that movement's own drawn rate (planner_authority_measurements.md S5 item 2), add it to
> data/grammars/planner_axes/<slice>.yaml as autocorrelation.lead_class, and re-run.`

The message names what failed, why, and the fix. This is the whole mechanism by which step 5 is
blocked on evidence rather than approximated.

### 7.9 What is not measured

Each item is a build gap with its measurement stated, not a parked limitation (D014).

1. **P(class | metrical position within the phrase).** §5.6 settles position relative to the close
   and refutes harmonic function; position within the phrase needs a phrase segmentation the corpus
   does not carry directly. *Blocks:* §7.5's licence socket.
2. **The run-length / autocorrelation of the density class (R4d).** *Measurement:* lag-1 and lag-2
   autocorrelation of the per-bar busier-voice label within each movement, against the i.i.d. null at
   that movement's own drawn rate. *Blocks:* all of §7 — this is the §7.8 throw.
3. **The within-movement sd of the register seat.** The between-piece centre sd is measured (3.4
   lower, 2.7 upper) but the stationary within-movement sd the AR(1) walk needs is not.
   *Measurement:* per movement, the sd of the per-bar mean pitch of each voice at `durationDoubt = 0`,
   then the population median of those sds, on the 216-movement register population.
   *Blocks:* §6.8's register walk only; the density walk is unaffected.
4. **How much each context multiplier itself varies piece to piece.** The §5.6 multipliers are pooled
   across movements; the hierarchical question one level down is unmeasured. *Blocks:* nothing today
   — it bounds how much confidence the multipliers deserve.
5. **The `"in_cadence"` band.** No multiplier was measured for a bar inside a close longer than two
   bars (the top 20% of the drawn distribution). *Measurement:* the §3 paired within-movement test,
   restricted to movements whose measured close is 3 or more bars. *Blocks:* nothing — the row is
   baseline by declaration.
6. **The carrier-swap period's distribution.** `base_recipes.yaml` states in its own comment that its
   `2` is a **15-movement census** and that the 0.65 escalation point is **authored**, because no
   detector measures a swap period. Fifteen is exactly the size R5 calls unsafe, and
   `HULL_MIN_POPULATION = 16` is this spec's refusal to draw from it.
7. **The relief set.** Which bars a figure augments has no corpus distribution at all, and a draw
   would not satisfy R2 anyway: it must be keyed to a musical event, and **the relief bar is
   abolished as a concept**.

### 7.10 What step 5 deletes, and why it cannot delete it yet

When §7 unblocks, these are the sites R2 removes. Until then L028 stops new ones appearing and none
of these may be "fixed" in place — a modulus replaced by a different modulus is the same mistake in a
new modulus, and that has been tried three times (mod 4, then a coprimality guard, then mod 3).

| site | what it is |
|---|---|
| `figuration/spun_elaboration.py:18` `_RELIEF_PERIOD: int = 3` and its single read at `:28` | the relief clock. Module-private, in no shared constants file, so the documented "two relief clocks on coprime periods" is enforced by nothing |
| `figuration/spun_elaboration.py:22` `bar_rhythm_cell` | the whole function; its inputs are `(cell, bar)` and it has no harmony in scope |
| `surface/surface_rhythm.py:37-47` `_bar_class` | the **second** relief clock, a modulus-4 repose/run cycle, independent of the first |
| `figuration/figuration_spun_peer.py:167` | the seven-bar shape schedule's modulus |
| `figuration/figuration_spun_peer.py:170` `i % 8 in shape` | the within-bar slot modulus |
| `figuration/rhythm_budget.py:53` `_TRADE_WALK_OSCILLATION` | a **third** period-3 clock on the trade band centre |
| `figuration/rhythm_budget.py:185-190` `soprano_note_count` | R2 already implemented, in the renderer, wrongly: a density interpolated over the arc position, then `round(density * beats)`. R2 is not adding a mechanism; it is moving and re-grounding one that exists |
| `planner/tempo.py:97-109` `_density_shift` | tempo derived from density — two of R1's five units in one line |
| the four thresholds on the fabricated tension curve — `tension >= 0.7` picking the suspension type, `TENSION_DENSE_THRESHOLD = 0.65` the rhythm transform, `FRAGMENTATION_TENSION_THRESHOLD = 0.6` fragmentation, ~~`STRETTO_DEV_TENSION = 0.75` stretto~~ (RETIRED 2026-09-19 by fingerprints W2: devices are placed at a journey STATION from the per-piece exhibition ledger and the entry path reads no tension at all) | the inventory's **fourth family**. L028 does not see the comparisons, and it does not need to: the curve they read is itself `f(bar / total_bars)`, which rule c3 rejects at its construction site in `arc_planner`. Kill the curve and the four thresholds have nothing to threshold — which is why they are on this list and not declared out of scope. Until step 5, they read a curve L028 has already condemned, and that is the honest state |

`figuration_spun_peer.py:99` asserts at import that `len(_PEER_SHAPE_CYCLE) == PEER_RHYTHM_CYCLE_BARS`
because `device_schedule_owner.bass_led_bars` prefers a carrier-swap role period coprime to it. Deleting the
cycle means deleting that coupling too, and `PEER_RHYTHM_CYCLE_BARS` with it — which is why this is
one step and not eight.

---

## 8. What each layer may not do, and how it is checked

### 8.1 The renderer

May not decide how many notes a voice plays, what note values it uses, where its attacks fall, which
voice is busier, which chord tone is taken, or when the chord changes. **May not hold RNG.** It still
owns everything realisation is: voice leading, spelling, playability, and the choice of pitch within
the planned constraints.

The RNG half is falsifiable and gets a checker:

> **NOT BUILT (re-checked 2026-12-07).** `check_a005.py` was never committed (the build-state
> list in the header), so A005 still has no checker. The specification below also predates the VM
> migration: `src/figuration/` no longer exists, so `figuration` leaves `_EXECUTOR_PACKAGES`, the
> must-reject fixture needs a live executor path (`src/surface/`, say), and the two verified
> `import random` sites of the census paragraph below were deleted with that package. Whoever
> builds the checker re-derives the package set from the tree and lets its first run be the census.

```python
# workflow/tools/lawcheck/check_l028.py's sibling, registered the same way
# check_a005.py
def check(*, path: str, source: str) -> list[Violation]:
```

Reports `A005` for any of the following in a file whose first path segment is `src` and whose second
is in `_EXECUTOR_PACKAGES = frozenset({"figuration", "surface", "cadence", "episode", "entry",
"realizer", "checker", "output"})`:

* an `ast.Import` or `ast.ImportFrom` of `random` or `secrets`;
* an `ast.Call` whose callee's last segment is `Random`, `random`, `gauss`, `choice`, `sample`,
  `shuffle`, `randint` or `randrange`;
* a parameter or annotation whose name ends `_rng` or whose annotation's last segment is `RngSource`
  or `Random`.

`_LAW = "A005"` — an existing law (`laws.md:15`) acquiring its first checker, not a new law id.

Opt-out `# lawcheck: A005 <reason>`, parsed identically. Its must-reject fixture is a
`random.Random(...)` call in a `src/figuration/` path; its must-pass fixtures are the same call in a
`src/planner/` path (where RNG belongs), and `src/humanisation/` (S001: the sole sanctioned
render-time RNG, past the engraving boundary).

**`check_a009.LAYER_MAP` must gain both new packages in the same commit** — `close` and `axis_draw` are
both PLANNER-layer, and until they are in the map the import-direction check simply does not see them.
*(Open, re-checked 2026-12-07: both packages are in the tree and `LAYER_MAP`
(`check_a009.py:52-63`) carries neither, so their import direction is unchecked. The entries are
owed.)*
`check_a005._EXECUTOR_PACKAGES` must NOT gain `close`: `src/close/` holds RNG on purpose (§5.3 draws the
length there) and holds no renderer at all (§5.9). The two sets are related but not the same, and
deriving one from the other would put `close` in the wrong one.

`_EXECUTOR_PACKAGES` deliberately omits `composition_model`, which straddles the seam today — every
model's `build_spans` draws. It also omits `device_schedule` (its `walk.py` is a planner-side sampler),
`theory` and `analysis` (null models and bootstraps, not generation). Narrowing
`composition_model` is its own step and is not this spec's.

**What this checker finds on the tree as it stands, by clause.** Clause 1 (an `import random`) matches
exactly two files: `src/figuration/fortspinnung/textures.py` and
`src/figuration/fortspinnung/full_prelude.py`. Nothing under `src/surface/`, `src/cadence/`,
`src/episode/`, `src/entry/`, `src/realizer/`, `src/checker/` or `src/output/` imports it. Clauses 2 and
3 (a bare `Random(...)`/`choice(...)` call, or a `*_rng` parameter threaded in from the planner) will
surface further sites, and this spec does not enumerate them: the checker's own first run is the
enumeration, and guessing at it in prose is how a count becomes wrong. All of them are baselined by
`--new-only`, so none blocks a commit; §17 carries the two verified ones.

### 8.2 The planner

May not compute a musical quantity from a proportion of the total, from a modulus on the bar index, or
by interpolating over `bar_index / total_bars`. **Its own existing arithmetic is the largest violation
in the tree, not the renderer's.** Checked by L028 (§3), which is package-blind on purpose.

### 8.3 The close engine

May not modify a bar the body committed and may not re-decide anything the planner already decided.
Enforced by construction (§5.11) rather than by a checker: `plan_close` cannot reach the body's notes,
because `BodyTail` is frozen and carries copies.

---

## 9. The enforcement test — a distribution test, not a mean test

> **Amended 2026-09-15:** `tools/distribution_check.py` was never built, and its first consumer
> (step 5) is refused. `axis_draw/axis_distribution.py`, the pure half, stays as D018's
> distribution-test arithmetic.

Compose N seeds, measure each piece's own rate, and compare the **distribution** against the corpus —
spread as well as centre. A scalar model passes a mean test and fails this one, which is exactly why
it is the check to write first.

**It splits along the pure/IO seam, and the two halves land at different steps.**
`ks_two_sample_exceeds` is arithmetic over two lists: it is built with step 4 and carries its own E007
reject fixture, a scalar-model sample it must flag. `tools/distribution_check.py` composes, and until
some step converts an axis there is nothing downstream of the draw to measure — it lands with step 5
(§15).

**Run on today's tree it is a BASELINE, and its expected result is a FAIL.** That is worth saying
because it inverts the usual reading of a red test: the current engine is effectively the scalar model
this section is built to detect, so a *pass* before any conversion would be the surprise — it would
say the corpus and the unconverted engine already agree in spread, and the whole draw machinery is
unmotivated. Whoever first runs it should record the number as the "before", not treat it as a gate.

```python
# tools/distribution_check.py
def main(argv: list[str]) -> int:
```

CLI entry taking argv without the program name (A010: the callable lives in `src/`, the argv parsing
in `tools/`). Arguments: `--genre`, `--slice`, `--axis` (repeatable), `--seeds N`.

Procedure:

1. Compose `N` pieces at seeds `1000 .. 1000 + N - 1`, where `N` is `--seeds`, defaulting to
   `DISTRIBUTION_TEST_SEEDS`. The constant is the default only; at run time there is one source of
   truth and it is the argument.
2. For each piece, measure its own realised rate for the axis from the emitted `.note` — not from the
   plan, since the point is to test what came out. The measurement must be the **same definition the
   corpus measurement used**, or the two samples are not comparable:
   * read the `.note` through `checker.note_stream_reader.read_voices`, which returns
     `dict[voice, tuple[NoteRow, ...]]` sorted by `(onset, -midi)`;
   * decide the UPPER voice by **mean pitch**, never by track order — `tActuator.ordinal` is
     anti-correlated with register (the highest ordinal is the lowest voice in 94.6% of two-actuator
     movements), and the same trap applies to a `.note` track column;
   * for each bar, count each voice's attacks; label the bar `upper`, `lower` or `equal` by which
     count is larger, `equal` on a tie;
   * `lead_upper` for the piece is the share of bars labelled `upper`. `density_centre` is the mean
     of the per-bar total attack counts.
3. Two-sample **Kolmogorov-Smirnov**, in its critical-value form so that no new dependency is needed
   (`pyproject.toml` pins numpy only; there is no scipy, and this spec's header claims no new
   dependency):

   ```python
   def ks_two_sample_exceeds(
       *, a: tuple[float, ...], b: tuple[float, ...], c_alpha: float,
   ) -> bool:
       xs = sorted(set(a) | set(b))
       n, m = len(a), len(b)
       assert n > 0 and m > 0
       d = max(
           abs(sum(1 for v in a if v <= x) / n - sum(1 for v in b if v <= x) / m)
           for x in xs
       )
       return d > c_alpha * ((n + m) / (n * m)) ** 0.5
   ```

   The axis REJECTS when this returns True. `c_alpha` is `DISTRIBUTION_TEST_KS_C = 1.36`, the standard
   asymptotic coefficient at alpha 0.05. The asymptotic form is deliberate: at n = 60 against m = 239 it
   is accurate enough for a go/no-go gate, and transcribing the exact Kolmogorov series would add a
   page of numerics to a test whose subject is already a proxy.
4. Accept the spread when `DISTRIBUTION_TEST_SD_RATIO_LO <= sd(drawn) / sd(corpus) <=
   DISTRIBUTION_TEST_SD_RATIO_HI`, with `sd` the sample standard deviation (`n - 1` denominator).
5. Return 0 on both accepts, 1 otherwise, printing D, the critical distance and the sd ratio.

```python
DISTRIBUTION_TEST_SEEDS:        int = 60      # the DEFAULT for --seeds, not a second source
                                              # of truth; matches the existing five-genre sweep
DISTRIBUTION_TEST_KS_C:       float = 1.36    # the asymptotic KS coefficient at alpha = 0.05
DISTRIBUTION_TEST_SD_RATIO_LO: float = 0.71   # 1/sqrt(2), rounded inward
DISTRIBUTION_TEST_SD_RATIO_HI: float = 1.41   # sqrt(2), rounded inward
```

KS is the right test because it is sensitive to shape, not only to location — a mean test is what the
scalar model would pass.

**Its reject fixture (E007).** `check_distribution_check_rejects_a_scalar_model` feeds the test a
synthetic sample of N identical values equal to the corpus mean and asserts a non-zero exit: the sd
ratio is 0.0, far below the floor, and the KS statistic is 1 minus the corpus CDF's mass at that
point. A checker that has never rejected a fixture proves nothing.

**E008 applies.** This compares a run against the CORPUS, never against a previous run's output. It is
not a golden file and must never become one.

---

## 10. Data files

> **§10.1-§10.3 REFUSED 2026-09-15**: no `planner_axes` mine or promoted file will be written
> (rejected §9).

### 10.1 The mine

```python
# tools/mine_planner_axes.py
def main(argv: list[str]) -> int:
```

CLI entry taking argv without the program name (A010). Arguments: `--slice <name>` (required),
`--db corpus/canonical.db` (default), `--out-dir <dir>` (default `analysis.io.paths.mined_dir(slice)`,
so a scratch directory can be given and the before/after diff read — the sanctioned way to regenerate,
per `extract_type_grammars`). Exit 0 on success; it throws rather than degrading (L021).

It writes `data/mined/<slice>/planner_axes.yaml`. The slice directory is produced whole or not at all
by one fail-fast run and is addressed only through `analysis.io.paths.mined_dir(slice_name)`.

**Per-movement columns.** One row per movement of the slice, in ascending `movement_id`, each carrying
that movement's own value for every declared axis — never a pooled figure, because a pooled mean is a
value no individual piece takes and reproducing it is the known failure (row A4's flagship). The
measurement of each column is the same measurement the figures in
`planner_authority_measurements.md` came from; the traps that silently corrupt it, all of which the
mine must honour:

* **the UPPER voice is decided by mean pitch**, never by `tActuator.ordinal` — the highest ordinal is
  the lowest voice in 94.6% of two-actuator movements;
* `vMovement.key` is a key **signature**, not a key — use `tCadence.key`, which spells `"F minor"` /
  `"F# major"`, not the project's internal `Fm` convention, so testing for a trailing `m` labels every
  movement major;
* a `tMovementMetre` row at or before `origin_tick` overrides the header, and where there is no header
  the FIRST declared row is the metre (37 of the 45 header-less movements declare theirs after
  `origin_tick`) — this is what fills `MovementRow.metre`;
* a numerator-1 signature is an **anacrusis marker**, never a metre;
* genre resolves as `COALESCE(NULLIF(genre,''), work_genre)`;
* dedup on (catalog, base number, **ordinal**, title) — keying on the work alone collapses a suite to
  one movement and deletes three dance movements in four;
* read `durationDoubt = 0` wherever a length matters, or read `vNoteStrict`: `Duration` is the
  inter-onset interval and is NULL for 14.4% of notes on average, absent exactly where the IOI is
  undetermined, i.e. on held notes in polyphony;
* `MovementRow.work` is the dedup key's work identity, and it is what §6.7's quote gate groups on.

**R4d's i.i.d. null must be TESTED, not assumed** — the design says so explicitly, and this is the
only place a test can live. For each serial axis (`SERIAL_KINDS`, §6.2 rule 10) plus `lead_class`:

1. within each movement, compute the lag-1 autocorrelation of the per-bar series;
2. build the null by shuffling that movement's own bars and recomputing, `NULL_SHUFFLES` times;
3. the artefact's `autocorrelation` entry is the **population median of the observed lag-1 values**;
4. `mine_planner_axes` **refuses to write** the entry, naming the axis, unless the observed median
   lies outside the central 95% of the pooled shuffled null — i.e. unless the corpus has actually
   established that the axis is serially structured at all. An axis that fails is omitted, and its
   absence is what makes §6.2 rule 10 throw rather than a zero being written that reads like a
   measurement.

`NULL_SHUFFLES = 200`, authored (§16.2). For the density curve the answer is already known: measured
lag-1 **+0.18** against a shuffled null of **-0.01**, positive in 73.5% of 690 movements — the test
passes and the figure is real. For `lead_class` the answer is unknown, and that is §7.9 item 2.

**`mine_planner_axes.py` emits no close-length figure at all.** The close is corpus-wide and is mined
by `tools/research/mine_close_shape.py` into `data/grammars/close_shape.yaml` (§5.3). Stating it here removes the
second reading of where that span comes from.

**Ids are corpus-generation-scoped.** `tMovement` ids are assigned by the build, not catalogue
numbers, so a stale artefact read against a later corpus resolves silently to different music. That is
why the file carries the corpus stamp, why the mine validates it deeply with
`analysis.io.corpus_provenance.from_json` (§6.2 rule 3), and why artefacts are **regenerated, never
repointed**.

**Tests** (`tests/mine_planner_axes_test.py`): `check_the_mine_refuses_an_axis_whose_null_is_not_beaten`
feeds a synthetic population of i.i.d. per-bar series and asserts the axis is omitted from
`autocorrelation` and named in the message;
`check_the_mine_writes_an_axis_whose_null_is_beaten` feeds an AR(1) population at rho 0.4 and asserts
the entry is present and within 0.06 of 0.4; `check_the_upper_voice_is_decided_by_mean_pitch` feeds a
two-actuator movement whose ordinal order is inverted and asserts the columns are not swapped.

### 10.2 The promoted file

```yaml
# data/grammars/planner_axes/<slice>.yaml
# Mined planner axes. Regenerable: python tools/mine_planner_axes.py --slice <slice>
# Promotion from data/mined/<slice>/planner_axes.yaml is a separate, deliberate act.
# One grammar per slice, named after it and corpus-stamped: the SLICE is the category,
# and there is no classifier assigning types within one.
meta:
  slice:      preludes
  population: 31
  corpus:
    schema:      canonical
    db_label:    canonical.db
    derivations: [decorate@2.0.0@2026-08-03T17:58:17, load@2.0.0@2026-08-03T17:58:17, pin@2.0.0@2026-08-03T17:58:17, quantise@2.0.0@2026-08-03T17:58:17, select@2.0.0@2026-08-03T17:58:17]

axes:
  - {name: lead_upper,        kind: probability,  draw: blend,    condition: "",      lo: 0.0000, hi: 1.0000}
  - {name: lead_lower,        kind: probability,  draw: blend,    condition: "",      lo: 0.0000, hi: 1.0000}
  - {name: lead_equal,        kind: probability,  draw: blend,    condition: "",      lo: 0.0000, hi: 1.0000}
  - {name: density_centre,    kind: curve,        draw: blend,    condition: "",      lo: 4.0,    hi: 48.0}
  - {name: surface_rhythm,    kind: distribution, draw: blend,    condition: metre,   lo: 0.0000, hi: 4.0000}
  # register_lower / register_upper stay undeclared PERMANENTLY (2026-08-27): the
  # register walk is SUPERSEDED by register_authority_specs.md (frame + events +
  # script); the within-movement sd now exists (that spec's M1) and still MUST NOT
  # declare these rows -- a generative register walk is a rejected route,
  # planner_authority_rejected.md S8. Rule 10's within_sd requirement remains the
  # load-time guard for any curve axis someone declares by mistake.
  - {name: upper_lower_ratio, kind: scalar,       draw: fixed,    condition: "",      lo: 2.27,   hi: 2.27}

movements:
  # ILLUSTRATIVE SHAPE ONLY. The values below are pooled medians assembled from six
  # different populations -- they are NOT any movement's vector, and a real row is one
  # movement's own six numbers, one per declared axis. Showing medians here would be the
  # pooled-mean mistake R5 exists to name, so the row is marked rather than dressed up.
  - {movement_id: 1, work: "BWVxxx", metre: [4, 4], vector: [0.60, 0.30, 0.10, 17.7, 0.58, 2.27]}
  # ... one row per movement of the slice, in ascending movement_id

# NOTE there is no `close_length` span here. The close-length CDF is corpus-wide and lives
# in data/grammars/close_shape.yaml (S5.3): its statistics are asserted against a
# population of 433, and with 31 movements every achievable mass is a multiple of 1/31, so
# a per-slice file could never satisfy them. Rule 1's exact key set rejects the span so a
# stale copy cannot creep back.

context_multipliers:          # the S5.6 table verbatim
  opening:              {upper: 1.00, lower: 1.00, equal: 0.83}
  baseline:             {upper: 1.00, lower: 1.00, equal: 1.00}
  pre_interior_cadence: {upper: 1.00, lower: 0.84, equal: 1.00}
  at_interior_cadence:  {upper: 1.00, lower: 0.62, equal: 1.00}
  pre_close:            {upper: 1.06, lower: 0.76, equal: 1.00}
  in_cadence:           {upper: 1.00, lower: 1.00, equal: 1.00}
  penultimate:          {upper: 1.20, lower: 0.57, equal: 1.00}
  final:                {upper: 0.81, lower: 0.83, equal: 2.17}

autocorrelation:              # R4d: one figure per SERIAL axis (probability or curve),
                              # i.i.d. null TESTED by the mine (S10.1). `lead_class` is
                              # PERMITTED and absent here -- which is what makes S7.8's
                              # throw fire with the measurement named, rather than this
                              # file failing to load.
  lead_upper:     0.00        # placeholder shape: the mine writes a measured value or
  lead_lower:     0.00        # omits the axis entirely; it never writes a zero it did
  lead_equal:     0.00        # not measure (S10.1 step 4)
  density_centre: 0.18        # measured: +0.18 against a shuffled null of -0.01,
                              # positive in 73.5% of 690 movements

within_sd:                    # the AR(1) walk's stationary sd -- CURVE axes only
  density_centre: 4.76
```

The emitter is hand-rolled flow YAML built line by line, never `yaml.dump` — exact, deterministic, no
dependency — with distributions sorted descending by value then name so a re-mine diffs cleanly. Every
number carries its evidence in a comment, or says it is AUTHORED and not mined.

### 10.3 The two-directory rule

A per-slice mine writes `data/mined/<slice>/`. Composition reads `data/grammars/planner_axes/`.
Promotion between them is a deliberate manual act, and a mining run must never write into the
compose-time directory — `tests/analysis/mining_phases_test.py:167` already tests exactly that, and it
needs no edit: `_COMPOSED_GRAMMARS` is `data/grammars` and `_tree_digest` walks it with `rglob`, so a
new subdirectory is covered the moment it exists.

**A CORPUS-WIDE mine stages too, into `data/mined/_corpus/`.** `tools/research/mine_genre_length.py` (§4.3b)
and `tools/research/mine_close_shape.py` (§5.3) have no slice to key on, and the rule above named only
`<slice>` — read absolutely it forbade them, read loosely it exempted them, and the loose reading is
the dangerous one. **The staging step's value has nothing to do with slices.** It exists so a human
decides when a re-mine becomes what composes, and that decision matters MORE for a corpus-wide file,
not less: re-mining one slice's axes moves the genres built on it, while re-mining `genre_length.yaml`
moves the length of every piece the engine produces. The compose-time homes stay exactly where §4.3b
and §5.3 put them — `data/grammars/genre_length.yaml`, `data/grammars/close_shape.yaml` — and
promotion into them is the same manual copy.

The leading underscore keeps `_corpus` out of the slice namespace, so a slice can never be named into
a collision with it and `data/mined/*/` globs that expect slices can exclude it by prefix.

---

## 11. `grammar.md` additions

Doc drift is a defect. `docs/Tier1_Normative/grammar.md` is stamped *Last updated: 2026-03-18* and its
`## YAML File Grammars` section carries seven entries, none of them for a mined file — the three
existing `data/grammars/device_schedule/*.yaml` files -- five of them: `base_recipes`,
`figure_recipes`, `inventions`, `preludes`, `preludes_cells` -- are already missing from it. This spec
adds the
**first** mined-YAML entry; there is no in-document precedent, only the seven authored-file entries to
copy the form from. The pre-existing omission is noted in §17 as a separate defect, not silently
inherited.

Added under `## YAML File Grammars`, in the house form (an `### <glob path>` heading, then a fenced
BNF block of `field: TYPE` productions with terminals from `definitions.md`):

> **State of the obligation (re-checked 2026-12-07).** Of the entries below, only
> `data/lawcheck/r1_units.yaml` has reached `grammar.md` (`### data/lawcheck/r1_units.yaml`). The
> `close_shape.yaml` and `genre_length.yaml` grammars describe two live files and are still owed to
> `grammar.md`; the `planner_axes` entry was refused with its artefact, and the constraints on
> `planner_axes`, `context_multipliers` and `FormalPlan.rhythm_plan` went with it.

```
### data/grammars/planner_axes/*.yaml

> **REFUSED 2026-09-15** (rejected §9).

planner_axes    ::= meta: axes_meta
                    axes: [axis_decl+]
                    movements: [movement_row+]
                    context_multipliers: { BAR_CONTEXT: class_multiplier }+
                    autocorrelation: { STRING: FLOAT }+
                    within_sd: { STRING: FLOAT }+

axes_meta       ::= slice: STRING
                    population: POS_INT
                    corpus: corpus_stamp

corpus_stamp    ::= schema: "legacy" | "canonical"
                    db_label: STRING
                    derivations: [STRING+]

axis_decl       ::= name: STRING
                    kind: AXIS_KIND
                    draw: AXIS_DRAW
                    condition: AXIS_CONDITION
                    lo: FLOAT
                    hi: FLOAT

movement_row    ::= movement_id: POS_INT
                    work: STRING
                    metre: [POS_INT, POS_INT]
                    vector: [FLOAT+]

class_multiplier ::= upper: FLOAT
                     lower: FLOAT
                     equal: FLOAT

AXIS_KIND       ::= "scalar" | "probability" | "distribution" | "curve"
AXIS_DRAW       ::= "blend" | "quantile" | "fixed"
AXIS_CONDITION  ::= "" | "metre"
BAR_CONTEXT     ::= "opening" | "baseline" | "pre_interior_cadence"
                  | "at_interior_cadence" | "pre_close" | "in_cadence"
                  | "penultimate" | "final"
```

```
### data/grammars/close_shape.yaml

```
close_shape     ::= population: POS_INT
                    corpus: corpus_stamp
                    length_cdf: [[POS_INT, FLOAT]+]
                    dominant_upper: [[CLOSE_INTERVAL, FLOAT]+]

CLOSE_INTERVAL  ::= "unison_octave" | "minor_third" | "major_third"
                  | "dissonant_fourth" | "fifth" | "minor_sixth"
                  | "major_sixth" | "minor_seventh" | "major_seventh"
```

Structural constraints for this file, which moved off `planner_axes` with the span:

- `length_cdf` must be ascending in both elements and its last cumulative must be `1`
- `dominant_upper`'s masses must sum to `1` within `RATE_SUM_TOLERANCE`, and every name must be a
  `CLOSE_INTERVAL`
- `population` must be `433`, and the §5.3 statistics are asserted against it — never against a
  slice's `meta.population`

### data/grammars/genre_length.yaml

```
genre_length    ::= corpus: corpus_stamp
                    counts: { STRING: POS_INT }+
                    lengths: { STRING: [[POS_INT, FLOAT]+] }+
```

Structural constraints:

- `set(lengths)` must be a subset of `set(counts)` — a genre may be counted and found too thin to carry
  a distribution, but never the reverse
- every `counts[g]` for `g` in `lengths` must be at least `HULL_MIN_POPULATION`
- every `lengths[g]` must be ascending in both elements, and its last cumulative must be `1`
- every bar count must be at least `MIN_BODY_BARS`

### data/lawcheck/r1_units.yaml

r1_units        ::= schema_version: POS_INT
                    dimensionless: [GLOB+]
                    notes: [GLOB+]
                    time: [GLOB+]
                    metre: [GLOB+]
                    tempo: [GLOB+]
                    density: [GLOB+]
                    index: [GLOB+]
                    total: [GLOB+]

GLOB            ::= STRING          # fnmatch pattern over a lowercased identifier segment
```

Added under `## Structural Constraints`:

- `len(movement_row.vector)` must equal `len(planner_axes.axes)` for every row
- `planner_axes.meta.population` must equal `len(planner_axes.movements)`
- `close_shape.length_cdf` must be ascending in both elements, and its last cumulative must be `1`
  (`data/grammars/close_shape.yaml`, not the per-slice file)
- `set(context_multipliers)` must equal the full `BAR_CONTEXT` set
- `set(autocorrelation)` must equal the set of `axis_decl.name` where `kind` is `"probability"` or
  `"curve"`, together with the literal key `"lead_class"` — the density class is realised per slot from
  three `probability` columns and so is one serial quantity spanning three axes (§6.2 rule 10)
- `set(within_sd)` must equal the set of `axis_decl.name` where `kind` is `"curve"` — it parameterises
  the AR(1) walk, and only a curve is walked

Added under `## Referential Constraints`:

- `planner_axes.meta.slice` must match a directory in `data/mined/`
- every `axis_decl.name` must appear exactly once
- `FormalPlan.rhythm_plan`, when not null, must have `len(bars) == FormalPlan.total_bars`

The domain-type section gains `RhythmPlan`, `BarRhythmPlan`, `SlotRhythmPlan`, `BodyTail`, `ClosePlan`
and `ClosePlanned` in the same BNF style as the existing entries.

---

## 12. Module manifest

> **Amended 2026-09-15:** the refused chain's modules are deleted or will never be built; see the §6
> and §7 banners.

```
src/close/
    __init__.py            # empty (L018)
    close_engine.py        # plan_close (S5.9), the orchestrator
    close_length.py        # ClosePlan, inverse_cdf, plan_close_length (S5.3)
    close_handover.py      # build_body_tail (S5.4)
    close_context.py       # resolve_bar_context (S5.5)
    close_shape.py         # CloseShape, parse_close_shape, load_close_shape (S5.3)
    close_harmony.py       # the appended slots: lead-in at home, then the departure (S5.9 step 2)
    close_spans.py         # the lead-in FigurationSpecs (S5.9 step 3)
                           # A009: planner-side only. NO module here imports a renderer;
                           # the appended bars are realised by the body's own figure engine
                           # and by driver_pipeline._render_cadences.

src/axis_draw/
    __init__.py            # empty (L018)
    axis_artefact.py       # AxisDecl, MovementRow, ClassMultiplier, CorpusStampFields,
                           #   PlannerAxes -- THE DATACLASSES ONLY. Imports nothing from
                           #   this package: it is the bottom of the stack, which is what
                           #   makes the cycle below impossible by construction (S6.2a)
    axis_artefact_axes.py  # the axis/row parsers: rules 4-7, 11, 12, 13
    axis_artefact_stats.py # the serial/curve rules 8-10
                           #   -- split out because parse_planner_axes with all thirteen
                           #   rules inline exceeds the 30-statement function cap (M008)
    axis_artefact_parse.py # parse_planner_axes -- the top-level shape, rules 1-3 and the
                           #   span dispatch. ABOVE the two rule modules, never beside
                           #   the dataclasses (S6.2a)
    axis_artefact_load.py  # load_planner_axes, axes_for -- the filesystem half only
    axis_streams.py        # axis_rng (S6.3)
    axis_hull.py           # simplex_weights, blend_vectors, blend_conditioned (S6.4, S6.4b)
    axis_quote.py          # quote_free_sample (S6.7)
    axis_resolve.py        # DrawnRates, resolve_blend, resolve_rates (S6.1, S6.6)
    axis_walk.py           # walk_curve (S6.8)
    axis_mine.py           # the per-slice mine's callable half (S10.1)
    axis_distribution.py   # ks_two_sample_exceeds and the S9 comparison

src/planner/
    body_length.py         # assert_body_lands_on_tonic (S4.5)
    genre_length.py        # GenreLengths, parse/load, draw_debt_body_bars (S4.3b)
    rhythm_plan.py         # plan_rhythm, draw_slot_class, licensed_classes,
                           #   assert_rhythm_measurements_present (S7.4-S7.8)
    rhythm_plan_context.py # contextual_rates (S5.7)
    rhythm_plan_counts.py  # slot_counts (S7.6)

src/common/
    domain_rhythm_plan.py  # RhythmPlan, BarRhythmPlan, SlotRhythmPlan, BodyTail
                           #   -- re-exported from common.domain. ClosePlan lives in
                           #   close/close_length.py and ClosePlanned in close/close_engine.py,
                           #   beside the functions that construct them.
    constants_planner_axes.py  # the axis salts (S6.3 AS BUILT), AXIS_SALTS, and the CROSS-MODULE half
                           #   of S6.5's table only. NOT the S9 statistics and NOT the
                           #   other module-private entries: L002 puts a constant with one
                           #   reader beside its reader, and S6.5's second table says where
                           #   each of those lives. S6.5 is the specific statement and wins

workflow/tools/lawcheck/
    r1_units.py            # UnitRegistry, lookup, is_dimensionless, load_unit_registry,
                           #   classify, _callee_name, _CLAMP_CALLS (S3.2, S3.3).  72 stmts
    r1_positions.py        # _MOD_OPS, _SCALE_OPS, _COMBINE_OPS, ModPositions, _binop_ids,
                           #   _test_roots, mod_positions (S3.4, S3.5).  30 stmts
    r1_rules.py            # _RATIO_CALLS, the nine rule predicates, _RULES,
                           #   first_matching_rule (S3.4).  68 stmts
                           #   Three r1_* modules, not one: M008 -- see S3.3a for the
                           #   measured counts and why an ESTIMATE is not admissible here
    check_l028.py          # the walk, the opt-out and the message only (S3.5).  38 stmts
    check_a005.py          # S8.1
    # edits: lawcheck_run.py (two import lines + two _CHECKERS entries),
    #        lawcheck_test.py (the two fixture blocks)

tools/
    mine_planner_axes.py   # the per-slice mining CLI (S10.1)
    mine_close_shape.py    # the corpus-wide close CLI (S5.3)
    mine_genre_length.py   # the corpus-wide per-genre bar-count CLI (S4.3b)
    distribution_check.py  # the S9 driver -- deliberately NOT *_test.py: pytest.ini
                           # collects every `*_test.py` under the rootdir and would
                           # import a CLI as a test module
                           # A010: each is argv parsing over a callable in src/ --
                           # axis_draw/axis_mine.py, close/close_mine.py and
                           # axis_draw/axis_distribution.py respectively, listed above.

data/
    grammars/close_shape.yaml    # corpus-wide, NOT per slice (S5.3)
    grammars/genre_length.yaml   # corpus-wide, per genre (S4.3b)

data/
    lawcheck/r1_units.yaml
    grammars/planner_axes/<slice>.yaml

tests/
    body_length_test.py        # S14.1
    genre_length_test.py       # S14.1b
    close_engine_test.py       # S14.2
    axis_draw_test.py          # S14.3
    rhythm_plan_test.py        # S14.4 -- skips at module level until S7.9 item 2
    rhythm_refusal_test.py     # S14.4 -- the refusal itself, always green
    mine_planner_axes_test.py  # S10.1's three fixtures
    distribution_check_test.py # S9's must-reject fixture
```

**AS BUILT (re-checked 2026-12-07) — where the tree differs from the block above.**

* `src/close/` holds `close_append.py` (`append_final_cadence`, `piece_total_bars`, `close_bars`,
  `pad_arc_to` — the as-built close, §5.10), `close_length.py`, `close_shape.py` and
  `close_statistics.py` (the load-time statistics gate, split from `close_shape.py`). `close_engine`,
  `close_handover`, `close_harmony` and `close_spans` were never committed; `close_context` was
  refused.
* `src/axis_draw/` holds `axis_artefact.py`, `axis_distribution.py`, `axis_hull.py` (no
  `blend_conditioned`), `axis_quote.py` and `axis_streams.py`. The artefact parse/load modules,
  `axis_resolve` and `axis_walk` were refused; `axis_mine.py` was never built.
* `src/planner/` holds `body_length.py` (dormant, §4.5) and `genre_length.py`; the `rhythm_plan*`
  modules and `common/domain_rhythm_plan.py` were refused or never committed.
* `workflow/tools/lawcheck/` holds the three `r1_*` modules and `check_l028.py` (re-measured
  counts in §3.3a); `check_a005.py` was never built (§8.1).
* The two corpus mines live at `tools/research/mine_close_shape.py` and
  `tools/research/mine_genre_length.py` and are self-contained research scripts: there is no
  `close/close_mine.py` or `axis_draw/axis_mine.py` callable behind them. `tools/mine_planner_axes.py`
  and `tools/distribution_check.py` were never built.

**Modules changed, not added:**

| file | section | what changes |
|---|---|---|
| `src/planner/formal_planner.py` | §4.2, §4.3, §5.1b | the length branch, `_LENGTH_DEBT_MODELS`, the cadence merge, `_genre_length_bounds` |
| `src/composition_model/base.py` | §4.2 | `body_bars` added abstract, `resolve_total_bars` deleted |
| `src/composition_model/canon_model.py` | §4.2 | `resolve_total_bars` override deleted (`:98`) |
| `src/composition_model/device_schedule_model.py` | §4.2 | override at `:133` becomes `body_bars` |
| `src/composition_model/figuration.py` | §4.2, §5.1b | override at `:288` deleted; the cadence-bar carve-out at `:159` |
| `src/composition_model/fortspinnung_model.py` | §4.2 | override at `:89` deleted |
| `src/composition_model/prelude_derivation.py` | §4.2, §5.1b | override at `:103` deleted; `body_end` at `:141`/`:157` |
| `src/grammar/program_fit.py` | §4.2 | `total_bars_of` becomes ritornello's `body_bars` |
| `src/driver.py` | §4.2, §4.4 | the `resolve_total_bars` call at `:216` deleted; `--bars` narrowed |
| `src/planner/plan_invariants.py` | §4.6, §4.7 | the owners builder gains the close participant; the new total-vs-spans check |
| `src/planner/plan_invariants_checks.py` | §4.6 | `assert_coverage` (`:51`) consumes the owners map unchanged — listed because a reviewer will look for it |
| `src/planner/harmonic_planner.py` | §4.6, §5.9 | the ownership map's close participant; `_validate` over the merged grid |
| `src/planner/cadence_planner.py` | §5.1b | the final-cadence emission and its assertion deleted (`:205-229`) |
| `src/common/domain_form.py` | §7.3 | `FormalPlan.rhythm_plan` added, defaulted |
| `src/composition_model/device_schedule_vm_route.py` | §7.3 | `rhythm_plan` crosses the seam at `:95` and `:100` |
| `src/common/constants.py` | §6.3, §6.5 | facade re-exports only; it defines no values |
| `workflow/tools/lawcheck/check_a009.py` | §8.1, §12 | `LAYER_MAP` gains `close` (planner) and `axis_draw` (planner); without the entries both new packages are invisible to the import-direction check |
| `docs/Tier1_Normative/laws.md` | §3.1 | the L028 entry |
| `docs/Tier1_Normative/grammar.md` | §11 | two YAML grammars, the domain types, the constraints |
| `docs/Tier4_Specs/planner.md`, `arc_planner.md`, `cadence_planner.md` | §17 item 13 | doc drift, same commit |

*(The `figuration.py`, `fortspinnung_model.py` and `prelude_derivation.py` rows and
`src/grammar/program_fit.py` name files deleted with the VM migration and the ritornello cut; the
`driver.py:216` call is gone and `--bars` is applied through `schedule_length` at `driver.py:341`;
`check_a009.LAYER_MAP` has not gained `close` or `axis_draw` (§8.1, open). The table is otherwise
the specification as written.)*

Every new filename is unique across the project (M006, verified against `src/`, `tools/` and
`workflow/`). Every new module is at most 80 SLOC and every new function at most 30 SLOC (M008), which
is why the close engine is six modules and the draw machinery seven.

---

## 13. Constraints on callers

All enforced by assertions at entry to the named function.

1. `plan_close` requires `tail.body_bars >= MIN_BODY_BARS`.
2. `plan_close` requires `close.span_bars >= spec.bars` (§5.2).
3. `plan_close` requires `tail.notes` to be non-empty for every voice, ordered by
   `(onset, -pitch)` within each voice.
4. `resolve_bar_context` requires `1 <= bar <= total_bars`. It needs no lower bound on
   `close_start` because the contexts are anchored to the end (§5.5).
5. `blend_vectors` requires `axes.population >= HULL_MIN_POPULATION` and at least two distinct
   `MovementRow.work` values.
6. `simplex_weights` requires `k >= HULL_BLEND_K` and `1.0 / k <= max_weight < 1.0`.
7. `walk_curve` requires `0.0 <= rho < 1.0`, `sd > 0.0`, `n >= 1`, `lo <= centre <= hi`.
8. `slot_counts` asserts `voice_count in (2, 3)` as its first statement, and
   `round(density * slot_share) >= voice_count` as its third. There is no fourth branch.
9. `plan_rhythm` requires `axes.autocorrelation` to carry `"lead_class"` — the §7.8 throw.
10. `RhythmPlan.slot_at` requires `1 <= bar <= len(self.bars)`; a short plan is a planner bug, never a
    render-time substitution.
11. `assert_body_lands_on_tonic` requires a `HarmonicGrid` whose slots cover
    `[0, body_bars * bar_length)`.
12. `plan` (`formal_planner`) no longer accepts `total_bars`; a caller passing it is a `TypeError`.
    `--bars N` means the PIECE TOTAL and reaches the model as
    `brief.schedule_bars = N - close.span_bars` — the BODY's share (§4.4). Asserts
    `N - close.span_bars >= MIN_BODY_BARS`. *(As built since #0346: `N - appended_close_bars(...)`,
    the final cadence's own span — §4.4 AS BUILT.)*

---

## 14. Tests

`check_` functions and `Check*` classes in `*_test.py` files, per `pytest.ini`. Written alongside the
code; **run only at the gate** — before an audition or a commit, never mid-flight, and only the
targeted files (E009). Every validator ships the fixtures it must reject (E007). No comparison with
past output anywhere (E008).

### 14.1 `tests/body_length_test.py`

#### `check_body_lands_on_the_home_tonic`

A grid whose last body slot is `local_key == "C"`, `function == "T"`, `root_pc == 0`; assert
`assert_body_lands_on_tonic` does not raise.

#### `check_body_ending_in_the_key_but_not_on_the_tonic_is_rejected`

The same grid with `function == "PD"`; assert `AssertionError`. This is the fixture that makes the
"chord statement, not a key statement" contract falsifiable — a spec that only checked `local_key`
would pass it wrongly.

#### `check_body_ending_on_the_wrong_root_is_rejected`

`function == "T"`, `local_key == "C"`, `root_pc == 7`; assert `AssertionError`.

#### `check_declared_total_matching_the_spans_passes` / `check_declared_total_short_of_the_spans_is_rejected`

A plan whose `total_bars` is one less than the last covered bar; assert
`assert_declared_total_matches_spans` raises naming both numbers. This is the check that closes the
`rest_fill` silence.

### 14.1b `tests/genre_length_test.py`

#### `check_a_mined_genre_draws_from_its_own_distribution`

A fixture file whose `prelude` CDF puts all its mass on 40 bars; assert `draw_debt_body_bars` returns
`40 - close.span_bars` for every seed in `1000..1099`. *(As built since #0346: `40 - final_bars`, the
final cadence's own span; the file's fixtures take `final_bars=`, not `close=`.)*

#### `check_an_unmined_genre_falls_to_the_authored_range`

The same fixture with `prelude` absent; assert the result lies inside `bars_range` minus the close, and
that the draw is reproducible for a given seed.

#### ~~`check_a_genre_in_neither_route_is_rejected`~~ — DELETED, and its property moved

This named the `assert genre in authored` that §4.3b step 2 ruled out on 2026-08-06, so the fixture
went with the assert. **The property it protected is still required** and must not be lost with it:
"neither route" has to stay fatal, because a law with no reject fixture is not falsifiable.

It moves, because the surviving gate is in a different module. The check is now
`_genre_length_bounds`'s `assert form in _FORM_DEFAULT_MIN_BARS`, so the fixture belongs in
**`tests/formal_planner_test.py`**, not here:

> **`check_a_form_with_no_geometry_is_rejected`** — call `_genre_length_bounds` with a form absent
> from `_FORM_DEFAULT_MIN_BARS`; assert `AssertionError` naming the form and both tables. This is the
> fixture that proves the length routes have no third state and no default length.

Note the granularity moved with it, and that is the point of the ruling: the question is *does this
FORM declare a geometry*, never *does this GENRE tune one*. A genre declining to tune is the normal
case — 32 of the 50 genres did before the cull, and 4 of the 7 do after it.

#### `check_a_thin_genre_is_rejected_at_load`

A file declaring a `lengths` entry whose `counts` is 15; assert `parse_genre_lengths` raises naming the
genre, 15 and `HULL_MIN_POPULATION`. Fifteen is the census size R5 calls unsafe.

#### `check_a_distribution_without_a_count_is_rejected`

A `lengths` entry for a genre absent from `counts`; assert the raise. A distribution with no recorded
population is exactly what §17 item 1 caught in the tree already.

#### `check_the_drawn_total_is_a_piece_total_not_a_body_total`

Assert that for a CDF pinned at 40 and `close.span_bars == 6`, the returned body is 34 — the close comes
off the drawn number, because the mined counts are whole Bach movements including their own closes.
*(As built since #0346: a 3-bar final gives body 37, and body + the appended final is exactly 40.)*

### 14.2 `tests/close_engine_test.py`

> **Amended 2026-09-15:** the resolver and multiplier fixtures were deleted with their modules; the
> close-length fixtures remain.

> **Which of these exist, as of 2026-08-06 — the split is #0283's, and it is declared here rather
> than left to look like an oversight (D014).**
>
> **BUILT and green (10 fixtures):** everything covering §5.5 `resolve_bar_context` and §5.7's
> multiplier arithmetic, including `check_the_contexts_are_anchored_to_the_end_not_to_the_close`
> below. These are arithmetic over `(bar, total_bars, ClosePlan, interior_cadence_bars)` and over
> three dimensionless probabilities. Neither module reads or imports `close_shape`, and neither has
> a call site yet, so nothing composed has changed.
>
> **HELD by #0283 — the three LENGTH fixtures** (`check_close_length_reproduces_the_corpus_median`,
> `check_close_length_is_not_a_proportion`,
> `check_close_length_cdf_missing_the_mass_at_one_is_rejected`), plus `close_handover.py`,
> `close_engine.py` and §5.1b's three planner edits. **Every one of the three needs a CDF, and there
> is no criterion behind the population that would produce it.** Writing them against an invented CDF
> asserts the fixture rather than the corpus — confirmation-by-construction, which is precisely what
> #0283 exists to prevent. They are not written until the criterion is authored.
>
> **And #0283 blocks more than step 3, which was not understood when it was filed.**
> `load_close_shape()` is survivable today only because §4.3's conditional draw reaches it solely
> when `needs_close`. **The moment §5.1b lands and the close engine runs for every piece, the missing
> artefact kills every compose — including step 2's own confirming run.** So the mine is not a
> step-3 tail item to be picked up later: it is step 3's *first* item, and it gates re-confirming
> work that is already finished.

#### `check_close_length_reproduces_the_corpus_median`

Draw over seeds `1000..1999` from the promoted artefact carrying the §5.3 CDF; assert the sample
median is **1**, the share at 1 is within 0.05 of **0.6236**, and the maximum drawn never exceeds
**15**. *(Re-based 2026-08-06 with the rest of §5.3; this read median 2 / 0.4229 / 22 against the
retired population.)*

#### `check_close_length_is_not_a_proportion`

Draw for two fixture pieces whose body lengths differ by a factor of 4 at the same seed; assert the
drawn close length is **identical**. Close length is conditioned on nothing, and the measured
rho = -0.859 against total bars is an ARTEFACT (the divisor is on both sides) and is NOT the
kill; the kill is that close length is independent of total bars.

#### `check_close_length_cdf_missing_the_mass_at_one_is_rejected`

A `close_shape.yaml` fixture whose mass at 1 is 0.10; assert **`parse_close_shape`** raises naming the
statistic, the expected **0.6236** and the 0.10 found *(re-based 2026-08-06; was 0.4229)*. Not
`load_planner_axes`: the CDF is not in the per-slice artefact and that loader never sees it (§10.2).

#### `check_a_cdf_over_the_wrong_span_is_rejected`

A CDF ending at 22 instead of 15; assert the raise names the span. **The span gate fires before the
mass gate**, so without this a re-mine that moved the ceiling would be reported as whichever mass
check happened to trip first — a true rejection with a misleading reason. Same reject-plus-accept
standard as §14.1b's two-route gate: a rejection fixture proves the gate fires, and only a second
fixture proves it fires *for the stated reason*.

#### `check_the_contexts_are_anchored_to_the_end_not_to_the_close`

The load-bearing fixture. `total_bars=32`, no interior cadences, and the SAME eight contexts for the
last eight bars at three different drawn close lengths:

```python
for close_bars in (1, 2, 4):
    c = ClosePlan(bars=close_bars, lead_in_bars=3)
    assert [resolve_bar_context(bar=b, total_bars=32, close=c,
                                interior_cadence_bars=frozenset())
            for b in range(25, 33)] == [
        "baseline", "baseline", "baseline",
        "pre_close", "pre_close", "pre_close",
        "penultimate", "final",
    ], close_bars
```

Bars 28, 29, 30 are `d = 4, 3, 2` and so `pre_close`; bar 31 is `d = 1` and `penultimate`; bar 32 is
`final`. **The drawn close length changes none of it**, which is the whole point: every multiplier lands
at the distance from the end at which it was measured. A close-anchored resolver fails this fixture at
`close_bars = 4`.

#### `check_a_long_close_reaches_the_unmeasured_band`

`total_bars=32`, `close.bars=8`, so `close_start = 25`. Assert bars 25, 26, 27 (`d = 7, 6, 5`, all at or
past `close_start`) resolve `"in_cadence"`, that bar 24 resolves `"baseline"`, and that the
`in_cadence` multiplier row is all 1.00 — the unmeasured band behaving as the baseline by declaration.

#### `check_pre_close_never_reaches_the_unmeasured_distance`

For every `close_bars` in `1..22` at `total_bars=40`, assert no bar with `d >= 5` resolves
`"pre_close"`. This is the falsifiable form of "at 5-8 bars out there is nothing": it fails for any
resolver that anchors the band to `close_start`.

#### `check_opening_never_wins_over_the_close`

`total_bars=8`, `close.bars=2`: bar 4 is `d = 4`, so `pre_close`, and it is also inside the opening
band. Assert bar 4 resolves `"pre_close"` — rule 3 outranks rule 7.

#### `check_multipliers_renormalise_to_one`

For every context in `BAR_CONTEXTS`, assert `contextual_rates` returns three values summing to 1
within tolerance and none negative.

#### `check_the_final_bar_more_than_doubles_the_equal_rate`

Base rates `(0.61, 0.29, 0.10)`; assert `contextual_rates(context="final").equal` exceeds
`2.0 * 0.10 / <the renormaliser>`, i.e. that the 2.17 multiplier survives renormalisation as an
increase, and that `upper` falls.

#### `check_harmonic_function_is_not_a_context`

Assert `BAR_CONTEXTS` contains no name mentioning tonic, predominant or dominant, and that
`resolve_bar_context` takes no `HarmonicSlot`. The refutation is structural, and this fixture is what
stops it being re-added.

#### `check_the_close_engine_appends_and_never_rewrites`

Build a body, call `plan_close`, and assert every onset in `ClosePlanned` is at or after
`body_bars * bar_length`, and that the input note list is unchanged object-for-object.

#### `check_a_template_longer_than_the_appended_span_is_rejected`

`lead_in_bars=0`, `close.bars=1`, a 3-bar `cadenza_grande` spec; assert `AssertionError` from the §5.2
invariant.

#### `check_body_tail_with_a_silent_voice_is_rejected`

A tail whose voice 1 has no notes; assert `AssertionError` naming the voice. The close cannot seat
against silence.

### 14.3 `tests/axis_draw_test.py`

> **Amended 2026-09-15:** only the simplex, blend (quote-gate), stream-salt and distribution fixtures
> remain. The artefact-rule, metre-blend, drawn-rate and walk fixtures were deleted with their modules.

#### `check_simplex_weights_sum_to_one_and_respect_the_bound`

Over 1,000 draws at `k=3, max_weight=0.5`: assert every draw sums to 1 within tolerance, has exactly
3 entries, and has `max(w) <= 0.5`.

#### `check_simplex_weights_reject_an_unsatisfiable_bound`

`k=3, max_weight=0.30`; assert `AssertionError` — `1/3 > 0.30`, so no weight vector exists.

#### `check_the_bound_moves_the_expected_maximum_off_the_vertex`

Over 2,000 draws from `_uniform_simplex(rng=..., k=3)` — the unbounded construction of §6.4 step 2a,
named and exposed precisely so this fixture can call it, since `simplex_weights` asserts
`max_weight < 1.0` and cannot be called unbounded — assert the mean maximum weight is within 0.03 of
11/18 = 0.6111. Then over 2,000 `simplex_weights(k=3, max_weight=0.5)` draws, assert the mean maximum is
within 0.02 of 4/9 = 0.4444. This is the fixture that makes R4e's "away from the
vertices" measurable rather than asserted.

#### `check_a_blend_of_one_work_is_rejected`

An artefact whose every `MovementRow.work` is `"BWV846"`; assert `parse_planner_axes` raises naming
the single work. A slice that cannot produce a non-quote blend is an artefact defect.

#### `check_a_blend_never_draws_three_movements_of_one_work`

An artefact where 14 of 16 rows share one work; over seeds `1000..1999` assert every returned row
triple spans at least two works.

#### `check_a_population_below_the_floor_is_rejected`

`population = 15`; assert `parse_planner_axes` raises naming `HULL_MIN_POPULATION`. Fifteen is exactly
the census size R5 calls unsafe, and it is the inventions slice's real size.

#### `check_a_serial_statistic_out_of_range_is_rejected`

Rule 8's falsifier, and it needs **two** cases because the rule has two clauses and a checker that only
ever fires on one of them is half a checker: an artefact whose `autocorrelation` carries `1.0` for a
**probability** axis, and one whose `within_sd` carries `0.0` for a curve axis. Assert
`parse_planner_axes` raises in both, naming the axis and the value. The probability case is the one
that matters — it is the half `walk_curve`'s own asserts never see (§6.2 rule 8).

#### `check_a_repeated_movement_id_is_rejected`

Rule 13's falsifier. An artefact of 16 rows in which one `movement_id` appears twice — `population` is
16 and every vector is the right width, so rules 5 and 7 both pass. Assert `parse_planner_axes` raises
naming the repeated id. Without this the file loads and the hull blend quietly weights one movement
double.

#### `check_a_metre_conditioned_axis_blends_only_its_own_metre`

An artefact whose 4/4 rows all carry `surface_rhythm = 0.58` and whose 3/8 rows all carry `0.47`, with
at least 16 rows in each; assert `blend_conditioned(metre=(3, 8), ...)` returns 0.47 for every seed
in `1000..1099`. A convex blend of identical values is that value, so any leakage across metres shows
up immediately.

#### `check_a_metre_below_the_floor_is_rejected`

The same artefact with only 8 rows in 3/8; assert `blend_conditioned(metre=(3, 8), ...)` raises
`ValueError` naming the metre, the subset size, the floor and the metres that do reach it — never a
fall back to the pooled column.

#### `check_the_metre_filter_does_not_touch_the_unconditioned_axes`

Assert `resolve_rates` returns the same `DrawnRates` for two pieces in different metres at one seed.
Only `condition == "metre"` columns are filtered. **No metre conditioning of the lead class has been
measured**, so the lead columns are drawn from the whole slice — the honest reason, and not the
eta-squared 0.023 figure, which is metre's effect on `offbeat_share` and says nothing about the lead
class. Measure before asserting.

#### `check_the_walk_reproduces_the_measured_autocorrelation`

`walk_curve(rho=0.18, sd=4.76, n=4000, centre=18.0, lo=4.0, hi=48.0)`; assert the realised lag-1
autocorrelation is within **0.05** of 0.18 and the realised sd within 0.3 of 4.76. The tolerance is
about 3 standard errors at n=4000 (the lag-1 standard error is roughly `1/sqrt(n)` = 0.016), so the
test is not flaky; a tighter tolerance would be. Clamping at `lo=4.0` fires on about 0.16% of steps at
this centre and sd and does not move either statistic measurably.

#### `check_the_walk_is_not_white_noise`

The same walk at `rho=0.439`; assert the realised lag-1 exceeds 0.35 and the realised lag-2 is within
0.06 of `0.439 ** 2`. The i.i.d. null predicts lag-1 -0.018 against a measured +0.439, and this is the
fixture that would catch a curve flattened into a per-bar coin.

#### `check_a_curve_axis_without_a_within_sd_is_rejected`

An artefact declaring `register_lower` as `kind: curve` with no `within_sd` entry; assert
`parse_planner_axes` raises naming the axis and the measurement. This is the §7.9 item 3 block made
falsifiable.

#### `check_a_curve_axis_without_an_autocorrelation_is_rejected`

The same, omitting `autocorrelation`.

#### `check_an_unknown_top_level_key_is_rejected`

An artefact carrying `axies:`; assert the raise names the unknown key and prints the legal set. A
misspelled span would otherwise be silently absorbed and the file would look mined when it is not.

#### `check_a_stale_corpus_stamp_is_rejected`

An artefact whose `meta.corpus.derivations` is empty; assert `parse_planner_axes` raises. No existing
mined-YAML loader validates a stamp; this one does.

#### `check_every_axis_salt_is_distinct`

Assert `len(set(AXIS_SALTS)) == len(AXIS_SALTS)`, that no entry collides with any of the seven
existing public salts `(101, 211, 307, 2, 409, 419, 523)`, and that every entry is at least 601 so no
axis stream coincides with the brief resolver's unsalted `Random(seed)` or `Random(seed + 1)`.
*(As built, `tests/axis_draw_test.py:98`: the existing salts are read off the tree (`_EXISTING_SALTS`,
the `SEED_*` integers of `constants_form` and `constants_cadence`; 307 has since been deleted), and
three sibling fixtures cover the non-axis salts, a must-reject collision and the register frame's
`+2 * voice` expansion — §6.3 AS BUILT.)*

#### `check_two_seeds_draw_different_rates`

Assert `resolve_rates(seed=1000, ...) != resolve_rates(seed=1001, ...)`. A seed must vary everything.

#### `check_one_seed_draws_the_same_rates_twice`

A005 within-run determinism: same seed, identical `DrawnRates`.

#### `check_adding_an_axis_does_not_reroll_an_existing_one`

Draw the lead rates from a 6-axis artefact and from a 7-axis artefact identical but for one appended
axis at the end; assert the lead rates are unchanged. This is what the per-axis salts buy, and the
fixture that fails if they are ever collapsed into one stream.

### 14.4 `tests/rhythm_plan_test.py`

> **REFUSED 2026-09-15** with step 5 (rejected §9).

**The skip mechanism, stated once and unambiguously.** This file's tests exercise a plan that cannot be
built until §7.9 item 2 lands, so the file opens with

```python
_AXES = load_planner_axes(path=_FIXTURE_AXES)
if "lead_class" not in _AXES.autocorrelation:
    pytest.skip(
        "the density class's run-length structure is unmeasured "
        "(planner_authority_measurements.md S5 item 2); tests/rhythm_refusal_test.py "
        "asserts the refusal itself",
        allow_module_level=True,
    )
```

A module-level `pytest.skip` is the only mechanism that can skip a whole file, and the reason string is
the measurement's name — so a skipped run *reports* the block rather than hiding it. This is not a
`pytest.mark.skip` decorator and not a silently-passing `check_` guard: both would be quieter than the
gap deserves.

**The refusal test lives in a different file** — `tests/rhythm_refusal_test.py` — precisely so it is
never inside the skip:

#### `check_the_rhythm_plan_refuses_to_run_without_the_run_length_measurement`

In `tests/rhythm_refusal_test.py`. Assert `plan_rhythm` raises `ValueError` whose message names
`autocorrelation.lead_class`, `planner_authority_measurements.md` and the mining command. It is green
today and it is the test that makes "blocked on evidence" a fact rather than a claim.

The remaining tests in `tests/rhythm_plan_test.py` are all behind the skip.

#### `check_the_plan_spans_the_whole_piece`

`len(plan.bars) == total_bars` and `bars[i].bar == i + 1` for every `i`.

#### `check_a_short_plan_asserts_rather_than_substituting`

`RhythmPlan.slot_at(bar=total_bars + 1)`; assert `AssertionError` naming the range. The other read
contract in the tree silently substitutes a constant, and this fixture pins which one applies.

#### `check_a_bar_with_two_slots_carries_two_slot_plans`

58.2% of Bach's bars carry two chord labels; assert a two-slot grid bar yields two `SlotRhythmPlan`
entries whose spans tile the bar exactly.

#### `check_a_unison_flag_on_a_lead_slot_is_rejected`

`SlotRhythmPlan(lead="upper", unison=True)`; assert `AssertionError`.

#### `check_the_upper_lead_splits_at_the_measured_ratio`

`slot_counts(density=20.0, lead="upper", slot_share=Fraction(1), voice_count=2)`; assert the ratio of
the two counts is within 0.15 of 2.27.

#### `check_the_lower_lead_inverts_the_ratio`

The same with `lead="lower"`; assert the lower count exceeds the upper.

#### `check_no_voice_is_planned_silent`

Over `density` in `4.0 .. 48.0` step 0.5 and all three classes, assert `min(counts) >= 1`.

#### `check_more_than_three_voices_throws`

`voice_count=4`; assert the raise names the standing 2-voice rule and continuo as the one exception.

#### `check_the_realised_class_rate_matches_the_drawn_rate`

Plan 200 bars at `rates=(0.61, 0.29, 0.10)` in the `baseline` context; assert each realised share is
within 0.05 of its drawn rate.

#### `check_the_licence_socket_is_consulted`

Monkeypatch `licensed_classes` to return `frozenset({"upper"})`; assert every slot's `lead` is
`"upper"`. Confirms the R4c enforcement point is on the path and is not decorative.

#### `check_the_relief_period_is_gone`

Grep-style structural fixture: assert `_RELIEF_PERIOD` does not appear in `src/figuration/`, that
`surface/surface_rhythm.py` contains no `% 4`, and that `figuration_spun_peer.py` contains no
`% len(`. Skipped until §7 lands, and the test that makes step 5's deletion list checkable rather than
aspirational.

### 14.5 `workflow/tools/lawcheck/lawcheck_test.py`

The 23 reject fixtures of §3.7 and the 15 fixtures of §3.8 (14 pass fixtures and the test-path
exemption) — **38 in total, as built and counted 2026-12-07, and this is the one place the count is
stated**; the three A005 fixtures of §8.1 were specified with them and never built, because
`check_a005.py` was never committed —
inline as source strings under their per-law banner comments. `check_every_per_file_checker_is_wired`
already covers registration and needs no edit; none of `r1_units.py`, `r1_positions.py` and
`r1_rules.py` exposes a `check`, so the wiring guard ignores all three correctly (it globs
`check_*.py`).

---

## 15. Verification, in order

> **BUILD ORDER AMENDED 2026-08-06.** Steps 1-4 are provenance machinery — where a number comes
> from — and **not one of them changes which chord sits in a bar**. The first audition of `prelude`
> and `sarabande` returned *"terribly scholarly"*, root-caused to #0290: the planner emits root motion
> with no quality, 8 chord types where Bach uses 18 on the same roots. **§18 (chord quality) now
> precedes steps 3 and 5.** Step 3's close engine polishes the punctuation of a piece whose chords are
> the defect; step 5 refines rhythm over the same. Step 2 is committed and stands.


Per `way_of_working.md`: predict, implement once, one confirming compose, and a surprise is a full
stop.

**Each step is independently verifiable. Steps are NOT independent of each other, and the claim that
they were is withdrawn** (2026-08-06). It bent four times before it broke: §5.3's three modules had to
be pulled forward into step 2; §15's step-2 prediction carried a close term step 2 cannot produce;
§4.3's close draw put a step-3 artefact on every plan's critical path; and §4.3 step 6's floor check
needed a total that only exists after step 3. Each was repaired individually while the claim stood,
which is three repairs too many. **The true relation:** the close's LENGTH participates in the body's
length whenever a piece total is targeted, so step 2 and step 3 share one number and always did. What
survives, and is what actually matters, is that **each step has its own confirming run that does not
require the next step to be built** — §4.3 step 2's conditional draw is what buys that back for
step 2, and the table below states each step's run separately for that reason.

| step | what confirms it |
|---|---|
| 1 · L028 | `runtests.cmd workflow` — the §14.5 fixtures. No compose. The tree must still commit clean under `--new-only`. **A fixture that disagrees with the checker is a STOP, not a fix** (§3.7). Then two measurements M008 cannot make for itself (§17 item 15): `check_m008._statement_lines` over each of the four new modules, every count at or under 80; and a sweep of the checker over `src/`, whose per-rule tally must match §3.7's stated 273 with `b2` at 0 and `c3`/`c4` at 1 and 2 (the 2026-08 tree; the 2026-12-07 re-sweep is 96, with `b2` and `c4` at 0 and `c3` at 1, §3.7). A rule family at zero that §3.7 does not declare as guarding a future shape is a broken rule, not a clean tree. |
| 2 · length as an output | `python tools/compose.py --genre canon --home-key C --seed 1000 --out <dir>` after the BLAS cap. **The genre must be one whose model implements `body_bars`** — `canon` runs the `canon` model, whose length is a whole number of ground cycles derived from the seed; a `periodic` genre such as `minuet` is in `_LENGTH_DEBT_MODELS` and would take the surviving draw branch and demonstrate nothing. **This named `invention_schedule` until 2026-08-06, when the genre roster was culled from 50 files to 7** (`laws.md` M010) and that genre was deleted. Of the seven survivors — `bourree`, `canon`, `hornpipe`, `invention`, `minuet`, `prelude`, `sarabande` — three derive their own length (`canon` by ground cycles, and `invention`/`prelude` on `device_schedule`, which self-sizes over its walked chain); the four `periodic` genres take the draw. *(As of 2026-12-07 `invention` is `form: imitative` and takes the debt draw; only `prelude` runs on `device_schedule`. The roster has regrown to 29 genre files. `canon` still derives and is still the right genre for this step.)* `canon` is used here. Predicted before running: the piece is **body-only**, so the total equals `sum(span_bars over the walked chain)` and `plan.body_bars == plan.total_bars`. **No close term appears in this prediction** — an earlier revision predicted `+ 3 + the drawn close`, which step 2 cannot produce: `plan_close` is not called from `formal_planner.plan` (§4.3) and the close engine does not exist until step 3. The close's contribution is step 3's prediction, and keeping it out of step 2's is what preserves this table's own claim that no step requires the next. Read the `.note` and the `.trace`; a total that does not equal that sum is a surprise and a full stop. |
| 3 · the close engine | one compose at the same seed; the last `CLOSE_LEAD_IN_BARS + close.bars` bars are new and no earlier bar has moved. Then Bob on the `.note`, then Chaz on the `.trace`, never mixing the vocabularies. |
| 4 · the draw machinery | `tests/axis_draw_test.py`, and that alone. Converts nothing, so no audition — and **no `tools/distribution_check.py` run**, which an earlier revision named here and which cannot mean anything yet: §9 composes pieces and measures their REALISED rates, but with nothing converted no composed piece's rate is downstream of a drawn axis, so the comparison would score today's engine against the corpus and say nothing about the machinery. §9's pure half (`ks_two_sample_exceeds` in `axis_draw/axis_distribution.py`) IS built here and carries its E007 reject fixture — a scalar-model sample it must flag — because it is arithmetic over two lists and needs no compose. The composing half in `tools/` is built with the first step that converts an axis, which is step 5. |
| 5 · the rhythm plan | cannot run. `tests/rhythm_refusal_test.py` is green; `tests/rhythm_plan_test.py` skips at module level with the missing measurement named (§14.4). |

Then `workflow/tools/validate.py`, then `log.cmd`, then ask the operator for approval to commit.

---

## 16. Constant ledger — mined, or authored

Every number this spec introduces. A number not in the mined column is a decision, and it says so.

### 16.1 Mined

| constant | value | population |
|---|---|---|
| `TWO_VOICE_UPPER_LOWER_RATIO` (exists) | 2.27 | 10,984 two-voice clavier bars |
| `EQUAL_UNISON_SHARE` | 0.520 | 1,966 equal bars |
| `CLOSE_LENGTH_MAX` | 15 | 433 movements, the #0283 criterion (was 22 over an unreproducible 752) |
| the close-length CDF and its nine assertions | §5.3 | as above; re-based 2026-08-06 |
| per-genre piece bar counts | §4.3b | canonical.db, per genre, at least `HULL_MIN_POPULATION` movements each |
| the seven MEASURED context-multiplier rows | §5.6 | 239 two-actuator movements / 13,965 bars, paired within movement. The eighth, `in_cadence`, is authored — see §16.2 |
| `density` rho, within-sd | 0.18, 4.76 | 690 movements / 41,545 bars |
| `register` rho | 0.439 | 216 movements, 2,000 movement-clustered bootstraps |
| the per-movement lead and surface-rhythm columns | §6.6, §10.2 | as declared per row |
| `OPENING_BARS` | 4 | the measured opening band (equal x 0.83, p=0.0012, 49 movements up against 132 down) |

### 16.2 Authored

> **D018 (2026-08-06) makes this table an audit list, not just a record.** No musical decision may be
> taken from a fixed number; it is drawn from a distribution. A row here is lawful only if it is a
> feasibility bound, a structural invariant, a measured zero, or a mechanism parameter. Two rows are
> neither and are marked **D018 DEBT** below. The rest are bounds or mechanism and stand.


| constant | value | reasoning |
|---|---|---|
| `HULL_BLEND_K` | 3 | R4e says `k >= 3`; this is its floor, and a larger `k` shrinks the hull toward the centroid |
| `HULL_MAX_WEIGHT` | 0.50 | R4e requires a bound below the uniform expected maximum of ~0.61; 0.50 is the nearest round value below it and above `1/k` |
| `HULL_WEIGHT_MAX_ATTEMPTS` | 64 | L011 guard; exhaustion probability `0.75 ** 64` ~ 1e-8 |
| `QUOTE_SAMPLE_MAX_ATTEMPTS` | 64 | L011 guard; unreachable for a valid artefact |
| `HULL_MIN_POPULATION` | 16 | the first size above the 15-movement census R5 names as unsafe |
| `MIN_BODY_BARS` | 8 | the shared body floor -- device_schedule reads it too (was its own `_MIN_TOTAL_BARS`, folded in at unified-close Stage 3), so step 2 introduces no new floor |
| `DISTRIBUTION_TEST_SEEDS` | 60 | matches the existing 60-cell five-genre sweep size |
| `DISTRIBUTION_TEST_KS_C` | 1.36 | the standard asymptotic KS coefficient at alpha = 0.05 |
| `DISTRIBUTION_TEST_SD_RATIO_LO/HI` | 0.71 / 1.41 | `1/sqrt(2)` and `sqrt(2)`, rounded inward |
| the axis salts | `AXIS_SALTS` in `common/constants_planner_axes.py` (617 and up; 601/607/613 retired) | distinct primes above every existing salt (§6.3) |
| `_EXECUTOR_PACKAGES` | §8.1 | the packages that are unambiguously executor today; `composition_model` deliberately excluded |
| the `r1_units.yaml` patterns | §3.2 | the review-gate half of L028, per E007 |
| `_CLAMP_CALLS` | `{"min", "max"}` | the one wrapper the tree puts around a c3/c4 denominator (§3.3). Deliberately a named pair, not "any unclassified call": the general form cascades through rules a and d |
| the `"in_cadence"` multiplier row | all 1.00 | UNMEASURED; baseline by declaration, with its measurement named (§7.9 item 5) |
| `CLOSE_LEAD_IN_BARS` | 3 | **CLOSED 2026-09-21, #0386 — NOT D018 debt.** It is the REGISTER GATHER window and nothing else: `ClosePlan.lead_in_bars` is gone (always this constant, read by no one), so the only readers are `register_events` A6 and `register_frame_draw`. | the WIDTH of the one measured band, "2-4 bars from the close" (measurements §3, 239 movements / 13,965 two-voice bars, paired: lower ×0.76 p=6e-06, upper ×1.06 p=0.010), with 5-8 bars out non-significant in all three classes. §3's own caveat says the per-movement spread D018 would draw from is UNMEASURED — there is no population. The harmonic quantity that has one is a DIFFERENT quantity: at-home room before the close is median **1** bar and admits 3 bars in 7/77 departing and 16/128 never-left (`tools/research/probe_close_lead_in.py`) |
| `CLOSE_TAIL_BARS` | 4 | the 3-bar measured effect band plus the final bar — what the handover must carry for the close to seat against real notes |
| `RATE_SUM_TOLERANCE` | 1e-9 | floating-point slack on three renormalised floats; not a measurement tolerance |
| `CONTINUO_SHARE` | 0.25 | **RETIRED 2026-09-15** with the refused rhythm plan. Was **D018 DEBT** — as above, and it has no corpus behind it either. | **no corpus behind it at all.** The two-actuator population the ratios come from excludes continuo by construction. Ear-gate before trusting (§17) |
| `_LENGTH_DEBT_MODELS` | three models | the enumerated step-2 debt (§4.2 case (c)), now `imitative` + `periodic` + `prelude_arch` (corrected 2026-09-15: `prelude_arch` re-entered as debt by construction when its Form returned at 31649c63; `formal_planner.py:105-109`). It once held nine; the seven genre-less Forms of the VM migration (`figuration`, `variation`, `sectional`, `prelude_arch`, `prelude_derivation`, `line_engine`, `fortspinnung`) left with their models (#0280 residual sweep). The direction of travel is still shrink-to-empty |
| `GENRE_BARS_RANGE`'s surviving entries | authored | the transitional table for a genre not yet mined (§4.3b); shrinks entry by entry as the mine covers each genre (corrected 2026-09-15: it never empties. The `duetto` entry is permanent: it has no mineable corpus slice, so the authored route is the only legal home for its length. Corrected again 2026-12-07: authored lengths now live in the genre files themselves under `body_bars_range:` (the duetto's (44, 50) left `GENRE_BARS_RANGE` on 2026-10-03, `formal_planner.py:98-100`), and the table holds only `invention`, `prelude` and `minuet`. A genre that needs an authored length states it in its genre file). `_FORM_DEFAULT_BARS_RANGE` is **not** part of it — that is a required per-form registry and permanent (§4.3) |
| `NULL_SHUFFLES` | 200 | the R4d i.i.d.-null resample count (§10.1); 200 puts the 2.5/97.5 percentiles on real order statistics |
| `SERIAL_KINDS` | probability, curve | which axes need a temporal figure (§6.2 rule 10); a scalar does not vary within a piece and a distribution's per-slot sampling is out of scope |
| `fusion_max_bars` (every `data/formations/*.yaml`) | 1 | a FEASIBILITY (veto) bound, not a decision (`nvoice_parts.md` S5.3): a fused run longer than it is vetoed by the plan and reported by `part_fusion`; its first reader is the checker's part kind (the parts core's K9d), coupled to the census's `sustained_fusion_bars` (2) by an assert. Bach's trio trebles: fused 4.5% of bars, longest span 3 (census) -- evidence, never an allowance |
| `collision_max_beats` (every `data/formations/*.yaml`) | 1 | a FEASIBILITY (veto) bound (S5.3): a unison held past it, outside a cadence arrival, is a collision; its first reader is `part_collision` (K9d). Bach's rate is the K9d head note of `checker_bach_calibration.md` |

---

## 17. Outstanding — for the operator

Each is a disagreement or a gap this spec found while being written. None is repaired here: a
mid-flight side-fix is whack-a-mole, and the triage question is whether each deserves its own session.

**Every item below carries the operator's ruling of 2026-08-05.** Eleven of the fourteen were ruled;
#3, #4 and #6 were not and stand as filed. Where a ruling has already been carried out, the item says
where.

1. **The three lead marginals disagree between doc and code.** `constants_two_voice_texture.py:54`
   `TWO_VOICE_BUSY_TARGET` reads upper 0.6056 / lower 0.2673 / equal 0.1360;
   `planner_authority_measurements.md` §1 reads 0.5979 / 0.2603 / 0.1418 over 239 movements and 13,965
   bars. This spec draws per-piece rates and never reads the pooled marginal, so nothing here depends
   on the answer — but one of the two is wrong and the code constant is the one a sweep scores
   against. **RULED and DONE:** 0.6056 / 0.2673 / 0.1360 is the truth, *and it must not be set in
   stone* -- it is a population reference for the S9 distribution test, never a per-piece target, since
   a piece that hits it exactly is a piece with no identity (R4a, R5).
   `planner_authority_measurements.md` S1 now carries the ruled figures, retires the 0.5979 row, records
   that the code constant has **no provenance comment** so its population is unknown, and states that
   `TWO_VOICE_BUSY_TARGET`'s name is wrong: it is a reference, not a target.
2. **`planner_authority.md` §2 cites "the standing no-interior-cadence ruling"; laws.md D017 permits
   light interior cadences** where idiomatic, chiefly to mark a modulation, and keeps the
   `CADENCE_BUDGET_BARS_PER` budget. §5.5 resolves this mechanically (the set is read off
   `plan.cadences` and is empty for a continuous genre), so the spec is correct either way. Which text
   is authoritative is an operator ruling. **RULED and DONE: D017 governs -- interior cadences are
   permitted, "only tiny ones."** `planner_authority.md` S2 now says so, retires its
   "no-interior-cadence" parenthetical, and states that the planner's interior-arrival plan and its
   `CADENCE_BUDGET_BARS_PER` budget stay put; only the final cadence moves out (S5.1b).
3. **`grammar.md` is missing every mined YAML that already exists.** The
   `data/grammars/device_schedule/*.yaml` files — **five**, not three — and everything under
   `data/mined/` are absent, and the file is stamped 2026-03-18. §11 adds the first mined entry and sits
   beside the omission rather than inheriting it. *Triage: a finding — five missing entries plus the
   `data/mined/` roster, with no dependency on this work.*
4. **`AriosoPlan.voicing_rank` is drawn, stamped, and never read.** The docstring claims the renderer
   maps the rank onto legal chord tones; `arioso_pulse_accompaniment.pulse_accompaniment` takes no plan and
   picks the first voicing surviving a parallel veto. It is the precedent this spec's plan structures
   copy, and half of it is dead. *Triage: a finding — a separate diagnosis.*
5. **The two `register_targets` read contracts disagree.** `figuration_span_frame.py:92` asserts;
   `melody_skeleton.py:138-139` silently substitutes `GAIT_MELODY_TARGET_MIDI`. §2.1 picks the
   asserting one for everything new, which leaves the existing divergence in place. *Triage: a
   finding — a silent fallback is an L021 violation and deserves its own session.* **RULED:
   "absolutely strict and canonical, no exceptions."** So the fallback is not merely tolerated in place:
   `melody_skeleton.py:138-139` must lose its `GAIT_MELODY_TARGET_MIDI` / `FIGURATION_LOWER_TARGET_MIDI`
   substitution and assert as `figuration_span_frame.py:92` does. That is an engine change whose output
   can move, so it needs its own session with a confirming compose and a Bob/Chaz read. (Carried out
   at the N-voice parts core's K11: `build_frame` (now `src/register/melody_skeleton.py:90`) asserts the planner's per-bar register and bass targets;
   no output moved, since no genre declares `surface:`; nvoice_parts.md S10.6 item 133.)
6. **`SEED_FORM_JOURNEY_SALT = 2`, and the brief resolver's base stream is unsalted `Random(seed)`.**
   So piece seed S's journey stream is bit-identical to piece seed S+2's home-key stream. The six new
   salts are all at least 601 to stay clear of it, and §14.3 tests that; the existing collision is
   untouched. *Triage: a finding.*
7. **`SEED_FORM_TIER2_SALT` is shared by two axes and `SEED_FORM_BARS_SALT` by two quantities**, against
   `planner_authority.md`'s one-stream-per-axis convention. Step 2 removes one of the two
   `SEED_FORM_BARS_SALT` consumers, which halves the problem without fixing it. *Triage: no finding —
   it becomes a one-line change when either axis is next touched.* **RULED: "then 100 is a bad
   choice, make it larger?" -- and larger is the wrong axis.** S17a below has the arithmetic: what
   matters is the SPACING between salts, not their magnitude, and no spacing is robust while the seed
   range is open-ended. The fix that works is a hash of `(seed, axis name)`, which re-rolls every
   existing stream. Needs a further ruling. (The TIER2 half is gone: the salt was split below, and at the
   parts core's K10 the voice-order draw and `SEED_FORM_TIER2_SALT` were deleted outright, nvoice_parts.md
   S10.6 item 124.)
8. **`docs/Tier2_Architecture/compose_pipeline.md:150` documents `seed XOR SEED_FORM_FUNCTION_SALT`.**
   No such constant exists and nothing in the tree derives a stream by XOR; every real construction is
   integer addition. Live doc drift. **RULED "delete" and DONE:**
   `docs/Tier2_Architecture/compose_pipeline.md` no longer names the constant or the XOR, and now states
   the real construction -- `random.Random(brief.seed + <SALT>)`, plain integer addition.
9. **`docs/Tier4_Specs/renderer.md:39` shows a `render_cadence` call matching no live signature**, and
   `src/cadence/cadence_renderer.py` is a definition-free facade. §5.9 cites
   `cadence.cadence_render_pipeline.render_cadence` directly. **RULED "fix it" and DONE:**
   `docs/Tier4_Specs/renderer.md:39` now names the live signature, records that
   `src/cadence/cadence_renderer.py` is a definition-free facade over it, and states that the `onset`
   and `bar_length` arguments never existed.
10. **Eight `body_bars` derivations are unauthored, and they are the largest hole in this spec.**
    `imitative`, `periodic`, `figuration`, `variation`, `sectional`, `prelude_arch`,
    `prelude_derivation` and `line_engine` lay their spans over a known total, so length-as-output
    needs a per-model derivation from each one's own grammar (§4.2 case (b)). Of the twelve registered
    models only four — `device_schedule`, `ritornello`, `canon`, `fortspinnung` — already derive their
    length. Step 2 therefore lands as a mechanism plus those four conversions, and the debt is
    enumerated in `_LENGTH_DEBT_MODELS` rather than hidden. Each remaining conversion is its own
    analysis with its own confirming compose. *Triage: eight findings, or one per model as it is next
    touched — the operator's call, because folding all eight into step 2 would make step 2
    unreviewable.* **RULED: adopt the mined
    genre length** (§17a.1, specified in §4.3b) as the transitional route, inverse-CDF rather than
    mean-plus-jitter, with `_LENGTH_DEBT_MODELS` kept as the list of who still owes the real
    conversion. The eight conversions themselves are still unassigned.
11. **Two executor modules import `random`, against A005**, and the `*_rng`-parameter clause will name
    more. `src/figuration/fortspinnung/textures.py` and `src/figuration/fortspinnung/full_prelude.py`
    are the two verified import sites; how many sites the threaded-`_rng` clause finds is not counted
    here, deliberately (§8.1). `--new-only` baselines all of them. *Triage: no finding — the checker's
    first run is the inventory, and it lands with step 1.* *(Both sites were deleted with
    `src/figuration/` in the VM migration, and `check_a005.py` was never built, §8.1; the ruling
    applies to whatever that checker's first run finds.)* **RULED "fix them."** The two verified
    sites get either a planner-threaded RNG or a `# lawcheck: A005 <reason>` justification, decided per
    file after reading them. Either way it can move the fortspinnung surface, so it needs its own session
    with a confirming compose -- not a blind edit.
12. **`CONTINUO_SHARE = 0.25` has no corpus behind it.** Continuo is the one sanctioned 3-voice
    texture and the two-actuator population every ratio in this spec comes from excludes it by
    construction. Any continuo genre adopting the rhythm plan must ear-gate it first. *Triage: no
    finding — it is inert until a continuo genre adopts §7, which cannot happen before §7.9 item 2.*
13. **`definitions.md` §2 and §3 state the bar-length formula with a spurious factor of 4.** Both give
    `bar_length = Fraction(numerator, denominator) * 4`; `theory.metre.bar_length` returns
    `Fraction(metre[0], metre[1])`, and §2's own table agrees with the code (4/4 gives `Fraction(1)`,
    where the stated formula gives 4). A Tier-1 normative encoding is wrong, and every doc that copied
    it inherits the error. **RULED "fix the rulebook" and DONE.** And the blast radius I estimated was
    wrong: a tree-wide sweep for the `* 4` form finds **only those two lines** -- nothing in `src/`,
    `tools/`, `workflow/` or any other doc copied it. `definitions.md` S2 and S3 now give
    `Fraction(numerator, denominator)`, S3 points at `theory.metre.bar_length` as the thing to call
    rather than re-derive, and both carry the dated correction with its reason (a leftover
    crotchet-is-1 convention that S1.2 disowns).
14. **This spec's own doc-drift obligation, in the same commit as the code.** Step 1 touches
    `laws.md` §Language and `grammar.md`. Step 2 makes `docs/Tier4_Specs/planner.md`'s "Bar counts"
    table and its `total_bars` prose wrong, and `arc_planner.md` interpolates over position at three
    of the sites L028 rejects. Step 3 makes `cadence_planner.md`'s bar-reservation rules wrong. Each
    must be updated with the step that breaks it, not after.
15. **M008 was structurally blind to a new module until after the commit that introduced it landed —
    CLOSED by #0279.** Found while transcribing step 1, 2026-08-06, and NOT a step-1 defect.
    `check_m008.check` gates on `gitdate.is_new(path=path)`, and `gitdate.add_date` reads
    `git log --diff-filter=A`, which sees only COMMITS; an untracked or merely staged file has no
    add-date. `is_new` then blanket-grandfathered that missing date, so the size cap was not enforced
    at the one moment it would help: while the module is being written. Step 1's `r1_rules.py` reached
    **98 statements against a cap of 80** with `lawcheck_run.py` exiting 0 on it, and the same hole
    applied to M006. **#0279 split the ambiguous None**, exactly along the line this item drew: a path
    absent from `HEAD`'s tree but present on disk is classified NEW (`git ls-tree HEAD -- <path>`
    empty against a resolvable HEAD is the falsifiable test), while genuinely unknown provenance — git
    unavailable, no resolvable `HEAD`, a dateless shallow clone — still fails open, because a file
    whose age cannot be established must never block a commit. #0369 then made the classification the
    same inside a worktree's pre-commit hook as from a shell. What remains true, and is why §3.3a
    states MEASURED counts and §15 runs the counter explicitly: a green lawcheck run is still not
    proof, since `--new-only` reports an already-over-cap module only when it grows, and the hook lints
    the working tree, not the index.
16. *(RESOLVED: the model, its module and its planner-table entries were deleted with the VM
    migration, vm_implementation.md D3; nothing in `src/` names it. The item is the record.)*
    **`prelude_derivation` is a registered model with no genre and no test of its own class** — found
    2026-08-06 while ruling §4.2's `resolve_total_bars` deletion, and NOT a step-2 defect. No
    `data/genres/*.yaml` carries `form: prelude_derivation`, so it is reachable only by an explicit
    `--form prelude_derivation`, yet it is in the registry, in `_LENGTH_DEBT_MODELS`, and holds
    `_FORM_DEFAULT_MIN_BARS` 16 and `_FORM_DEFAULT_BARS_RANGE` (36, 44) with a comment recording that
    the operator wants ~40 bars. It implements the 2026-07-21 derivation-ledger ruling — *borrow and
    transform previous ideas, a per-bar ledger with memory* — so it is not dead by intent, only
    unrouted. *Triage: a finding, and its own session. Authoring a genre for it means an audition
    (Bob, then Chaz) and retiring it means deciding a ruled design is not wanted; step 2 may do
    neither.* Step 2 only stops overstating its reach (§4.2).
17. **Does operator ruling 2026-07-06 survive the fortspinnung rework?** It says *fortspinnung has a
    natural N bars and ignores total_bars*, and it is what §4.2a's scaffolding protects. But
    `fortspinnung_circle_of_fifths.md` §2 — merged and ear-approved — describes the built Form as a
    planner-scheduled **N-bar** Form, sibling of `prelude_arch`, *"not the retired self-sizing
    'tower'"*, which *"uses the base `resolve_total_bars` (honours N)"*. A Form that honours N does
    not self-size, so the two statements cannot both govern the same engine. Today the tree runs the
    **tower** (`data/genres/fortspinnung.yaml` is still `form: figuration` + `idiom: fortspinnung`,
    and `FortspinnungModel.resolve_total_bars` still returns `emergent_total_bars`), so the older
    ruling is the one in force and step 2 respects it. **RULED 2026-08-06: the tower is to be
    excised — filed as finding #0280**, which carries the ear gate (`fortspinnung_rework.md` §6:
    one full-length piece, A minor, seed >= 1000, Bob then Chaz, no excise before approval) and the
    execution order. The question answers itself once #0280 lands: the approved Form honours N, so
    2026-07-06 does not survive it. Step 2 neither entrenches the ruling nor breaks it — §4.2a names
    #0280 as its deletion trigger instead. **RESOLVED 2026-08-14 — #0280 landed.** The VM migration
    (commit 2bf281de) deleted BOTH fortspinnung engines — the self-sizing tower and the registry N-bar
    Form — along with `data/genres/fortspinnung.yaml`, and #0280's residual sweep removed
    `length_authority` and the §4.2a scaffolding. There is no fortspinnung engine left to honour or
    ignore N, so operator ruling 2026-07-06 is moot rather than superseded. The question is closed.
18. **RULED 2026-08-06 — no module is named for a GENRE (`laws.md` M009).** A genre is data, one file
    in `data/genres/`, and composes by selecting techniques; code names techniques. The criterion is
    the ruling's own — *a technique is a technique precisely because it is usable in more than one
    genre* — and it is **usable**, not *used*, so a count is evidence for the review-gate and never a
    substitute for it (E007). **Two of this spec's own names fail it**: `prelude_arch` and
    `prelude_derivation` are Forms named after a genre (`prelude` is never an `idiom:` or a `form:`
    anywhere; the technique those genres declare is `broken_chord`). They are a *phase-bank arch* and
    a *derivation ledger*. Filed as **#0282**, with **#0281** for M009's checker and technique
    registry. **Consequence for step 2, and the only one:** those two strings appear in
    `_LENGTH_DEBT_MODELS` (§4.2 case (c)), in §4.2 case (b)'s list of the eight models still owing a
    `body_bars`, and in §12's ownership map — **they are PROVISIONAL and will move.** Whoever authors
    either model's `body_bars` derivation should expect to rename it in the same breath. Nothing else
    in this spec is affected: no module it introduces carries a genre name (`genre_length.py` names
    the concept, not a genre). *Triage: two findings, both their own sessions; step 2 neither waits
    for them nor pretends the names are stable.*
19. **RESOLVED 2026-08-07 — #0283 closed `implemented`.** The criterion was authored and recorded
    ahead of the mine, the distribution was re-derived to a population of **433**, `dominant_upper`
    was authored over its own 68 two-voice closes, and the artefact is promoted with a load-time
    gate that rejects a re-mine against a different population. The item is kept below as the
    record of what was wrong, and its numbers are historical — read §5.3 for the live ones.
    ~~**The 752-movement close population has no recorded selection criterion.**~~ §2 of
    `planner_authority_measurements.md` reports the close-length distribution over "752 movements with
    a **resolvable** final cadence" and never defines *resolvable*; the word appears twice in the tree
    and both are the claim itself. No filter over `canonical.db` reaches 752 (`is_final` gives 1221;
    with a `tHarmony` reading and a known cadence type, 1016; PAC+IAC, 974). **And §5.3's own guard is
    what makes this permanent**: `assert population == 752` plus nine statistics to ±0.005 can be
    satisfied only by a mine already tuned to hit 752, so the guard is passable only by
    confirmation-by-construction — the single thing it exists to prevent. *Triage: a finding, its own
    session, and it blocks `tools/research/mine_close_shape.py` and therefore all of step 3.* Step 2 is
    unblocked separately by §4.3 step 2's conditional draw; the criterion must be **authored and
    recorded**, never recovered by searching for a filter that happens to fit.
20. *(Historical, 2026-08-06. Today `prelude` is `form: device_schedule`, `prelude_arch` is its own
    genre and Form, and `wtc_prelude`, the five `prelude_*` sub-families, `prelude_derivation` and
    `src/figuration/` are gone.)*
    **"Prelude" names four unrelated things**, and the collision is what makes the above hard to see.
    `--genre prelude` is `figuration` + `broken_chord`; `--genre wtc_prelude` is the `prelude_arch`
    model; `--genre prelude_cadential|figural|fortspinnung|imitative|solo` are five `device_schedule`
    sub-families over the `preludes` slice; `--form prelude_derivation` is a fourth model; and
    `src/figuration/fortspinnung/prelude.py` is fortspinnung's own per-step renderer, reached by none
    of them. Nothing here is duplicated code — each is live and distinct, and the five genres differ
    in real knobs (`schedule_r`, `default_affect`). But a reader cannot infer from a `prelude_*` name
    which model runs, which is a `vocabulary.md` question and outranks any of them. *Triage: a
    vocabulary ruling, not a refactor; no code is wrong.*

---

### 17.1 Filed 2026-08-06 — the audition session

21. **#0286** `hornpipe` cannot compose a bar: metre 3/2 is in no metre table, and the guard that
    would have said so (`rhythm_split.py:84`) is in a different function from the raising subscript.
    One of the seven surviving genres.
22. **#0287** `compose.py`'s exit code is the FAULT COUNT, not a status — `main()` returns
    `total_faults`. A piece that fails entirely exits 0; a good piece with two parallel fifths exits
    2. Every unattended reading of this tool has been wrong in both directions.
23. **#0288** the close-length CDF ends in a lone outlier: 0.9977 at 6 bars then 1.0 at 15, so bars
    7-14 carry zero mass and roughly 1 piece in 430 gets a 19-bar append. Four candidates, two of
    them traps.
24. **#0289** two interior PACs in a 29-bar prelude, ruled against by the ear. Not a rule violation —
    the decoration taper passes — but they close the key they are about to LEAVE, one bar before the
    modulation, which is the phrase-stamp D017 forbids. Root cause: `broken_chord` is absent from
    `CONTINUOUS_FLOW_IDIOMS`.
25. **#0290** the quality defect, specified in §18. **The largest of the five.**
26. **D018's audit** — §16.2 above. **CLOSED 2026-09-21.** Both named entries are gone, neither by
    becoming a draw. `CONTINUO_SHARE` was retired 2026-09-15 with the refused rhythm plan.
    `CLOSE_LEAD_IN_BARS` closed `superseded` (#0386) on measurement: it is the width of the one
    measured band (2-4 bars from the close; 5-8 out non-significant), the per-movement spread a draw
    would need is UNMEASURED so there is no population, and the harmonic quantity that does have one
    is a different quantity at median 1 bar. Step 3 is not blocked on it; `ClosePlan.lead_in_bars`,
    the field that made it look like an undrawn axis, was removed in the same commit.

---

## 17a. The two second-pass rulings — both now settled

Both were ruled with a question mark and both are now decided (operator, 2026-08-05). Recorded here
because in each case the first proposal was not what shipped, and the reasoning is what stops it being
re-proposed.

### 17a.1 (#10) The eight unconverted models: a mined genre length — ADOPTED

**Proposed:** "take the average length for the genre from the corpus and add randomness off the main
seed." **Adopted, with one change to the mechanism**, and specified in §4.3b.

`GENRE_BARS_RANGE`'s tuples are authored numbers nobody measured, and the corpus can supply real ones,
so this makes every piece's length a corpus fact for the first time. The change: draw by **inverse-CDF
over the genre's own per-movement bar counts**, not mean-plus-jitter — a symmetric model over a skewed
distribution is R4b's exact objection and the reason the close length is drawn the way it is.

**And it is a better INPUT, not the conversion.** A length drawn up front is still a number decided
before the music, which every planner downstream still carves; R1's *piece length is an OUTPUT* is not
delivered by it. `_LENGTH_DEBT_MODELS` therefore stays as the list of who still owes the real thing.
§4.3b says this in the spec itself so the two cannot be conflated later.

### 17a.2 (#6, #7) Salt aliasing: no primes, no hash, no re-roll — SETTLED

**Proposed, in turn:** "make it larger?", then "just change 100 to a nearby prime?" **Neither, and
neither was needed** — the earlier recommendation in this section (a whole-tree hash re-roll) was
over-engineering for a defect with no audible failure mode, and is withdrawn.

**Primality is the wrong tool.** Aliasing is *equality of sums*: two streams are identical iff
`seed1 + salt1 == seed2 + salt2`. Magnitude cancels, and factors never enter — `Random(1000 + 101)` and
`Random(1101 + 0)` are the same stream whether or not 101 is prime. Primality defeats **modulus
resonance** (a cycle length sharing a factor with a period), which is a real problem elsewhere in this
tree — `PEER_RHYTHM_CYCLE_BARS = 7` is deliberately coprime to the swap period — and does nothing here.

**And cross-piece aliasing costs nothing.** If two salts are equal then the two seeds are equal, i.e.
the same piece. So **every possible collision is between two different axes in two different pieces**,
and same-axis-across-pieces is impossible by construction. Two consumers read one shared uniform
sequence completely differently — one draws a bar count by inverse-CDF, the other picks a key from a
list — so nothing is audible in either piece. #6 is real, inert, and now a comment beside the salts so
the alarm is not re-derived.

**The one that can bite is #7, and it is WITHIN a piece.** Two axes sharing a salt draw the identical
sequence, so one piece's two decisions move together. `SEED_FORM_TIER2_SALT = 307` was shared by the
exordium choice and the entry voice order, inert only because both sit behind flags frozen `False` —
unfreeze either without splitting and it wakes. **DONE:** `SEED_FORM_EXORDIUM_SALT = 313` is split out,
`SEED_FORM_TIER2_SALT` is now the voice-order draw alone, and `constants_form.py` carries the whole
argument above it. The change is **provably inert**: neither consumer runs while its flag is `False`,
so no stream is consumed and no output can move — no audition required. (Later, at the parts core's K10,
nvoice_parts.md S10.6 item 124: the voice-order draw, its flag `SEED_FORM_VARIES_VOICE_ORDER` and
`SEED_FORM_TIER2_SALT` were deleted -- the imitative exposition states the formation's lead cycle,
`common.imitative_parts.lead_cycle` -- again inert, the flag having been frozen `False`.)

**The six salts this spec adds are unchanged.**

### 17a.3 (#14) "Fix retroactively" — how I read it, and what I did

Items #8, #9 and #13 were pre-existing drift and are now fixed in this branch. §17's item 14 is
different: the paragraphs it names in `planner.md`, `arc_planner.md` and `cadence_planner.md` are
**correct today** and become wrong only when steps 2 and 3 land, so there is nothing retroactive to fix
in them yet. I have therefore read "fix retroactively" as *fix the drift that already exists rather than
treating it as someone else's*, and left item 14 standing as the same-commit obligation it was. Item #3
(`grammar.md`'s five missing mined-YAML entries) was **not** ruled and stays a finding; say the word and
it goes in the same sweep.

---

## 18. Spec: chord quality (#0290)

The planner emits root motion and no quality: every degree takes its one diatonic triad, so the
engine plays 8 chord types where Bach plays 18 on the same roots. This is the whole fix.

### 18.1 The rule

**Q1a — the PIECE draws its own quality profile.** A vector over the eight qualities, drawn as a
hull blend of k >= 3 movements' own profiles with the maximum weight bounded (R4e, the §6 draw
machinery). Not the pooled marginal.

**Q1b — each chord draws from the pooled `(degree, mode)` row, TILTED by the piece's profile.**
Take the row from `planner_authority_measurements.md` §8.1 (major) or §8.2 (minor), multiply each
entry by `piece_profile[q] / pooled_marginal[q]`, renormalise, draw. One draw per chord, from the
piece's own RNG stream (R4).

**Why two steps, and not one pooled table** (corrected 2026-08-06 — the first version of this spec
was a single fixed table and that was wrong). **Every quality is overdispersed across movements**
(§8.9): `major` runs p10 `.049` to p90 `.320` — a 6.5x range — at X2/df **11.94**, the same
magnitude as the lead axis's 11.35 that R4a was written for. A single table hands every piece
`major` at `.170`, which is the pooled-mean failure R4a and R5 both name: a piece that reproduces
the corpus average exactly is a piece with no identity.

The split is what keeps both facts: the **conditional shape** is the grammar and is shared (degree 5
is dominant-flavoured in every prelude), while the **overall colour** is the piece's own (one prelude
is full of diminished chords, another has almost none).

**Q2 — `dominant`-function chords take no minor-flavoured quality.**
`minor7`, `minor` and `major7` are exactly `.000` over 2,490 dominant chords (§8.3). A veto applied
before the draw, not a weight inside it.

**Q3 — consecutive CHORDS never share a quality. Not consecutive SLOTS.**

**Q4 — the final chord is a plain triad** (`major` or `minor`), 78.5% measured (§8.8). The close
engine's, not the progression planner's.

### 18.2 Why Q3 is one sentence and not three

The measurement (§8.7) is bimodal: runs of 2-4 are suppressed to about half of chance, runs of 5+ are
nearly twice chance. **Only the suppression is specified.** Operator ruling 2026-08-06: *"in practice
we have no idea when 5+ is acceptable so the rule is 2-4 running, period."* A long sustain is a
prolongation or a pedal — it has a musical reason we have not measured, and emitting one without that
reason is noise wearing the shape of a pattern.

**"Consecutive chords" and "consecutive slots" are not the same thing, and reading Q3 as slots is
false of this grid** (corrected 2026-08-07, found when the checker first met real output). A chord
spans two slots wherever a bar splits — the authored cadence V held across a barline (`cadenza_composta`)
occupies one slot per bar — so a slot-wise
reading reports one sustained dominant as three `major -> major` violations. Q3 compares **across a
chord change only**, and §18.2's own words are the justification: a chord that never changed has not
*repeated* anything, and the sustain case is the prolongation the operator ruled out of scope. The
exclusion is not a loophole: the same quality on a **different root** is still refused, and the
checker ships that fixture.

**Q3 also needs one slot of LOOKAHEAD, because two branches do not draw.** The forced and secondary
dominants are authored major triads (the B2 leading-tone contract) and are not mineable against their
roots — a secondary dominant's root is not a degree of the local key. A drawn `major` landing
immediately before one is a repeat the draw had no way to see. `draw_quality` therefore takes a
`forbid` set and `_resolve` passes the next authored quality where it knows it. Fixed at source, not
by relaxing the checker.

> **KNOWN CONSEQUENCE, and it is a live question rather than a defect (2026-08-07).** Q3 is a hard
> veto, and §8.7 measured a soft suppression — same-quality runs of 2-4 occur at 0.54-0.73x chance,
> not at zero. A veto is therefore *stronger* than the measurement, and it **systematically demotes
> whatever the preceding degree favours**: degree 1 follows degree 5, degree 5 is `dom7` .579, so
> `dom7` at degree 1 falls from the tilted row's rank 1 to realised rank 3. **The realised marginal of
> a Q3-constrained walk is not the tilted row**, so §18.4's Q1 test asserts support and top-three, not
> top-one — an exact-rank assertion would encode this as the expectation.
>
> **RULED 2026-08-07: Q3 is a WEIGHT, not a veto.** Down-tilt the previous quality to the measured
> suppression (§8.7 gives 0.54-0.73x across run lengths 2-4; use ~0.6x) rather than zeroing it.
>
> Two reasons, and the second is the binding one. It matches §8.7, which measured suppression and not
> absence. And **a hard veto is a fixed rule where the corpus gave a distribution, which is what D018
> forbids** — the law would have been violated by its own spec three sections later. The operator's
> "the rule is 2-4 running, period" ruled the *5+ clause* out of scope; it never ruled the 2-4 half a
> prohibition, and transcribing it as one was mine.
>
> The marginal distortion goes with it: the realised histogram returns toward the tilted rows, so
> §18.4's Q1 test may tighten from top-three once the weight lands. Do not tighten it before
> measuring what the weight actually yields.
>
> **NOT IMPLEMENTED (re-checked 2026-12-07).** The code carries no weight: Q3 is still a veto in
> `planner.quality_draw.draw_quality`, zeroing `previous` and `forbid` outright. What changed is
> that the veto now YIELDS (quality_layering Phase A): when the hard vetoes leave a palette that Q3
> would empty, the Q3 vetoes are dropped and the repeat is LC-forced, which the checker exempts.
> The ~0.6x weight this ruling asks for remains owed; §18.3 describes the mechanism as built.

**Forbidding 2-4 forbids 5+ by construction**, because a run of five is reached only by passing
through a run of two. So Q3 needs no upper clause and no run-length counter: a rule about the
*previous chord alone* delivers the whole of the measured suppression. If a sustain is ever wanted it
must be entered deliberately, as a decision with its own reason, and Q3 amended then.

### 18.3 Mechanism

Draw from the table with the previous chord's quality **zeroed and the remainder renormalised** —
not draw-and-retry. One draw, no attempt bound (L011), deterministic per seed.

```python
# src/planner/quality_draw.py (as built, re-checked 2026-12-07)
def draw_quality(*, degree: str, mode: str, previous: str | None, function: str,
                 profile: dict[str, float], table: QualityTable,
                 rng: random.Random, span: Fraction, forbid: frozenset[str] = frozenset(),
                 avoid: frozenset[str] = frozenset()) -> str:
```

`degree` is the diatonic degree as a string `"1"`..`"7"` (asserted); `table` is the mined quality
table; `span` is the chord's length in the note stream; `forbid` is the next authored slot's quality
(§18.2's lookahead); `avoid` is the softest preference layer (the raised sixth, toccata.md §6l.11).

Order: take the pooled row for `(degree, mode)`; tilt it by the piece profile (Q1b); then the
**hard** vetoes, never yielded — every quality outside the locally-complete palette for
`(mode, degree)`, the unemittable qualities, Q2's set when `function` is `dominant`, and every
seventh-bearing quality when `span <= MIN_SEVENTH_SPAN`; then the **soft** Q3 veto — zero `previous`
and `forbid` — which YIELDS when it would empty the row, leaving an LC-forced repeat; then `avoid`,
which yields first; renormalise; draw.

`profile` is the piece's own vector from Q1a, drawn once and stamped on the plan — the
drawn-once-and-stamped pattern, so every chord in a piece is tilted the same way and the piece has
one harmonic colour rather than a fresh one per bar.

**If the HARD vetoes leave no mass, throw**, naming degree, mode, function, the row and the hard
vetoes (as built; Q3 yields rather than reaching this throw).
That is a genuine dead end — a degree whose whole distribution is one vetoed quality — and it is a
fault in the table or the veto, never something to paper over with a default (L021). No measured row
in §8.1 or §8.2 is concentrated enough to reach it: the most extreme cell is `.721`.

### 18.4 The checks

* **Q3 is falsifiable and cheap**: no two adjacent CHORDS in `HarmonicGrid` share a quality across
  a chord change (§18.2: a sustained chord spanning two slots repeats nothing), exempting an
  LC-forced repeat, an applied-dominant pair and a pair neither of whose slots drew
  (`quality_invariants.check_no_repeated_quality`, `_is_lc_forced`). Ships
  with a reject fixture — a hand-built grid with `dom7 → dom7` — which it must refuse.
* **Q2 likewise**: no `dominant`-function slot carries `minor7`, `minor` or `major7`.
* **Q1 is a distribution test, not a value test** (`planner_authority.md` §7): compose N seeds and
  compare the realised quality histogram against §8.1/§8.2 — spread as well as centre. A generator
  that emits the modal quality every time passes a mean test and fails this one.

### 18.5 What this does NOT do

`HarmonicSlot` already carries `chord_pcs: frozenset[int]` and a `numeral` field documenting
`"V/V" = secondary dominant`, so **no data-model change is required** — the plan can already express
every quality in the table. Only `plan_figuration_progression` changes: it walks degrees today and
must draw a quality alongside each one.

Nothing here touches root motion, span structure, cadence placement or length. Those are #0289,
#0290's span half, and steps 2-3, and they stay separate.

