"""Load the launcher menu and validate its local Python targets."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_NAME = re.compile(r"[a-z][a-z0-9-]*")


@dataclass(frozen=True)
class Prompt:
    label: str
    flag: str = ""
    required: bool = False


@dataclass(frozen=True)
class Action:
    id: str
    title: str
    summary: str
    reads: str
    writes: str
    script: Path
    args: tuple[str, ...]
    prompts: tuple[Prompt, ...]
    environment: dict[str, str]
    accepts_args: bool


@dataclass(frozen=True)
class Group:
    id: str
    title: str
    actions: tuple[Action, ...]


def _action(row: dict[str, object]) -> Action:
    script = row["script"]
    assert isinstance(script, str), f"Expected a script path, got {script!r}"
    target = (ROOT / script).resolve()
    assert target.is_relative_to(ROOT / "tools") and target.suffix == ".py" and target.is_file(), (
        f"Launcher target must be an existing Python script under tools: {script}"
    )
    fields = tuple(row[key] for key in ("id", "title", "summary", "reads", "writes"))
    assert all(isinstance(value, str) and value.strip() for value in fields), f"Invalid action metadata: {row}"
    args = row.get("args", [])
    assert isinstance(args, list) and all(isinstance(arg, str) for arg in args), f"Invalid fixed arguments: {row}"
    prompts = row.get("prompts", [])
    assert isinstance(prompts, list), f"Expected a list of prompts: {row}"
    environment = row.get("environment", {})
    assert isinstance(environment, dict) and all(
        isinstance(key, str) and isinstance(value, str) for key, value in environment.items()
    ), f"Expected environment variable names and string values: {row}"
    accepts_args = row.get("accepts_args", True)
    assert isinstance(accepts_args, bool), f"Expected accepts_args to be true or false: {row}"
    return Action(*fields, target, tuple(arg.replace("{root}", str(ROOT)) for arg in args),
                  tuple(Prompt(**prompt) for prompt in prompts),
                  environment, accepts_args)


def _ids(ids: tuple[str, ...], *, reserved: tuple[str, ...] = ()) -> None:
    assert len(set(ids)) == len(ids), f"Duplicate IDs: {ids}"
    assert all(_NAME.fullmatch(key) and key not in reserved for key in ids), f"Invalid IDs: {ids}"


def load_catalogue() -> tuple[Group, ...]:
    with (HERE / "actions.toml").open("rb") as stream:
        rows = tomllib.load(stream)["groups"]
    groups = tuple(Group(row["id"], row["title"], tuple(_action(action) for action in row["actions"]))
                   for row in rows)
    _ids(tuple(group.id for group in groups), reserved=("search",))
    for group in groups:
        _ids(tuple(action.id for action in group.actions))
    return groups
