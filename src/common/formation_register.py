"""The `register_order` check of a formation (split from formation_rules to keep that module under M008)."""
from __future__ import annotations

from common.domain_formation import Formation


def check_register_order(*, f: Formation, names: list[str], where: str) -> None:
    """A declared `register_order` lists every part once, agrees with each body's own order, and keeps the foundation
    last (the close and the template read it there)."""
    if not f.register_order:
        return
    assert sorted(f.register_order) == sorted(names), (
        f"{where}: register_order {list(f.register_order)} must list exactly the parts {names}, once each")
    assert f.register_order[-1] == f.parts[-1].name, (
        f"{where}: register_order must keep the foundation {f.parts[-1].name!r} last, got {list(f.register_order)}")
    for body in f.bodies:
        placed = [f.register_order.index(m) for m in body.order]
        assert placed == sorted(placed), (
            f"{where}: register_order {list(f.register_order)} contradicts body {body.name!r}'s order {list(body.order)}")
