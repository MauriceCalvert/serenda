"""Parse saved YAML briefs uploaded through Composer."""

import yaml

from composer_inputs import genres


def load_brief(data: dict) -> dict:
    """Return a brief mapping with a supported genre and seed."""
    source = data.get("yaml")
    assert isinstance(source, str), "Choose a YAML brief."
    try:  # lawcheck: L001 malformed uploads must become a recoverable HTTP response
        brief = yaml.safe_load(source)
    except yaml.YAMLError:
        brief = None
    assert isinstance(brief, dict), "The file must contain a YAML brief mapping."
    genre = brief.get("genre")
    assert isinstance(genre, str) and genre in genres(), "Choose a brief with an enabled genre."
    seed = brief.get("seed")
    assert type(seed) is int and 1000 <= seed <= 9999, "Brief seed must be between 1000 and 9999."
    return brief
