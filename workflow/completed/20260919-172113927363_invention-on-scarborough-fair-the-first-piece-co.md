## 2026-09-19 (17:21) — Invention on Scarborough Fair, the first piece composed on an imported .mid subject

First real use of the `.mid` subject import. Delivered `d:\downloads\serenda\scarborough_invention\`.

THE SUBJECT. `scarborough_subject.mid` (4 bars, 3/4, the full opening phrase) is REFUSED and cannot
be made to work: it closes on the TONIC, and every DCP skeleton's final slot is V, so no skeleton
admits its arrival. His own recasts do: `_1bar` (closes on the tonic over the 1-bar frame's single
tonic slot) and `_2bar` (closes on degree 2 over I->V). Both read in Dm with ZERO alterations --
the tune's pitch set (D E F A) is wholly diatonic there -- and both pass every composer rule, so
no advisories.

IMPORTED BOTH, so whichever length the invention's seed draws is covered: 73/90 rows on the 1-bar
invertible/line frames, 73/112 on the 2-bar. ~4 minutes total.

THE PIECE. `--genre invention --seed 1000 --home-key Dm --subject-library imported --subject
import_scarborough_00`: seed 1000 drew the 1-bar subject; 37 bars, 598 notes, **0 errors**, 6
warnings, journey Dm-Dm-Am-F-Dm. Bar 1 is the tune note for note at concert pitch (D4 A4 E4 F4 E4
D4) and the tonal answer enters in bar 2 with the countersubject above. Provenance carried: the
`.brief` has `subject_library: imported` / `drawn_subject: import_scarborough_00`, the trace says
`gesture imported(scarborough)`.

The context-free `tools/check_piece_cli.py` additionally calls 2 masked_resolution items HARD (bars
11 and 24) which the compose-time checker, which knows the harmonic plan, classifies as warnings.
The compose verdict is the E010 gate and it is clean; the two bars are worth his ear. NOT auditioned
-- no render requested, and the ear is his.

CONTRAST, the Yesterday attempt earlier: refused for a different reason entirely. Its one chromatic
G# (a raised tonic in the only key that opens on a legal degree) is unspellable -- `cell_pos_midi_table`
binds every attacked note to its slot's WARRANTED spelling and a major slot warrants no raise -- so
all 360 solves were infeasible. Isolated it: G#->G natural gives 15 pairs, shortening the long held
note changes nothing. No key avoids it (D major needs a flattened 7th and the table has no lowering
branch; D minor needs two raises; A minor spells it perfectly but opens on degree 4, which
`pair_from_survivor` cannot rebuild). Operator's call, not taken.

OUTSTANDING (blocking the commit of the import work, which is still uncommitted on
`s/mid-subject-import`): the importer MISDIAGNOSES an unspellable note. It runs every solve, finds
nothing, and reports "the subject admits no clean countersubject as written -- a musical result, not
a tool failure", which is false. Fix: `admitting_skeletons` must also require that a skeleton can
SPELL the subject (membership in `cell_pos_midi_table`, the grid's own authority -- no duplicated
rule), refusing up front and naming the offending notes. A skeleton whose slot WARRANTS the raise
would then admit, which is musically right.
