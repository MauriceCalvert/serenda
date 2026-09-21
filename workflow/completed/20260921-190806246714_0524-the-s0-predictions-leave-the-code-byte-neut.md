## 2026-09-21 (19:08) — #0524: the S0 predictions leave the code, byte-neutrally

## Resolution

Implemented. Every S0 topic this finding names now carries its own staged pre-registration, read back and
key-checked, following the `mine_quote_class` pattern it pointed at. **Byte-neutral: all 56 regenerated
artefacts are identical.**

### Where a pre-registered prediction lives (question 1, which blocked this)

In the topic folder it governs, `data/mined/nvoice/<topic>/preregistration.yaml`, exactly as `quotes_4v`
already did. **No new data KIND and no `data/_readme.md` folder entry**, so question 3 (an operator ruling
on a new folder) does not arise: the charter already says `data/mined/nvoice/` is one folder per topic, and
a registration is an authored INPUT of that topic, told apart from its measured outputs by being read
rather than written. Each file is the complete registration of one run, so a value two runs share is stated
in both; each run reads only its own, before the corpus is opened, and refuses a schema or version it does
not implement.

| file | holds |
|---|---|
| `texture_2v/preregistration.yaml`, `texture_3v/...` | `BANDS_*`, `DESIGN_*`, `DOWNBEAT_DESIGN_2V`, `TIE_LEGAL_DESIGN_2V`, `POOLED_CHANGE_DESIGN_2V`, and the design SECTION each row is quoted from |
| `frame_ranks_2v/preregistration.yaml`, `frame_ranks_3v/...` | `HOME_BAND_2V`, `G3_CLEAR_SHARE_MIN_2V`, `DOCK_BAND_NEGATIVE_OF` / `DOCK_BAND_PIECES` |
| `sequence_trio_3v/preregistration.yaml` | R15's `PREREGISTERED` E1-E5 |
| `finals_census/prior_sec_3_4.yaml` | (b) `PRIOR_SEC_3_4`, under **its own descriptor** |

The prior gets its own file name and its own header because it is **not a prediction and not a
population**: it is a previous measurement's ANSWER, kept so the census can state what it overturned.
Nothing selects a movement from it, so it does not belong in `data/selection/populations.yaml`, and the
file says exactly that.

`tools/nvoice_preregistration.py` is the shared reader (49 statements, so no M008 opt-out is needed).
External data, so every read throws: a missing file, an empty one, a missing or unknown key, a wrong type,
a boolean where a number belongs, an empty string, a token the code does not implement, a schema or version
it does not implement. `tools/nvoice_preregistration_test.py` ships the reject fixture for each of those,
plus a check that all four live registrations load through the real tools' own key lists, plus the
falsifiers that matter: a registration stating a different band moves the verdict, and nothing else does.

### What deliberately stayed code, and why

Following the line `mine_quote_class` itself draws (its `IMPLEMENTED` table is code, its registered choices
are the file), and the one `tools/nvoice_rank.py` already states: a name every reader switches on, and that
the staged artefacts are KEYED by, can only drift if it is re-spelled in YAML.

1. **The C<=4 clearance boundary** (which the finding lists under `mine_register_frame_ranks.py:111-118`).
   It is not a prediction but the DEFINITION of the two classes every staged table is keyed by. It stays,
   and the defect it actually carried is fixed: `CLASS_SPARSE` / `CLASS_DENSE` were typed BESIDE the 4 and
   could have disagreed with it; both are now built from it.
2. **`mine_sequence_trio`'s `DEFINITIONS` and `VERDICT_RULE`** (only E1-E5 moved): those are the rules the
   code executes, and several are f-strings over its own constants, so a YAML copy would duplicate them.
3. **The sha256 pin.** `mine_quote_class` stamps its registration's digest into `result.yaml` and
   `provenance.json`. Doing that here would ADD a field to four staged artefacts, which is the one thing
   this change may not do. The pattern's load-bearing half -- the registration is READ, and one the tool
   does not implement is REFUSED -- is implemented in full; the digest is a staging decision for whoever
   next re-stages these topics, and there will be a re-stage anyway (below).

### (c) Shared vocabulary

- **The companion class has one home.** `CLASS_RUNNER` / `CLASS_PRINCIPAL` / `CLASS_SECONDARY` and, with
  them, sec 4.4's `principal_rank` rule move to `tools/nvoice_rank.py`, beside the rank vocabulary they
  belong with. `texture_grammar_roles` (which owned them as `KLASS_*`), `mine_sequence_trio` and
  `mine_companion_profile` now read that one home -- the last had also spelled `principal_rank`'s rule
  inline as a bare expression, so sec 4.4 could have been changed in one place and not the others while
  every staged table stayed keyed by the same three names. `texture_grammar_artic`, `texture_grammar_line`
  and the texture test import the tokens from the home rather than through `roles`.
- **The quantile has one implementation.** `mine_register_common.quantiles` is now a two-line CONTRACT over
  `texture_grammar_stats.quantiles`, which gained `places=None` for "unrounded". **The empty case is the
  one thing the two disagreed on, and the nan list is kept deliberately** rather than unified to the shared
  `None`: it is the weaker answer, but four M-tool callers already branch on their own emptiness
  (`... if values else [nan] * 3`) and the unguarded ones would begin ASSERTING where they now emit nan,
  which MOVES numbers in `data/mined/preludes/` -- a measurement change, not a tidy-up. It is now the last
  difference between the two, said so at the site, and it belongs to that slice's next re-stage. The fold
  was proved bit-identical to the deleted body over 28,000 comparisons (4,000 random samples x 7 quantile
  shapes, sizes 0/1/2/3/5/8/13/40/97, nan-aware).

### `census_nvoice_seats.py:123` -- the finding's one "possible live consequence" is REFUTED

The finding reads `SPUN_DEVICES`'s `migration` as "a device selector that matches nothing selects nothing,
silently". It is not a selector. The tuple is used at exactly one site, written into `census.yaml` as
`devices_sharing_the_spun_root_seat`, and nothing is ever filtered by it. `migration` is a real name from a
DIFFERENT vocabulary -- an engine break-plan event kind (`planner.break_grammar_vocabulary.EVENT_KINDS`),
which shares the spun root seat and has no corpus device label. The list is correct; that it mixes two
vocabularies is now stated in a comment at the site, which is the fix, and no value moved.

### Byte-neutrality, and how it was proved

**The committed artefacts are NOT the baseline, because the corpus moved underneath them.** They were
measured at stamp `2026-09-17T15:23:02`; the live `canonical.db` now stamps `2026-09-21T16:14:30`, and the
unchanged tools already reproduce different numbers from it (the corpus freeze, #0473, is still owed). The
baseline is therefore what the tools produce TODAY, unchanged, taken before any edit.

1. Ran every affected tool unchanged and snapshotted all 66 staged files.
2. Made the change.
3. **DELETED all 50 artefacts of the five re-runnable topics** and re-ran each tool, so a crashed tool
   could not pass on a stale file -- which is not hypothetical: the first attempt at this diff passed on
   stale files while `mine_texture_grammar` was in fact failing to import, and deleting first is what
   caught it.
4. For the three further tools the vocabulary fold reaches (`census_nvoice_seats`, `mine_b3_change_beat`,
   `mine_companion_profile`), took a separate baseline by restoring HEAD's `tools/` and running them, then
   restored the change and re-ran.
5. `diff -r` on both: **byte-identical, every file.** `data/mined/nvoice/` is untouched in this commit.

`nvoice_finals_census` is the one tool that could not be re-run (below), so its prior was proved instead by
loading the YAML and asserting equality with the deleted python literal, key for key AND in order.

### Left open, reported rather than parked

- **`tools/nvoice_finals_census.py` is DEAD ON MASTER**, pre-existing and unrelated to this change:
  `src/cadence/cadence_retrieval.py:289-291` made `tonic_pc` and `compasses` required keyword arguments and
  the tool at `:343-344` passes neither, so it raises `TypeError` before any measurement. Deciding what it
  should pass changes every number in `finals_census.yaml`, which is a re-stage and a measurement decision,
  not something a byte-neutral data move may do. Verified present at `master` by reading both files there.
- **`tools/mine_companion_profile.py`'s own `PREREGISTERED` (F1-F6), `DENSITY_BAND_PREL2FIG_C_P50` and
  `DENSITY_P50_FIG13_TOP_RUNNER` are the same shape** and are NOT converted. This finding's own inventory
  under (a) does not list them; the recipe above applies to them unchanged whenever that topic is re-staged.
- **Three pre-existing test failures**, present at HEAD with the tools untouched and untouched by this
  change: `texture_grammar_test.py::check_positions_are_heads_strong_beats_and_half_bar_window_starts`,
  `...::check_a_strong_beat_that_is_not_a_chord_window_start_never_enters_the_carry` and
  `mine_companion_profile_test.py::check_weak_slots_leave_out_strong_beats_and_window_starts`. All three
  encode the OLD half-bar / window-start behaviour of `src/theory/metre`, which moved under them; which
  reading is right is a measurement question in `src/`.
- The remaining (c) duplications this finding inventories and the prompt did not name (the device
  vocabulary's spellings, the backoff SE multiple and ALPHA, the prelude3 metre palette, the seven
  spellings of share places, `PITCH_CLASSES`) stand as the finding describes them.

Nothing here reaches composed output, so no Bob read is owed.

Commit: see the branch tip for `refactor(#0524)`.
