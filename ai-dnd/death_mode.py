"""The three death modes: one Literal, and the tuple derived from it."""

from typing import Literal, get_args

DeathMode = Literal["NORMAL", "PERMADEATH", "IRONMAN"]
DEATH_MODES: tuple[str, ...] = get_args(DeathMode)
