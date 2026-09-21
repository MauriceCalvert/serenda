## 2026-09-18 (15:02) — N-voice prelude: the selection data left the code, and nvoice_corpus became a facade

The operator, verbatim: *"tools\nvoice_corpus is a huge hard-coded mess, this must be yaml data, not code, the
follow-up aim is to make the entire engine n-voice capable for all genres. fix this first."* He also approved the
P4 baselines (`d:\downloads\serenda\baseline_2026-09-17`, "all approved"), so S1's referent exists.

THE DATA. `data/selection/` is a new data kind with its own `_readme.md`, listed in `data/_readme.md`.
`populations.yaml` holds the pinned populations -- members as catalogue triples -- each with the recipe that
RE-DERIVES it (`base:`/`from:`/`union:`, then `candidates:`, `keep:`, `numbers_in:`/`numbers_not_in:`,
`without:`, `plus:`), beside the named number sets, movement sets, duplicate sources and bases.
`families.yaml` holds the bar-role thresholds, the two selection FAMILIES with their gates, and the named
SELECTIONS with each test's own data. Two exact-key loaders cross-check each other (a family may only refuse a
number set the other file declares; a parent must be written above its child; a `without:` may only drop a
member) and ship 19 fixtures they must reject. What stays code is stated in the readme: arithmetic identities,
float tolerances, the five role tokens, the three selection TESTS, and the NAMES of the gates and verbs -- a gate
no reader applies could only be a silent no-op.

THE CODE. `tools/nvoice_corpus.py` went from 821 statements under an M008 opt-out to a 26-statement FACADE over
sixteen siblings (`nvoice_settings`, `_bar_role`, `_voice_bar`, `_piece`, `_stream_read`, `_bar_clock`, `_verdict`,
`_select_streams`, `_line_merge`, `_line_census`, `_select_lines`, `_rederive`, `_rederive_report`, `_provenance`,
`_device_labels`, `_chord_window`, plus `_movement_key`, `_population`, `_population_load`, `_selection_load`,
`_selection_sets`, `_data_read`, `_rank`). Every one is under the 80-statement cap, so the opt-out marker -- a
named review gate the S0 report left open -- is gone. It was claimed on "a flat list of single-purpose
functions", which a bar clock, two selection families and a derivation engine never were.

NO MEASURED VALUE MOVED, and that is the gate. Every population reproduces on its design bar count, and every
field of every population row -- members, bars, cite, and each reject with its reasons and shares -- is identical
to the pre-refactor run (compared once, uncommitted, per Q1(c); never a test, E008). Of the 66 staged artefacts,
62 are identical bar the corpus stamp and 4 differ only in prose: one cite string now names the data file, two
carry the finding renumber, and one carries the waiver's single spelling.

WHAT DID CHANGE, each deliberately and each in the artefact's `restaged` note. (1) The family `lines4` is `lines`:
the name is not the voice count. `LINES4_VOICES = 4` was handed `pop.voices` and IGNORED it, so a population
declared at any other count was silently censused at four -- the one thing stopping that census generalising past
N=4. (2) `criteria` is the two data files ECHOED instead of a code-side transcription under python NAMES.
(3) `notes` is derived per base and per voice count, with fig3's second reading under R1-figural a declared
`also_report_under` row. (4) A TWELFTH population, `accepted_2v_preludes`, is declared like the other eleven: it
lived as a literal in `mine_b3_change_beat` and so escaped both the re-derivation and the metre-change census.
It reproduces (19 members, 981 bars) and changes no metre -- closing the hole the last re-stage reported as open.

FOLDED BESIDE IT (A007, each a real second home): the rank vocabulary, which had five spellings, into
`nvoice_rank` (N=4 deliberately absent -- the inner ranks are unmeasured, and the reader says so rather than
inventing names); the Q4 floor-exception waiver, which was stamped into two artefacts under two DIFFERENT strings
as the same ruling; `fig4_solo_clean`'s 158 census bars, re-typed beside the population that already carried them;
`QUALITY_INTERVALS`, a second copy of `theory.chord_spelling`'s table that omitted `augmented` -- a quality
certify legally admits, so the tool would have asserted on a legal corpus row; `FULL_MIDI_RANGE` (L002/#0373);
and `M11` into a movement set.

BRANCH HYGIENE. The worktree was fast-forwarded onto master `bc3a4ed3` (it carried no commits of its own). This
branch's `#0481` collided with master's and is renumbered **#0484** throughout, including the artefacts that
cite it.

GATE: 337 targeted tests pass; `lawcheck --new-only` clean over all 55 branch python files; `validate.py` 450
findings valid; every new module measured directly against M008. NOT COMMITTED.

FILED #0485: the SIBLING tools' pre-registered band and prediction tables (`mine_texture_grammar:117-168` and
its kin -- whose own comment says "nothing but the design edits this table") and about nineteen remaining
shared-vocabulary duplications are still python. Its own session, because it needs a ruling this change did not
make: where a pre-registered prediction lives. One entry there has a live consequence --
`census_nvoice_seats.py:123` names a device `DEVICE_PRECEDENCE` does not carry, and nothing checks it.

NEXT: commit on approval, then S0's N=2 census half (i)-(viii), then S1.0. Design is at revision 7; its section 8
now records the measured engine-side obstacles to "n-voice for all genres": the producer layers are two-voice
(`fig_is_upper` about 62 times across 13 spun modules), and the mined register frame is keyed `upper:`/`lower:`
IN THE DATA, so a third voice has no band to draw -- a mining gap, not a refactor.
