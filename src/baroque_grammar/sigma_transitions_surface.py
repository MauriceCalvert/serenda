"""Sigma transitions for the SURFACE verbs (doc SS2.5).

INTENSIFY moves currency with material + harmony held; SWAP trades the carrier;
CONTRAST opens a panel bracket (depth + count both up -- the walker closes the
bracket); BREATHE is a caesura (identity on Sigma, terminal_owed untouched);
LIQUIDATE fragments a founded identity into the run-up to a close. Every one that
manipulates material asserts a referent is founded.
"""
from dataclasses import replace

from baroque_grammar.phase_view import PhaseView
from baroque_grammar.sigma_state import Currency, Sigma

_ORDER: tuple[Currency, ...] = (Currency.low, Currency.mid, Currency.high)
_DELTA: dict[str, int] = {"escalate": 1, "thin": -1}


def _shift_currency(*, current: Currency, sign: "str | None") -> Currency:
    idx: int = _ORDER.index(current) + _DELTA.get(sign, 0)
    return _ORDER[min(len(_ORDER) - 1, max(0, idx))]


def intensify(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Signed change of rhythmic currency, identity + harmony held."""
    assert sigma.referents, "INTENSIFY holds an identity -- needs a founded referent"
    return replace(sigma, currency=_shift_currency(current=sigma.currency, sign=view.sign))


def swap(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Trade the running figure between carriers; material + harmony invariant."""
    assert sigma.referents, "SWAP trades a running figure -- needs founded material"
    return replace(sigma, carrier=view.referent if view.referent is not None else sigma.carrier)


def contrast(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Open a panel bracket: panel_depth + 1, contrast_count + 1 (walker closes it)."""
    return replace(
        sigma, panel_depth=sigma.panel_depth + 1, contrast_count=sigma.contrast_count + 1)


def breathe(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """A caesura with no harmonic arrival -- identity on Sigma (terminal_owed untouched)."""
    return sigma


def liquidate(*, sigma: Sigma, view: PhaseView) -> Sigma:
    """Fragment founded identity into cadential figuration (the run-up to CLOSE)."""
    assert sigma.referents, "LIQUIDATE fragments a founded identity -- needs a referent"
    return sigma
