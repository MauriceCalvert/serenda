---
id: 0332
slug: second-voice-want-blind-to-altered-tones
severity: low
disposition: wontfix
scope: src/realizer/spun_peer.py, src/realizer/spun_suspension.py, src/realizer/spun_support.py, src/realizer/spun_request.py
rules: [L028]
blocked_by: []
---

# The second voices' quality-tone bias (`want`) tests NATURAL pitch classes, so an ALTERED quality tone can never match it

Found 2026-08-26 during root_pin.md Stage 3 root-cause analysis (the residual `chord_not_stated`
drive). The #0329 sub-case-3 machinery — the moving peer's `states_want` term
(`spun_peer._ranked_peer_positions`), and the `want` term `spun_suspension` threads into
`_ranked_support_positions` — is **structurally inert for exactly the altered tones it was built
for**, because it compares in two different pitch-class spaces:

- `want` is seeded from `quality_pcs` = the slot's **sounding** pitch classes
  (`slot.chord_pcs`), e.g. the diminished fifth D♭ = pc 1;
- every membership test reads the candidate's **natural** midi —
  `pos_midi(pos) % 12 in want` — and the natural that will be *lowered to* D♭ at emission is
  D = pc 2. The two can only agree when the tone is diatonic in the span's frame
  (`spell_line` applies `lowered_natural_pcs`/`raised_natural_pcs` after these choices).

The same mismatch corrupts the seeding subtraction: `want = quality_pcs − {m % 12 for fig
notes}` reads the figure's natural midi, so a figure already sounding the altered tone does not
shrink `want`, and the voice chases a tone that is already stated.

## Why it stayed invisible

For diatonic sevenths (the common case) natural == sounding and the bias works. For the altered
dim/aug fifth — the very tone that names a diminished chord — the bias silently no-ops; the
three dialogue-texture `chord_not_stated` faults in the 2026-08-26 seeds-1-24 baseline (vii of
A♭ twice, vii of F once) sat exactly on lowered-alteration dim fifths the peer could never see.

## Impact today

Low. The figure-side weave (`realizer.spun_weave`, landed with root_pin.md Stage 3) discharges
the quality-tone obligation before the second voice seats, so `want` is now a belt-and-braces
preference rather than the obligation carrier, and seeds 1–24 compose 0 `chord_not_stated`.
The defect remains: the bias is dead code for altered tones, and a doubled statement is
possible where the figure states an altered tone the peer cannot see as stated.

## Repro

Construct a dialogue bar over a slot whose quality tone is an altered natural (e.g. vii of A♭
inside an E♭ frame: `chord_pcs` {7, 10, 1}, `lowered_natural_pcs` {2}); observe
`_ranked_peer_positions` rank natural-D candidates with `states_want == 1` although D sounds
D♭, the wanted pc 1.

## Fix direction (own session)

Compare in ONE space: either thread the slot's alteration channel through
`SecondVoiceRequest` so the tests read sounding pcs (`spun_cell._sounding_pc`), or pre-map
`quality_pcs` back to the natural pcs that will spell onto them. Decide there whether the
weave supersedes `want` entirely (removal is the operator's call — additive-never-replacing).

## Ruling (operator, 2026-08-26): the weave supersedes — REMOVE `want`

The figure-side weave (`realizer.spun_weave`, root_pin.md Stage 3) is now the sole quality-tone
obligation carrier; the `want` bias is superseded dead weight. The fix is therefore **removal**,
not a pc-space repair: delete the `want`/`states_want` term from `spun_peer`, `spun_suspension`,
`spun_support`, and `spun_request` (the `SecondVoiceRequest` field). Own session — the removal
changes the second voice's seat selection wherever `want` currently tips a diatonic-seventh tie,
so it must recompose the prelude slice error-clean and is ear-gated on that texture shift. Not to
be bundled with the episode root-statement work (root_pin.md's companion `episode_root_statement.
md`) so the two texture changes are separately ear-gated.

## Resolution

WONTFIX — operator ruling 2026-08-26. After two days of diminishing-returns whack-a-mole
toward error-free pieces, the operator closed the entire open-findings queue and demoted the
harmonic-plan checks (`chord_not_stated` / `unrooted_arrival`) from error to warning:
"perfection is not reachable." No code change for this finding. Reopen only on an explicit
operator decision to resume this specific problem.
