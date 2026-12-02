# data/formations/ -- the ensemble classes, read as players

A formation says who plays what. The part index is the score track. Parts with the same body belong to one player, while independent players keep separate bodies. The formation carries the constraints and defaults used where several parts share a player. See the parts design for ownership and notation.

Loaded by `src/common/formation_load.py` (exact keys, typed values, the rules of
`src/common/formation_rules.py`, each refusal with a must-reject fixture in `tests/formation_load_test.py`); a
consort's binding (`FormationBinding`) by `src/mix/consort_loader.py`, the default binding by
`src/common/formation_binding.py`.

**Status (K1, nvoice_parts_build.md):** the scoring reads each part's BODY (the performer: `Instrument.body`, the
one body test in the tree) and BAND (`band: own` on a multi-part body plans in its held hand's own band) through
`driver_scoring.scoring_from_formation`; the rest is read from later stages (the foundation from K6 and the
`artefact_row` homes from K7, both below; the two veto bounds from K9d, by the checker's part kinds, below; groups and
presence still later).

| File | Bodies | Bound by |
|---|---|---|
| `keyboard_2` | one player, two hands | harpsichord, organ, clavichord, piano; the default binding |
| `keyboard_3_rh` | one player, three parts (middle on the right hand) | harpsichord3 (the closed canons) |
| `keyboard_4_rh` | one player, four parts | harpsichord4 |
| `one_player_2` | one player, two parts, no hand named | violin_duo, harp |
| `obbligato_1` | a solo player; one keyboard's two held hands | flute_harpsichord |
| `duo_2` | two single-line players | flute_cello, oboe_violone, recorder_alto_bassoon, recorder_duo, violin_cello |
| `trio_3` | three single-line players | recorder_trio, wind_trio |
| `solo_1` | one single-line player | cello, violin |
| `keyboard_3` | one player, three parts (the middle hand-free) | nothing yet: KB3.0, dark |
| `trio_sonata` | three single-line players; the two trebles one home group (`bound` homes) | nothing yet: T1b, dark until T2 |
| `organ_trio` | three players: manual I, manual II, pedal; the manuals one home group (`mined` homes) | organ_trio (O, dark: no genre binds it until O.1) |
| `keyboard_4_woven` | four one-part players on one harpsichord (soprano on the right hand, alto and tenor on either hand, bass on the left), `bound` homes from Bach's four-voice WTC fugues; `close_one_body: true` -- its close keeps Bach's spacing as one body, the four players sounding on one keyboard (toccata_implement.md S4h.3) | harpsichord4_woven (the woven `fugue4`) |
| `keyboard_3_woven` | three one-part players on one harpsichord (soprano on the right hand, alto on either hand, bass on the left), `bound` homes from Bach's 26 three-voice WTC fugues; `close_one_body: true` (toccata.md S6aa) | harpsichord3_woven (the sinfonia as the capriccio's fugue, `capriccio_work`) |
| `organ_4_woven` | four one-part players on one two-manual organ (soprano manual I, alto and tenor manual II, bass on the pedal, walking in quavers), `bound` homes | organ4_woven (the woven `fugue4` with `--consort organ4_woven`) |
| `consort_4` | four single-line players, the last the foundation; centre homes, no home group, the trio's hand-off marks | recorder_quartet (R4; composes the woven `fugue4` with `--consort recorder_quartet`) |
| `keyboard_duo_4` | TWO keyboard players, two parts each, each high and low (soprano+tenor, alto+bass; part order S, T, A, B, register order S, A, T, B), keyboard_4_woven's homes and hand bindings; the lines TRADE between the players' like hands at entries (`trades`) | harpsichord_duo_4 (operator 2026-10-03: the four-voice fugue for two harpsichords) |
| `keyboard_4_hands` | ONE harpsichordist, four parts on one body (`hand_span: 12`, Bach's p99 over the 19 four-voice WTC fugues): every vertical within two hands' reach, plan-hard in the weave's veto and in the close's seat (`playability_hand_reach`); soprano+alto planned on the right hand, tenor+bass on the left, every part `band: body`; Bach's homes on the body's compass | harpsichord4_hands (operator 2026-10-03: a fugue4 one player can play; `--consort harpsichord4_hands`) |

The first eight files RESTATE today's scoring: no home group, and homes that restate today's draw (the last three
are the new formations, below). The three
`keyboard_*` files, `duo_2` and `one_player_2` name ARTEFACT ROWS (`artefact_row`: `upper`/`lower`,
`keyboard_3_rh` adding `middle`, `keyboard_4_rh` `inner_high`/`inner_low`): the register frame draws each part on
the row its home names, by row name (`src/planner/register_frame_draw.py`, the parts core's K7), and refuses a row
the genre's artefact lacks or a home of any other kind. `duo_2`'s and `one_player_2`'s rows are the keyboard
corpus's, restating the draw a frame-drawing genre makes on them today (the SD set's since K2; nvoice_parts.md
§10.6 item 69; D018 debt: a duo's own mined rows are owed). `obbligato_1`, `trio_3` and `solo_1` keep centre homes
(`band_centre`), which no stage reads before T1. New formations arrive with their stages: `keyboard_3` (KB3.0),
`trio_sonata` (T1b; `bound` homes, compass positions authored from Bach's eight movements) and `organ_trio` (O.0;
`mined` homes and gap, `data/mined/nvoice/part_homes/two_manual.yaml`, promoted by `tools/research/promote_part_homes.py`
from Bach's 22 organ trios on `data/instruments/organ_two_manual.yaml`). The drawn homes (`bound`, `mined`) are
drawn once per piece by `src/planner/part_home_draw.py`. Keyboard N=4 arrives later; the four-recorder consort arrived at R4 as `consort_4` (centre homes, as `trio_3`: the woven `fugue4` reads no drawn home). The labels are today's voice names for
the part count, so no emitted text changes when they are read (read since K9a: the final gate's fault names, the
header gloss, the D.solo trace leaf and the generated trace legend; nvoice_parts.md §10.6 items 87, 94).

`_pair_relations.yaml` (`schema: pair_relations`) is not a formation either: the fusion and collision DEFINITIONS
the checker's part kinds and the parts census both read (nvoice_parts.md S5.3-S5.4; the parts core's K9d moved them
out of `data/selection/formations.yaml`'s `census:` block, values unchanged). Loaded by
`src/common/pair_relations_load.py` (a closed key set, typed, refusals in `tests/pair_relations_load_test.py`). It holds
DEFINITION numbers only -- `coincidence_tolerance`, `doubling_pc_share`, `proximity_semitones`, the three `fused_*`
shares, `sustained_fusion_bars` and `collision_run_onsets` -- never a veto bound: `fusion_max_bars` and
`collision_max_beats` stay each formation's, and `sustained_fusion_bars` must equal every formation's `fusion_max_bars`
+ 1 (asserted by `checker/pair_scope.formation_scope`). Changing `coincidence_tolerance` or `doubling_pc_share` moves
the part-map proposer's output (re-run the census's `propose`, re-review every `review: auto` entry). Every reader of
`data/formations/*.yaml` skips a stem starting with `_`.

`_defaults.yaml` is the default binding of a genre that names no consort (§2.1): `no_consort: {instrument,
formation, rows}`, each row exactly `{part, actuator, profile}`. `profile` is the humanise INSTRUMENT the part is
performed as (a `data/humanisation/instruments/` stem, refused if no file), stated as a consort row states it
(the parts core's K9b, nvoice_parts.md §9.3). It is the binding's render half, read apart from the planner half
(`common.formation_binding.load_default_profiles` vs `load_default_binding`, A005): a bare `--humanise` style
takes its instrument from these rows, the tools' `--humanise` default is built from them
(`default_humanise_profile`), and an explicit `instrument/style` stays the caller's, verbatim. A single "instrument/style"
spec names one instrument, so `default_humanise_profile` refuses rows that name different profiles.
Two more readers since the parts core's K10 (nvoice_parts.md §10.6 items 120, 128): the EXORDIUM seats every voice
that shares a body in the planning band of the FIRST part's row (its instrument and actuator, built as the scoring
builds the part: `common.formation_binding.default_first_part`, `exordium.exordium_octave.shared_body_frame`), the
historic keyboard frame, on EVERY shared body: every keyboard AND the one-player pairs, two parts on one body (the
`harp` and `violin_duo` consorts on `one_player_2`) -- D018 debt for both, named as the swap test's keyboard
exemption is; and the plan header names `instrument` as a consort-less piece's instrument (`default_instrument`).
Changing the first row's instrument or actuator therefore moves every keyboard and one-player-pair exposition.

**Keys** (every one required unless marked): `schema: formation`, `name` (= the file stem), `why`, `parts`
(each `{name, body, function: line | foundation, band: body | own, label, home}`, plus an optional `pace: [num,
den]` -- the shortest inter-onset the part plays, at most a crotchet; the weave sounds every line but a full subject
statement on that grid, `WeaveComplex.pace_for`, O.1b; only `organ_trio`'s pedal states one; and an optional
`apex_above: N` -- the weave caps the part's planned apex at its DRAWN home plus N semitones, so parts sharing one
instrument keep their own registers, fugue4 W-3, Bach's four-voice WTC fugues reaching a median 7 above each voice's
median at their p95; only the four-voice formations state it), `bodies` (each `{order,
hand_span, staves: grand | one, staff_of}`), `home_groups` (each `{members, max_gap: {kind: mined | bound, ...}}`),
`eligible` (every part: a part outside it is refused, since nothing composes one -- the accompany stage and its
per-part `accompany:` producer key were deleted with trio_continuo on 2026-10-07, `trio_continuo.md` S11; the
imitative Form plans the eligible parts, the brief's `thematic_voices`, `common/imitative_parts.py`; the loader still
reads `eligible_ruling`, which only a shorter list needed), `presence:
{tacet_causes, silent_bar_share}`, `fusion_max_bars`, `collision_max_beats`, and optionally `tenure: [lo, hi]` and
`handoff_marks: {mark: share}` (the hand-off mark shares a plan draws from, the rest seamless; only `trio_sonata`
states them, ruled (B) 2026-10-02, `planner/handoff_mark_draw.py`; an `entry` share needs `entry` among the tacet
causes), and `trades: [[part, part], ...]` (TRADE PAIRS: two parts on different two-part bodies at the same place in
their bodies' order, whose lines the two players' like hands exchange at subject entries -- only `keyboard_duo_4`,
step 2 of the two harpsichords, 2026-10-03; `src/mix/duo_trades.py`, applied in the MIDI build, so the rendered
tracks are then SEATS, a (player, hand) each, while the `.note` stays per line), and `register_order: [part, ...]`
(the parts top to bottom ACROSS bodies where that is not part order -- only `keyboard_duo_4` states it, 2026-12-01:
two players who each span high and low put the alto above the tenor though the tenor is part 1, a body's parts being
contiguous; read by `Formation.partner_side` across bodies and `imitative_parts.vertical_order`, so the weave's lanes,
the entry companions and the episodes agree with the drawn homes; it must list every part once, agree with each
body's order and keep the foundation last). A home is `{kind: artefact_row,
row}`, `{kind: mined, artefact, half_width}`, `{kind: bound, position: [lo, hi], half_width}` or `{kind:
band_centre, half_width}`. A body's `order` is also the checker's crossing orientation (every pair of its parts,
the earlier one upper; `checker/pair_scope.py`, K9a). `staves` is NOT read (nvoice_parts.md §10.6 item 90), and
`staff_of` is empty or names EVERY part of the body: empty, a part is homed by its register, and where the register
cannot say the body's first part engraves on the upper staff and every other part on the lower
(`output/part_staff.py`, K9a); declared, each part is HOMED on its staff (1 upper, 2 lower), ahead of the register,
its excursions still judged by pitch (2026-10-07, R18 without KB4). Only a `grand` body that is its formation's
only body may declare one, its staves non-decreasing down `order`, at most two parts per staff. Only
`keyboard_4_hands` declares one ({S, A} / {T, B}): one player's four parts homed by median put three on one staff
whenever the alto sat low (toccata D/1004).
The authored `half_width` and veto bounds go on D018's audit list
(`planner_authority_specs.md` §16.2) when a stage first reads them: `fusion_max_bars` and `collision_max_beats` are
there since K9d, whose checker kinds `part_fusion` and `part_collision` are their first reader
(`checker/pair_scope.formation_scope` carries them to `checker/piece_checker_parts.py`).

**The foundation.** Exactly one part is `function: foundation`, and it must be the formation's **LAST part and
the last of its body's `order`** -- the loader refuses anything else by name (`formation_rules.validate`; the
parts core's K6, nvoice_parts.md S10.6 item 62). It is the part that owes the chord roots: the root pin (spun
spans and imitative episodes), the close floor and the template close's bass sit on it, and a close maps its
lines onto the parts in CLOSE ORDER, the foundation last (`src/common/close_order.py`). Every shipped file lists
it last, so a read of "the last part" is a read of the foundation by construction, never a rank.
