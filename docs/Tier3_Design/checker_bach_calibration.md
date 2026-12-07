# Calibrating the hard-fault checker to Bach's own tolerance — RULED

Status: **RULED 2026-09-15 — the checker tiers win** (operator ruling on #0396). The recalibration
landed 2026-08-28 as a demotion: `parallel_perfect`, `voice_crossing` and `voice_unison` are
piece-level WARNINGS (`common/constants_piece.py` `PIECE_WARNING_KINDS`), still reported but never
gating an audition (E010), and `laws.md` D012/E010 now state that tier. Generation is unchanged:
`parallel_perfect` stays hard at the two-voice subject, seat and DCP gates
(`TWO_VOICE_HARD_ERROR_KINDS`, D010). The context- and rate-gated shapes of §5 were not built; the
sections below are the proposal as written, kept as its record. [2026-09-23: §5 is SUPERSEDED — the
beat-level octave class it reached for is the W4 kind `beat_octaves`, a WARNING priced at the seats
(ruling 2026-09-18), its ceiling Bach's per-piece rate; see §5's head.] [2026-09-25: a second
metric kind, `metric_parallels` (similar perfects or contrary octaves on consecutive beats or
subdivisions, both pitch classes moved, that neither `parallel_perfect` nor `beat_octaves`
reports), is a WARNING under the same precedent (`docs/Tier4_Specs/metric_parallels.md`); its Bach
counts, the committed provenance, are in §5's head.] [2026-09-29: the parts core's two distinct-body kinds,
`part_fusion` and `part_collision`, are WARNINGS from birth, their Bach counts measured before any tier: the K9d
head note below.] Answers the operator
observation (2026-08-28, during the R0.3 whole-set re-audit): *"our error rules are technically
correct but real music allows them in small doses."* This measures how far the checker's ERROR bar
sits from Bach's own practice, and proposes a recalibration. It is normative-adjacent (L004,
`piece_checker`, Bob's rubric), so it changes nothing until ruled on.

Method is the way-of-working method: **measure real Bach first** (`canonical.db`), do not tweak.

## Head note (2026-10-09) · `unresolved_struck_second` on Bach

A WARNING kind (`checker.piece_checker_struck_second`): two voices strike a literal 2nd at once, each at least
`PIECE_VERTICAL_MIN_DURATION`, and NEITHER steps on to a contiguous successor. Measured on the engine's own reading
of Bach (`analysis.proof.corpus_check.movement_notes`): **0 in the 15 inventions' 474 bars (one refused by the
reader) and 0 in the sinfonias' 544**, where R015's `unprepared_dissonance`, which lumps it with treated accented
dissonance, counts 37 in the inventions (S1). Ours: organ trio F/6 bar 32 (a Bob BLOCKER), sinfonia Dm/1001 bar 7,
trio sonata Gm/1002 bar 13. PROMOTED to error 2026-10-09 (his ear approved the woven pieces it moved): an error tier refusing
none of Bach, and hard at the weave's own gate (`weave_gate.WEAVE_HARD_KINDS`, never the subject certify gate) --
priced as a warning it moved no note (`data/mined/_readme.md`, the 2026-10-09 re-mine).

## K9d head note (2026-09-29) · `part_fusion` and `part_collision` on Bach

`docs/Tier3_Design/nvoice_parts.md` S5.4 sets no tier for the two part kinds before Bach is measured by this
document's method. **The stated DEVIATION:** the measurement runs the checker's ruler CORE (`checker.part_slices`,
`part_fusion_ruler`, `part_collision_attacks`, `part_collision_ruler`) on the parts census's own clock, not
`check_piece`, because `check_piece` takes one metre and 34 part-map movements change metre. Its input is the
census's (`tools/research/nvoice_part_kinds_calibration.py --corpus <main checkout>/corpus --bounds-from trio_3 --listed trio_sonata,obbligato`; every hit and exemption is listed for the two classes that calibrate a shipped formation, counts for the rest): every
movement of the reviewed part map the census measures, every distinct-body pair, the census `Stream` notes of all
mapped parts as exact Fraction images, the census's bar lines, the beat per bar by `theory.metre.beat_length` on each
bar's own metre, the bounds of the shipped `trio_3` (`fusion_max_bars` 1, `collision_max_beats` 1). The committed
record, with every hit by movement and 1-based census bar, is `data/mined/nvoice/part_kinds_calibration/calibration.yaml`.

The Bach rows (canonical.db; the legacy composers are evidence only, R3.6, and sit beside them in the record):

| class | movements | bars | distinct pairs | `part_fusion` (per 100 bars) | `part_collision` (per 100 bars) | rule-2 exempt attacks |
|---|---|---|---|---|---|---|
| trio_sonata | 8 | 793 | 24 | 8 (1.01) | 9 (1.14) | 11 |
| obbligato | 49 | 4738 | 107 | 44 (0.93) | 62 (1.31) | 101 |
| strings_4 | 4 | 708 | 24 | 59 (8.33) | 60 (8.47) | 27 |
| concerto | 16 | 2546 | 345 | 278 (10.92) | 1188 (46.66) | 817 |
| orchestral_suite | 19 | 2453 | 317 | 146 (5.95) | 1747 (71.22) | 1036 |
| satb_chorale | 18 | 370 | 108 | 45 (12.16) | 22 (5.95) | 5 |
| chorale_obbligato | 7 | 210 | 221 | 67 (31.90) | 197 (93.81) | 56 |
| satb_motet | 8 | 1116 | 205 | 55 (4.93) | 392 (35.13) | 238 |

Read before any tier:
- **The independent-line classes are the calibration.** In the trio sonatas and the obbligato sonatas -- two or three
  players on independent lines, the texture the composing formations `duo_2`, `trio_3` and `obbligato_1` write -- Bach
  trips each kind about once per 100 bars. The ensemble classes are dominated by colla-parte doubling (an oboe on the
  first violin's line, the violins in unison): `part_fusion` excuses a DOUBLED bar and `part_collision` has no such
  exemption, so their collision rates count orchestration, not two lines colliding.
- **The hard check holds.** BWV 1039/2 census bars 6-15 (whole notes [4.5, 12.0)): no hit of either kind; the trebles'
  unison joint attacks there are at 4.75, 10.4375, 10.5 and 11.5, and 10.5 is exempt by rule 2 (the bass's own
  previous attack A2 (45) at 10.375, its attack D3 (50) on the bar line: +5 mod 12). The movement's own hits are bar 47
  (a unison run into a held B4, the bass rising a tritone to the bar line) and bar 112 (the flutes' two unison runs in
  the approach to the final cadence, before its exempt arrival on the bar line at 84.75).
- **Rule 2's over-exemption** (a key-free superset of "5 -> 1 of the local key") is read from the record's
  `rule2_exempted` lists: 11 exempt unison attacks in the Bach trio sonatas, 101 in the obbligato sonatas, 3089 over
  the whole part map; each lists the bass's two pitches.
- **The beat is not yet one definition.** The census's `beat_of` reads 6/4 as compound, `theory.metre.beat_length` as
  simple: `part_collision` counts BWV 1014/1 4 (beat_length) against 1 (beat_of), 1030/2 7 against 2, and 1066/4 0
  against 0. Which is the felt beat is an operator ruling in the style of #0476; neither was rewired.
- **One language for fusion, up to input slack.** The checker's per-bar fusion classes equal the census's on every
  legacy pair and on 1312 of 1351 Bach pairs; the 107 Bach bars that differ (BWV 1050/1, 1050/3, 1067/7, 1068/1,
  1068/4, 1068/5, 1030/1) are all INPUT differences: the census reads six-decimal onsets with a 1e-6 slack (a gate end
  3e-7 past a triplet-grid onset is silent to it and sounding to the exact reading; five bars sit within 1e-6 of the
  0.75 coverage threshold). 446 of 143,255 Bach slices differ that way, and 69 of the Bach collision stretches touch
  one (none in the trio or obbligato sonatas).

## 1 · The measurement

Ran the engine's own hard-fault checker over real Bach with the existing rung-R6 tool
(`tools/analysis/corpus_check_cli.py` → `analysis.proof.corpus_check.check_movement`), which turns a
corpus movement into the engine's `Note` list and runs `check_piece` — the SAME checker that gates
our output. Population: the **14 barrable 2-part inventions** (BWV 772–786; one refused, note-domain
double-stop) — the exact genre of the R0.3 pieces the operator flagged.

**Result — real Bach trips our ERROR bar 31 times over 14 movements (~2.2 errors/movement):**

| error kind | count on real Bach (14 inventions) |
|---|---|
| `parallel_perfect` | **16** |
| `voice_crossing` | **10** |
| `voice_unison` | **5** |

Plus 80+ WARNINGS (`unprepared_dissonance` 37, `masked_resolution` 26, `literal_repeat` 7,
`exposed_second` 5, …). Our generated inventions carried 1–4 parallel_perfects each — **well inside
Bach's own rate** (16/14 ≈ 1.1 per movement).

**Leap distribution** (separate measurement, `scratchpad/bach_leaps.py` on the same 14 inventions,
via the documented `movement_notes` API): per-movement **max melodic leap 12–24 st, median 19, and
0/14 exceed the 24-semitone physical ceiling.**

## 2 · What the numbers say — the two classes split

The operator's "small doses" intuition is **confirmed for the voice-leading classes and refuted for
the leap ceiling**:

- **`parallel_perfect`, `voice_crossing`, `voice_unison` — the checker is over-strict.** Bach commits
  all three routinely in two-part writing: parallels at passing points, hand-crossings (a two-part
  invention crosses hands constantly — the "hand identity lost #0015" concern is a *generation-side*
  worry, not a Bach-fault), and momentary unisons. Firing these as hard ERRORS makes real Bach
  un-auditable by our own gate, and makes `error_count = 0` an impossible bar for the 2-voice base.

- **`physical_leap` (24-st ceiling) — RETIRED (operator ruling 2026-08-31).** As originally measured
  the ceiling was corpus-VALID (Bach's inventions never exceed it) — `invention_C_5`'s bar-36 bass
  leap F4→B1 = 30 st read as a genuine generator/close-seating artifact, not a false positive. That
  analysis is kept as history, but the `physical_leap` fault has since been excised entirely: leaps
  are now bounded only by the stylistic ceiling at generation, and there is no physical-leap check.

This is the payoff of measuring first: the same "error" list contained one real over-strictness and
one probable real fault, and only the corpus told them apart.

## 3 · The precedent this extends

`analysis.proof.corpus_check` already recognises the phenomenon and handles two kinds:
`literal_repeat` is downgraded to warning over the repertoire (`_GENERATOR_CALIBRATED`) because "it
describes the music rather than indicting it," and `unprepared_dissonance` is a warning because D012
scopes it to cadence spans a real movement lacks. **This proposal extends that same principle — a
gate reporting outside its calibration — from those two kinds to the three ERROR classes above.**
The mechanism (D012 severity tiers, context scoping) already exists; only the classes covered change.

## 4 · The design tension — do not blind the checker

The checker serves two masters at once: (a) **catch generation faults** (its D010 job — "guards
detect, generators prevent"), and (b) **not over-flag Bach-legal idiom**. A blanket downgrade of
parallel/crossing/unison to warning would satisfy (b) but wreck (a): a generator that spews exposed
parallel octaves would sail through. So the recalibration must be **context/rate-gated, not blanket** —
calibrated so it still REJECTS the generation-fault fixtures while PASSING Bach. Every change ships
its must-reject fixtures (E007): a Bach movement that must go clean AND a generation artifact that
must still ERROR.

## 5 · Proposed recalibration (each its own gate + fixtures; operator rules the shape)

**[SUPERSEDED 2026-09-23 by the rulings, kept as the record.]** No shape below was built. The first
bullet's ERROR above Bach's per-movement rate went the other way twice. The tiers were ruled flat
(#0396, 2026-09-15: "the checker tiers win"). And the metric octave class the note-to-note rule
cannot see — an octave on one beat, an octave on the next, a voice moving between — was ruled
(2026-09-18, W4) a new kind, `beat_octaves`, at **WARNING** tier: it is reported, never gates an
audition, and is PRICED at the seats (the joint pair solve's `beat_octave_cost`, the certified
carriers' ranking), never vetoed. No error threshold sits above Bach's rate. The ceiling's home is
Bach's own PER-PIECE distribution, `data/mined/<slice>/beat_verticals.yaml` (S0's T3,
`analysis/harmony/beat_verticals.py`), read against each composed piece — never a pooled mean and
never a gate. See `laws.md` D012/D013 and `docs/Tier4_Specs/fingerprints_w4_octaves.md`.

**[2026-09-25, `metric_parallels` — P1, the checker over Bach.]** The kind was run through this
document's tool on the rebuilt `canonical.db` (read-only, 2026-09-25):

- `tools/analysis/corpus_check_cli.py --catalog BWV --work-genre invention` — **11**
  `metric_parallels` warnings over the 14 two-part inventions the tool checks (15 are barrable;
  BWV 779 is refused, an actuator that double-stops), in 7 of them: BWV 772 1, 774 1, 777 2, 782 1,
  784 1, 785 4, 786 1. Every other count is unchanged by the kind: `beat_octaves` 10 (BWV 773 1,
  776 1, 777 2, 781 3, 782 1, 784 2, W4's own P1), `parallel_perfect` 15 (the 16 in §1 is the
  pre-rebuild corpus, as W4 recorded), `voice_crossing` 10, `voice_unison` 5, and 0 errors.
- `--catalog BWV --numbers <the 15 prel2fig works> --ordinals 1 --max-actuators 2` — 10 of the 15
  are refused whole: nine for a double-stopping actuator (BWV 847, 848, 856, 860, 871, 875, 882,
  924, 937) and BWV 858 because it is notated 12/16 and `check_piece` takes denominators 2, 4 and 8
  only. **2** `metric_parallels` over the five checked, both in BWV 889; BWV 877, 879, 935 and 938
  carry none. (BWV 858 first ENDED the run on `check_piece`'s denominator assert; the tool now
  refuses it by name, `analysis.proof.corpus_check.movement_metre_refusal`, beside the double-stop
  refusal, fixed at source 2026-09-25 with a must-reject fixture in `tests/analysis/corpus_check_test.py`.)

**Against the prediction.** Per work, both runs equal the C0 instrument's CHECKER column (its rule
over `movement_notes`, the tool's own reading) — but that column was built AFTER these runs, so P1
confirms the instrument post hoc; it was not a prediction registered before the run. Against the
scratch census (the top note of every stream, uncollapsed and unrefused, `metric_parallels.md` §1.2)
the counts differ in three works by a cause the design's P1 list did not name: **ornament
collapse** (#0235, `movement_notes`). The corpus writes a trill as alternating semiquavers; this
tool reads it as one sign, so the trilling voice is oblique and its census hits go: BWV 879 5 to 0,
BWV 781 2 to 0, BWV 786 2 to 1. It is recorded as a third, delegated P1 deviation class (after the
top-note/lowest-note choice and the anacrusis phase), in `metric_parallels.md` §1.2.

These are the committed counts; the census figures are commentary. The kind reports Bach in half
the inventions, so a warning (never an error) is the tier the numbers allow.

**[2026-10-01, `metric_parallels` — M3.0, the duetti and the sinfonias.]** M3.0's miner
(`tools/research/mine_metric_regions.py`, `data/mined/nvoice/metric_regions/`; its design note S2 sat in the untracked
`output/` tree, and commit `1870f06cc` records it) reads
the class (`metric_members`) and the kind (`check_movement`) on all three imitative slices, through the same
`movement_notes` reading, and reproduces both per work as a registered STOP: the inventions' kind is P1's 11 above
(class 20); the **duetti** BWV 802-805 carry kind **8** (all in BWV 802, every one a barline fifth) and class 11; the
**sinfonias** BWV 787-800 carry kind **12** (787 2, 790 1, 794 2, 796 1, 798 4, 800 2) and class 14 over three
voice pairs. BWV 801 is refused (9/16), BWV 779 (a double stop). So the kind reports Bach in one duetto of four and
six sinfonias of fourteen: the warning tier holds on both.

- **`parallel_perfect` → rate-and-context-gated.** Not every parallel is equal. The discriminators to
  measure next (a follow-up corpus pass, before coding): on-beat vs off-beat, exposed (outer-pair,
  similar leap into) vs passing (stepwise, weak-beat, one voice ornamental). Proposal: an isolated,
  passing, weak-beat parallel is a WARNING (Bach's dose); an exposed structural one, or a rate above
  Bach's per-movement ceiling, stays an ERROR. The per-movement rate ceiling is mineable now
  (Bach ≈ 1.1/movement; set the error threshold from the corpus distribution's upper tail).
- **`voice_crossing` → downgrade in a two-part texture.** Hand-crossing is idiomatic 2-part invention
  writing (10 in 14 Bach inventions). Proposal: crossing between the two voices of a 2-voice piece is
  a WARNING, not an error (the "hand identity" concern belongs to generation, not to a Bach-fault
  gate). Re-ruling needed — this rule was L004-scoped.
- **`voice_unison` → downgrade / scope.** Momentary unison at a passing point is Bach (5 in 14).
  Proposal: a sustained/structural unison collapse stays an error (#0325's real target); a momentary
  passing touch is a warning.
- **`physical_leap` → since RETIRED.** Originally proposed KEEP (corpus-valid ceiling), but the
  fault was later excised entirely (operator ruling 2026-08-31); it no longer exists in the checker.

## 6 · Consequence for R0.3 (the readiness gate)

Until the checker matches Bach's tolerance, **`error_count = 0` is not a meaningful base-solidity
signal** — it demands the base be *stricter than Bach*. Operator ruling (2026-08-28): **hold the R0.3
base-solidity audition until this recalibration lands**, then re-audit on a checker that flags real
faults, not Bach-legal idiom. This connects directly to readiness-charter **R2.6** ("a technical
over-constraint, not just a false positive") and the standing principle that the checker is *a floor,
not the goal* (`way_of_working.md`).

## 7 · Open decisions for the operator

1. Approve the direction (recalibrate parallel/crossing/unison to context/rate gates; keep the leap
   ceiling; investigate the 30-st close leap separately)?
2. The follow-up corpus pass to fix the discriminators + the per-movement parallel-rate ceiling —
   run it now, or after you rule on the shape?
3. Scope: is this a normative campaign of its own (it touches L004 + Bob's rubric + `piece_checker`),
   or folded into the readiness charter's R2.6?
