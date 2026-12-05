from collections import defaultdict
from dataclasses import dataclass

_Event = tuple[int, int]  # (timestamp, points)


@dataclass(frozen=True)
class _Season:
    start: int
    end: int  # exclusive

    def overlaps(self, other: "_Season") -> bool:
        return self.start < other.end and other.start < self.end


class Leaderboard:
    def __init__(self) -> None:
        # Keeping every scoring event (not just totals) is what makes seasons and undo possible.
        self._events: dict[str, list[_Event]] = {}
        self._seasons: dict[str, _Season] = {}
        self._undo: list[tuple[str, str, list[_Event]]] = []  # (action, player, events removed)
        self._audit: defaultdict[str, list[str]] = defaultdict(list)

    # ---- level 1 ----

    def add_score(self, timestamp: int, player: str, points: int) -> int:
        self._events.setdefault(player, []).append((timestamp, points))
        self._undo.append(("add", player, []))
        self._audit[player].append(f"{timestamp} add {points}")
        return self._score(player)

    def get_score(self, timestamp: int, player: str) -> int | None:
        return self._score(player) if player in self._events else None

    def remove_player(self, timestamp: int, player: str) -> bool:
        if player not in self._events:
            return False
        self._undo.append(("remove", player, self._events.pop(player)))
        self._audit[player].append(f"{timestamp} remove")
        return True

    # ---- level 2 ----

    def top(self, timestamp: int, n: int) -> list[str]:
        return self._ranked({p: self._score(p) for p in self._events}, n)

    def rank(self, timestamp: int, player: str) -> int | None:
        if player not in self._events:
            return None
        mine = self._score(player)
        return 1 + sum(self._score(p) > mine for p in self._events)

    # ---- level 3 ----

    def add_season(self, timestamp: int, name: str, start: int, end: int) -> bool:
        season = _Season(start, end)
        if name in self._seasons or start >= end or any(season.overlaps(s) for s in self._seasons.values()):
            return False
        self._seasons[name] = season
        return True

    def season_top(self, timestamp: int, name: str, n: int) -> list[str] | None:
        season = self._seasons.get(name)
        if season is None:
            return None
        totals: dict[str, int] = {}
        for player, events in self._events.items():
            in_window = [pts for t, pts in events if season.start <= t < season.end]
            if in_window:
                totals[player] = sum(in_window)
        return self._ranked(totals, n)

    # ---- level 4 ----

    def undo(self, timestamp: int) -> bool:
        if not self._undo:
            return False
        action, player, removed = self._undo.pop()
        if action == "add":
            events = self._events[player]
            _, points = events.pop()  # LIFO: the newest action on this player is this one
            if not events:
                del self._events[player]
            self._audit[player].append(f"{timestamp} undo add {points}")
        else:
            self._events[player] = removed
            self._audit[player].append(f"{timestamp} undo remove")
        return True

    def audit(self, timestamp: int, player: str) -> list[str]:
        return list(self._audit.get(player, []))

    # ---- helpers ----

    def _score(self, player: str) -> int:
        return sum(points for _, points in self._events[player])

    @staticmethod
    def _ranked(totals: dict[str, int], n: int) -> list[str]:
        ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
        return [f"{player}({score})" for player, score in ordered[:n]]
