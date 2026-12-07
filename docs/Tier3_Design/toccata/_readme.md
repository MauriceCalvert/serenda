# docs/Tier3_Design/toccata

Use this directory for the studies behind the Capriccio and organ Toccata. The studies are dated readings of the source music. The main design and stage record show what the engine did with the evidence.

The working set of the toccata lane beside `../toccata.md` (the design and its stage record). Every study here reads
`canonical.db` through a tool under `tools/`, and its numbers are that tool's output. The tools read one of OUR `.note`
files with the same eyes through `tools/research/note_movement.py` (`--note`, or the `ours` report of `toccata_keys` and
`toccata_chords`).

| file | what it is | tool |
|---|---|---|
| `toccata_fragments.md` | BWV 911 and then every keyboard toccata as repeated fragments; the subject/countersubject weave per fugue (S3, S6.2); what varies on restatement, the pitches and not the rhythm (S6.4); the three papers applied (S7) | `toccata_fragments.py`, `toccata_ideas.py`, `toccata_variation.py`, `toccata_subject_ends.py`, `toccata_siatec.py` |
| `toccata_keys.md` | the key journeys, above all inside the fugues | `toccata_keys.py` |
| `toccata_chords.md` | how, why and when chords are struck | `toccata_chords.py` |
| `toccata_filler.md` | the fugues' material that is neither subject nor countersubject; episodes as harmonic sequences | `toccata_filler.py` |
| `toccata_subject.md` | the paired-ideas composer (subject + countersubject, 911's case) and its variation operator, built on the above | `mine_toccata_ideas.py`, `paired_ideas_demo.py`; code `src/paired_ideas/` |
| `fugue_plan_census_before.txt`, `fugue_plan_census_after.txt` | the woven fugue planner's refusals over 40 seeds in D and D minor, before and after the conditioned arrival draw (`toccata_implement.md` S4g.2) | `tools/fugue_plan_census.py` |
| `toccata_implement.md` | the study implemented: OUR fugue measured with the tools above (each given a `.note` reader), each finding mapped to the engine, a staged plan (`../toccata.md` S6r) | `note_movement.py`, `note_plan.py` and the `--note` / `ours` branches of the tools above |
| `toccata_bob_bach.md` | Bob, blind, on six of Bach's harpsichord toccatas (910, 911, 913-916): his verdicts, what he faults in Bach by kind, and what that means for our gates (the override's precedent) | a scratch sheet script (recipe in its S5); the runbook's multi-part blind protocol |
| `study_2026-10-08/` | the seven musical readings behind `../toccata.md` S6p | `toccata_digest.py` |
