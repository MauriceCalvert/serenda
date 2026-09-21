## 2026-09-15 (14:45) — #0367 closed: the rebuilt Sforzando state renders; the render now refuses a FLAC not in temperament; KEY_PC has one home

Three changes, branch s/sfz-rebuild-keypc.

1. #0367 -- PREMISE OVERTURNED, one real frame defect fixed.
Predicted R1 (pure recompression through rebuild_state, zlib 78da, header state length stale +2)
to render silent; it rendered AUDIBLE. Hard stop; answered by reading, not rendering: the
finding's silent renders came from the #0366 session's uncommitted render-time repoint inside
reaper_render (reverted, unrecoverable), never from a rebuild_state + encode_block file.
The defect: REAPER's VST header line (the codec's "magic line0", kept verbatim) declares the
state's byte length -- equal to the state lines' length in all 29 VST blocks of the committed
fx_sources, VST3 and VST2. The codec changed the state length without updating it, and folded
the program-trailer line into the state. REAPER tolerated +2 (R1) but the codec wrote a frame
REAPER never writes. Fix: rpp_sforzando_cegp.decode_block splits header/state/trailer and
refuses a misdeclared header (on READ); encode_block writes the true length in REAPER's layout
and decodes the splice back.
No zlib level x memLevel x strategy (1485 combos, 3 instruments) reproduces Sforzando's deflate
bytes (closest 2-3 bytes off): the proposed byte-identity unit test cannot exist.
Renders (invention C/1000 .human.mid, harpsichord, --template, temp copies only):
  R1 stale header, recompressed        audible
  R2 R1 + true header length           audible
  R3 fix_rpp_sample_paths --write, slot relocated to a longer path   audible, WIII 1.26c vs ET 4.12c
  R4 scala= -> existing src/publisher/werck3.scl (the finding's repro) audible, same reading
fix_rpp_sample_paths --write does not refuse: R3 is its render proof. README's Recorder_CE
example was false history (the recorders load VCSL, re-authored in REAPER) -- corrected.

2. TEMPERAMENT GATE (operator, mid-session: "add an assert to ensure that werckmeister is really
applied"). reaper_render._assert_in_temperament measures every rendered FLAC against the notes
it played (publisher.temperament_measure) and refuses one not in the declared temperament;
--voice measures that voice alone (_played_midi). Runs after the normalise so silence still
reports as silence. sounding_notes hoisted into temperament_measure (tools/measure_temperament
shared a private copy). Must-reject: equal-tempered synthetic render. Consequence: a render too
short to carry a verdict (6 pcs x 8 notes) is now refused. Only harpsichord measured live.

3. KEY_PC (L002). Defined identically in common/keysignature.py and theory/harmony_scale.py.
Cross-module -> common.constants (constants_notation, beside PITCH_CLASS_NAMES). Repointed
temperament, reaper_host, device_probe, key_planner, compose_brief_args, harmony_scale; dropped
from the theory.harmony facade; measure_temperament's derived _NAMES replaced by
PITCH_CLASS_NAMES. grep: one definition left. Docs: counterpoint_solver_legal_set.md,
digests.json + guide rebuilt (1-line diff), chromatic/keys comment.
NOT WIDENED (reported to operator): the same 17-key dict also lives in
corpus/tools/canonical/decorate_music.py and 5 corpus/research scripts; the sharp 12-name tuple
13x; letter->pc 5x; letter->step 12x (tools/weave_prototype).

Gate: 328 targeted tests pass (3 skipped); lawcheck --new-only exit 0; validate OK; M008
measured: cegp 70, rpp_sforzando 47, temperament_measure 75, harmony_scale 79 (of 80).
SURFACED, FILED: #0371 -- composition_guide_paths_test red on master, 95 stale digest paths
(filed as 0368 on the branch; renumbered before commit, master already held 0368-0370).
Docs same change: fix_rpp_sample_paths.md/.py, publisher/_readme.md S4/S5/S9, data/tuning/_readme,
render_mix.md, runbook, reaper.yaml comment.
