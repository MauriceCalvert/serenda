"""Launch Serenda tasks from a numbered menu or PowerShell."""

import argparse
import sys

from launcher_actions import command, run, search
from launcher_catalogue import Group, load_catalogue
from launcher_menu import menu


def _parser(groups: tuple[Group, ...]) -> argparse.ArgumentParser:
    return argparse.ArgumentParser(
        prog="tools.cmd", usage="%(prog)s [search WORD ... | GROUP ACTION [ARGS ...]]",
        description="Open the task menu or run a tool directly.",
        epilog="Groups: " + ", ".join(group.id for group in groups),
    )


def _direct(groups: tuple[Group, ...], argv: list[str]) -> int:
    parser = _parser(groups)
    route, *rest = argv
    if route in ("-h", "--help"):
        parser.print_help()
        return 0
    if route == "search":
        parser.add_argument("query", nargs="+")
        print(*(f"{command(group, action)}  {action.title}" for group, action in
                search(groups, " ".join(parser.parse_args(rest).query))), sep="\n")
        return 0
    for group in groups:
        if route == group.id:
            return _group_command(group, rest, parser)
    parser.error(f"Unknown group {route!r}. Use tools.cmd --help.")


def _group_command(group: Group, argv: list[str], parser: argparse.ArgumentParser) -> int:
    if not argv or argv == ["--help"] or argv == ["-h"]:
        print(group.title)
        for action in group.actions:
            print(f"  {command(group, action)}  {action.summary}")
        return 0
    for action in group.actions:
        if argv[0] == action.id:
            args = argv[1:]
            if not action.accepts_args and args in (["--help"], ["-h"]):
                print(f"{action.summary}\nReads: {action.reads}\nWrites: {action.writes}")
                return 0
            if not action.accepts_args and args:
                parser.error(f"{command(group, action)} takes no arguments.")
            return run(action, args)
    parser.error(f"Unknown action {argv[0]!r}. Use tools.cmd {group.id} --help.")


def main(argv: list[str]) -> int:
    groups = load_catalogue()
    if argv:
        return _direct(groups, argv)
    if not sys.stdin.isatty():
        _parser(groups).print_help()
        return 0
    return menu(groups)


if __name__ == "__main__":
    try:  # lawcheck: L001 translate normal terminal cancellation into CLI exit status
        sys.exit(main(sys.argv[1:]))
    except EOFError:
        sys.exit(0)
    except KeyboardInterrupt:
        sys.exit(130)
