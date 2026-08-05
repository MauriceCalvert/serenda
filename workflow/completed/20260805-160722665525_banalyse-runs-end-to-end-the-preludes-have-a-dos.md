## 2026-08-05 (16:07) — banalyse RUNS END TO END: the preludes have a dossier pair, three picks PARTIAL

The first live run of the harness in its post-#0277 shape, and the first slice-wide
banalysis that was affordable to finish.

RAN. Both workflows over data/mined/preludes at grammar depth, launched by ADDRESS
({repo_root, slice}) from serenda-wt\dossier. opening.js 26 agents, form.js 30 -- against
~25 predicted -- 0 errors, 0 empty returns, ~36 minutes. The roster/sample cross-checks
passed on both sides, which is the one part of the new path no test could reach: the Roster
phase reads nums AND sample off args.json, asserts both ascending, asserts the sample is a
subset, and asserts the roster count against the files actually on disk.

coverage reads {roster: 92, profiled: 15} in both results. Both validate through
contract_schema; both dossiers rendered by dossier.py with the sample bound leading.

OPENINGS -- five archetypes: frozen-bass chord-mould ostinato (95, 1103, 1577, 1890);
implied-polyphony single-line moto perpetuo (736, 936, 1479); pedal-anchored carrier-swap
relay (852, 1436, 1529, 1636); melody-led over a real accompaniment (1076, 1539); imitative
subject exposition (1701, 1925).

ALL THREE PICKS CAME BACK PARTIAL. None confirmed, none refuted. The ostinato pick cannot
state metre and mode together (1103 Cm 4/4, 1890 Cm 3/4, 95 C MAJOR 4/4 -- as written only
1103 satisfies it); the melody-led pick's metre is 3/2 read in the exemplar's own units, not
3/4; the imitative pick is 1701-shaped and 1925 does not belong as described. Fix those
before authoring anything from them.

FORM -- the dominant shape is a single unbroken 16th span closed by ONE terminal cadence,
articulated by texture and register rather than harmony. Six of fifteen state exactly one
cadence in the whole movement. Four form types: invariant-figure ostinato, Fortspinnung spin
with carrier-swap, sectional toccata, return-articulated closed forms.

The lens phase CORRECTED THE TAXONOMY FROM OUTSIDE THE SAMPLE, which is the sampling design
working as intended (profiles from 15, evidence from all 92): written-out performance repeats
exist in the slice (1174 is A A B B with four windows matching to the decimal; 1159 doubles
both strains), and there is a real binary sub-family with medial dominant arrivals (1159 b33,
1591 b48, 1587 b16) -- so "no midpoint cadence" is a rule for the SPUN preludes only. It also
found the corpus CLASS label calls 442, 1918 and 1902 through-composed while their window
fingerprints show verbatim late reprises.

ONE OF MY OWN NUMBERS WAS WRONG, and #0277 now carries the measurement. The Resolution
predicted a ~73KB result. Measured compact: opening 122,381 (against the inventions' 154,572)
but form 188,219 (against 147,759) -- the form result went UP on a slice 6x larger, after 69KB
of profiles came out of it. The structural claim holds and is the one that mattered: there is
no per-movement term left, so neither number grows with the roster. But "bounded" was reported
as if it also meant "small", and it does not. vocab is 140KB of form's 188KB across EIGHT
lenses -- the four general ones plus four prelude-typed ones the taxonomy phase selects. The
next scaling risk is therefore a family whose taxonomy names MORE FORM TYPES, not a longer
roster.

No composition changed, so no Bob->Chaz checkpoint applies. validate.py OK, 270 findings.
