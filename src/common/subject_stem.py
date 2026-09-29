"""How a pinned subject name matches a committed library row.

A library row's `stem` (`GeneratedSubjectPair.source_stem`) spells its key upper-case --
`prize_C_42_09`, `prize_Am_1013_08` -- and a pin (the --subject flag, a brief's `subject_stem`)
names that row ignoring case (operator ruling 2026-09-28). Three readers ask the question: the
pin lookup (`subject_source_dcp_select`), the trace's provenance (`subject_provenance`) and the
`.brief` dump (`brief.brief_dump`). Kept in `common` so all three read one rule and never
disagree -- the brief package sits below the subject source and may not import it.
"""


def stem_names(*, pin: str, stem: str) -> bool:
    """Does the pinned name *pin* name the library row *stem*? Ignoring case: `prize_c_42_09`
    names `prize_C_42_09`."""
    return pin.casefold() == stem.casefold()
