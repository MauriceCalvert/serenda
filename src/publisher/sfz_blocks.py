"""The one SFZ form the patch rewriters read (``publisher.sfz_extend``, ``publisher.sfz_regulate``):
bare headers, one opcode per line under them, ``//`` comments. The VCSL patches they rewrite are
written that way. Anything else -- two opcodes on one line, an opcode on a header line,
``#include``, ``#define``, a ``key=`` opcode -- is refused rather than guessed around, naming the
line, and a rewrite keeps every line it does not change verbatim.
"""
import re

_HEADER: re.Pattern[str] = re.compile(r"<(\w+)>")
_OPCODE: re.Pattern[str] = re.compile(r"([a-z_0-9]+)=(.*)")
_SECOND_OPCODE: re.Pattern[str] = re.compile(r"\s[a-z_0-9]+=")


def sfz_blocks(text: str) -> list[list[str]]:
    """The patch as blocks: a leading block of comments, then one block per header line, each
    holding its header and the opcode / comment / blank lines under it."""
    blocks: list[list[str]] = [[]]
    for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), start=1):
        stripped: str = line.strip()
        if _HEADER.fullmatch(stripped):
            blocks.append([stripped])
            continue
        opcode: re.Match[str] | None = _OPCODE.fullmatch(stripped)
        assert not stripped or stripped.startswith("//") or (len(blocks) > 1 and opcode), (
            f"SFZ line {number} {stripped!r} is not a bare header, a one-opcode line under a header, "
            f"or a comment; the patch rewriters read only that one-opcode-per-line form")
        assert opcode is None or (opcode[1] != "key" and not _SECOND_OPCODE.search(opcode[2])), (
            f"SFZ line {number} {stripped!r}: key= and two opcodes on one line are not read here")
        blocks[-1].append(stripped)
    return blocks


def sfz_opcodes(block: list[str]) -> dict[str, str]:
    """The opcodes under *block*'s header, by name."""
    return {m[1]: m[2] for line in block[1:] if (m := _OPCODE.fullmatch(line))}


def sfz_text(generated_note: str, blocks: list[list[str]]) -> str:
    """*blocks* written back, headed by the ``//`` comment lines of *generated_note*."""
    note: list[str] = [f"// {line}" for line in generated_note.split("\n")]
    return "\n".join([*note, *(line for block in blocks for line in block)]).rstrip("\n") + "\n"
