"""Resolve the imitative lead policy: the genre's optional `lead:` block, which a brief's `lead_strategy`
overrides (docs/Tier3_Design/nvoice_parts.md S10.6 item 119; the parts core's K10).

The block is the home of the imitative Form's lead policy. At K10 it carries only what is read:
`lead: {strategy: round_robin | woven | rotation}`, exact-keyed (`rotation` since T1b.2: the longest-waiting law,
`planner.lead_rotation_plan`, its tenure bound read off the FORMATION). `turns.every_part`, the marks and the rest of
S4.1's policy join it at T1, each with its reader (#0380). It is OPTIONAL and validated on EVERY genre, the
`duetto:` block's precedent: the legality matrix composes a preset on another Form, so a block required on one
Form or refused on another would break a legal route; an absent block is today's `round_robin`. A block that is
stated is validated whether or not a brief's `lead_strategy` then overrides it: an override never hides a
malformed block.

`lead_strategy` stays a BRIEF key: every written `.brief` records it (`ResolvedBrief.lead_strategy`), and a brief
may command `woven` (the composition guide's knob). A genre FILE carrying it is refused by name in
`brief_resolver_genre._load_and_overlay`, naming the block as the fix. Every key here is read as a literal off the
dict it lives in, so the allowlist's reader scan (`tests/brief_key_scan.py`) sees it.
"""
from common.constants import LEAD_STRATEGY_DEFAULT, VALID_LEAD_STRATEGIES


def _block_strategy(*, merged: dict) -> str | None:
    """The strategy the `lead:` block states (the merged genre file and brief), or None where no block is stated. A
    malformed block -- not a mapping, a key missing, a key extra, an unknown strategy -- is refused by name with its
    fix."""
    if "lead" not in merged:
        return None
    lead_keys: frozenset[str] = frozenset({"strategy"})    # the block's CLOSED key set: exactly the knob K10 reads
    block: object = merged["lead"]
    assert isinstance(block, dict), (
        f"the `lead:` block must be a mapping `{{strategy: <one of {sorted(VALID_LEAD_STRATEGIES)}>}}`, got "
        f"{type(block).__name__} {block!r}; fix the genre file or its brief")
    missing: list[str] = sorted(lead_keys - {str(k) for k in block})
    extra: list[str] = sorted({str(k) for k in block} - lead_keys)
    assert not missing and not extra, (
        f"the `lead:` block carries exactly {sorted(lead_keys)}; it lacks {missing} and sets {extra} that no "
        f"reader reads (the rest of the lead policy joins at T1, nvoice_parts.md S4.1); fix the genre file or "
        f"its brief")
    strategy: object = block["strategy"]
    assert isinstance(strategy, str) and strategy in VALID_LEAD_STRATEGIES, (
        f"`lead: {{strategy: {strategy!r}}}` must name one of {sorted(VALID_LEAD_STRATEGIES)}; fix the genre "
        f"file or its brief")
    return str(strategy)


def resolve_lead_strategy(*, merged: dict, brief: dict) -> str:
    """How the imitative lead hands off across its rotating entries: `round_robin` (the lead cycle in order) or
    `woven` (a seed-drawn order). The genre's `lead: {strategy}` block (the merged genre file and brief) is
    validated FIRST, whenever it is stated (`_block_strategy`); then a brief's `lead_strategy`, validated against
    `VALID_LEAD_STRATEGIES`, commands the strategy; else the block's; else `LEAD_STRATEGY_DEFAULT`."""
    stated_block: str | None = _block_strategy(merged=merged)
    if "lead_strategy" in brief:
        stated: object = brief["lead_strategy"]
        assert isinstance(stated, str) and stated in VALID_LEAD_STRATEGIES, (
            f"the brief's lead_strategy must be one of {sorted(VALID_LEAD_STRATEGIES)}, got {stated!r}; "
            f"fix the brief (or drop the key: the genre's `lead:` block decides)")
        return str(stated)
    return LEAD_STRATEGY_DEFAULT if stated_block is None else stated_block
