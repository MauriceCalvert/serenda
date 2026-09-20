---
id: 478
slug: a-brief-stated-metre-or-subject-length-is-silently-ignored-where-the-genre-draws-it
severity: medium
disposition: implemented
scope: brief.brief_resolver_metre, brief.brief_resolver_subject_length, composition_model.device_schedule_model
rules: [L021]
blocked_by: []
---

# A brief-stated metre or subject length is silently ignored where the genre draws it

## Problem

Two brief keys are accepted and do nothing on the genres that draw them -- the "input that looks accepted
and does nothing" failure `tools/compose_brief_args.py` exists to refuse:

* **`metre`.** `brief_resolver_metre.metre_palette` treats the merged `metre` as the metre of a genre with
  NO figure pool. Where the genre has one (`prelude`, `toccata_prelude`, `prelude_arch`), the seed draws
  from the pool and a brief's `metre: [2, 4]` is never read.
* **`subject_length_bars`** on a device_schedule genre. `brief_resolver_subject_length` returns the
  model's `declared` length when the brief states one; `DeviceScheduleModel.resolve_knobs` supplies an
  inert 1 regardless of the brief, so a brief's value is dropped.

Every `.brief` a compose writes states both, so a re-compose from a `.brief` (`publish.cmd`) reads them
too: the pinned metre is re-drawn from the seed, which reproduces it only while the palette is unchanged.
When the palette changes -- as on 2026-09-17, when the prelude's close filter unlocked 2/2 and 9/8 -- a
re-compose silently draws a different metre than the `.brief` says, and only the note-identity check
catches it.

## Repro

`compose --genre prelude --seed 34` writes a `.brief` naming its drawn metre. Edit that metre to another
pool metre and re-compose from the file: the piece keeps the seed's metre.

## Fix sketch

A ruling first: should a brief PIN these on a drawing genre (then the pin must still pass the close
filter -- `final_coverage.final_drawable` -- and be refused, naming the gap, when it does not), or be
refused outright as meaningless there? Either way, never silently ignored.


## Resolution (2026-09-20)

**A stated value is PINNED where the Form reads it and REFUSED where nothing does -- never silently
ignored.** That was the ruling this finding asked for, and it is the same rule in both halves: the
brief is an input document, so a key it sets either decides something or says so.

### `metre` pins

`resolve_metre` now takes the raw `brief` beside `merged` and returns the stated metre when there is
one, held to `metre_palette` -- the pool, intersected with the peer-rhythm profile, less
`metre_exclude`, then narrowed to the metres whose Bach final can be drawn for this mode, running
value and voice count. A metre outside that set is refused HERE, naming the palette, never replaced
by a draw (L021):

```
the brief pins metre 8/4, which this genre cannot compose in: it offers [(2, 2), (2, 4), (3, 4),
(3, 8), (4, 4), (6, 8), (9, 8)] for a major 2-voice piece closing at 1/16
```

Confirmed on the prelude at seed 34: with no `metre` key it draws 9/8 (23 bars, 536 notes) and is
byte-identical to the inline `--genre prelude --seed 34` compose; with `metre: [3, 4]` it composes
in 3/4 (23 bars, 392 notes, 0 errors). The CLI sets no metre, so every inline compose is untouched.

A Form that follows a model piece (`CompositionModel.pinned_metre`, the solo line) composes in that
piece's metre and `resolve_metre` is never reached, so a brief contradicting it is refused at the
call site rather than dropped. `cello_prelude` seed 1000 still composes unchanged (42 bars, 0
errors).

`publish_folder._PASSED_KEYS` now carries `metre` too. No flag sets it, so a published piece was
re-composed on a re-DRAWN metre and reproduced only while the palette was unchanged -- it changed on
2026-09-17. It is now pinned, so a re-publish reproduces the piece it published, and a metre the
genre can no longer render refuses by name instead of failing the byte-identity check with a
different piece in hand.

### `subject_length_bars` is refused where the Form has no subject

Two of the five Forms read the brief through `merged` (imitative, periodic), so for them `declared`
IS the brief's value and stating it already pinned it. The other three -- device_schedule,
prelude_arch, solo_line -- have no subject and return an INERT 1 without reading the brief. The
guard is in `resolve_subject_length`, the seam that knows both what the brief asked for and what the
Form answered, rather than in each of the three models. Restating the inert value still round-trips;
asking for a different one refuses, naming why.

### The premise about `.brief` round-trips was WRONG, and is now its own finding

This finding argued from "a re-compose from a `.brief` (`publish.cmd`) reads them too ... a
re-compose silently draws a different metre than the `.brief` says". **A re-compose from a written
`.brief` does not get that far: it is refused on nineteen keys** -- `composition_model` (retired in
favour of `form:`) plus eighteen the input allowlist does not admit. Measured here; filed as
**#0506**. `publish.cmd` is unaffected because `publish_folder` extracts a small allowlisted subset
rather than feeding the file back.

The defect this finding names is nonetheless real and is what was fixed: `metre` and
`subject_length_bars` are both LEGAL brief keys, so a hand-written brief -- the documented
positional argument -- set them and was silently ignored. That is the evidence the fix now rests on.

### What Bob said about the pinned piece, and why it is #0507 and not this

Blind Bob refused the 3/4 prelude and answered the metre question directly: the twelve-semiquaver
cell groups 6+6, so it reads as compound duple with the barline doing no perceptual work, and beat 2
is unarticulated in fourteen of twenty-three bars. That is **not the pin's doing** -- seed 33 DRAWS
3/4 with no pin and carries the same cell. Filed as **#0507** with both pieces as evidence.


### The `.brief` premise is restored (2026-09-20, same day)

**#0506 landed**, so a written `.brief` now re-composes byte-identically. The scenario this finding
originally argued from -- a re-compose reading the file's `metre` -- is therefore real after all,
and the pin above is what makes that reading reproduce the piece across a palette change rather than
silently draw another metre. The correction stands as written: the fix was justified on a
hand-written brief, and did not depend on the round trip working.
