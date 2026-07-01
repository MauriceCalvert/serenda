"""RNG source port -- A005: RNG lives in the planner, passed by parameter.

The seeded-randomness boundary. The planner draws seed-varying choices through
an injected `RngSource`; the executor / realisation layer (the renderers past
the engraving boundary) never receives one, so the engraved `.note` is
byte-reproducible per seed (A005/A008). `random.Random` satisfies this Protocol
structurally, so promoting the existing `random.Random` parameters to
`RngSource` is a typing cut with zero behaviour change.
"""

import typing

_T = typing.TypeVar("_T")


class RngSource(typing.Protocol):
    """The seeded-randomness sink the planner draws from (Phase 2 shell port).
    Injected as a parameter typed `RngSource`; production wires a concrete
    `random.Random(seed + salt)` at the planner edge, a test passes a
    `ScriptedRng`. Drawn so the executor / realisation layer never reaches an
    RNG (A005): seeded choice is a planning-time effect and never reaches the
    engraved `.note`.

    The method set is the exact union invoked on an injected rng across every
    in-scope planner call site (`randint`, `randrange`, `choice`, `shuffle`).
    Adding a caller method without declaring it here makes the retype unsound.
    `random()` is deliberately absent: its only caller sits in the CS/CP-SAT
    subject engine (out of scope); add it with the SubjectSource cut.
    """

    def randint(self, a: int, b: int) -> int: ...

    def randrange(self, stop: int) -> int: ...

    def choice(self, seq: typing.Sequence[_T]) -> _T: ...

    def shuffle(self, x: list[_T]) -> None: ...
