class Leaderboard:
    """A game-scoring service. Every method takes the current `timestamp` first.

    Timestamps are ints and never decrease between calls. Level 3 asks which points were
    scored *when*, so think about what you store from level 1.
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def add_score(self, timestamp: int, player: str, points: int) -> int:
        """Add `points` (may be negative) to the player, creating them if new. Returns the new total."""
        raise NotImplementedError

    def get_score(self, timestamp: int, player: str) -> int | None:
        """The player's total, or None if the player doesn't exist."""
        raise NotImplementedError

    def remove_player(self, timestamp: int, player: str) -> bool:
        """Remove the player and all their points. False if they don't exist."""
        raise NotImplementedError

    # ---- level 2 ----

    def top(self, timestamp: int, n: int) -> list[str]:
        """The top `n` players as "player(score)", score descending then name ascending."""
        raise NotImplementedError

    def rank(self, timestamp: int, player: str) -> int | None:
        """1 + the number of players with a strictly higher score (ties share a rank). None if unknown."""
        raise NotImplementedError

    # ---- level 3 ----

    def add_season(self, timestamp: int, name: str, start: int, end: int) -> bool:
        """Define season `name` covering scores timestamped in [start, end).

        False if the name exists, start >= end, or it overlaps another season.
        """
        raise NotImplementedError

    def season_top(self, timestamp: int, name: str, n: int) -> list[str] | None:
        """Like top, but only points scored inside the season, only players who scored in it.

        None if the season doesn't exist.
        """
        raise NotImplementedError

    # ---- level 4 ----

    def undo(self, timestamp: int) -> bool:
        """Revert the most recent not-yet-undone successful add_score or remove_player. False if none."""
        raise NotImplementedError

    def audit(self, timestamp: int, player: str) -> list[str]:
        """Every action ever applied to the player, oldest first, including undos:

        "<t> add <points>", "<t> remove", "<t> undo add <points>", "<t> undo remove".
        """
        raise NotImplementedError
