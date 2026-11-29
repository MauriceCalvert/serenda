"""Search the catalogue and dispatch tools with their existing CLI arguments."""

import os
import subprocess
import sys

from launcher_catalogue import Action, Group


def command(group: Group, action: Action) -> str:
    return f"tools.cmd {group.id} {action.id}"


def search(groups: tuple[Group, ...], query: str) -> tuple[tuple[Group, Action], ...]:
    words = query.casefold().split()
    return tuple((group, action) for group in groups for action in group.actions
                 if all(word in " ".join((group.title, action.title, action.summary, action.reads,
                                          action.writes, command(group, action))).casefold() for word in words))


def run(action: Action, args: list[str]) -> int:
    env = os.environ | action.environment
    return subprocess.run([sys.executable, "-u", str(action.script), *action.args, *args],
                          env=env, check=False).returncode
