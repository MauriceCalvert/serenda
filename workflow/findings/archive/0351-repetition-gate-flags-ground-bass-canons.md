---
id: 351
slug: repetition-gate-flags-ground-bass-canons
severity: low
disposition: wontfix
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

## Resolution — `wontfix` (2026-09-21, branch `s/f0351-repeat`)

The 2026-09-05 update set the bar for this finding itself: the cure had to be re-sited on "whatever
survives as the plan-level declaration of a ground/ostinato voice". **Nothing survives, nothing ever
reached the checker, and the class claim is wrong.** Three measurements, in order of how decisive
they are.

**1. The checker receives no voice-role declaration of any kind — so the cure has no site.**
`check_piece` takes `notes, metre, spans, voice_ranges, harmonic_grid, voice_bodies,
cadence_onsets, retrieved_spans, free_tail_spans, check_span_boundary`; the only per-voice fact
among them is `voice_bodies` (a physical instrument id, for the #0103 crossing scope). The gate
itself is `_check_literal_repeats(by_voice, metre)` over `find_loops(by_voice, metre, hard)`. The
finding's own evidence path is narrower still: `repetition_cli.check_file(path)` reads a bare
`.note` or `.mid`, which carry no declaration whatsoever. **So no plan-aware exemption can move the
10/1221 measurement this finding is founded on — by construction, not by omission.**

**2. There is nothing to declare.** `GeneratorSpec.material == "cantus"` on `CanonSpec` is the only
ground declaration the system has ever had. It is WRITTEN in two places (`canon_spec_parse._generator`
reads the YAML key; `canon_spec_v1.translate_v1` hard-codes `"subject"`) and READ in none — no
loader, no renderer branch, no gate. `data/cantus/` does not exist. Zero of the eight
`data/canon/presets/*.yaml` declares it. No genre in `data/genres/` is a ground-bass form (no
chaconne, no passacaglia, no ground). **The engine cannot compose a piece that has a ground, so the
gate cannot cry wolf on one**, and the false positive this finding describes cannot occur in
generated output at all. (It would bite if it could: `literal_repeat` is in `PIECE_ERROR_KINDS` and
in `TWO_VOICE_HARD_ERROR_KINDS`, so it refuses generation, it does not merely warn.)

**3. The class claim is refuted.** Re-measured on branch over all 1221 `corpus/samples/bach`
openings: **still 10 flagged (0.8%), unchanged** — but the table above names only 8 of them, and one
of the two it omits is not a ground at all. `861_Solo_Concerto_No_1_in_D_BWV972` flags **voice 1**,
mean pitch **76.8** against the bass's 56.8: the TOP line, looping the 8-event ritornello figure
`81 78 78 74 79 76 81 78` three times across bars 4-7. That is precisely the literal-figure rut the
gate was built for, sounded by Bach in the leading voice — a declared-ground exemption would not
have spared it. (The other omission, `912_..._BWV978` voice 2, mean 54.5, a 4-event cell
`62 57 53 50` twelve times over bars 1-6, *is* a genuine continuo ostinato.)

So the trade costs 0.8% on a corpus the engine does not write, it is already bounded by
`_BACH_FALSE_POSITIVE_CEILING` at 2%, and the proposed cure is unbuildable and would be incomplete
if it were built. **No behaviour changed** — moving a note or a threshold here would be tuning a
gate to a corpus ratio, which the operator forbids. What changed is that the system now states what
was measured:

- `src/checker/repetition.py` — the docstring's residue claim ("pedal points and bariolage") carried
  the 2026-07-04 study only; it now carries the 2026-09-21 re-measurement and its three classes, and
  a new bullet records that the gate is **ROLE-BLIND by design**: no voice is spared for being the
  bass or a declared ground, and guessing which voice is a ground would be a fixer (D008).
- `tests/repetition_test.py` — the ceiling comment claimed "every one is that class"; corrected, all
  ten named, and marked a ceiling and never a target. New falsifiable fixture
  `check_looping_voice_is_flagged_in_either_register`: the same cell looping under a live upper line
  and over a live lower line must give the identical verdict. It fails the moment a register or
  ground heuristic is slipped in — which is the guard this closure rests on.
- `docs/Tier3_Design/canon_engine.md` §11 — its one-line reference repeated the refuted class claim.

**Reopen only if a ground-bass genre is added.** At that point a plan-level declaration exists, it
can be threaded to `check_piece` as an explicit parameter beside `voice_bodies`, and the exemption
has a site. Until then the answer is not "not now", it is "there is nothing to exempt".
