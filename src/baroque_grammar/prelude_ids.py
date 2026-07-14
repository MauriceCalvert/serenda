"""Stable names for the Prelude-line grammar nodes + their tokens (build step 7).

Node ids are the tree namespace a genre YAML addresses (doc SS10, e.g.
``grammar: prelude.rounded_binary.minor``). The referent id, cell-trait clauses
and cadence-inventory flags are the vocabulary the Prelude nodes narrow over.
Kept in one module so the tree builder and its tests share one source of truth.
"""

# Spine node ids
ROOT = "baroque"
PRELUDE = "prelude"
THROUGH_COMPOSED = "prelude.through_composed"
TC_MAJOR = "prelude.through_composed.major"
TC_MINOR = "prelude.through_composed.minor"
ROUNDED_BINARY = "prelude.rounded_binary"
RB_MAJOR = "prelude.rounded_binary.major"
RB_MINOR = "prelude.rounded_binary.minor"

# Mixin ids
MIXIN_MAJOR = "mode.major"
MIXIN_MINOR = "mode.minor"

# The invariant cell's referent id (the mined head gesture the whole prelude spins)
HEAD = "head"

# cell_traits clauses (CONJUNCTION tokens; the mined-pool predicate, doc SS3)
TRAIT_SPINNABLE = "spinnable"
TRAIT_SWAP_COMPLEMENTARY = "swap_complementary"
TRAIT_MINOR_THIRD = "minor_third"

# cadence_inventory flags (SET tokens; class x locus x finality, doc SS2.8)
CAD_TERMINAL_HOME = "terminal_home"
CAD_INTERIOR_HOME = "interior_home"
CAD_INTERIOR_AWAY = "interior_away"

# Phase realisation data (build step 9 deploy) OWNED by the grammar engine. The
# fixed bar budgets + harmonic-station patterns SHARED with prelude_arch live in
# common.constants_prelude (L002 single source); only the engine-only tokens are
# here. SPIN/SWAP carry NO bars_fixed -- they absorb the remainder (the carrier-swap
# split), floored by common.constants_prelude.MIN_SPIN_BARS.
CADENCE_RESERVE_BARS = 0              # CLOSE: reserves the shared terminal-cadence window
RETRANS_BARS = 2                      # TRANSIT(retransition): the drive back toward home
LEAD_SOPRANO = "soprano"
LEAD_BASS = "bass"                    # SWAP flips the carrier to the low voice
