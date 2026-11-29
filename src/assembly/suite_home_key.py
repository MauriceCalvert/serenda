"""The home key a suite mapping states: the key the Composer offers for an assembly work (data/taxonomy/suites.yaml).

Split from `assembly.suite_plan` (M008). `load_suite_plan` has already refused a suites file of the wrong shape and
an unknown occasion; this reads the one optional key a mapping may carry."""
from pathlib import Path

import yaml

from assembly.suite_plan import SUITES_PATH


def suite_home_key(occasion: str, *, path: Path | None = None) -> str | None:
    """The home key the suite *occasion* states, or None for a bare movement list or a mapping that names none."""
    source: Path = SUITES_PATH if path is None else path
    spec: object = yaml.safe_load(source.read_text(encoding="utf-8"))["suites"][occasion]
    key: object = spec.get("home_key") if isinstance(spec, dict) else None
    assert key is None or (type(key) is str and key), f"{source.name}: {occasion!r} home_key must be a key name, got {key!r}"
    return key
