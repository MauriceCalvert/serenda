"""Index stable source coordinates for authored nodes and obligations."""
from typing import Iterator

import yaml


def source_index(root: yaml.Node, file: str) -> dict[str, dict]:
    paths = {}
    for path, node in walk(root):
        paths["/".join(path)] = {"file": file, "line": node.start_mark.line + 1,
                                "column": node.start_mark.column + 1}
        if len(path) >= 3 and path[0] == "variants" and isinstance(node, yaml.MappingNode):
            ident = next((value.value for key, value in node.value
                          if key.value == "id" and isinstance(value, yaml.ScalarNode)), None)
            if ident is not None:
                paths[f"nodes/{path[1]}/{ident}"] = paths["/".join(path)]
    return paths


def walk(node: yaml.Node, path: tuple[str, ...] = ()) -> Iterator[tuple[tuple[str, ...], yaml.Node]]:
    yield path, node
    if isinstance(node, yaml.MappingNode):
        for key, child in node.value:
            yield from walk(child, (*path, str(key.value)))
    if isinstance(node, yaml.SequenceNode):
        for index, child in enumerate(node.value):
            yield from walk(child, (*path, str(index)))
