"""Which frozen neighbours a solved voice is ADJACENT to at one grid position.

The episode solver folds every pairwise cost over every frozen neighbour (three_voice_texture.md
T1b). That is right for the PITCH-CLASS facts -- dissonance, parallels, direct perfects, interval
quality, motion -- because a clash is a clash however many voices lie between. It is wrong for the
three REGISTER facts -- the spacing cost, the hard spacing ceiling and the voice-crossing cost --
which are facts between a voice and the voice it actually stands next to. A bass under two upper
voices was being priced on the gap to a voice it does not stand beneath, and the 21-step ceiling was
applied across the voice between them (canon_engine.md 11.10, canon_breathing_solution.md Stop 4).

Adjacency is read from the REALISED levels (`pl + reg_off`) the solve already holds at the position,
so a pair whose voices cross -- the inverted canons -- changes which of them is adjacent exactly where
they cross. Ties (two neighbours in unison on one side) take the earlier tuple position, so the choice
is deterministic. One neighbour per side is trivially adjacent: that is what keeps the two-voice
solve and the three-voice middle-between-its-outers solve byte-identical. Pure.
"""


def adjacent_neighbours(lreg: list[int], nb_above: list[bool]) -> list[bool]:
    """Per neighbour, True iff it is the one immediately above (the lowest of those flagged above)
    or the one immediately below (the highest of those flagged below) the solved voice here."""
    above_j: int = -1
    below_j: int = -1
    for j, level in enumerate(lreg):
        if nb_above[j]:
            if above_j < 0 or level < lreg[above_j]:
                above_j = j
            continue
        if below_j < 0 or level > lreg[below_j]:
            below_j = j
    return [j == above_j or j == below_j for j in range(len(lreg))]
