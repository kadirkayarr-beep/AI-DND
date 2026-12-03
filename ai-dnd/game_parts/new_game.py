import game  # noqa: F401 - the surface check reads globals["game"] of every part function
import new_game_flow


def initialize_game(creation_choice=None, input_fn=input, print_fn=print):
    """Create or reset the player state without running the game loop.

    Importing this module is intentionally side-effect free.  The terminal
    entry point calls this function interactively, while tests and other
    callers can pass a choice and receive a ready-to-use rules engine.
    """
    return new_game_flow.initialize(creation_choice, input_fn, print_fn)
