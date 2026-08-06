---
id: 0284
slug: thirty-test-files-still-hard-code-a-genre-against-m010
severity: medium
disposition: open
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

## Resolution

<!-- Fill on completion: per-file, parameterised or deleted, and why. -->
