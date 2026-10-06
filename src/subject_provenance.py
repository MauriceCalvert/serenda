"""Name the subject a piece plays -- the D003 trace text that says which committed library row
(or none) the drawn pair came from, and how it was chosen.

`DcpSubjectSource` stamps the row's `stem` on the pair (`source_stem`) on every library draw; the
brief says whether that draw was pinned (`subject_stem`, the --subject flag) or seed-indexed. A
pair with no stem was composed on demand (the solo rung), or is a given tune the brief names (`tune`, read from its
source), and has no library row to name. Kept out
of the driver facade and the tracer so neither grows.
"""
from common.domain import GeneratedSubjectPair, ResolvedBrief
from common.subject_stem import stem_names


def describe_subject(*, pair: GeneratedSubjectPair, brief: ResolvedBrief) -> str:
    """How the trace names *pair*: its library row and how it was chosen, or that it was
    composed on demand. A pin names exactly one library row (ignoring case, `stem_names`), so a
    pinned brief and the drawn pair must agree; the trace names the row's own spelling."""
    assert brief.subject_stem is None or (
        pair.source_stem is not None
        and stem_names(pin=brief.subject_stem, stem=pair.source_stem)
    ), (
        f"the brief pins subject {brief.subject_stem!r} but the drawn pair came from "
        f"{pair.source_stem!r}: a pin names exactly one library row -- the draw did not honour "
        f"the pin"
    )
    if brief.tune is not None:
        return f"the tune {brief.tune} read from its source (no library row), sounding in {pair.home_key}"
    if pair.source_stem is None:
        return f"composed on demand (no library row), sounding in {pair.home_key}"
    how: str = "pinned by --subject" if brief.subject_stem is not None else "seed draw"
    return f"library row {pair.source_stem} ({how}), sounding in {pair.home_key}"
