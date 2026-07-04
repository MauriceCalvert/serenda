"""Transform a base rhythm into a varied rhythm grid for episode repetitions.

Preserves recognisability while preventing literal repetition across
sequential statements.  See docs/Tier4_Specs/rhythm_transform.md.

Facade: the implementation lives in cohesive sibling modules; the public
names are re-exported here so every importer resolves unchanged.
"""
from __future__ import annotations

# Re-exported on the facade so `from episode.rhythm_transform import X`
# resolves for every importer and white-box test, exactly as before the split.
from episode.rhythm_transform_types import (  # noqa: F401
    TransformSpec,
    TransformedGrid,
)
from episode.rhythm_transform_load import load_transforms  # noqa: F401
from episode.rhythm_transform_apply import apply_transform  # noqa: F401
from episode.rhythm_transform_select import select_transform  # noqa: F401
