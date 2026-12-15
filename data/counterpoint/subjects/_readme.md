# DCP subject library — the subject-generator (sg) pipeline

This directory holds the **committed frame library** used by `DcpSubjectSource`. A frame records metre, bars, harmonic rhythm and voice count. Each frame has its own subfolder.

## Which library to use

Composer reads the flat catalogue at `data/counterpoint/subjects.yaml`. It gives each line a stable ID and lists the frames in which that line is certified. The Subject tab follows the Brief's mode, supported metre, length and scoring. Three-voice manifests contribute catalogue records as well. Grail is a query for devices, so the available set changes with the Brief.

The frame directories here serve manifest readers and keep published pins. The current build is described under **Current sweep — search, resume, export** below. Earlier sweeps are useful evidence for how the library was measured.

## Layout — one subfolder per frame

```
<metre>_<bars>bar_<harmonic_rhythm>_<N>v[_line]/
    subject_prizes.yaml     the ONE manifest: the first --manifest-limit subjects of the
                            library order + the full prize span. COMPOSE reads it (unioning both spans), and the
                            layered CS2 sweep (--voices 3) reads it too, the same way;
                            browsably small.
    _readme.csv             one row per library row, the browsable index: the subjects span
                            in ranked order, then the prizes not listed there; `prize` and
                            `listed` flag the span (a compose draws EVERY row of the file --
                            `listed` says only which span it was ranked into). The last
                            column, `faults` (2026-09-29), is the listener-fault ledger's ids
                            for the row's subject line, space-separated, empty when
                            fault-free, counted LIVE from the row (so a frame swept before
                            rows stored their faults is indexed as truly as a new one).
    provenance.json         git rev, sweep tallies and `subject_source` of the run that produced
                            the frame.
    pinned_subjects.yaml    (some frames) the PIN-ONLY store: rows a re-sweep dropped that a
                            published or approved piece still pins, verbatim; promote keeps it
                            (section 3, promote).
    prize_<key>_<seed>_<NN>.{mid,note,pdf,yaml}    rendered prize demos.
    subject_<key>_<seed>_<NN>.{…}                  rendered non-prize demos (top --demos).
```

**Every manifest row is named** (operator ruling 2026-09-15). Its `stem` is `prize_`/`subject_`
+ the canonical key (C or Am) + the sweep seed + its rank `NN` (its position in the ranking). A
stem is therefore a function of the ORDER: the re-sweep under the quality-first order (below) renames
every row, and a stem cited in a doc or a log stays reproducible only from git history -- except a stem a
published or approved piece PINS, which the frame's pin-only store keeps (section 3, promote). Since
2026-09-29 the sweep names every row at every manifest rewrite, so a killed run's record is named too
(finalize, below). A compose names the row it drew in the `.trace` (`L1 Subject`) and the `.brief` (`drawn_subject`),
and `--subject <stem>` pins any row, the stem matched ignoring case (`prize_c_42_09` names
`prize_C_42_09`; two rows differing only by case would be refused as ambiguous, operator ruling
2026-09-28). A name does not promise demo files: only the prizes and the
top `--demos` are rendered, and `tools\dcp\dcp_render_entry.py --stem <stem>` renders any named row on
demand (`--prizes N` / `--ranked N` the first N rows of either span).

**Which composer built a frame** (2026-09-15). The manifest header, and `provenance.json` after
promotion, carry `subject_source`: `{product: complex, archetype: …, rhythm_source: …, head_rhythms: …}` —
subjects COMPOSED gesture-first, each frozen against its countersubjects — and those rows also carry the
subject's `gesture` recipe. `head_rhythms` is how the composed heads drew their opening rhythm: `corpus` (Bach's
counts, uniform 8th/16th openings included) on a 1-bar frame since 2026-09-15, `distinctive` otherwise; a
complex frame stamped without it drew distinctive heads. A manifest written before the stamp reads `product: unrecorded`; every frame committed before
2026-09-15 was built by the joint head-first S+CS solve. That path is **retired** (Session 4 of
`docs/Tier3_Design/sg_engaging_subjects_solution.md`, after the blind ranking below): every sweep composes its
subjects, and promotion refuses a manifest stamped `product: joint` before it writes anything, so an old
scratch sweep cannot replace a committed frame. A composed subject arrives on a chord tone of the frame's final
slot (the tonic triad on a 1-bar frame, the dominant triad under the 2-bar I→V skeleton), the degree drawn
uniformly among them. It has at
least six notes, and its notes before the close use at least two values (operator rulings 2026-09-15).
*(Operator ruling E1, 2026-09-29, `docs/Tier3_Design/subject_quality_first.md` addendum: from the 2026-09-29
re-sweep the LIBRARY path draws a subject's final degree from J.S. Bach's measured subject endings, by the degree
the subject opens on (`counterpoint.subject_endings.ending_weights`, over ALL seven degrees; the `endings` section of
`data/mined/_corpus/subject_spin.yaml`), so a library subject may end OFF the final chord and run on into its
countersubject, as 41% of his tonic-opening subjects do. It supersedes the uniform chord-tone draw and the
`arrives` chord-tone refusal for the library only; the canons keep both. Every committed frame predates it.)*

**The LIBRARY composer (2026-09-30; `docs/Tier3_Design/subject_quality_first.md` P5/P6 and its addendum).** Since
2026-09-30 every sweep composes its rows' subjects with `counterpoint.subject_library_compose` (`compose_batch`,
called by `subject_generator.subject_dcp_complex`), not with the canons' `gesture_compose`, which the closed canons'
on-demand subject alone keeps; the committed frames predate it and take it at their re-sweep. A library subject is J.S. Bach's voice-faithful HEAD
(`data/mined/_corpus/subject_heads.yaml`, rulings R2/Q1: imitative and one-part openings, at most one repeat, rhythms
only from heads he started on a beat) at the class quota of his own class shares (R3), a drawn CHAIN of authored spin
operations -- run, neighbour/turn, broken chord, leap-fill, pedal, head restatement, inversion, retrograde, modified
restatement, fragment, fresh-cell sequence -- whose parameters come from his spin census
(`data/mined/_corpus/subject_spin.yaml`, R4), laid on the metric grid, and a CLOSE of exactly one lead onto a final
degree drawn from his endings (E1). It is refused WHOLE, never patched, for: a legality fault (not `arrives`), zones
not developable, more than one re-struck note (R1: the only repeat a library subject can carry is its head's own), a
cell stated three times in sequence (Q3(a)), and the addendum's whole-line falsifiers -- a metre break, an unclean
seam, a tritone into the final, a broken leading-note duty, two broken-chord figures. Subject i of a unit draws on
its own stream from (key, opening degree, seed, i), the countersubjects on the unit's `cs` stream. The stamp then
reads `subject_source: {product: complex, archetype: …, rhythm_source: …, head_rhythms: …, head_source:
voice_faithful, spin: operator_chain, laying: metric_grid, unit_stream: key_degree_seed, endings: bach_full,
restrike_max: 1}` (a line frame adds `countersubject: constructed`; `subject_generator.subject_dcp_provenance`, addendum
A10): `restrike_max` is the countersubject re-strike cap the sweep's makers and gates ran under, bound ONCE for the
stamp and the gates, the stamp's one count (a bare int). A frame stamped before 2026-09-30 carries none of the
composer words and no `restrike_max`.

**No more than one re-struck note in a countersubject (R1, operator ruling 2026-09-29;
`docs/Tier3_Design/subject_quality_first.md` P7).** *"No more than ONE repeated note (adjacent re-struck identical
MIDI pitch) in each of the subject, CS1 and CS2 -- in the LIBRARY SWEEP only."* A sweep caps both countersubjects at
`LIBRARY_LINE_RESTRIKE_MAX` (1): the solved CS1 and CS2 through a CP-SAT law (`counterpoint.law_restrike`,
`counterpoint_solver_legal_set.md` §20.1), the constructed line countersubject through its walk
(`cs_build_state.LineState`), and both statement gates refuse an over-cap line as a falsifier. The cap counts the
realised MIDI: a same-letter chromatic step (G then G-sharp) moves. An imported subject's countersubjects are exempt
(`None`), as is the compose-time inversion counter-line. The SUBJECT's own cap belongs to its composer: the library
composer (above, built 2026-09-30) meets it by construction and refuses an over-cap draft as a falsifier; in a frame
swept before it, the ledger's `restruck` fault sends an over-cap subject behind every fault-free subject (the order
below). **Every committed frame predates R1** and awaits the re-sweep; a read-only re-rank shows which rows the cap
loses (*Re-rank a committed frame*, below).

**Invertible and line frames** (operator rulings 2026-09-15, `docs/Tier3_Design/sg_engaging_subjects_solution.md`
§4.6). A genre's `invertible:` flag names the frame its countersubject is drawn from. The invertible frame is the
default: every invertibility mode solved, each subject keeping its most CAPABLE countersubject (the order below). A
LINE frame (a `_line` folder) holds a countersubject chosen for its line, still required to invert at the octave
because the exposition sounds it above the answer, each subject keeping its FIRST-DRAWN countersubject (re-priced
for the metric class since M3c.1, item 1 below). Since
2026-09-29 both kinds list their subjects in the one quality-first order. One line frame is promoted, `4-4_1bar_bar_2v_line` (2026-09-16,
from `--invertible false` sweep 2 of §4.7). A plain-mode solve was measured
to make plunging, one-way countersubjects (listed: 13.4 diatonic steps, 77% moving one way; Bach's counter-lines
span 5.8 and move one way 14% of the time), so a line frame's countersubject is CONSTRUCTED from Bach's
countersubject figures (§4.7, landed 2026-09-16 by operator ruling; its clash rules are the gate's own detectors
since #0418), and `--invertible false` sweeps it. The manifest `frame:` header records `invertible`. The invention
draws the line frame (`invertible: false`); every other shipped genre draws the invertible frame. The header's
`voice_count` is the frame's own LINE count, and the compose-side draw reads it: an imitative draw on a consort
applies the register-arch gate exactly when the frame is a three-line (`3v`) frame (`WEAVE_LINE_COUNT`,
`subject_source_dcp_select._frame_lines`, the parts core's K10), so a header without it is refused by name.

**The whole file is the reachable library** (#0497, operator ruling 2026-09-21). A compose draws from
the UNION of the two spans -- the `subjects:` span in its ranked order, then the prizes that span does not
list -- so a curated prize the `--manifest-limit` cap dropped is reachable by a seed and not only by a
`--subject` pin. It was not: a LINE frame has no rung to float its prizes inside the cap, and the
invention's own frame listed 1 of its 13, leaving twelve rows no seed could draw.
**The listed ORDER still shapes the library**, because it decides which non-prize survivors get listed at
all. **Since 2026-09-29 it is SUBJECT QUALITY FIRST** (operator rulings R5 and Q2;
`docs/Tier3_Design/subject_quality_first.md` P8, `subject_generator.subject_dcp_quality_order`). The operator heard
the top prizes of the rung-first order and every one was faulty ("the subject only has 2 notes", "4 hammers", "a
3-note scale sequenced by thirds"): intricacy first had rewarded static, re-struck material. The order, for every
sweep frame (2-voice invertible, 2-voice line, 3-voice layered):

1. **One row per subject** -- capability's ONLY job. An invertible or 3-voice frame keeps each subject's most
   capable countersubject (`_capability_key`: rung, grail joint quality, mean stretto richness, twelfth, tenth,
   breadth, CS life, stretto, richness, unit); a line frame keeps the first-drawn one. That choice is then
   RE-PRICED for the metric class (M3c.1, 2026-10-02, `subject_dcp_result_rank._repriced`): among the subject's
   countersubjects of the same unit, rung, prize status and certified distances, with no less CS life, the one
   sounding the fewest class arrivals (`subject_dcp_class.pair_class_count`) is kept, the old choice winning ties.
   No subject moves in the order. Promoted for the 1-bar and 2-bar line frames and the 1-bar invertible frame; the
   2-bar invertible frame (drawn by the CLOSED canons, which must not move) and the 3-voice frames still hold the
   pre-M3c choice.
   **Since M3c.2 (2026-10-02, operator ruling "re-draw the duetti") an INVERTIBLE sweep also SOLVES each
   countersubject with the class priced lexicographically** (`counterpoint.solve_class`, `law_metric_class`): the
   plain solve first, kept where it carries no member; else the class minimised, then the preference objective
   under that minimum -- never a weight, never a veto. The header stamps `class_price: lexicographic`. Re-swept and
   promoted for `4-4_1bar_bar_2v` only: class-carrying rows 89 -> 40 of 579, CS life median unchanged; the listing
   changed, so every seed-drawn duetto re-draws. The 2-bar invertible frame (the closed canons') is NOT re-swept and
   takes the price at its next re-sweep; an imported subject's fill does not price it (the operator picks by ear).
2. **Quality, outermost, one boolean:** every subject whose line carries no listener-named fault
   (`subject_generator.subject_faults`: `restruck`, more than one re-struck note; `within_a_third`, an ambitus of
   two steps or less; `one_pitch_half`, one pitch on at least half the notes; `sequenced_thrice`, a 2-4-interval
   cell stated three times in sequence, run continuation excluded) before every faulted one. No count of flags, no
   weights.
3. **Head class** inside each stratum, alternated at the library's Bach class shares
   (`counterpoint.subject_heads_library.library_prior`, his voice-faithful imitative and one-part heads, read live
   from the committed `subject_heads.yaml`: scale .1887, neighbour .1675, hammer .1727, arpeggio .2509,
   resolved_leap .1503, octave_frame .0699 as mined 2026-09-29). No class goes first (#0157) and none is removed
   (#0350).
4. **Note count** inside a (stratum, class) group, at that group's own shares, so the listed top keeps the density
   the composer made (the capability order favoured thin subjects: ranked by it, the complex 1-bar frame listed
   6.8 notes from a 7.9-note survivor pool).
5. **Sweep order** (seed, mode, opening degree, ordinal) -- a uniform sample, never an order of merit. Rung,
   stretto and capability never order subjects: a capability tie-break would refill the listed span from the
   stretto-certified ~14% of survivors, the static material the operator heard as faulty (#0496, #0503).

It is an ORDER, never a screen: no row leaves either span, a frame never empties, and every grail stays in the
always-full prize span, so the duetto's grail query and each genre's intricacy query are untouched (the rung stays
a stamp). No head-memorability score is written or ranked: the joint path's `subject_interest`, which rows swept
before Session 4 still carry and every reader ignores, retired with it. **A frame keeps the order it was swept
with, and every committed frame predates this one**: it is rung-first (swept 2026-09-15 to 2026-09-23), or, before
2026-09-15, grail-first, then capability, then head memorability. The re-sweep replaces them; the library table
above is re-measured then.

**What a quality-first manifest stores.** Every row gains `faults: [..]` (the ledger's ids for its subject line,
`[]` when fault-free; `subject_dcp_provenance.emit_row_provenance`), so the manifest says why a row sits where it
does. The header states the order in one comment and stamps `order: quality_first`, `fault_ledger` (each id's
bound, quoted), `fault_free_subjects` and `fault_free_by_class` (over ALL survivors) and `listed_by_class` (the
listed span). A fault predicate that changes takes a NEW id, so a stored id never changes meaning. The operator's
IMPORTED tree (`data/counterpoint/imported/`) is not a sweep and is not in this order: its manifest states its own
order comment (newest import first, each import's countersubjects in the capability order,
`rank_countersubjects`), carries no quality stamp, and still stores each row's `faults`.

**The solve is register-neutral and a countersubject keeps Bach's span (2026-09-17,
`docs/Tier3_Design/counterpoint_solver_legal_set.md` §20).** No instrument enters a sweep: every voice of a solve
shares one derived range and only the voices' order is decided (`counterpoint.solve_register`, `law_freeze`); the
harpsichord's hands the solve once read gave every countersubject a floor to slide to, and the triple's two upper
voices one centre. Every countersubject -- solved CS1, solved CS2, constructed line countersubject -- draws a span
bound from Bach's countersubjects of like density over a subject of its length, and the gates refuse one wider than
the widest Bach wrote (`counterpoint.span_draw`, `data/mined/_corpus/countersubject_span.yaml`: 7 steps over a 1-bar
subject, 15 over a 2-bar one; the old ceiling was 16). **Every frame below was swept before it and awaits a re-sweep**
(the order under *Re-sweep after 2026-09-17* below); their numbers are the old sweeps'. The committed 3-voice frame's
CS2 lines spanned a median 14 steps (Bach's: 4 to 6); an 8-unit slice of the 1-bar invertible frame under the new
solve gave its countersubjects a median of 4 and a maximum of 7. *(The operator's first re-sweep confirmed the spans
in every frame but starved the 2-bar triple -- 4 admitted, the layered solve timing out over the whole shared range
-- so each solve's grid now gives every voice only the range its seat needs, and all six frames are re-swept again:
§20 of `counterpoint_solver_legal_set.md`.)*

**THE COMMITTED LIBRARY TODAY -- re-swept 2026-09-30 under SUBJECT QUALITY FIRST and THE COUNTERSUBJECT CLOSE.**
Every frame was re-swept and promoted by `tools\dcp\dcp_resweep_all.cmd` on the branch that built
`docs/Tier3_Design/subject_quality_first.md` (the library composer: Bach's voice-faithful heads, the drawn
operation chain, Bach's endings, at most ONE re-struck note in the subject, CS1 and CS2, the quality-first order)
rebased onto `countersubject_close.md` (every countersubject closes with its subject on the home chord, IV, or the
primary chord holding the subject's last note). Every frame passes the re-sweep gates: the stamp carries
`restrike_max: 1` and the composer words; no subject, CS1 or CS2 re-strikes twice; every listed row is fault-free
(the prize span keeps every grail, a faulted one at its back -- an order, never a screen); every row's lines share
their last value and close. **`4-4_2bar_bar_2v` holds 397 of its 400 units**: three units crashed on MemoryError
(`failed_units` in its manifest: minor 1/86, minor 1/92, minor 5/10) and the operator kept the frame as swept
rather than re-sweep it (2026-09-30).

| frame | pairs | self-stretto | mirror-stretto | prizes (major / minor) |
|---|---|---|---|---|
| `4-4_1bar_bar_2v` | 109,953 (re-swept 2026-10-03, below) | 368 | 549 | **81** (53 / 28) |
| `4-4_1bar_bar_2v_line` | 88,188 | 189 | 601 | **8** (2 / 6) |
| `4-4_2bar_bar_2v` | 74,682 (397 units) | 12 | 25 | **0** |
| `4-4_2bar_bar_2v_line` | 51,058 | 2 | 22 | **0** |
| `4-4_1bar_bar_3v` | 6,076 triples, 347 admitted (re-layered 2026-10-03, below) | | | **52** (34 / 18) |
| `4-4_2bar_bar_3v` | 3,965 triples, 187 admitted | | | **0** |

**The 1-bar invertible frame re-swept and the 1-bar 3-line frame re-layered 2026-10-03 with SHADOWING PRICED**
(lane C, for the operator under his /goal; `docs/Tier3_Design/counterpoint_solver_legal_set.md` §20.3). Bob refused
every fugue4 piece for a countersubject landing on the subject's own note ("the countersubject hits the subject's
4th and 8th notes at the octave or unison"), so the countersubject solve now minimises those landings after the
metric class, lexicographically and never as a veto (`law_shadow`, `solve_class.solve_lexicographic`): S x CS1 in
the 2-voice sweep, S x CS2 in the layered one. A minor draw also keeps its class-only countersubject, so the minor
grail rung keeps capacity (major takes the full price). Shadows per bar fell from 1.69 to 0.76 (S x CS1) and 1.49 to
0.29 (S x CS2), against J. S. Bach's 1.09; both frames stamp `shadow_price: lexicographic`. Every seed-drawn duetto,
sinfonia, trio sonata, organ trio and fugue4 re-draws; pinned pieces keep their rows through the pin-only stores.

Fewer prizes than before (306 / 39 / 211 in the invertible, line and 3v frames): the one-repeat cap and Bach's
own heads and endings take the formula subjects that carried most of them (operator ruling R5: the tricks are
nice to have, not essential). The duetto draws its grails from `4-4_1bar_bar_2v`, which keeps 63 major and 34
minor. The table below is the library as it stood before, kept as the record.

**THE LIBRARY BEFORE 2026-09-30 -- re-swept TWICE on 2026-09-23 (fingerprints W7).** The SECOND sweep (the
numbers in the table) adds W7's two certifier fixes (`algorithmic_fingerprints.md` §4 W7): a suspension resolves
before the next strong beat -- in the solver law, the checker's R015 and the stretto certifier -- and a strong
beat NEITHER voice strikes must sound an invertible consonance or an admitted suspension
(`subject_dcp_stretto_points.held_accent_rejects`). Stored and live certification agree on every row (0
offsets). The FIRST sweep (charter §5.1 items 3-5) re-swept and promoted all six frames under three changes at once: the stretto certifier judges the whole
window the follower sounds (the leader's companion tail and its join, #0500's overhang -- below, *A stretto
is certified over the whole time its follower SOUNDS*); W4's subject law forbids beat octaves
(`counterpoint.law_beat_octaves` in the CP-SAT legal set, and `subject_dcp_statement_gate.statement_beat_octaves`
for a LINE frame, whose countersubject is constructed and never solved); and every row now stores
`fortspinnung_notes` (#0496 axis 2). The frame descriptions and the table below keep the numbers of the sweeps
that BUILT each frame; these are the numbers it has now:

| frame | pairs | self-stretto | mirror-stretto | prizes | one-material prizes |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v` | 90,392 | 606 | 1,136 | **306** (first sweep 382; before, 33) | 16.3 % (15.4 %; 30.3 %) |
| `4-4_1bar_bar_2v_line` | 93,812 | 320 | 1,075 | **39** (51; 13) | 12.8 % (11.8 %; 61.5 %) |
| `4-4_2bar_bar_2v` | 80,556 | 16 | 53 | **0** (3; 0) | -- |
| `4-4_2bar_bar_2v_line` | 85,233 | 4 | 49 | **0** (0) | -- |
| `4-4_1bar_bar_3v` | 3,911 triples, 393 admitted | | | **211** (272) | |
| `4-4_2bar_bar_3v` | 3,972 triples, 189 admitted | | | **0** (2) | |

On the first sweep, stored and live certification agreed on every row of every frame (0 offsets gained or
lost; before it the six manifests disagreed with the live certifier on 1,546 offsets). No row's certified pair
carries a beat octave. Composed on it, 40 of 40 invention seeds (C, G, Am, Dm x 1000-1009) compose (38 of
40 on the old library), with the same error kinds and counts; blind Bob ranked the top demos of the old and
new libraries even in the top half, with the mean rank leaning about one place to the old (charter §4 W7 Outcome).
On the second sweep, no demo holds a dissonance through to the next strong beat. Invention C/1000 and G/1005,
duetto G/1001 and sinfonia C/1000 compose with 0 errors. Blind Bob refused the MATERIAL of the top demos again, not
the fix: two of the three he read are pairs the first sweep already held unchanged (charter §4 W7).

The voice count is **always** suffixed, so 2-voice and 3-voice frames are symmetric and
self-labelling:

- `4-4_1bar_bar_2v/`  — the 2-voice invention frame (subject + CS1). Since 2026-09-15 the COMPLEX
  product (`subject_source.product: complex`): composed subjects, each frozen against a solved
  countersubject — first promoted after the operator's blind ranking of prize demos put it ahead of
  the joint frame it replaced (13 of 20 winners against 0), then re-swept the same day with 1-bar
  heads drawn on Bach's opening rhythms (`head_rhythms: corpus`) and the density-neutral listed
  order, which a blind ranking of rows drawn from each frame's listed span put ahead of the first
  complex frame (10 of 20 winners against 7), then swept once more under the operator's subject rule
  (at least six notes, two note values before the close) and promoted: its listed rows average 8.68
  notes against 6.79 in the first complex frame.
- `4-4_1bar_bar_2v_line/` — the invention's LINE frame (`invertible: false`): composed subjects against CONSTRUCTED
  countersubjects (§4.7 of `docs/Tier3_Design/sg_engaging_subjects_solution.md`), every row certified at the octave.
- `4-4_2bar_bar_2v_line/` — the invention's 2-bar LINE frame (2026-09-17, #0468): the same composer and constructed
  countersubjects over a 2-bar I→V skeleton (`--length-bars 2 --harmonic-rhythm bar --invertible false`, 100 seeds;
  85759 pairs, 1306 invertible at all three distances, 0 prizes). The invention draws it when its seed draws a 2-bar
  subject (`subject_length_source: inventions`, Bach's measured 2 in 6). Blind Bob preferred the 2-bar invention in
  both pairs heard (C/1000, G/1005).
- `4-4_1bar_bar_3v/`  — the 3-voice sinfonia frame (subject + CS1 + CS2), design S8, LAYERED onto
  `4-4_1bar_bar_2v` (`--voices 3`). Re-layered onto the frame re-swept for #0436/#0391 and the tonal answer: 497
  subjects layered, 3,900 candidate triples, 288 admitted (18 prizes), every pair invertible at the octave, tenth and
  twelfth.
- `4-4_2bar_bar_2v/` — the 2-bar invertible frame (a complex sweep, 100 seeds: 61,829 pairs, 0 prizes). The legacy
  `canon` genre (`form: canon`) draws it.
- `4-4_2bar_bar_3v/` — the 2-bar 3-voice frame, layered onto `4-4_2bar_bar_2v` (500 subjects layered, 72 admitted, 0
  prizes). No shipped genre draws it; a sinfonia brief with `subject_length_bars: 2` would.

**Removed 2026-09-16, the 2-bar frames restored 2026-09-17 (`89b97b6d`).** The operator's 2026-09-16 ruling ("remove
everything that wasn't just promoted") removed the joint-built frames `4-4_2bar_bar_2v`, `4-4_2bar_bar_3v`,
`3-4_1bar_bar_2v` and the earlier `4-4_1bar_bar_3v`; they stay in git history. `4-4_2bar_bar_2v` and `4-4_2bar_bar_3v`
came back the next day as complex sweeps, so `data/genres/canon.yaml` composes again. The three weaver anchors
(`prize_Am_1013_08`, `prize_C_1010_13`, `prize_C_1022_24`) exist in no committed frame.

`cs2_reference/` is a hand-kept reference, not a swept frame, and it is now the ONLY non-frame
folder here: `custom/` held four hand-authored operator sources and moved to
`../imported/_sources/` on 2026-09-21, which is the side of the line they belong on -- this tree
is swept output and says so above.

**Subjects the operator wrote himself live NEXT DOOR, not here** (ruling 2026-09-19). A monophonic
`.mid` imported by `tools\dcp\dcp_subject_import.py` gets its countersubject, answer and CS2 from this
same machinery, but its rows are written to `data/counterpoint/imported/<frame>/` -- a PIN-ONLY
tree no blind seed draw reads, which ACCUMULATES rather than being cleared, so a re-sweep of a
frame here can never delete one. A compose names it with `--subject-library imported --subject
import_<name>_00`. See `data/counterpoint/imported/_readme.md`.

## One manifest — every reader unions its two spans

A sweep writes a single `subject_prizes.yaml` (operator ruling 2026-09-01; the retired
complete `subject_all.yaml` is gone — the complete set OOMs structurally). It carries two
spans: the full **prize** stratum and the `--manifest-limit` ranked **subjects** top.
`subject_dcp_layered` (the CS2 sweep) lays a third line onto **every octave-invertible
survivor**, so it reads this file and **unions** the two spans (deduped by subject identity),
which recovers every prize even when `--manifest-limit` truncates the subject span — the joint
1-bar frame listed the top 500 of its 2,216 prizes. `--manifest-limit` therefore bounds only
the non-prize tail the layerer sees; the prize span is always full.

**The blind DRAW unions them too** (#0497, operator ruling 2026-09-21).
`subject_source_dcp_select._library_rows` builds the compose pool as the `subjects:` span in
ranked order plus each prize that span does not list, deduped by `stem` (the draw and the
`--subject` pin therefore see one identical library). Until then the draw read `subjects:`
alone while the pin read both, so a prize the cap dropped was pin-only — 12 of the invention
line frame's 13, with no rung to float them inside the cap. A prize whose rank IS inside the
cap is listed verbatim in both spans, so the dedup is what stops the invertible frame drawing
its 33 prizes at double weight. Every committed row is named, and the union refuses an
unnamed one rather than dropping the prize span behind a `None` key.

## Current sweep — search, resume, export

The offline sweep composes a line and checkpoints it without a metre. It then fits the frozen line to eligible frames and certifies its counterpoint in each one. Use the current commands here for a new sweep. The older recipes below record the manifests that shipped with earlier releases.

```powershell
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --seeds 24
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --resume output\subjectgen\<run>
.venv\Scripts\python.exe tools\dcp\dcp_pack_subjects.py output\subjectgen\<run>
```

The sweep prints its run directory and defaults to 32 workers. `--metre` and `--length-bars`
filter the second stage. `--resume` reuses the saved plan and completed candidate receipts.
Every accepted candidate carries a solo MIDI and a YAML listing its certified combinations.
The export writes one flat `subjects.yaml` per frame under the run's `library` folder. It
preserves the capability fields for later filtering. The existing promotion command can
read that folder explicitly with `--src`.

See [the meter-agnostic sweep design](../../../docs/Tier3_Design/subject_search_meterless.md).

### From a sweep to the committed library (the test11 run, 2026-11-30)

The stages run in this order, each reading the one before it:

1. **Sweep.** `dcp_subject_search.py --cs --seeds 64 --workers 16 --out output\test11 --devices 6`.
   Stage 1 composes unmetered units and checkpoints each one under `<run>\unmetered`. Stage 2 takes
   each frame in turn (3/4, 4/4 and 6/8 at one and two bars; 12/8 at one bar) and certifies the
   lines. Before a frame's workers start, the parent maps the shared subjects into that frame on a
   single thread, so the console is quiet for some minutes at each frame boundary. At the end of a
   frame the sample watcher finishes its audition files, which adds a further quiet spell.
   `--resume <run>` continues from the checkpoints.
2. **Collect (optional, a look at the whole yield).**
   `dcp_collect_subjects.py <earlier run> <later run> --out <file>` writes one flat `subjects.yaml`
   of every accepted subject with a clean audition. The later-listed run wins where they overlap.
   The test11 run, collected over test8, gave 6,056 subjects in 6,412 frame placements. Collect
   writes the file named by `--out` and nothing else, so it leaves the library as it stands.
   The committed `data\counterpoint\subjects.yaml` also holds the three-voice frames (2026-12-01), added
   by `dcp_catalogue_from_manifests.py`: their sweep's run folder is gone, so the one-shot reads each `*_3v`
   manifest, groups its rows by subject line, certifies each line as a sweep's audition would (the best-ranked
   combination that builds a clean audition names the `devices`; a subject with none keeps `devices: 0` and
   stays listed) and merges the entries. Re-running it replaces those frame records.
3. **Pack.** `dcp_pack_subjects.py <run>` exports one flat `subjects.yaml` per frame into
   `<run>\library\<frame>\`. It runs for several minutes, so it is best left without a time limit.
4. **Promote.** `dcp_promote_subjects.py --src <run>\library` copies the frames into
   `data\counterpoint\subjects`. It checks everything before it writes and refuses a manifest
   stamped `product: joint`, a reused stem, and a re-sweep that drops a stem a published piece pins
   (section 3 below, and `pinned_subjects.yaml`). Promotion renames every row of a replaced frame,
   so the pins are worth reading first.
5. **Three-voice layer.** `dcp_subject_search.py --voices 3 --metre <n/d> --length-bars <b>` layers
   a third invertible line (CS2) onto the *committed* two-voice frame of that metre and length,
   and writes the `_3v` frame folder. It reads the library that promotion filled, so stage 4
   precedes it. One invocation covers one frame; `--configs <file>` with `voices: 3` entries
   covers several.

The sweep's worker pool is `SupervisedPool` (`src/subject_generator/subject_dcp_supervised_pool.py`):
one spawned process per unit, a one-hour limit per unit, and two re-runs of a unit whose worker is
lost. A worker that vanishes therefore ends as a reported failure of that unit and the sweep goes on.

Open points, each to be settled by a measurement:
- The layered sweep reads `invertible_at` (including the octave) and `harmonic_skeleton` from the
  committed rows. Packed rows of the test11 run carry both: `3-4_1bar_bar_2v` holds 4,657 of each,
  with the octave among the invertible distances.
- Promotion accepts the packed folder. A promote of the test11 library into a scratch `--dest`
  wrote all seven frames, each as `subject_prizes.yaml` (the packed `subjects.yaml`, byte for byte
  in size), `provenance.json` and `_readme.csv`, with no rendered demos. That run could not test the
  pin check, which reads the committed frames' `pinned_subjects.yaml` and the `publish\` briefs; the
  promote into `data\counterpoint\subjects` is where it applies.
- The layered sweep was recorded for the 4/4 sinfonia frames. A trial with `--max-units 2` on all
  seven frames (2026-11-30) layered 3/4 and 4/4 (22 triples checked per frame) and finished cleanly on
  all seven. The compound frames yielded no candidates: 6/8 at one bar gave 0 combinations from 40
  units, and 6/8 at two bars and 12/8 gave none from 2. The full run (2026-11-30, 8 workers; a first
  attempt at 16 died of `MemoryError` and was resumed) kept that: the three compound frames gave 0
  candidates and have no 3-voice frame. Promoted: `3-4_1bar_bar_3v` (1,521 candidates), `3-4_2bar_bar_3v` (599), `4-4_1bar_bar_3v` (694) and `4-4_2bar_bar_3v` (22). The 4/4
  frames replaced the old rows built on the earlier subjects; five rows in the 1-bar frame and one in
  the 2-bar frame are carried in `pinned_subjects.yaml`. A trial of 3/4 2-bar rows layered under 6/8
  2-bar (8 units) produced pairs in 6 and an accepted row in 2: `layer_one` does not check a row
  against the metre it is layered under. Whether that reuse is musically right (a hemiola against the
  6/8 beats) is untested by ear.

`tools\dcp\dcp_layer_all.cmd` runs stage 5 for every frame in `tools\dcp\dcp_frames_3v.yaml` as one
command (`--resume <run>` continues; `--max-units N` makes a short trial; `DCP_WORKERS` sets the
workers, default 16), under the machine lock.

## Historical pipeline — search → (finalize) → promote

Run everything with the checkout's own venv python. All commands are PowerShell, from the
worktree/checkout root.

### 1 · historical search and measurements

Sweeps a frame, certifies invertibility in double counterpoint, ranks, and writes the two
manifests + demos into a scratch `--out` folder. The sweep has **two modes**, and choosing the
wrong one is the classic *"no prizes"* surprise — read the next block before running.

#### Two sweep modes — `--skeletons` vs the seed sweep

Once the frame is fixed, generation has exactly **two axes**:

1. **The harmonic skeleton** — the chord-per-slot progression. Every skeleton opens on the tonic
   and closes on `V`, so only the *interior* slots vary. Its size is therefore **fixed by the
   frame**, not a knob:

   | harmonic slots | interior slots | skeletons / mode |
   |---|---|---|
   | 1 (`1-bar` @ `bar`) | 0 | **1** (tonic only) |
   | 2 (`2-bar` @ `bar`, `1-bar` @ `half_bar`) | 0 | **1** (I→V) |
   | 3 | 1 | several |
   | 4+ | 2+ | many |

   (`slots = slots_per_bar(harmonic_rhythm) × bars`; `bar`→1/bar, `half_bar`→2/bar.)

2. **The composed subjects and their countersubjects** — which subjects a unit composes (12 per
   unit, each a corpus head class, shape and rhythm developed into a line; since 2026-09-30 the library
   composer's, above) and which countersubject rhythms it solves against each (4 draws per invertibility
   mode). **This is where prizes live.**

`--skeletons` enumerates axis 1 exhaustively and runs **one unit per (skeleton, opening degree)**
at a single realization depth — deterministic, complete over skeletons, zero redundancy. The
**seed sweep** (the default; `--seeds N`, no `--skeletons`) re-runs those units under N seeds,
and each seed composes **different subjects and draws different countersubject rhythms** — i.e.
it samples axis 2 deeply. The two modes are not rivals; they cover different axes:

- **Many skeletons (≥3 slots)** → `--skeletons` is right: enumerate every progression exactly
  once instead of re-hitting the common ones by luck.
- **Few skeletons (the 1- and 2-bar bar-rate invention frames = 1 skeleton) → the seed sweep is
  right.** `--skeletons` there runs just **4 units** (2 modes × 2 opening degrees × 1 skeleton),
  a few hundred pairs, and finds **essentially no prizes**. All prize variety on these frames
  lives in axis 2, which only seeds reach.

**Both committed 2-voice libraries were built by seed SWEEPS, not `--skeletons`** — each by a COMPLEX sweep of 100
seeds (the 1-bar 2026-09-16, the 2-bar 2026-09-17; the table's 2-bar row is the retired joint frame's, ≈500 seeds /
≈400k pairs, 2026-09-01) — and prize density depends on the frame AND the product:

| frame | product | pairs | with self-stretto | prizes | prize rate |
|---|---|---|---|---|---|
| `4-4_1bar_bar_2v` | complex, 100 seeds | 75,896 | 89 | **33** | 0.04 %/pair |
| `4-4_2bar_bar_2v` | complex, 100 seeds | 61,829 | 3 | **0** | 0 |
| `4-4_2bar_bar_2v` (retired) | joint, ≈500 seeds | 398,762 | 1,082 | **161** | 0.04 %/pair |

(The first complex 1-bar frame, on distinctive-only heads and with no note floor, held 134 prizes from
77,866 pairs: denser subjects stretto less often. The joint 1-bar frame before it
held 2,216 prizes from 398,600 pairs, 0.56 %/pair. Joint pairs
are many countersubjects of few subjects, and a joint subject is bent until it strettos; a complex
subject is composed first and never bent, so fewer of them stretto, but the listed rows are
distinct composed subjects. Distinct prizes saturate with depth, and a sweep since stage D also
refuses every pair that is not answer-clean — see below.)

**Answer-clean (stage D, 2026-09-02).** The sweep refuses a pair whose countersubject, transported
to sound against the answer, carries a hard fault there, and stamps `answer_clean` on every row it
writes. **The composer never reads that stamp** (2026-09-21): it is a sweep-time cache of a pure
function of the row, and it goes stale whenever `counterpoint.answer` moves — the flattening clause
below left 8 committed rows stamped clean whose transported countersubject now carries a hard fault
against the answer they sound. So the verdict is RECOMPUTED per row (`subject_dcp_render.
pair_from_survivor`, 1.8 ms a row), which skips a non-clean row in a draw and refuses a pin on one
wherever the exposition sounds the countersubject against the answer (`subject_source_dcp_select`).
This also covers a frame swept before 2026-09-02, which carries no stamp at all.

**The second entry as it sounds (2026-09-16, #0436 / #0391).** The verdict judges the answer as an
EXACT transposition of the subject (its contour following its steps, its accidentals making every note
a perfect fifth or fourth above: F# for B in C), and the countersubject transported with it ABOVE the
answer, where the exposition sounds it (`counterpoint.answer_transposition.second_entry`,
`counterpoint.certify.answer_profile`). The two frames an answer exposition draws were re-swept under it:
`4-4_1bar_bar_2v` (the duetto) and `4-4_1bar_bar_2v_line` (the invention). The 3-voice frame was re-layered onto the re-swept invertible frame.

**Which notes a tonal answer mutates (2026-09-16, amended 2026-09-21).** Only the head's STRUCTURAL dominant is
answered a fourth up: a degree 5 that opens the subject or is reached or left by a leap
(`counterpoint.answer.tonal_notes`). A 5 the head passes through by step, and every neighbour of a mutated 5, takes
the real fifth, and a subject with no structural dominant in its head is answered real. Measured over Bach's
imitative expositions: 12 of 14 opening 5s mutate, 3 of 50 passing 5s do, and the neighbours of a mutated 5 keep the
fifth. The former rule mutated every head degree 5, 6 and 7, which turned a head running up through its dominant
into a repeated note and a chromatic slide. A prize's stretto against its answer is judged against this answer, with
the answer's own accidentals. All three frames were re-swept under it.

**And a mutation may never FLATTEN a rising step into a repeated note** (2026-09-21, #0510; the fresh corpus read is
`data/mined/_corpus/tonal_answer.yaml`, `tools/research/mine_tonal_answer.py`). The test above judges each degree 5 alone, so
a subject that CLIMBS by step to its dominant and then leaves it by a leap had that crest mutated — and the answer
then sounded the note it had just sung, which blind Bob heard as *"the stair isn't there"*. Over the 24 tonal answers
of the same population the fourth is a contiguous RUN (22 answers hold exactly one), **no run begins on a rising step
(0 of 26)**, and one answered interval in 357 is flattened to a repeat at all. So a run whose entry would flatten a
rise is DROPPED, and a head left with nothing to mutate takes a REAL answer. The mirror clause — a run LEFT on a
falling step, which Bach repairs by carrying it forward (BWV 870) — is deliberately NOT written: blind Bob read our
unrepaired form of it (`prize_C_17_00`, 5 4 3 2 1 answered 1 1 7 6 5) and called it *"Orthodox, and right"*. Over the
committed library the clause moves 163 of 3778 rows: 43 lose their tonal answer entirely and 120 keep a shorter run.
**Every frame here predates it, and a row stores no answer** — the answer, its type and its `answer_clean` verdict
are all recomputed from the row's own pitches at draw time — so no frame is left claiming an answer it no longer has.
The one thing a row DOES store that the answer feeds is its certified stretto set, and **9 of the 163 carry one**;
those 9 join the re-sweep already owed for the stretto gate's own 2026-09-21 relaxation, rather than opening a
second one.

The same read REFUTED **#0489**, which asked for the head's opening INTERVAL to be protected from turning a step into
a leap: Bach opens it 7 times in his 24 tonal answers, closes it 6 and keeps it 11 (BWV 847's G A-flat is answered C
E-flat). Changing the first interval's class is his practice, and no clause guards it.

A 1-bar subject self-strettos trivially; a 2-bar subject rarely — so the **2-bar frame was ≈14×
prize-poorer** at equal depth (≈400k pairs each, both joint). "Lots of 2-bar prizes" therefore needs a **large seed
budget** (distinct-prize yield scales ~linearly with pairs until the composed-subject space saturates). Skeletons
cannot help a 2-slot frame — it admits exactly one.

#### Commands

**2-voice invention library — PRIZE-mining (low-slot frame → seed sweep, NOT `--skeletons`):**
```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --seeds 500 --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_2bar_bar_2v
```
Raise `--seeds` for more distinct prizes; watch the prize count flatten (saturation) in the live
tallies.

**The committed 1-bar library** (≈10 min at `--workers 32`, which needs ≈12 GB of free commit memory;
33 prizes in the sweep before 2026-09-17):
```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --seeds 100 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --out output\subjects_complex_v3\4-4_1bar_bar_2v
```
**Multi-skeleton frame (≥3 slots) — complete skeleton coverage via `--skeletons`:**
```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --skeletons --length-bars 4 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_4bar_bar_2v
```

**3-voice sinfonia frame** (layers CS2 onto the committed 2-voice frame — reads its
`subject_prizes.yaml`, unioning the prize and subject spans; the 2-voice sibling must be
swept + promoted first). `--out` is the **parent**: the layered sweep names its own
`4-4_1bar_bar_3v` subfolder under it (it knows its frame), so a 3-voice run can never land in
a 2-voice-named folder:
```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --voices 3 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp
```
Since 2026-09-30 the layered sweep REFUSES a committed 2-voice frame whose `subject_source` records no
`restrike_max`, or a value other than the cap it layers under (`subject_dcp_provenance.assert_swept_at`, addendum
A10): its countersubjects were not made and gated under this sweep's cap, so the refusal names the 2-voice re-sweep
and promotion to run first. Every frame committed before 2026-09-30 is refused until its 2-voice sibling is
re-swept.

Add `--max-units 20` for a quick sanity slice before the full run.

### 2 · finalize (after a killed run, or to name an older frame) — `tools\dcp\dcp_finalize_manifest.py`

A run killed before its final stage leaves `subject_prizes.yaml` with **every row already named by
its rank** — since 2026-09-29 the sweep names every row at every manifest rewrite
(`subject_dcp_output.rank_stems`, `subject_dcp_run` / `subject_dcp_layered`) — but no prize demos
and no `_readme.csv`, which are written once, at the end. Finalize completes it from the manifest
alone, no re-solve (`subject_generator.subject_dcp_finalize`):

- **It names by RANK**, the row's position in the frame's whole library order, never its place in
  a span. A `subjects:` row's rank is its position there. A prize's is the position of its own
  ranked copy when the `subjects:` span lists it, else the `NN` of the name the sweep gave it, which
  must lie beyond the listed span: under the quality-first order a grail may sit anywhere in the
  order, so its place in the `prizes:` span is not its rank.
- **It renders** the demo family of every prize whose `.mid`, `.note` and `.yaml` are not all
  present (the `.pdf` is best-effort), stamps any `stem: null` line, and rewrites `_readme.csv`. A
  frame whose prize demos are all there re-renders nothing and only names any unnamed row.
- **It refuses**, naming the fix (re-sweep the frame): a named row whose name disagrees with its
  rank; a prize span that does not rise in rank; a `subjects:` span listing one subject twice; a
  prize-span row that is not a grail, or a listed grail the prize span omits; a manifest with no
  prizes (a complete run names every row itself and needs no finalize). A LEGACY killed manifest —
  written before the rewrite named its rows, every row `stem: null` — is named wherever the rank is
  in the file (every `subjects:` row, every listed prize); one holding an UNLISTED grail is refused
  with "re-run the sweep", because that grail's rank is in no file.

Promote refuses an unnamed row, so run this first on a legacy manifest.
```
.venv\Scripts\python.exe tools\dcp\dcp_finalize_manifest.py output\subjects_dcp\4-4_1bar_bar_2v
```

### 3 · promote — `tools\dcp\dcp_promote_subjects.py`

Copies the manifest + the demos + a provenance stamp verbatim from the scratch `--src` into
the committed library here, keyed by each manifest's frame header. `--src` is the **parent**
of the frame folder(s).
```
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src output\subjects_dcp
```
A promote never touches a frame's `pinned_subjects.yaml` (below). It REFUSES, before writing anything:
- a manifest that reuses one of the store's stems;
- a re-sweep that would DROP a row a published bundle pins (every `subject_stem` a `.brief` in the shared
  `publish\` pins from this library). Carry each such row VERBATIM into the frame's store first, then promote.

**The pin-only store, `pinned_subjects.yaml`** (2026-10-01; `src/subject_source_dcp_pinned.py`). A re-sweep
renames and replaces every row, so a piece that PINS its subject by stem names a row that no longer exists. The
2026-09-30 re-sweep did that to published 010 and the approved duetto D/37, and both stopped composing.

A frame therefore keeps, beside its manifest, the rows a published or approved piece still pins, VERBATIM from the
manifest they were swept into. Each entry carries `pinned_by` (the piece) and `from_rev` (the revision). The store
is PIN-ONLY, like the `imported` tree: a pin may name one of its rows, and no seed draw sees them. A stem in both
the manifest and the store is refused as ambiguous, and so is a store whose `frame:` header is not the manifest's.

Today it holds two rows, both from `5234e80e6`:
- `4-4_1bar_bar_2v`: `prize_C_42_09` (duetto D/37);
- `4-4_1bar_bar_3v`: `prize_Am_1283_160` (published 010).

Add a row only for a piece that pins it; delete it when nothing does. A seed-drawn published piece pins nothing, so
a re-sweep redraws it. Q1 set B reports that move, and republishing is the operator's call.

### Re-render rows — `tools\dcp\dcp_render_entry.py`

Every manifest row is a lossless render source (pitch levels + skeleton + frame header), so any
row rebuilds its demo family without re-solving. The tool takes the rows a manifest names
(`--stem <stem>`, repeatable, kept under that name; every sweep manifest since 2026-09-29, killed or
complete, names every row, and a legacy one is named by the finalizer above) and/or the first N rows of the
`prizes:` span (`--prizes N`) and of the `subjects:` span (`--ranked N`, named by position), and
writes them under `<manifest dir>\renders` unless `--out` names another folder:
```
.venv\Scripts\python.exe tools\dcp\dcp_render_entry.py data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --stem prize_Am_15_193 --out d:\downloads\serenda\renders
```

**After a change to the demo renderer** (`midi\subject_demo.py`) the committed demos here are the
OLD renderer's until the frame is next re-swept. `--committed` refreshes them in place, one frame
per call and alone: it re-renders every row whose demo is committed beside the manifest, and
replaces a demo family only where a SOUNDING file (`.mid`, `.note`, or the `.yaml` row-file)
moved. The `.pdf` is never the trigger -- Ghostscript stamps every engraving with its date and a
fresh ID, so it never matches -- and so a change to the engraving ALONE
(`output\subject_demo_pdf.py`) is not refreshed by it: re-promote the frame for that.
```
.venv\Scripts\python.exe tools\dcp\dcp_render_entry.py data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --committed
```

### Re-solve one subject — `tools\dcp\dcp_resolve_subject.py`

Re-solves ONE committed subject line of a 3-voice frame under the CURRENT solve and choice rules, keeping the
subject: the sweep's 2-voice search freezes the line and solves its countersubjects, the library keeps one
(harmony first, then capability), and `layer_one` adds CS2. The line's rows in the frame manifest are swapped
for the new ones in the packer's order, `_readme.csv` is regenerated, `provenance.json` records the swap under
`resolved_lines`, and the catalogue entry moves to the new id (a new CS1 makes a new line stem, so a new id).
`--dry-run` prints the new rows and writes nothing. First used 2026-12-15 on CCOCNDXG -> CD25WB6L (publish 025's
bar 2, `counterpoint_solver_legal_set.md` §20.4).
```
.venv\Scripts\python.exe tools\dcp\dcp_resolve_subject.py --frame 4-4_1bar_bar_3v --subject CCOCNDXG --dry-run
```

### Re-rank a committed frame — `tools\dcp\dcp_rerank_manifest.py`

Read-then-report: re-gate and re-rank a committed frame's rows through the CURRENT rules
(without re-solving) and print the diff — how many rows re-evaluate clean vs are lost to a
gate the sweep predated, and the prize count before vs after. It writes nothing; promoting a
re-ranked manifest is a separate operator decision, and only a **re-sweep** recovers pairs the
old dedup discarded (they are not in the manifest to recover):
```
.venv\Scripts\python.exe tools\dcp\dcp_rerank_manifest.py data\counterpoint\subjects\4-4_1bar_bar_2v
```
Since 2026-09-29 a committed frame is re-gated as the LIBRARY it is: under R1's countersubject re-strike cap, so a
row whose CS1 (or CS2) re-strikes more than once is reported LOST, and re-ranked in the quality-first order. The
report also counts, then lists, every row whose stored `faults` a live recount of its subject line no longer gives
(`subject_faults.stored_fault_disagreements`; a row that stores no `faults` counts as one). Every committed frame
predates stored faults, so today EVERY row is listed (500 of `4-4_1bar_bar_2v`'s 500, 535 of the line frame's 535);
after the re-sweep the number is 0, and a non-zero count then means the ledger changed under a stored judgement.
The read-only run of 2026-09-29: `4-4_1bar_bar_2v` 478 of 500 rows re-gate clean, 22 lost (15 to the cap alone, 7
to gates that predate it), prizes 306 -> 290; `4-4_1bar_bar_2v_line` 509 of 535 clean, 26 lost, all to the cap,
prizes 39 -> 37.

### Historical re-sweep after 2026-09-17 — every frame, 2-voice first

The register-neutral solve and the span law change every countersubject, so every frame is re-swept, in this
order. **`tools\dcp\dcp_resweep_all.cmd` runs the whole sequence in one go** and stops at the first step that fails,
before anything after it is promoted (`$env:DCP_WORKERS` sets fewer than its default 24 workers, his count for the
re-sweep since 2026-10-07); it holds the machine lock for the whole run, and `tools\dcp\dcp_resweep_all.cmd <step>` resumes at a step, keeping the ones before it.
A unit a MemoryError kills is re-run once after its sweep's pool drains; one killed on both runs is logged at the end,
recorded in the manifest's `failed_units`, and the step still completes (operator ruling 2026-10-07: *"these
occasional memory errors are inevitable"*). Any other crashed unit fails the step. By hand, from the checkout root
(PowerShell): the 2-voice sweeps are independent; the 3-voice layering reads the PROMOTED 2-voice invertible frame,
so promote those first. Each sweep composes the same subjects from the same seeds, but which of them a frame
LISTS changes, because a subject's rung and rank depend on its countersubjects (the 2026-09-17 re-sweep kept 144 of
the 1-bar invertible frame's 500 listed subjects; a line frame, which lists each subject's first survivor, kept
nearly all). *(Under the quality-first order of 2026-09-29 a subject's place depends on its own line and its sweep
position, and on its countersubjects only through whether it survives at all.)*
```
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\resweep\4-4_1bar_bar_2v
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --invertible false --out output\resweep\4-4_1bar_bar_2v_line
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\resweep\4-4_2bar_bar_2v
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --invertible false --out output\resweep\4-4_2bar_bar_2v_line
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src output\resweep
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --voices 3 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --out output\resweep3
.venv\Scripts\python.exe tools\dcp\dcp_subject_search.py --voices 3 --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --workers 32 --out output\resweep3
.venv\Scripts\python.exe tools\dcp\dcp_promote_subjects.py --src output\resweep3
```
The last sweeps took about 10, 5, 31 and 3 minutes (2-voice, in that order) and 2 and 10 minutes (3-voice) at 32
workers, which need about 12 GB of free commit memory. What each frame should show is predicted in §20 of
`counterpoint_solver_legal_set.md`: countersubject spans at Bach's (1-bar median about 4, never above 7; 2-bar
median about 6), CS2 no longer a median 14.

## The knobs — each controls exactly one thing

| flag | controls |
|---|---|
| `--seeds` | **seed-sweep depth**: number of random units per (mode, opening degree) — each seed a fresh batch of composed subjects + countersubject draws. The prize lever on low-skeleton frames. Default `24`; the committed libraries used ≈100. **Ignored under `--skeletons`** |
| `--seed-base` | first seed of the sweep (default `0`); shift it to extend an existing sweep with fresh, non-overlapping draws |
| `--skeletons` | enumerate every harmonic skeleton **once** (deterministic, complete, no redundancy) instead of the seed sweep. Right only for **≥3-slot** frames; on a 1-skeleton frame it runs 4 units and finds ~no prizes (see *Two sweep modes*) |
| `--max-units` | how much of the sweep space actually runs (cost / coverage; `0` = all) |
| `--manifest-limit` | how many top-ranked subjects `subject_prizes.yaml` lists in full beside the always-full prize span (`0` = all; default 500). Bounds only the non-prize tail the CS2 layerer sees |
| `--demos` | how many top-ranked survivors are **rendered** as demo files (every prize is rendered on top regardless). Affects neither manifest: every listed row is named either way |
| `--voices` | `2` = fresh S+CS1 sweep; `3` = layer CS2 onto the committed 2-voice frame |
| `--invertible` | `true` (default) = the invertible frame; `false` sweeps its LINE frame (the `_line` folder): each composed subject frozen against countersubjects constructed from Bach's countersubject figures (see *Invertible and line frames*). Recorded in the manifest `frame:` header; a campaign frame sets `invertible:` in its config instead |

Every sweep composes 12 subjects per unit and solves 4 countersubject draws per invertibility mode against each
(`subject_dcp_complex`); the stamp `subject_source` records it. There is no product or head-source switch: the
joint head-first solve, its enumerated head pool, `--product`, `--head-source`, `--per-mode-limit` and the
`kopfmotiv_min_pool` tunable were retired together in Session 4.

A **prize** (GRAIL) is a survivor invertible at BOTH the tenth AND twelfth, **and** strettable
against BOTH a delayed copy of itself (**self-stretto**) AND its melodic inversion
(**mirror-stretto**) — the rarest find, always rendered and listed regardless of the curated cap.
Self-stretto is the binding rarity on longer frames: a 2-bar subject seldom self-strettos, which
is why the 2-bar frame yields ≈30× fewer prizes than the 1-bar (table above).

**A stretto is certified over the whole time its follower SOUNDS (2026-09-22).** A delayed
follower owes its whole statement, so it runs `delay` past its leader's end, and the leader
carries on over that overhang with cs1's tail (#0500). The self and mirror passes therefore
judge the leader as `counterpoint.stretto_tail.lead_line` -- the subject, then cs1's tail moved
into the subject's contour frame -- which is exactly the line the entry renderer emits. Judging
only the two statements' overlap had certified duetto G/1007's mirror stretto at 3/8, whose join
into the tail sounds parallel unisons; and cs1 was never certified against the INVERSION a mirror
follower sounds, nor at the metric positions a delay moves its tail to. Re-certified over the
rows committed BEFORE the 2026-09-23 re-sweep, the live offsets fell from 1,756 to 641 and the prizes to 23 / 13 / 17 / 0 / 0 / 0
(1-bar 2v / 1-bar line / 1-bar 3v / the three 2-bar frames). The answer pass keeps the bare
statements: no treatment renders an answer follower at a delay.
