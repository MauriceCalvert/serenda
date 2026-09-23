"""The unmined-genre refusal, at brief resolution (T5, #0292).

**Operator ruling: the VM must refuse to compose an unmined genre.** Five of the seven genres
have no mined figure grammar, and `grammar_attribution.overlay_path` falls back to the shared
`figure_recipes.yaml` -- which is not a neutral default but the PRELUDES slice's mine. So an
unmined genre routed through the VM composes on prelude numbers and, in that module's own
phrase, "looks mined when it is not". This is the majority case, not an edge one.

**This is the CONFIGURATION error, and the one that fires in practice.** Its sibling lives in
`composition_model.mined_recipe_source.mined_recipes` and is a DATA error; that one is
unreachable if this
one holds, which is what makes it the right assert rather than a duplicate (D010). One site
would force a single message to serve both, and a missing genre would read as a syntax error
-- which is also why `grammar_load`'s typo guard is deliberately NOT widened here: that guard
is about a MALFORMED grammar, this is about an ABSENT one.

**Scoped to `realizer == "vm"`, and the scoping is load-bearing.** The dances are unmined by
definition (D1) and compose on the legacy route; an unscoped check refuses all four and breaks
invariant 4. The refusal is about the VM composing on another slice's numbers -- a genre that
never reaches the VM is not in its scope.

**This is why a VM-rendering Form must DECLARE `realizer: vm`** (vm_migration.md S5.6b D2). Since
T10 excised the budget engine the field selects between no alternatives; it has stopped being a
routing switch and become the genre's declaration of which figure engine composes its body, and
that declaration is the only thing that arms this gate. A Form that reaches `realize_span` without
it composes on whatever overlay resolves, unasked -- the silent state this exists to forbid.

**The comparison is against the brief's OCCASION, not its genre** (S5.6b D3). `brief.genre` is the
preset FILENAME; the stamp names the occasion of the mined slice. See `grammar_attribution.describes`.

**No new brief field for the slice.** The slice is `brief.schedule_type`, the existing one-line
declaration, exactly as the deleted `axis_artefact_load.axes_for` argued: adding a field where a
declaration already exists would create two ways to say the same thing.
"""
from __future__ import annotations

from common.constants import REALIZER_VM
from device_schedule.device_schedule_grammar_attribution import (
    GRAMMARS_DIR,
    describes,
    overlay_path,
    read_attribution,
)


def assert_mined_or_borrowed(*, genre: str, occasion: str, schedule_type: str, realizer: str,
                             borrow_mine: str) -> None:
    """Refuse a VM compose whose figure overlay is not attributed to this brief's occasion.

    *genre* is the preset name and appears only in the MESSAGE (it names the file the operator
    edits); *occasion* is what the attribution is tested against (S5.6b D3).

    Raises `ValueError` -- a configuration error the operator fixes in a genre file, not an
    assert about internal state. Silent on every legacy-routed genre.
    """
    if realizer != REALIZER_VM:
        return
    if borrow_mine:
        return                      # a declared borrow; recorded in the trace and the header
    path = overlay_path(schedule_type=schedule_type)
    attribution = read_attribution(path)
    if describes(attribution, slice_name=schedule_type or "preludes", occasion=occasion):
        return
    available = sorted(p.stem for p in GRAMMARS_DIR.glob("*.yaml")) if GRAMMARS_DIR.is_dir() else []
    whose = (f"slice {attribution.slice_name!r} / occasion {attribution.genre!r}"
             if attribution is not None else "nothing (it carries no meta: stamp)")
    raise ValueError(
        f"{genre} asks for the mined realizer (realizer: vm) but its figure overlay is not "
        f"its own: {path.name} is attributed to {whose}, and this brief is occasion "
        f"{occasion!r} with schedule_type {schedule_type!r}.\n"
        f"Composing anyway would put another slice's measurements in this genre's notes and "
        f"the piece would look mined when it is not (#0292).\n"
        f"Fix one of:\n"
        f"  - mine {genre} and promote its grammar into {GRAMMARS_DIR} "
        f"(promoted slices today: {available});\n"
        f"  - set `realizer: legacy` in data/genres/{genre}.yaml;\n"
        f"  - or state the loan explicitly with --borrow-mine <slice>, which composes and "
        f"records WHOSE numbers were used in the trace and the piece header."
    )


def assert_not_declared_in_genre_file(*, genre_file: dict, genre_path_name: str) -> None:
    """A borrow may not be declared in a genre YAML (#0292 Q3).

    Checked against the FILE, before the brief is overlaid: the merged dict legitimately
    carries `borrow_mine` when `--borrow-mine` was passed. Allowing it in the file would make
    a loan permanent by accident -- today's silent-fallback defect with an extra step.
    """
    assert "borrow_mine" not in genre_file, (
        f"`borrow_mine` is declared in {genre_path_name}. A borrow is a development act, not "
        f"a genre property -- pass --borrow-mine <slice> on the command line, so the loan is "
        f"stated per run and recorded in that run's output.")
