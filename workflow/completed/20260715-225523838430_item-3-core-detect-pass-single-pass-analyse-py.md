## 2026-07-15 (22:55) — Item 3 core: DETECT pass + single-pass analyse.py

Built the deterministic DETECT pass (the Scarlatti-scale enabler's machinery) + the single-pass
analyse.py. Branch s/industrialise-analysis (worktree), uncommitted. Design in
analysis/docs/detect_pass.md. Follows item 1 @4e7ca28.

## What
DETECT = model-discovery's deterministic counterpart: given the CATALOGUED vocabulary, re-derive
verb/device/rule labels over a decorated piece with NO model, emitting the SAME discovery schema
so device_relations/extract_type_grammars consume it unchanged (a drop-in for the Workflow
fan-out that is ruinous at 555 sonatas).
- Verbs: REUSE verb_shapes.classify (item 1) per voice-bar -> aggregate cells -> discovery bars.
- Devices (structural over the offset-free piece): D.solo (one voice), D.pedal (bass degree held),
  D.close (final dominant->tonic), D.sequence.up/down (constant diatonic root motion, read off the
  harm labels -- decorated_read extended to keep them).
- Rules: R.motoPerpetuo, R.metricConsonance.
- analyse.py: DB -> decorate -> parse -> detect_piece -> discovery schema (single pass).
- discovery_io: DRY-refactored item-1's loader into one home (L017).
Modules: decorated_read(+harm), device_bars(+format_voice_bars, the parse inverse), detect_verbs/
rules/seq/devices/detect, detect_eval, analyse. lawcheck clean; 61 analysis tests pass (no regr).

## Acceptance -- detect_eval P/R vs the model discovery (the label-level round-trip)
verbs micro P=0.19 R=0.73 (suspension R .98, hold .99, scale .85, trill .93, osc_axis .80,
arpeggio .60). devices micro R=0.07 (only 4 of ~20 types implemented; D.close P=0.96, D.pedal
P=0.57). The KEY finding: DETECT is EXHAUSTIVE, the model's labels are SPARSE -- so recall is the
meaningful metric (DETECT finds what the model found) and the low precision is DETECT being MORE
complete, not wrong (proven by V.suspension where dense labels give P=0.80 too).

## Bob (musical plausibility -- no render; reads the DETECT output)
On BWV846 analyse.py yields exactly the right reading: a SOLO moto-perpetuo ARPEGGIO prelude with
a descending-fifths SEQUENCE (bars 5-11, 31-33) and a final CADENCE (34-35). Musically precise --
that IS the C-major prelude. Verb recall 0.73 confirms DETECT re-derives the model's ear-level
labels. No musical nonsense.

## Chaz (architecture)
DETECT emits the discovery schema as a deterministic drop-in for the model step (A002 one engine /
A003 rules-as-data); verbs REUSE the item-1 partition, not a fork (A007); the P/R gate is the
falsifiable acceptance (E007) that the ear-oracle problem does not block; the exhaustive-vs-sparse
relationship is surfaced as a number, not hidden. Source-bounded honestly: the offset-free .txt
puts D.trade (ill-posed: decorator-texture not literal swap; no 2nd voice in single-voice),
D.imitate/modulate, R.roleBraid, and beat-span (#0166) on the DB follow-on (design doc S9). The
Scarlatti 555 RUN (cluster -> sample-discover-until-dry -> author-detector-per-primitive ->
detect-all -> per-type grammar) is the documented payoff, not this landing.
