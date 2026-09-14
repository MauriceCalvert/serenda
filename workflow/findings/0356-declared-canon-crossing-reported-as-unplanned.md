---
id: 356
slug: declared-canon-crossing-reported-as-unplanned
severity: medium
disposition: implemented
scope: checker.crossing, canon.canon_map, driver_spans
rules: [L004]
blocked_by: []
---

## Problem

`data/canon/presets/third_accompanied.yaml` and `fifth_accompanied.yaml` declare
`crossing_exempt: true` -- the L004 "intentional and marked" clause, and the whole reason those two
canons may ride one keyboard body (R-4). The flag never reaches the checker. It is read once, at
LOAD, by `canon_spec_refuse._refuse_crossings` (the R-4 refusal), is not a field of `CanonSpec`, and
dies there. The checker's exemption comes from a different place entirely.

So the pair crosses exactly as the preset says it will, and every crossing is reported as
`voice_crossing ... (unplanned crossing, L004; hand identity lost, #0015)`.

## Repro

```
compose.cmd --genre canon_third_accompanied --home-key C --seed 1000 --no-pdf
```

24 warnings, 6 of them `voice_crossing` between the two strict voices (and one `voice_unison`).
`canon_fifth_accompanied` reads 13 with 4 crossings. `canon_engine` (an octave pair, no crossing)
reads 4, and the distinct-body `canon_contrary_accompanied` reads 10 with none -- distinct bodies are
never flagged, per L004.

**Those counts are STALE and do not reproduce (re-measured 2026-09-14).** They were taken at
`55af8e76`, before `85e00576` (#0355) changed where the image is seated -- and a crossing is a
register relation, so re-seating the pair moved them. At the current tip the same command reads **10
warnings, 4 of them `voice_crossing`, no `voice_unison`**, and `canon_fifth_accompanied` reads **3
warnings with NO crossing at all**. So the incidence is seat- and seed-dependent and much smaller
than filed; the wiring gap itself is static and was confirmed unchanged. `canon_contrary_accompanied`
still reads no crossing (distinct bodies, as L004 says).

## The map (measured)

- The checker reads `PieceSpan.crossing_exempt` (`checker/piece_checker_faults.py:25`) at
  `piece_checker_crossing.py:131` (crossing) and `:163-164` (unison).
- The **only** writer of `crossing_exempt=True` is `driver_spans._plan_spans`, on ENTRY spans, and
  only when `plan.entries` is non-empty.
- `CanonEngineModel.build_spans` returns `PlanSpans(entries=[], ...)`, as does `CanonModel`. A canon
  plan yields `figuration@N` and `cadence@N` spans only, neither exempt. So no canon can ever be
  exempted, however its preset is written.
- `harpsichord3` binds all three voices to one `harpsichord` body, so
  `_shared_body_pair_selector` keeps every pair in scope.

## Why now

Before #0354 the keyboard pair was seated an authored octave apart and did not cross, so the flag
being inert cost nothing. #0354 seats the pair by the preset's own map -- a third or a fifth apart,
in one register, crossing -- which is the point, and it is what makes the missing wiring visible.

## Not an E010 blocker

`voice_crossing` and `voice_unison` are deliberately excluded from `TWO_VOICE_HARD_ERROR_KINDS` /
`PAIR_GATE_HARD_KINDS`, so they are warnings. All seven engine canons compose 0-error.

## The open design question (why this is a session, not a patch)

WHICH region is exempt? The strict body only, or the appended close too? Does the free bass's pair
with each strict voice inherit it (it should not -- the bass is not invertible against the pair)?
`driver_spans` hardcodes the exemption to entry spans, so the answer needs a span the canon model can
emit and a `CanonSpec` field to carry the preset's declaration into it. Files that would change:
`common/domain_canon.py` (the field), `canon/canon_spec_parse.py` (read it),
`composition_model/canon_engine_model.py` (emit the region), `driver_spans.py` (stop assuming
entries), and `docs/Tier4_Specs/piece_checker.md` + `docs/Tier1_Normative/grammar.md`.

## Also exposed

`data/genres/canon.yaml` (the shipped v1 canon) binds the two-voice `harpsichord` consort, so its
pair is shared-body too; its v1 `canon:` block cannot carry `crossing_exempt` at all. R-4 does not
fire there only because its level gap is a whole octave (`seatable`).

## Resolution

The declaration now has two readers instead of dying at load, and the checker's exemption is
PAIR-SCOPED so it cannot swallow the free bass.

- `CanonSpec.crossing_exempt` carries the preset's flag (parsed in `canon_spec_parse`), and
  `canon_spec_refuse._refuse_crossings` reads it from there rather than from the raw mapping -- one
  fact, one source (L017).
- `canon_map.image_pairs` / `planned_crossing_pairs`: the image voice pairs, and those of them the
  preset declares planned. They live with `pair_crossing_class`, the other crossing-class predicate.
  A `free` voice is never among them, which is the whole point -- the accompanied canon's bass is
  composed against the pair, not derived from it.
- `CanonEngineModel.build_spans` puts them on `PlanSpans.crossing_exempt_pairs`; the planner carries
  them to `FormalPlan`; `driver_spans._plan_spans` stamps them on the FIGURATION (body) spans. The
  body boundary is deliberate: the appended close is composed, not derived, so the images'
  invertibility does not hold across it and a crossing there is still unplanned.
- `PieceSpan.exempt_pairs` (`frozenset | None`) and a pair-aware `exempt(t, va, vb)` in
  `piece_checker_crossing._persistent_relation_faults`. `None` exempts every pair, which keeps the
  imitative ENTRY span's meaning exactly as it was -- an entry is the whole texture rearranging
  itself -- so every non-canon genre's span grid and verdict are unchanged by construction.

**Verified.** `canon_third_accompanied --home-key C --seed 1000`: 10 warnings -> **6**, the 4
`voice_crossing` gone, 0 errors, and **10 bars / 186 notes unchanged** -- a checker fix must not move
a note. The two `parallel_perfect` faults against voice 2 (the free bass) survive, which is the pair
scoping working on a real piece rather than in a fixture. Controls unchanged:
`canon_fifth_accompanied` 3 warnings / 205 notes, `canon_contrary_accompanied` 3 / 192,
`prelude_arch` 4 warnings with no crossing among them. 135 targeted tests pass; lawcheck clean.

Falsifying fixtures (`tests/piece_checker_test.py`): `check_exempt_pairs_excuses_only_the_named_pair`
puts three shared-body voices in a span declaring only `(0, 1)` and requires `(0, 2)` to STILL be
flagged -- it fails against the over-broad exemption this finding would otherwise have installed;
`check_exempt_pairs_none_still_excuses_every_pair` is its contrast on identical notes.

### Answers to the open design question

- **Which region?** The body, not the close. The exemption holds exactly where the strict derivation
  does.
- **Does the free bass inherit it?** No -- `image_pairs` excludes `kind: free`, and the fixture above
  is the guard.
- **Widened beyond crossing:** `_check_voice_unison` (#0325) already shared `crossing_exempt`, so a
  canon's images may now also meet at a unison inside the body. That is right for the same reason --
  a pure mirror at `level: 0` passes through its axis by construction -- but it is a real widening,
  recorded here rather than left to be discovered.

### Still open, not folded in

`data/genres/canon.yaml` (the v1 canon on a shared-body 2-voice `harpsichord`) cannot declare
`crossing_exempt` at all -- its v1 block is `{distance_bars, interval_semitones}`, so
`translate_v1` leaves the new field default-False. R-4 does not fire there because its level gap is a
whole octave (`seatable`), so nothing is broken today; whether the v1 form should be able to declare
it is a question for whoever decides that genre's future (#0363 asks the same of it).
