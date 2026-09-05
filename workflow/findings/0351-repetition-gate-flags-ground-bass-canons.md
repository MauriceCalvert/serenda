---
id: 351
slug: repetition-gate-flags-ground-bass-canons
severity: low
disposition: open
scope: checker.repetition
rules: [E007]
blocked_by: []
---

## Problem

The literal-repeat gate flags **10 of the 1221 real Bach openings** in `corpus/samples/bach`
(0.8%), and every one of them is a **ground bass or continuo ostinato**:

| file | what loops |
|---|---|
| `204_Canon_a4_BWV1074` | voices 1 and 2, a 9-event cell 3x over bars 1-15 |
| `207_Canon_super_fa_mi_a_7_BWV1078` | voice 8, a 4-event cell **6x** over bars 1-7 |
| `209_Canon_triplex_a_6_BWV1076` | voices 5 and 6, an 8-event cell 3-4x over bars 1-9 |
| `541_Goldberg_Variations_BWV988_..._14_Canons_on_the_[ground]` | voice 4, a 5-event cell 3x |
| `301_Peasant_Cantata_BWV212` | voice 1, a 6-event cell 3x, twice |
| `1031_Violin_Sonata_BWV1014_3_Andante`, `1771_bwv0979_01`, `1882_bwv0997_01` | a continuo ostinato |

This is not a surprise to the gate — `checker/repetition.py` says so in its own docstring: *"a
genuine ground bass under a live surface is one such voice; in composed output, pre-performance,
that is the defect we want surfaced"*. The gate warns on ANY looping voice deliberately, because in
GENERATED output a looping voice is the rut the operator complains about.

The question this finding carries is whether that trade is still the right one now that a real
corpus can be measured against it: a cantus-firmus / ground-bass texture is a legitimate baroque
form the engine can compose (`canon_spec` has `cantus` voices; BWV 1087 is 14 canons ON a ground),
and on such a piece the gate cries wolf on the one voice that is *supposed* to repeat. A
`cantus`-aware exemption — spare a voice the plan DECLARES as a ground — would keep the rut
detection and stop the false positive, and would cost nothing on the genres that have no ground.

## Evidence / repro

```bash
python - <<'PY'
import sys; sys.path.insert(0, "tools"); sys.path.insert(0, "src")
from pathlib import Path
from repetition_cli import check_file
files = sorted(Path("corpus/samples/bach").glob("*.note"))
print(sum(1 for p in files if check_file(path=p)), "of", len(files), "flagged")
PY
```

Main checkout only (`corpus/` is gitignored). Reads 10 / 1221.

## How it surfaced

`tests/repetition_test.py::check_real_bach_openings_are_clean` asserted that NO real Bach opening is
flagged, against `docs/Tier6_Reference/andante/viterbi/bachsamples` — a path commit `22d8c337`
("remove the retired andante reference tree") deleted, so the test had been asserting a path that
exists nowhere and could never pass. Repointing it at the live `corpus/samples/bach` (2026-09-04,
session `s/canon-repeat`) is what produced the measurement above. The test now guards a CEILING on
the false-positive rate (2%) rather than an absolute zero, with the ground class named in a comment
and this finding cited — it does not encode a verdict on the trade.

## Related

- `checker/repetition.py`, `checker/repetition_scan.py` — the gate and its thresholds, all
  corpus-calibrated against 250 real Bach pieces (2026-07-04 study).
- Finding #0349 and `canon_engine.md` section 11.7 — the generated-side rut this gate exists for.
  Nothing here weakens that: the engine's dux was flagged by no rule at all, which is the separate
  blind spot 11.7 names.

## Update 2026-09-05 — stays open through the canon reduction; the canon dependency is only the CURE

Reviewed when #0349 was closed `wontfix` for the canon stream's reduction/restructure. This finding
does **not** ride with it and stays open: the defect is in `checker.repetition`, and the evidence is
**10 real Bach corpus openings** (`corpus/samples/bach`), not engine output. Nothing here depends on
the canon engine existing.

What the restructure does touch is the *proposed cure*. The suggested exemption — "spare a voice the
plan DECLARES as a ground" — was pinned to `canon_spec`'s `cantus` voices, and that spec is in the
reduction's blast radius. So the exemption must be re-sited on whatever survives as the plan-level
declaration of a ground/ostinato voice, and it must not be re-proposed as a canon-shaped fix. Until
then the guard stands as it is: `tests/repetition_test.py::check_real_bach_openings_are_clean` holds
the false-positive CEILING (2%, currently 0.8%), which encodes no verdict on the trade.
