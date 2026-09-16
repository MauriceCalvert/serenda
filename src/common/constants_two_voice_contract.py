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

Every contract in the alphabet is built. The interlocked bass engine is built at its FIRST audition
step (prelude_break_plan.md S5.3 B1b): the piece opens on its figure over a held tonic pedal. The
co-equal pedal-plus-oscillation bass is the ear-gated second step, and it extends this contract's
realisation rather than the alphabet.
"""

# The carrier-swap DIALOGUE (BWV 856, 860): the running figure hands between the hands over a
# moving peer counter-line -- the `prelude` genre's texture, unchanged.
CONTRACT_SWAP_DIALOGUE: str = "swap_dialogue"
# The FIXED-DIVISION leaping bass (BWV 850): one unbroken running line over a bass that strikes
# one chord tone per beat by leap, no hand-off ever -- the toccata-prelude line (B1a).
CONTRACT_FIXED_LEAPING_BASS: str = "fixed_leaping_bass"
# The INTERLOCKED bass engine (BWV 865): both hands run and the bass is a co-equal engine over a
# pedal-plus-oscillation axis -- the pedal-prelude line (B1b). Step 1 opens the piece on its figure
# over a held tonic pedal (device_schedule_contract.with_opening_pedal).
CONTRACT_INTERLOCKED_BASS_ENGINE: str = "interlocked_bass_engine"

TWO_VOICE_CONTRACTS: frozenset[str] = frozenset({
    CONTRACT_SWAP_DIALOGUE, CONTRACT_FIXED_LEAPING_BASS, CONTRACT_INTERLOCKED_BASS_ENGINE,
})
# The contracts whose TEXTURE carries a piece with no interior form event (operator decision 2,
# prelude_break_plan.md A5): the break plan may come out flat on these and is refused flat on every
# other. The interlocked engine is not one yet -- at B1b step 1 its body is the swap dialogue under
# a pedal opening -- and joins when its co-equal bass engine is built.
SELF_CARRYING_CONTRACTS: frozenset[str] = frozenset({CONTRACT_FIXED_LEAPING_BASS})
