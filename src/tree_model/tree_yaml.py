"""Read strict YAML and retain its original bytes digest."""
from hashlib import sha256
from pathlib import Path

import yaml

from .tree_values import TreeError, require


class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent: yaml.Node | None, index: object) -> yaml.Node:
        event = self.peek_event()
        require(not isinstance(event, yaml.AliasEvent) and not getattr(event, "tag", None),
                str(event.start_mark), "aliases and explicit tags are forbidden")
        return super().compose_node(parent, index)

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep)
            require(isinstance(key, str) and key not in result, str(key_node.start_mark),
                    f"invalid or duplicate mapping key {key!r}")
            result[key] = self.construct_object(value_node, deep)
        return result


def read(path: Path) -> tuple[dict, str]:
    try:  # lawcheck: L001 Report I/O and YAML errors with the source path.
        data = path.read_bytes()
        value = yaml.load(data.decode("utf-8"), Loader=StrictLoader)
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        raise TreeError("grammar", str(path), str(error)) from error
    require(isinstance(value, dict), str(path), "expected a document mapping")
    return value, sha256(data).hexdigest()
