# paired_ideas

This package makes two related ideas for the Capriccio fugue. The subject and countersubject start life in a single line and can recur in the later texture. The engine draws from the written rules and measured slices.

The capriccio fugue's subject + countersubject, composed the way the operator read BWV 911's fugue on 2026-10-08: two
ideas in one voice, the subject and then the countersubject, woven through the fugue thereafter. The design, the
corpus facts it stands on and the prediction it was built against are `docs/Tier3_Design/toccata/toccata_subject.md`.

It reads ONLY the mined rules `data/mined/manualiter_toccata/fugue_ideas.yaml` (written by
`tools/research/mine_toccata_ideas.py` from
`canonical.db` through the toccata study tools), never a Bach piece (R10). It is additive: it touches no other package
and the DCP subject library is untouched. Its single-line legality is the subject composers' own
(`counterpoint.gesture_legal`), and its weighted draw theirs (`counterpoint.gesture_spin.weighted_key`).

| module | what it does |
|---|---|
| `paired_rules.py` | loads and checks the mined rules: heads, sequenced cells, the interval joins table, class sizes, the variation counts |
| `paired_idea.py` | `Idea` (diatonic levels + note values + lead), the shared draws, the degree wrap, the legality call |
| `paired_head.py` | the HEAD: a mined rhythm, intervals drawn by what they join (short/long notes), a tonic-triad ending |
| `paired_cs.py` | the COUNTERSUBJECT: a mined cell rhythm, fresh intervals, sequenced by its mined step, then its run to its mined degree |
| `paired_compose.py` | the line: head, head again a bar later, then the countersubject on the cell's grid; refused by assertion when no attempt is legal |
| `paired_vary.py` | `vary`: a variation that keeps the inner rhythm and redraws intervals at the measured odds (the pitches vary, the rhythm does not) |

Demo: `.venv\Scripts\python.exe tools\paired_ideas_demo.py --key Cm --seeds 1 2 3` writes a `.mid` and a `.note`
per seed: the line, then variations of the head and of the countersubject.

- `paired_slices.py` — The mined SLICES a brief may name for the woven fugue's variation hooks
  (`restatement_variation`, read by `planner.entry_variation`, `entry_pairs`, `key_arrivals` and `episode_variation`):
  each `data/mined/<folder>/fugue_ideas.yaml` names its own slice in its ...
