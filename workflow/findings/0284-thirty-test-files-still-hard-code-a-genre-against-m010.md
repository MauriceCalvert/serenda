---
id: 0284
slug: thirty-test-files-still-hard-code-a-genre-against-m010
severity: medium
disposition: wontfix
scope: tests/
rules: [M010, E007]
blocked_by: []
---

# Thirty test files still hard-code a genre, and M010 forbids it

`laws.md` **M010** (operator ruling 2026-08-06) forbids code from hard-coding a genre, and says so
of test code explicitly. The commit that introduced M010 also culled `data/genres/` from 50 files to
7 and deleted the **39** test files that named a culled genre — they were already broken. **Thirty
more remain**: they hard-code only genres that survived the cull, so they still pass, and they are
violations all the same. This finding is the enumeration M010 calls for ("existing violations are
enumerated and cleared under their own finding, not grandfathered by date").

**A note on how the 39 were found, because the first count was 30 and it was wrong.** The first
sweep matched `genre=` / `--genre` / `occasion=` positions and missed every genre name held in a
data structure — `tests/compound_metre_dance_test.py` carried `("passepied", (3, 8))` in a
parametrize table, and eight more files were the same shape. A second sweep over **operative string
literals** (AST constants, docstrings excluded) found the remaining nine. Anyone re-running this
enumeration should scan literals, not assignment syntax; and should exclude docstrings, or prose
mentioning a genre reads as a violation.

They pass today for one reason: `invention`, `minuet`, `prelude`, `canon`, `bourree`, `sarabande`
and `hornpipe` happen to be the seven that survived. The next roster change rediscovers them exactly
the way this one did — 30 files failing for a reason having nothing to do with what they assert.

## The thirty

Each names one or more of the seven surviving presets in `genre=` / `--genre` / `occasion=` position.

| file | preset(s) named |
|---|---|
| `tests/annotation_engrave_test.py` | invention |
| `tests/archetype_steer_test.py` | invention |
| `tests/canon_invariant_test.py` | canon |
| `tests/compass_overlap_test.py` | invention, minuet |
| `tests/compose_output_flags_test.py` | invention |
| `tests/exordium_recipe_test.py` | invention |
| `tests/exordium_unusual_shapes_test.py` | invention |
| `tests/figtrade_density_test.py` | prelude |
| `tests/figuration_test.py` | invention, prelude |
| `tests/figuration_trading_test.py` | prelude |
| `tests/formal_planner_test.py` | invention |
| `tests/gait_test.py` | minuet |
| `tests/humaniser_port_test.py` | minuet |
| `tests/idiom_fingerprint_test.py` | prelude |
| `tests/melody_core_test.py` | minuet |
| `tests/midi_writer_port_test.py` | minuet |
| `tests/note_writer_contract_test.py` | minuet |
| `tests/periodic_circle_of_fifths_test.py` | minuet |
| `tests/periodic_fortspinnung_test.py` | minuet |
| `tests/periodic_test.py` | minuet |
| `tests/publisher_bundle_test.py` | prelude |
| `tests/render_outputs_test.py` | minuet |
| `tests/sg_generate_test.py` | invention |
| `tests/sg_gestures_test.py` | invention |
| `tests/sg_kopfmotiv_test.py` | invention |
| `tests/sg_objective_pair_test.py` | invention |
| `tests/sg_transform_test.py` | invention |
| `tests/subject_source_port_test.py` | invention |
| `tests/tempo_term_test.py` | invention, minuet |
| `tests/tracer_test.py` | invention |

## Repro

```
grep -rlE "genre[\"']?[ ]*[:=][ ]*[\"'][a-z_0-9]+[\"']|--genre[ =][a-z_0-9]+" tests/
```

Then classify each hit against M010's three review-gate exemptions. The two that matter here:
`tests/corpus/` and `tests/analysis/` name **corpus** genre labels — `canonical.db`'s `genre`
column, carrying `ciacona`, `concerto`, `sonata`, `suite` — which is a different namespace and
**exempt**; and a deliberately-invalid name in a rejection fixture (`no_such_genre`,
`nonexistent_preset`, `badmodel`) is legal and required. Seven files are exempt on the first ground.
**The classification is E007, not the grep**: the grep finds candidates, a reader decides.

## Resolution shape

M010 gives two outcomes and they are not interchangeable — the choice is per file, and it is the
whole work of this finding:

1. **Take whatever the roster offers.** A test using a genre as a *vehicle* to reach the engine —
   `melody_core`, `midi_writer_port`, `note_writer_contract`, `tracer`, `render_outputs`,
   `humaniser_port`, `annotation_engrave` — does not care which genre it composes. It should
   parameterise over `data/genres/*.yaml`, or take one as a fixture, and then it survives any cull.
   This is the majority.
2. **Delete.** A test that cannot be written without naming a particular genre is testing the genre,
   not the engine (M010's own words), and is deleted rather than repointed.

Some are genuinely the second kind and should not be quietly converted to the first:
`periodic_circle_of_fifths_test` and `gait_test` may be asserting something true of the *minuet*
rather than of the periodic Form, and `canon_invariant_test` may be asserting something true of the
`canon` genre rather than the canon technique. Deciding which is which is the review-gate; a blanket
parameterisation would silently turn a genre assertion into a false claim about every genre.

## Why `medium` and not `high`

Nothing is broken. Every one of the 30 passes today, and will keep passing until the roster moves
again. The severity is the coupling, not a failure.

## Related

- `laws.md` **M010** — the law this enumerates against.
- **#0285** — the `src/` half. Five further test files name a culled genre and were deliberately
  **kept**, because what they address is a src constant keyed by genre name (`FUGUE_PROFILE`, the
  `surface_dance` RHYTHM table) rather than a `data/genres/` preset. Deleting them would have hidden
  the src violation.
- **M009** (module naming, landing on another branch) — the sibling law. Same principle: a genre is
  data, code names techniques.

## Progress — findings-drain 2026-08-25 (10 converted; E007 cases left for the operator; kept OPEN)

List reconciled first: **13 of the finding's 30 files are gone** on current master
(`archetype_steer`, `exordium_unusual_shapes`, `figtrade_density`, `figuration`,
`idiom_fingerprint`, `melody_core`, `periodic_circle_of_fifths`, `periodic_fortspinnung`, and the
five `sg_*`), and `formal_planner_test` already uses an opaque `_GENRE = "placeholder_genre"` — so
it was never a violation. The 17 that remain were classified per M010's two outcomes plus the E007
technique exemption.

**A shared fixture was built:** `tests/genre_fixture.py` — `a_composable_genre()` returns one
genre drawn purely from `data/genres/` (no genre name in the module or its callers), the
cull-surviving vehicle M010 asks for. Import as `from tests.genre_fixture import
a_composable_genre`.

**Converted (vehicle → fixture), each re-run green:**
`tracer_test`, `annotation_engrave_test`, `compass_overlap_test`, `compose_output_flags_test`,
`exordium_recipe_test`, `humaniser_port_test`, `midi_writer_port_test`, `note_writer_contract_test`,
`publisher_bundle_test`, `subject_source_port_test` — 10 files. Where a test threaded the genre into
an output stem (`minuet_C_42.mid`) the genre is bound once and the stem rewritten `f"{g}_C_42..."`;
where it round-tripped the literal (`assert loaded["genre"] == "prelude"`) it now asserts against
the injected value.

**Kept, E007-cleared (technique, not genre — justification comment added in-file):**
- `canon_invariant_test` — asserts the canon INVARIANT (comes mechanically derived from the dux),
  which IS the canon technique; no other genre exhibits it. *(Note: this test is a **pre-existing
  RED on master** — a canon-compose `chord_not_stated`/strictness failure, docstring-diff-only from
  me; unrelated to M010 and outside this finding.)*
- `duetto_devices_test` — asserts the duetto's double-counterpoint devices (stretto, invertible
  counterpoint), techniques the duetto is the one genre built to exhibit.
- `canon_lock_test` — the `"canon"` literal is a malformed-block **rejection fixture** value,
  M010-exempt.

**Genuinely genre-coupled — E007 decisions LEFT FOR THE OPERATOR** (converting them manufactures a
false claim, which M010 and this finding forbid; they test an engine path only one genre/Form
reaches, so they are keep-as-probe or narrow-parameterise, not blanket-swap):
- `figuration_trading_test` — the figure-trading path needs the prelude's `device_schedule`
  (`schedule_type`); a generic genre raises "device_schedule model needs schedule_type".
- `render_outputs_test` — two path-stem tests ARE vehicles, but they share a helper with
  `check_score_render_sounds_the_trill`, which asserts a minuet-specific final-PAC trill. Split the
  helper or keep as the minuet probe.
- `tempo_term_test` — exercises affect-vs-explicit-tempo precedence; only `invention`/`prelude`
  lack an explicit genre `tempo:`, so the fixture's `bourree` (tempo 126) defeats the assertion.
- `gait_test`, `periodic_test` — minuet as the **periodic probe** (`periodic_probe.md`), with
  3/4-metre and symmetric-binary assertions that are minuet-specific. The finding names these two
  as the review-gate.

**Newer M010 test-violations found beyond the finding's enumeration** (documented, not converted —
this finding is bounded to its own list; recommend a follow-up sweep): `compose_affect_flag`,
`compose_brief_output`, `compose_consort_flag` (duetto), `device_schedule_{figure_overlay,gather,
plan_tree}` (Form-coupled), `annotation_build` (asserts a specific resolved triple), `score_title`,
`mined_refusal_gate` (genre-specific attribution by design, #0292).

**Disposition kept `open`:** the vehicle half is done, but the genre-coupled decisions above are
the review-gate this finding says is the operator's, and the newer-set sweep remains.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
