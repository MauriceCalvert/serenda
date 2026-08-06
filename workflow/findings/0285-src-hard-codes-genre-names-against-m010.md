---
id: 0285
slug: src-hard-codes-genre-names-against-m010
severity: medium
disposition: open
scope: src/subject_generator/kopfmotiv_viewpoints.py, src/surface/surface_dance.py, src/
rules: [M010, E007]
blocked_by: []
---

# `src/` hard-codes genre names, and deleting the tests that exercise it would hide that

`laws.md` **M010** (2026-08-06) forbids code from hard-coding a genre. The commit that introduced it
cleared `tests/` of the genres culled from `data/genres/`. **The engine was not swept**, and at least
two constructs in `src/` are keyed by genre name.

This finding exists because of how it was found. Five test files name a culled genre and were
**deliberately not deleted**:

| file | literal |
|---|---|
| `tests/sg_kopfmotiv_test.py` | `genre_type="fugue"` |
| `tests/sg_kopfmotiv_viewpoints_test.py` | `profile_for_genre(genre_type="fugue")` |
| `tests/sg_objective_test.py` | `genre_type="fugue"` |
| `tests/subject_independence_floor_test.py` | `genre_type="fugue"` |
| `tests/surface_dance_test.py` | `RHYTHM` must contain `"gavotte"` |

None of the five is broken by the cull, because none reads `data/genres/`. They address **src
constants**:

- `src/subject_generator/kopfmotiv_viewpoints.py:202` defines `FUGUE_PROFILE` (and an
  `INVENTION_PROFILE` beside it), selected by `profile_for_genre(genre_type: str)` at line 224. A
  function keyed by genre name, returning a per-genre constant, is the violation M010 names.
- `src/surface/surface_dance.py:29,35` defines the surface-rhythm table `RHYTHM` with keys
  `"gavotte"`, `"bourree"`, `"sarabande"` and other dance names.
- `src/planner/formal_planner.py:70-93` — **`GENRE_BARS_RANGE` and `GENRE_MIN_BARS` are keyed by
  genre name**, and four of the keys name genres culled on the day M010 landed: `fugue`, `chaconne`,
  `fortspinnung`, `fantaisie_canon`. Added 2026-08-06.

  **Ruled: the authored tables are NOT exempt.** M010's three exemptions are technique names, corpus
  labels and rejection fixtures; these are none of the three. `fugue`, `chaconne` and
  `fantaisie_canon` are genres, and while `fortspinnung` *is* a technique under M009, here it is used
  as a **genre key**, which is the reading that governs. Being sanctioned by
  `planner_authority_specs.md` §4.3b does not exempt them either — that spec already calls the table
  transitional and shrinking to empty as genres are mined, so the law and the spec agree on the
  destination.

  **The four culled entries are dead and should simply go**: both tables are read through `.get()`
  with a form default, and a culled genre cannot be composed at all, so removing them changes no
  behaviour. **The three survivors — `invention`, `prelude`, `minuet` — stay**, and are the
  enumerated M010 debt here: each is load-bearing until its genre is mined into `genre_length.yaml`
  or its model authors a `body_bars`, at which point §4.3b's own shrink-to-empty rule deletes the
  entry rather than this finding. `_FORM_DEFAULT_MIN_BARS` and `_FORM_DEFAULT_BARS_RANGE` are keyed
  by **form**, not genre, and M010 does not reach them.

**Deleting those five tests would have removed the only observation of the src violation while
leaving the violation in place**, which is the opposite of what M010 is for. They are kept
deliberately, and this finding is the record of why — so a later sweep does not "clean" them and
close the hole silently.

## The review-gate this turns on (E007)

Whether a dance name in a *surface rhythm table* is a genre or a technique is exactly the judgement
M010 sends to a review-gate. A gavotte rhythm is arguably a **technique** — a rhythmic figure usable
by any genre that wants it — in which case `surface_dance.py` is legal and only its *name* is
suspect. `FUGUE_PROFILE` is harder to defend: a kopfmotiv profile *for the fugue genre* is a genre's
private code, which is M010's core case.

`src/corpus/tools/canonical/interpret_class.py:36` carries a third list of dance names, and that one
is **exempt**: it classifies `canonical.db` rows, which is the corpus namespace, not `data/genres/`.

## Repro

```
grep -rn "FUGUE_PROFILE\|def profile_for_genre" src/
grep -rn '"gavotte"' src/
```

Then sweep `src/` for the full set. **Do not sweep by grep alone** — the earlier count of "genre
references in src/" was inflated by technique words (`fortspinnung`, `pedal`, `dialogue`, `canon`,
`arioso` all name techniques and are legal under M009/M010) and by prose in comments and docstrings.
The scan must read operative string literals, not text, and a human must classify each.

## Resolution shape

1. **Sweep `src/` for operative genre-name literals**, excluding docstrings and comments, and
   excluding the technique vocabulary and the corpus namespace.
2. **Per site, decide (E007)**: technique — rename and keep; genre — the per-genre constant moves
   into `data/`, where a genre is allowed to declare its own profile.
3. `profile_for_genre` is the first candidate: a genre-keyed dispatch over two constants is the
   shape M010 forbids, and the two profiles look like genre YAML data.
4. The five tests above are then re-pointed or deleted with their src construct, not before.

## Why `medium`

Nothing fails. This is coupling, and it is narrower than it first looked once the technique words
and the corpus namespace are excluded.

## Related

- `laws.md` **M010** — the law.
- **#0284** — the 30 test files that hard-code a *surviving* genre. Same law, the `tests/` half.

## Resolution

<!-- Fill on completion: the swept sites, the per-site classification, and where each landed. -->
