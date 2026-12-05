from exercise import Leaderboard


def board(*scores: tuple[int, str, int]) -> Leaderboard:
    lb = Leaderboard()
    for t, player, points in scores:
        lb.add_score(t, player, points)
    return lb


class TestLevel1:
    def test_add_score_returns_running_total(self):
        lb = Leaderboard()
        assert lb.add_score(1, "ann", 10) == 10
        assert lb.add_score(2, "ann", 5) == 15

    def test_negative_points(self):
        lb = Leaderboard()
        lb.add_score(1, "ann", 10)
        assert lb.add_score(2, "ann", -15) == -5

    def test_get_score(self):
        lb = board((1, "ann", 10), (2, "bob", 3))
        assert lb.get_score(3, "ann") == 10
        assert lb.get_score(3, "bob") == 3
        assert lb.get_score(3, "zoe") is None

    def test_zero_total_still_exists(self):
        lb = board((1, "ann", 0))
        assert lb.get_score(2, "ann") == 0

    def test_remove_player(self):
        lb = board((1, "ann", 10))
        assert lb.remove_player(2, "ann") is True
        assert lb.get_score(3, "ann") is None
        assert lb.remove_player(4, "ann") is False
        assert lb.remove_player(4, "zoe") is False

    def test_removed_player_starts_fresh(self):
        lb = board((1, "ann", 10))
        lb.remove_player(2, "ann")
        assert lb.add_score(3, "ann", 4) == 4


class TestLevel2:
    def test_top_sorted_by_score_then_name(self):
        lb = board((1, "cat", 5), (2, "ann", 9), (3, "bob", 5), (4, "dan", 1))
        assert lb.top(5, 3) == ["ann(9)", "bob(5)", "cat(5)"]

    def test_top_n_larger_than_players(self):
        lb = board((1, "ann", 1), (2, "bob", 2))
        assert lb.top(3, 10) == ["bob(2)", "ann(1)"]
        assert Leaderboard().top(1, 3) == []

    def test_top_reflects_removals(self):
        lb = board((1, "ann", 9), (2, "bob", 5))
        lb.remove_player(3, "ann")
        assert lb.top(4, 2) == ["bob(5)"]

    def test_rank_competition_style(self):
        lb = board((1, "ann", 9), (2, "bob", 5), (3, "cat", 5), (4, "dan", 1))
        assert [lb.rank(5, p) for p in ["ann", "bob", "cat", "dan"]] == [1, 2, 2, 4]

    def test_rank_all_tied(self):
        lb = board((1, "ann", 3), (2, "bob", 3))
        assert lb.rank(3, "ann") == 1 and lb.rank(3, "bob") == 1

    def test_rank_unknown(self):
        assert board((1, "ann", 3)).rank(2, "zoe") is None

    def test_rank_updates_with_scores(self):
        lb = board((1, "ann", 9), (2, "bob", 5))
        lb.add_score(3, "bob", 5)
        assert lb.rank(4, "bob") == 1 and lb.rank(4, "ann") == 2


class TestLevel3:
    def test_season_counts_only_points_in_window(self):
        lb = board((5, "ann", 10), (10, "ann", 1), (15, "bob", 4), (19, "ann", 2), (20, "bob", 100))
        assert lb.add_season(21, "s1", 10, 20) is True  # [10, 20): 20 is outside
        assert lb.season_top(22, "s1", 5) == ["bob(4)", "ann(3)"]

    def test_season_only_lists_players_who_scored_in_it(self):
        lb = board((1, "ann", 10), (12, "bob", 1))
        lb.add_season(13, "s1", 10, 20)
        assert lb.season_top(14, "s1", 5) == ["bob(1)"]

    def test_season_can_be_declared_before_scores(self):
        lb = Leaderboard()
        lb.add_season(0, "s1", 100, 200)
        lb.add_score(150, "ann", 7)
        lb.add_score(150, "bob", 7)
        lb.add_score(250, "ann", 7)
        assert lb.season_top(300, "s1", 1) == ["ann(7)"]
        assert lb.get_score(300, "ann") == 14

    def test_unknown_season(self):
        assert Leaderboard().season_top(1, "nope", 3) is None

    def test_invalid_or_duplicate_seasons(self):
        lb = Leaderboard()
        assert lb.add_season(1, "s1", 10, 20) is True
        assert lb.add_season(1, "s1", 30, 40) is False  # name taken
        assert lb.add_season(1, "bad", 50, 50) is False  # empty window
        assert lb.add_season(1, "s2", 19, 30) is False  # overlaps s1

    def test_adjacent_seasons_do_not_overlap(self):
        lb = Leaderboard()
        assert lb.add_season(1, "s1", 10, 20) is True
        assert lb.add_season(1, "s2", 20, 30) is True
        assert lb.add_season(1, "s0", 0, 10) is True
        lb.add_score(20, "ann", 5)
        assert lb.season_top(31, "s1", 3) == []
        assert lb.season_top(31, "s2", 3) == ["ann(5)"]

    def test_removed_players_leave_season_boards(self):
        lb = board((10, "ann", 5), (11, "bob", 3))
        lb.add_season(12, "s1", 0, 100)
        lb.remove_player(13, "ann")
        assert lb.season_top(14, "s1", 3) == ["bob(3)"]


class TestLevel4:
    def test_undo_add(self):
        lb = board((1, "ann", 10), (2, "ann", 5))
        assert lb.undo(3) is True
        assert lb.get_score(4, "ann") == 10

    def test_undo_first_add_removes_player(self):
        lb = board((1, "ann", 10))
        lb.undo(2)
        assert lb.get_score(3, "ann") is None
        assert lb.top(3, 5) == []

    def test_undo_remove_restores_score_and_history(self):
        lb = board((5, "ann", 10), (6, "ann", 2))
        lb.add_season(7, "s1", 0, 6)
        lb.remove_player(8, "ann")
        assert lb.undo(9) is True
        assert lb.get_score(10, "ann") == 12
        assert lb.season_top(10, "s1", 1) == ["ann(10)"]

    def test_undo_is_lifo_across_players(self):
        lb = board((1, "ann", 10), (2, "bob", 20), (3, "ann", 30))
        lb.remove_player(4, "bob")
        lb.undo(5)  # bob back
        lb.undo(6)  # ann's 30 gone
        assert lb.top(7, 5) == ["bob(20)", "ann(10)"]

    def test_undo_with_nothing_left(self):
        lb = board((1, "ann", 10))
        assert lb.undo(2) is True
        assert lb.undo(3) is False
        assert Leaderboard().undo(1) is False

    def test_failed_remove_is_not_undoable(self):
        lb = board((1, "ann", 10))
        lb.remove_player(2, "zoe")
        lb.undo(3)  # undoes ann's add, not the failed remove
        assert lb.get_score(4, "ann") is None

    def test_audit_log_is_append_only(self):
        lb = board((1, "ann", 10), (2, "ann", -3))
        lb.remove_player(3, "ann")
        lb.undo(4)
        lb.undo(5)
        lb.add_score(6, "bob", 1)
        assert lb.audit(7, "ann") == ["1 add 10", "2 add -3", "3 remove", "4 undo remove", "5 undo add -3"]
        assert lb.audit(7, "bob") == ["6 add 1"]
        assert lb.audit(7, "zoe") == []

    def test_audit_survives_removal(self):
        lb = board((1, "ann", 10))
        lb.remove_player(2, "ann")
        assert lb.audit(3, "ann") == ["1 add 10", "2 remove"]
