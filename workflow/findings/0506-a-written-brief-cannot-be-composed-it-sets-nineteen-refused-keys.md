---
id: 506
slug: a-written-brief-cannot-be-composed-it-sets-nineteen-refused-keys
severity: high
disposition: open
scope: brief.brief_dump (the .brief writer), brief.brief_keys (the input allowlist), brief.brief_resolver_genre (the retired-field guard)
rules: [L021]
blocked_by: []
---

# Every `.brief` this system writes is refused as input, on nineteen keys

## Problem

`brief_dump` serialises the RESOLVED brief field for field, and the resolver refuses eighteen of
those fields plus one retired name. So the `.brief` beside every piece -- documented as "a
faithful, reproducible snapshot" in `brief_dump`'s own module docstring -- cannot be composed.

```
.venv\Scripts\python.exe tools\compose.py --genre prelude --seed 34 --no-pdf --out output\x
.venv\Scripts\python.exe tools\compose.py output\x\prelude_Eb_34.brief --no-pdf --out output\y
```

The second command refuses twice over, in order:

1. `genre YAML/brief uses the retired field 'composition_model:'; rename it to 'form:'`
   (`brief_resolver_genre`, the Phase-0 hard migration with no alias window). The dumper still
   writes it because `ResolvedBrief` still CARRIES that name -- the field was renamed at the input
   layer and kept at the resolved layer, and the dumper speaks the resolved vocabulary into a file
   that is read as input.
2. With that line removed, `assert_known_keys` refuses eighteen more:
   `answer_key_path, canon_spec, contour, deploy_exchange, deploy_mirror_stretto, draw_offset,
   drawn_subject, ground_degrees, implied_polyphony, interval_vocabulary, mode, notes_per_bar,
   pseudo_third_voice, rhythmic_archetype, schedule_bars, sequenceability_weight, subject_key_path,
   tempo_bpm` -- "key(s) that no reader reads".

Both refusals are correct as written. The defect is that the writer and the reader disagree about
what a `.brief` IS, and nothing tests the round trip.

## Why it matters

* The `.brief` is written TWICE per compose, the second time specifically so a refused piece still
  names the subject it drew and "reproduces" (D003, #0377). It does not reproduce.
* It is the only record of what actually drove a piece. A record that cannot be replayed is a
  record whose claims cannot be checked.
* It silently voids the premise of other work. #0478 was filed on the belief that a re-compose from
  a `.brief` reads its `metre` and silently re-draws it; a re-compose does not get that far. (That
  finding's own defect is real and was fixed on its other evidence -- a hand-written brief.)

## The design question this needs a session for

Three of the nineteen are different in kind, and the answer is not uniform:

* **`composition_model`** is a pure renaming leak: the dumper should write `form:`, or
  `ResolvedBrief` should finish the rename. One line either way, but it decides whether the
  resolved layer keeps a retired vocabulary.
* **DRAWN values** (`drawn_subject`, `tempo_bpm`, `mode`, `subject_key_path`, `answer_key_path`,
  `notes_per_bar`, `contour`, `rhythmic_archetype`, `interval_vocabulary`, ...) are the seed's own
  output. Making them legal input keys would let a brief CONTRADICT its seed, which is a much
  larger ruling than it looks -- it is the difference between a brief that says what to compose and
  one that says what was composed.
* **Genre knobs the resolver merges from the genre file** (`deploy_exchange`,
  `deploy_mirror_stretto`, `ground_degrees`, `implied_polyphony`, `pseudo_third_voice`,
  `sequenceability_weight`, `schedule_bars`, `canon_spec`, `draw_offset`) are legal in a GENRE YAML
  and not in a brief. Whether a brief may override them is a per-knob call.

So the fork is: either the dumper writes an INPUT brief (dropping everything the seed derived, which
makes the file reproducible only together with its seed -- which it already carries), or the
allowlist grows to admit what the dumper writes, which turns the brief into a full override surface.
The first is much the smaller change and keeps the seed authoritative; it is not this session's call.

Whichever way it goes, the round trip must be **tested** -- compose, re-compose the written
`.brief`, and assert the `.note` is byte-identical. There is no such test today, which is why a
snapshot nobody could load survived a rename.

## Related

- #0478 (the metre/subject-length pins): its fix stands, its `.brief` round-trip premise does not.
- `publish.cmd` re-composes a published piece; whether it goes through the `.brief` or re-runs the
  original invocation should be checked while fixing this, because one of those two is broken.
