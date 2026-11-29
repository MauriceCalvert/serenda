"""Numbered task and search menus for an interactive terminal."""

from launcher_actions import command, run, search
from launcher_catalogue import Action, Group


def _choose(count: int, *, search: bool = False) -> int | None:
    while True:
        value = input("Choose: ").strip()
        if search and value == "/":
            return None
        if value.isascii() and value.isdecimal() and len(value) <= len(str(count)) and int(value) <= count:
            return int(value)
        print(f"Enter a number from 0 to {count}." + (" Enter / to search." if search else ""))


def _prompt(action: Action) -> list[str]:
    args: list[str] = []
    for prompt in action.prompts:
        hint = "" if prompt.required else " (Enter to skip)"
        value = input(f"{prompt.label}{hint}: ").strip()
        while not value and prompt.required:
            value = input(f"{prompt.label}: ").strip()
        if value:
            args.extend((prompt.flag, value) if prompt.flag else (value,))
    return args


def _select_action(rows: tuple[tuple[Group, Action], ...]) -> None:
    if not rows:
        print("No actions found.")
        return
    for index, (_, action) in enumerate(rows, 1):
        print(f"  {index}  {action.title}\n     {action.summary}")
    print("  0  Back")
    choice = _choose(len(rows))
    if not choice:
        return
    group, action = rows[choice - 1]
    print(f"\n{action.title}\nReads: {action.reads}\nWrites: {action.writes}\nCommand: {command(group, action)}")
    if input("Continue? [y/N] ").strip().casefold() not in ("y", "yes"):
        return
    status = run(action, _prompt(action))
    print(f"\n{action.title} exited with status {status}.")


def menu(groups: tuple[Group, ...]) -> int:
    while True:
        print("\nS\u00e9renda tools")
        for index, group in enumerate(groups, 1):
            print(f"  {index}  {group.title}")
        print("  /  Search by task\n  0  Exit")
        choice = _choose(len(groups), search=True)
        if choice == 0:
            return 0
        if choice is None:
            query = input("Search: ").strip()
            if query:
                _select_action(search(groups, query))
        else:
            group = groups[choice - 1]
            print(f"\n{group.title}")
            _select_action(tuple((group, action) for action in group.actions))
