"""D-611: a question about the player's own coin ("4 bakırım var mı?", "kaç bakırım var") is answered from the purse."""
from __future__ import annotations

import re

import narration_claims

_ASKS = re.compile(
    r"^(?:(?:\d+\s+)?(?:bakir|gumus|altin)(?:im|um)|param)\s+var\s*mi\W*$"
    r"|^(?:kac\s+(?:bakir|gumus|altin)(?:im|um)|ne\s+kadar\s+param|kac\s+param(?:im)?)\s+var\W*$"
    r"|^param\s+ne\s+kadar\W*$|^kac\s+(?:bakir|gumus|altin)(?:im|um)\s+kaldi\W*$")


def asks(text: str) -> bool:
    """Return whether the line asks about the player's own purse."""
    return bool(_ASKS.search(narration_claims.fold(text)))


def told(listing: str, wallet: int | None, text: str) -> str:
    """Return the list with the purse added; a purse question gets the purse alone (an empty one told only to it)."""
    asked = asks(text)
    if wallet:
        purse = f"Kesende {wallet // 100} altın {wallet % 100} bakır var."
    else:
        purse = "Kesende hiç para yok." if asked else ""
    return purse if asked else f"{listing} {purse}".rstrip()
