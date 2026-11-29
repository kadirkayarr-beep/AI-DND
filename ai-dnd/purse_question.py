"""D-611: a question about the player's own coin ("4 bakırım var mı?", "kaç bakırım var") is answered from the purse."""
from __future__ import annotations

import re

_ASKS = re.compile(
    r"^(?:\d+\s+)?(?:bakir|gumus|altin)(?:im|um)\s+var\s*mi\W*$"
    r"|^(?:kac\s+(?:bakir|gumus|altin)(?:im|um)|ne\s+kadar\s+param|kac\s+param(?:im)?)\s+var\W*$")


def asks(folded: str) -> bool:
    """`folded` is the line as ``living_world.normalize_text`` makes it."""
    return bool(_ASKS.search(folded))


def line(wallet: int | None, text: str) -> str:
    """What the list says of the purse; an empty one is told only to a purse question."""
    import living_world  # imported here: living_world reaches equipment_economy, which imports this module
    if wallet:
        return f" Kesende {wallet // 100} altın {wallet % 100} bakır var."
    return " Kesende hiç para yok." if asks(living_world.normalize_text(text)) else ""
