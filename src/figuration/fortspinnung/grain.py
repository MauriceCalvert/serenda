"""The Fortspinnung GRAIN: the note value this package's figures are laid on.

The generator's whole surface is the running 16th (bach_prelude_grammar.md: the
running-16th carrier-swap is non-negotiable). The mined head's rhythm (``heads``),
the generated head space's rhythm (``head_space``), the follower's dyad grid and
the D013 lead sampling offset (``answer``), the bass's tiling grid (``bass``) and
the walking engine's veto lookback (``bass_engines``) are all counted in it.

It was written down five times over five modules, so an ear-driven change to the
grain had to find every one and missing one left the package silently inconsistent
(#0198). It is ONE decision, so it is declared ONCE, with a reach of exactly this
package -- not ``common``, which is a third tree none of those modules lives in.

This module names ONE value. It does NOT decide whether a figure engine may be
laid on an 8th instead: that is ``slot_figure._GRAINS`` / ``forms_parse._GRAIN_NAMES``,
which #0198 deliberately leaves open for the operator.
"""

from fractions import Fraction

SIXTEENTH: Fraction = Fraction(1, 16)
