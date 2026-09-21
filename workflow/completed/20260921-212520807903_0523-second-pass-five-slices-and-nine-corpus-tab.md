## 2026-09-21 (21:25) — #0523 second pass: five slices and nine _corpus tables re-mined, four hard stops

Finding #0523's remaining work, under the operator's 2026-09-21 ruling for this pass:
continue, but HARD-STOP at each table the engine reads as a live contract. Corpus read
from the main checkout at `2026-09-21T16:14:30`; never rebuilt, never copied.

REGENERATED, and the whole of what moved:

- `inventions`, `duetti`, `sinfonias` -- the 12 phases and every sibling mine
  (beat_verticals, entry_spacing, episode_material, interior_cadence, sequence_spans,
  subject_length, stretto_alignment, strong_beat_dissonance, invention_journey).
  **Not one measured value moved.** The only diff is the corpus stamp and the descriptor's
  new `admit_solo_string: false`.
- `motion_preludes` and `canon2v` -- the two slices that were still on the 2026-08-03 stamp,
  which is this finding's own subject. Their ids move and nothing else does: every feature
  row, every detected figure and device, every grammar member's mode / bars / device path is
  identical; `piece/` and `payload/opening/` move only by ACTUATOR id; `tier2/` moves in 8 of
  motion_preludes' 20 movements, the documented 2026-09-17 Tier-2 re-interpretation. Two
  additive schema fields arrived in the mining code between the runs (`features.json`'s
  `inner_*`, `figure_recipes.yaml`'s `distinctiveness`).
- `_corpus`: chord_quality, countersubject_figures, half_bar_clock, peer_rhythm, canon_rhythm,
  canon_register, final_sonority.

THREE DECOMPOSITIONS TAKEN AGAINST A CONTROL RATHER THAN ARGUED:

- chord_quality: same 96 works, same 9,791 chords, same marginal, and NOT ONE of the 95
  profile rows moved a value. `rows` shifts 29 chords major -> minor; `rows` is keyed on
  `tHarmony.local_key`, so adding BWV 873's own per-cell contribution back to (old - new)
  must be non-negative everywhere and sum to its chord count. It does, exactly: 247.
- countersubject_figures: re-running with BWV 873's OLD catalogue key forced back through
  `CsMovementRow.key_label` reproduces the committed file exactly. The catalogue fix is the
  entire cause, and it is one leap re-spelled from an augmented second to a third.
- peer_rhythm: 262 -> 251 density rows; the 11 that left are every one a BWV 1002/1003/1004/
  1007 movement, none entered, no surviving row moved, and only the four metres those 11 sat
  in changed a bar count.

FIXED AT SOURCE: `tools/mine_peer_rhythm.py` selected on `actuators = 2` alone -- a second
selection authority (L017) whose own docstring calls the population "the two-actuator CLAVIER
corpus". An unaccompanied violin or cello is ONE line whose double stops the encoding spreads
across two actuators, so that query read 11 of them as two-voice dialogues and the #0461 split
would have added 19 more. It now ANDs in `selection_source.solo_string_clause`, imported rather
than restated -- the `mine_register_common.strict_two_voice` idiom. The new
`check_shipped_artefact_refuses_solo_strings` was verified falsifiable: it rejects the
no-clause control (7 solo-string works present) and passes the shipped table.

FOUR HARD STOPS, each reported rather than absorbed:

- `_corpus/countersubject_span.yaml` -- `span_draw` is the counterpoint solver's live data
  contract and its loader refuses any other shape.
- `_corpus/close_shape.yaml` -- corpus-wide, roster-moved: 433 -> 441 movements, 68 -> 71
  closes. Neither BWV 873 nor the ruled exclusion.
- `_corpus/genre_length.yaml` -- likewise: nine genres gain movements from the split cello
  suites and the solo violin works, and two cross the 16-movement floor into `lengths`. The
  growth may well be CORRECT, which is exactly why it is a decision and not a refresh.
- `motion_preludes/break_grammar.yaml` and `prelude_journey.yaml` -- read LIVE at compose time
  by every genre declaring `schedule_type: motion_preludes`. They stay on 2026-08-03 beside
  their folder's now-current provenance; each carries its OWN stamp and every reader of their
  raw ids checks it, so the mismatch is deliberate and loud rather than silent.

ENGINE FACT WORTH NOT REDISCOVERING: the 12-phase engine REFUSES canon2v at phase 10b --
"2 ground devices (D.modulate, D.trade) ... this slice is not one texture with episodes" --
so the run fails fast there every time. That, not an omission, is why canon2v carries no
grammars/, figure_recipes.yaml, cell_vocabulary.yaml or run.json.

CONFIRMING COMPOSE (two pieces, read, no dance): prelude C seed 1000, 22 bars, 0 errors,
0 warnings; invention G seed 1001, 37 bars, 0 errors, 16 warnings. Both error-clean, E010
satisfied. Blind Bob on the prelude's `.note`: NOT FIT -- one rhythmic cell for seventeen
bars, bars 2 and 4 verbatim identical in both voices, the lower voice mimicking the upper's
rhythm, a three-bar static pedal at 18-20, a bare C major arpeggio filling bar 20, and no
prepared cadence. **Not one fault he names is reachable by this change**: they are the
prelude genre's standing faults, fed by the cell vocabulary, the device walk and the close
engine, none of which moved. His one positive remark is that the harmonic plan has an
argument -- which is the half chord_quality feeds. Recorded, not scoped onto this work.

GATES: pytest tests/analysis + 15 targeted suites 868 passed, 51 skipped, 0 failed (one
pre-existing pin on 262 peer densities updated to 251 with the rule stated beside it);
lawcheck 0 on three explicit paths; validate 489 findings valid.
