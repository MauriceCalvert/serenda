## 2026-07-16 (21:02) — Published prelude_fortspinnung C seed 1001 (harpsichord) + genre ensemble binding

Operator: "publish prelude_fortspinnung_C_1001 ... harpsichord, run with seed 1001"
(and confirmed seed 1001 -- a distinct 27-bar piece -- over the seed-1000 audition
render sitting in d:\downloads: "1001 is fine").

BLOCKER found + fixed at source: prelude_fortspinnung.yaml bound NO ensemble, and
publish_piece asserts brief.ensemble is not None (no default-instrument render since
FluidSynth retired 2026-07-08), while compose.py has no --ensemble override. Canonical
fix: bind `ensemble: harpsichord` in the genre (the 2-voice one-instrument keyboard
consort, harpsichord.yaml) -- "a keyboard genre must name an ensemble to be publishable".
Verified composition-invariant: seed-1001 .note is BYTE-IDENTICAL with vs without the
binding (a device_schedule genre states no subject, so no consort-compass re-span).

The resolved .brief was ALREADY in the publish bundle (publish.py:135 dump_brief +
_rehome); the operator's "include the .brief" was satisfied by publishing -- the
d:\downloads audition delivery just never carried one (.flac/.mid/.note/.trace only).

Reproduction check (A005 determinism): seed 1000 vm == the approved d:\downloads .note
(22 bars) byte-for-byte; seed 1001 vm = a different 27-bar walk. The downloads folder
name "..._1001" was a delivery misnomer over a seed-1000 compose.

RESULT: compose.py --genre prelude_fortspinnung --home-key C --seed 1001 --realizer vm
--publish -> publish/011_Prelude_fortspinnung_C_Major_Harpsichord (0 error/0 warn, 27
bars, 480 notes). Bundle: .note .mid .human.mid .trace .brief .flac(Werckmeister III/415,
reverb-on) .mxl .pdf. (Every bundle 001-011 also carries a stray .rpp -- pre-existing
publish-path leak, not touched here.)

Only source change: the one-line `ensemble: harpsichord` genre binding. Awaiting commit
approval (branch s/publish-brief; nothing committed).
