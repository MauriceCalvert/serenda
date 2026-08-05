## 2026-08-05 (12:12) — Args hand-off is the ADDRESS not the bytes -- #0276 implemented, #0277 filed

#0276 implemented: a workflow is launched with {repo_root, slice} and nothing
else. The launch value for the preludes fell from 60,908 bytes to 92, so the
hand-off is O(1) in slice size forever and the fugues (142) and chorales (83)
stop being unreachable at the front of the run.

THE CORRECTION. Hand over the address, not the bytes -- the same one
analysis.io.selection made when it stopped pinning ids and started re-resolving a
query. Three parts, because the finding's two candidates were each incomplete:

  - the three {id -> absolute path} maps are DERIVED, not carried. So is
    repo_root inside args.json: those absolute paths pinned a COMMITTED slice
    folder to whichever checkout wrote it, and the preludes' were rooted at
    serenda-wt\preludes -- a worktree, which is by construction temporary.

  - feats is read by the AGENTS that use it. The finding's candidate 1 -- a
    preamble agent returning feats against a schema -- is REFUSED. A schema
    constrains shape, not values, so it accepts axis: 0.28 where the file says
    0.208; automating a transcription is not removing it. The preludes' 92 rows
    carry the three shapes a model most reliably normalises away: imit null in 62
    of 92, curr a string that is "16th" in some rows and "0.0417" in others,
    work_genre empty in 5. prepare now writes payload/feats/<n>.json beside each
    movement's other files and the profile agent opens its own row.

  - the roster does cross, and is cross-checked. A script cannot list a
    directory, so a first phase reads nums off args.json -- 92 integers, not 60KB
    -- and the script asserts it is strictly ascending AND that its length
    matches the .note files the same agent counted. A lossy read stops the run
    instead of quietly analysing 91 of 92 movements.

prepare also writes args.json itself and reads it straight back through
load_args. Both callers used to serialise it separately -- two writers for one
artefact (L017), neither checking what it wrote -- and they disagreed about the
layout: the engine passed <slice>/payload, run_cli passed <slice>, so the
standalone driver wrote the digests one level up from where the engine put them.

EVIDENCE. The 60,908 -> 92 drop. data/mined/preludes/ regenerated through the new
payload leg against the same corpus (identity stamp unchanged): payload/opening/,
payload/form/ and payload/tier2/ came back BYTE-IDENTICAL, 92 files each -- only
args.json changed, payload/feats/ is new, provenance.json untouched and still
dating the set. 31 checks in workflow_args_test.py, 13 of them reject fixtures
(truncated / empty / missing args.json, a row missing key_auth, a row with a
surprise field, the pre-#0276 payload, an unordered roster, a duplicate, a roster
the feature table does not match, an empty roster, a missing payload file for
each of the four kinds), plus the cross-language check that each .js still
derives the paths workflow_args.payload_path writes.

NOT EXERCISED, AND SAID SO IN THE FINDING. No workflow completed in this session
and the preludes still have no dossier pair. The acceptance gate is the launch
value and the regeneration; producing the dossiers is separate work that merely
exercises the fix, and for a 92-movement slice it is the expensive half.

#0277 FILED -- the return path is the same defect mirrored, and harder. Each
workflow returns its whole result to the caller, which must write it to
<kind>_result.json. Measured on the committed inventions pair, 15 movements:
opening_result.json is 154,572 bytes compact, form_result.json 147,759, of which
~4,660 bytes per movement is the profiles term. At 92 movements that projects to
~515KB, twice at grammar depth -- against the 60,908 that #0276 called
unreachable. Worse than the args side in one way: a payload too big to hand over
fails at launch for nothing, while a result too big to write back fails after
~103 agents have run. So #0276 moved the wall from the front of the run to the
back rather than removing it, and the honest headline is that the LAUNCH is O(1),
not the run.

PRE-EXISTING RED, NOT MINE. 13 failures in tests/analysis/ (ornament_collapse,
ornament_compound, one corpus_provenance) fail identically on the untouched main
checkout. Not touched.

BEARS ON THE OPEN FORM-LAYER QUESTION -- observation only, not acted on. Reading
the inventions' committed form_result.json to size #0277 shows what the form
contract actually carries: sections is a list of {bars, character} where bars is
a STRING ("1-8") and character is prose, and cadence_tonal_architecture and
thematic_returns are single prose strings. So the measured facts the Tier-2
report already states -- cadence bar numbers with their method and confidence,
the key-area path, the section spans -- are re-narrated by an agent into prose
rather than carried as fields. Anyone weighing whether form_result.json should
hold them as machine-readable fields, with the dossier demoted to a rendering,
should know the fields are not merely absent: the agent is currently the only
thing standing between Tier 2 and the result, which is where the confidence
labels get dropped. Operator has not ruled it; left alone.
