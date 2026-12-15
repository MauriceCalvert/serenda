"""Isolation tests for the SubjectSource content-seam port (Part A).

Three guarantees:
  1. A `FakeSubjectSource` with a KNOWN pair fully governs
     `ImitativeModel.generate_pair` -- the model returns the fake's pair, not a
     freshly generated one, proving injection reaches the content seam.
  2. The port is FALSIFIABLE: injecting a `RaisingSubjectSource` makes
     generate_pair raise, proving the model really delegates to the injected
     source rather than to the real engine (E007).
  3. The production DEFAULT_SUBJECT_SOURCE carries NO static subject_generator
     import at module load -- the cycle-break / A009 layer-safety is preserved.
"""
import ast
import inspect

import pytest

from common.domain import GeneratedSubjectPair
from common.testing.dto_builders import a_brief, a_pair
from common.testing.service_fakes import FakeSubjectSource, RaisingSubjectSource
from composition_model.imitative import ImitativeModel
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from tests.genre_fixture import a_composable_genre
from tracer import NULL_TRACER


def check_fake_subject_source_drives_generate_pair() -> None:
    """The fake with a KNOWN pair fully governs the content seam: generate_pair
    returns THAT pair (a distinctive marker subject) and records the brief."""
    g: str = a_composable_genre()
    marker: GeneratedSubjectPair = a_pair(subject_degrees=[1, 4, 2, 5])
    fake: FakeSubjectSource = FakeSubjectSource(pair=marker)
    model: ImitativeModel = ImitativeModel()

    out: GeneratedSubjectPair | None = model.generate_pair(
        brief=a_brief(genre=g), tracer=NULL_TRACER,
        subject_source=fake,
    )

    assert out is marker
    assert out.subject_degrees == [1, 4, 2, 5]
    assert len(fake.calls) == 1
    called_brief, called_max = fake.calls[0]
    assert called_brief.genre == g
    assert called_max is None  # generate_pair calls generate(brief=brief) only


def check_generate_pair_delegates_to_injected_source() -> None:
    """FALSIFIABLE reject case: a RaisingSubjectSource makes generate_pair raise
    -- proving the model reached the INJECTED source, not the real engine. If
    injection were inert, no assert would fire."""
    model: ImitativeModel = ImitativeModel()
    with pytest.raises(AssertionError, match="wrong source"):
        model.generate_pair(
            brief=a_brief(), tracer=NULL_TRACER,
            subject_source=RaisingSubjectSource(),
        )


def check_fake_satisfies_the_protocol() -> None:
    """FakeSubjectSource is accepted at the SubjectSource parameter (structural
    satisfaction, the fake/real interchangeability contract)."""
    src: SubjectSource = FakeSubjectSource()
    pair: GeneratedSubjectPair = src.generate(brief=a_brief())
    assert isinstance(pair, GeneratedSubjectPair)


def check_default_source_has_no_static_subject_generator_import() -> None:
    """The default's .generate() lazy-imports the row->pair reconstruction
    (cycle-break): the subject_source MODULE body must not statically import the
    heavy subject_generator package, and the import must live INSIDE
    DcpSubjectSource.generate()."""
    import subject_source

    tree: ast.Module = ast.parse(inspect.getsource(subject_source))
    from_modules: list[str] = [
        node.module or ""
        for node in tree.body
        if isinstance(node, ast.ImportFrom)
    ]
    assert not any("subject_generator" in m for m in from_modules), (
        "subject_source must not statically import subject_generator "
        "(cycle-break; A009 layer-safety) -- keep the import lazy in .generate()"
    )

    # Since 2026-12-15 .generate() builds the played pair through subject_source_answer.played_pair (the pair
    # answering at the brief's interval), which holds the lazy import in its stead.
    import subject_source_answer
    gen_src: str = inspect.getsource(DEFAULT_SUBJECT_SOURCE.generate)
    assert "played_pair(" in gen_src, "the default DCP source builds its pair through played_pair"
    answer_tree: ast.Module = ast.parse(inspect.getsource(subject_source_answer))
    assert not any("subject_generator" in (node.module or "") for node in answer_tree.body
                   if isinstance(node, ast.ImportFrom)), "subject_source_answer must not statically import it either"
    assert "from subject_generator.subject_dcp_render import pair_from_survivor" in inspect.getsource(
        subject_source_answer.played_pair), "played_pair must lazy-import pair_from_survivor (cycle-break)"
