"""The two-voice CONTRACT of a device-schedule piece: WHICH texture the two hands hold for the
whole piece (docs/Tier3_Design/prelude_break_plan.md S3.5 and S5.3 B1).

Measured on the 20 motion preludes (data/mined/motion_preludes/break_grammar.yaml, 2026-09-16,
the opening-window classifier of analysis/form/break_contract.py): swap dialogue 9, interlocked
bass engine 6, slow bass 4, fixed leaping bass 1. The one fixed-division piece is BWV 850, one of
the operator's four named ideals; the interlocked engine is BWV 865, another.

A contract is a PRESET, never a drawn rate (operator ruling 2026-09-15, decision 1): each genre
line names one, the `prelude` keeps the swap dialogue byte-identical, and nothing draws among
them -- the operator hears a different two-voice contract as a different piece, not a variant.
These names cross the resolver, the device ISA and the genre files, so they live here (L002).
"""

# The carrier-swap DIALOGUE (BWV 856, 860): the running figure hands between the hands over a
# moving peer counter-line -- the `prelude` genre's texture, unchanged.
CONTRACT_SWAP_DIALOGUE: str = "swap_dialogue"
# The FIXED-DIVISION leaping bass (BWV 850): one unbroken running line over a bass that strikes
# one chord tone per beat by leap, no hand-off -- no carrier swap and no migration
# (device_schedule_contract `swap_period`, `admits_migration`; ruled 2026-09-28) -- the praeludium
# line (B1a). The one exception is a D.solo drawn onto the foundation, a single unaccompanied line.
CONTRACT_FIXED_LEAPING_BASS: str = "fixed_leaping_bass"
# The INTERLOCKED bass engine (BWV 865): both hands run and the bass is a co-equal engine over a
# pedal-plus-oscillation axis -- the pedal-prelude line (B1b: built and retired by ear 2026-09-16).
CONTRACT_INTERLOCKED_BASS_ENGINE: str = "interlocked_bass_engine"

# A contract binds the texture's RUNNER and its PRINCIPAL companion -- two roles at any part count (nvoice_parts.md
# S9.2 A24), so the sets are named CONTRACTS, not two-voice contracts.
CONTRACTS: frozenset[str] = frozenset({
    CONTRACT_SWAP_DIALOGUE, CONTRACT_FIXED_LEAPING_BASS, CONTRACT_INTERLOCKED_BASS_ENGINE,
})
# The contracts the engine renders today. A genre naming one outside this set is refused at
# resolve (L021), and the refusal names the build step that adds it.
CONTRACTS_BUILT: frozenset[str] = frozenset({
    CONTRACT_SWAP_DIALOGUE, CONTRACT_FIXED_LEAPING_BASS,
})
