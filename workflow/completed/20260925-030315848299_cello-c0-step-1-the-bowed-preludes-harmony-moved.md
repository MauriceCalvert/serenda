## 2026-09-25 (03:03) — cello C0 step 1: the bowed preludes' harmony moved to a neutral slice

walk_free.yaml (the hand-read free walk and applied-dominant shares of BWV 1007/1-1009/1, which BOTH solo-line
preludes walk on) moved byte-identical from data/grammars/cello_prelude/ to data/grammars/bowed_prelude/, with its
own _population.yaml (catalogue 1007-1009; harmony declared once, here -- the violin's own harmony: line deleted,
A007) and _readme.md (the byte rule). Both genres now say walk_grammar: bowed_prelude. The R7 promotion test covers
both directories and asserts the moved file is still under its gate (74 items; its one known red, the mixed corpus
stamp, is unchanged and leaves with walk.yaml at the flip).

Screen (docs/Tier3_Design/cello_prelude_passage.md S5.3, predicted): the six violin pieces and the four weave cello
pieces move 0 bytes of .note/.mid/.trace against the branch-point export (1d1c31806); each .brief changes exactly
walk_grammar. First step of the cello rewrite (C0).
