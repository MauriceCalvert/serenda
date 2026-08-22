"""E010 audition gate: a piece with errors is not fit for audition.

The checker's ERROR faults (D012 tier; warnings exempt) gate the audition. This
gate stands at the audition/publish boundary -- the point a DELIVERABLE is
produced -- and refuses to build one for a piece the checker reports any error
on. It does NOT touch D015/L030 at the generation layer: the driver still logs a
residual fault and renders the full surface FOR DIAGNOSIS (a compose to --out),
never aborting. Rendering that faulty surface for inspection is not auditioning
it; producing a deliverable of it is, and that is what this refuses.

Single source of the error-count idiom (A007): every audition-boundary caller
routes its error filtering through here, so "what counts as an error" cannot
drift from D012's ``severity == "error"``.
"""

from checker.piece_checker_faults import PieceFault

_ERROR: str = "error"


def error_faults(*, faults: list[PieceFault]) -> list[PieceFault]:
    """The D012 error-severity subset of ``faults`` (warnings excluded)."""
    return [f for f in faults if f.severity == _ERROR]


def assert_audition_clean(*, faults: list[PieceFault], context: str) -> None:
    """E010: refuse an audition deliverable that carries any checker error.

    ``context`` names the piece (stem/seed) so the thrown message points at the
    offending compose. Uses ``assert`` -- the L021 throw idiom -- so an
    error-carrying piece never reaches an expensive render or a written bundle.
    """
    errors: list[PieceFault] = error_faults(faults=faults)
    first: str = (
        f"; first: {errors[0].kind} at {errors[0].onset} "
        f"voices={errors[0].voices}: {errors[0].detail}" if errors else ""
    )
    assert not errors, (
        f"E010: {context} carries {len(errors)} checker error(s) and is NOT fit "
        f"for audition -- refusing to publish/deliver it{first}. Drive errors to "
        f"zero first; a diagnostic compose to --out still renders the faulty "
        f"surface for inspection (D015)."
    )
