"""Subject-source port -- inject the imitative subject/answer/CS engine.

The content-seam boundary for the imitative model. `ImitativeModel.generate_pair`
draws its subject pair through an injected `SubjectSource`. Production wires
`DEFAULT_SUBJECT_SOURCE` = `DcpSubjectSource`, the committed DCP counterpoint-
solver subject library -- the SOLE subject source since the old kopfmotiv / cell
/ CP-SAT generator was retired (docs/Tier3_Design/subject_generator_retirement.md).
A test passes a `FakeSubjectSource` with a canned pair.

`subject_source_dcp` carries no static edge into the heavy `subject_generator`
package (only the leaf `subject_dcp_frame`); its `.generate()` lazy-imports the
row->pair reconstruction, so this seam preserves the exact composition_model <->
subject_generator cycle-break the old inline `from subject_generator.generate
import generate` at the call site provided -- the registry pulls in this seam and
`subject_generator` pulls the registry back in.
"""
import typing

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_source_dcp import DcpSubjectSource


class SubjectSource(typing.Protocol):
    """The imitative subject-engine sink the content seam draws from (Part A
    isolation port). Injected as a keyword-only parameter defaulting to
    `DEFAULT_SUBJECT_SOURCE`; a test passes a `FakeSubjectSource`. The method
    mirrors the real `generate()`: keyword-only `brief` plus the optional
    `max_attempts` cap, returning a concrete `GeneratedSubjectPair`."""

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair: ...


# The production subject engine the content seam defaults to: the committed DCP
# subject library (a stateless singleton -- `.generate()` holds no instance
# state, so one instance is safe to share; the NULL_TRACER precedent).
DEFAULT_SUBJECT_SOURCE: DcpSubjectSource = DcpSubjectSource()
