"""Repository-root anchor for the constants facade.

`_ROOT` is the project root (three parents up from this file), the base every
data-directory and data-file constant resolves against. It lives in its own
module so both the `common.constants` facade and the sibling constant modules
that build paths (`constants_cadence`, `constants_form`, ...) import it without
a cycle back through the facade.
"""
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent.parent
