"""Read the flat subject catalogue fast: a JSON copy beside the YAML, rebuilt whenever the YAML changes."""
import json
import os
from pathlib import Path

import yaml

from common.yaml_cache import read_yaml


def load_catalogue(path: Path, size: int, mtime: int) -> dict:
    """The catalogue's data. Parsing the YAML takes seconds (7 s for 3138 subjects, longer on a busy machine) and a JSON
    copy loads in a tenth of a second, so the first read of a catalogue file writes `<file>.cache.json` beside it, stamped
    with the file's size and modification time, and every later read of the same file takes the cache. A cache that does
    not parse or carries another stamp is rebuilt from the YAML, which is always the authority."""
    cache = path.with_name(path.name + ".cache.json")
    stamp = [size, mtime]
    if cache.is_file():
        try:  # lawcheck: L001 a derived cache cut short by an interrupted write is rebuilt from the YAML, never trusted
            stored = json.loads(cache.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            stored = {}
        if stored.get("stamp") == stamp:
            return stored["data"]
    data = read_yaml(path, yaml.CSafeLoader)
    partial = cache.with_name(cache.name + ".tmp")
    partial.write_text(json.dumps({"stamp": stamp, "data": data}), encoding="utf-8")
    os.replace(partial, cache)
    return data
