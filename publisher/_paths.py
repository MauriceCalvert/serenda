"""Filesystem anchors for the publisher, and the engine-source bootstrap.

Kept out of ``__init__.py`` (L018: package inits stay empty). Importing this
module puts ``<root>/src`` on ``sys.path`` so the publisher's engine imports
(driver, output, brief) resolve when the package is used standalone, exactly as
tools/compose_cli.py sets up its path. Import it before any engine import.
"""

import sys
from pathlib import Path

# The repo root is the publisher package's grandparent; published bundles live
# under <root>/publish, the engine sources under <root>/src.
REPO_ROOT: Path = Path(__file__).resolve().parent.parent
PUBLISH_DIR: Path = REPO_ROOT / "publish"

_SRC: str = str(REPO_ROOT / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
