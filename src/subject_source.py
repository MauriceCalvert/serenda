"""Subject-source port -- inject the imitative subject/answer/CS engine.

The content-seam boundary for the imitative model. `ImitativeModel.generate_pair`
draws its subject pair through an injected `SubjectSource` instead of
lazy-importing `subject_generator.generate.generate` inline. Production wires
`DEFAULT_SUBJECT_SOURCE`, whose `.generate()` lazy-imports the real engine at
call time -- so this module carries NO static import of the (heavy, CP-SAT,
import-cycle-prone) `subject_generator` package, and stays layer-unmapped
(A009-safe: neither an executor->planner nor a checker->planner edge). A test
passes a `FakeSubjectSource` with a canned pair.

The lazy import inside `.generate()` preserves the exact cycle-break that the old
inline `from subject_generator.generate import generate` at the call site
provided: the composition_model registry pulls in this seam, and
`subject_generator` pulls the registry back in, so a module-level import here
would reintroduce the cycle.
"""

import typing

from common.domain import GeneratedSubjectPair, ResolvedBrief


class SubjectSource(typing.Protocol):
    """The imitative subject-engine sink the content seam draws from (Part A
    isolation port). Injected as a keyword-only parameter defaulting to
    `DEFAULT_SUBJECT_SOURCE`; a test passes a `FakeSubjectSource`. The method
    mirrors the real `generate()`: keyword-only `brief` plus the optional
    `max_attempts` cap, returning a concrete `GeneratedSubjectPair`."""

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair: ...


class _DefaultSubjectSource:
    """The production `SubjectSource`: delegates to the real
    `subject_generator.generate.generate`, imported lazily inside `.generate()`
    to keep this module free of a static `subject_generator` edge (cycle-break;
    A009 layer-safety)."""

    def generate(
        self, *, brief: ResolvedBrief, max_attempts: int | None = None,
    ) -> GeneratedSubjectPair:
        from subject_generator.generate import generate
        return generate(brief=brief, max_attempts=max_attempts)


# The production subject engine the content seam defaults to (a stateless
# singleton: `.generate()` holds no instance state, so one instance is safe to
# share -- the NULL_TRACER precedent).
DEFAULT_SUBJECT_SOURCE: _DefaultSubjectSource = _DefaultSubjectSource()
