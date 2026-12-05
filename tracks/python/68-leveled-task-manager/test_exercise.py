from exercise import TaskManager


def manager_with(*tasks: tuple[str, int]) -> TaskManager:
    tm = TaskManager()
    for name, priority in tasks:
        tm.add_task(1, name, priority)
    return tm


class TestLevel1:
    def test_ids_are_sequential(self):
        tm = TaskManager()
        assert tm.add_task(1, "write spec", 2) == "task1"
        assert tm.add_task(2, "review", 1) == "task2"

    def test_get_task(self):
        tm = manager_with(("write spec", 2))
        assert tm.get_task(2, "task1") == "write spec(2)"
        assert tm.get_task(2, "task9") is None

    def test_update_task(self):
        tm = manager_with(("write spec", 2))
        assert tm.update_task(2, "task1", "write RFC", 5) is True
        assert tm.get_task(3, "task1") == "write RFC(5)"
        assert tm.update_task(4, "task9", "x", 1) is False

    def test_delete_task(self):
        tm = manager_with(("a", 1))
        assert tm.delete_task(2, "task1") is True
        assert tm.get_task(3, "task1") is None
        assert tm.delete_task(4, "task1") is False

    def test_ids_are_not_reused_after_delete(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.delete_task(2, "task2")
        assert tm.add_task(3, "c", 1) == "task3"

    def test_duplicate_names_are_separate_tasks(self):
        tm = manager_with(("same", 1), ("same", 2))
        assert [tm.get_task(2, "task1"), tm.get_task(2, "task2")] == ["same(1)", "same(2)"]


class TestLevel2:
    def test_search_by_substring_sorted_by_priority(self):
        tm = manager_with(("fix login bug", 2), ("write docs", 5), ("fix crash bug", 9))
        assert tm.search(2, "bug", 10) == ["task3", "task1"]

    def test_search_is_case_sensitive_and_can_miss(self):
        tm = manager_with(("Fix bug", 2))
        assert tm.search(2, "fix", 10) == []

    def test_ties_by_creation_order_numerically(self):
        tm = TaskManager()
        for i in range(1, 12):
            tm.add_task(i, f"t{i}", 1)
        # task10 and task11 come after task2: creation order, not string order
        assert tm.search(20, "t", 11) == [f"task{i}" for i in range(1, 12)]

    def test_search_max_results(self):
        tm = manager_with(("a", 1), ("a", 3), ("a", 2))
        assert tm.search(2, "a", 2) == ["task2", "task3"]
        assert tm.search(2, "a", 0) == []

    def test_empty_filter_matches_all(self):
        tm = manager_with(("a", 1), ("b", 3))
        assert tm.search(2, "", 5) == ["task2", "task1"]

    def test_filter_by_priority_inclusive(self):
        tm = manager_with(("a", 1), ("b", 3), ("c", 5), ("d", 3), ("e", 7))
        assert tm.filter_by_priority(2, 3, 5) == ["task3", "task2", "task4"]
        assert tm.filter_by_priority(2, 8, 9) == []

    def test_search_reflects_updates_and_deletes(self):
        tm = manager_with(("a", 1), ("ab", 2))
        tm.update_task(2, "task1", "zzz", 9)
        tm.delete_task(3, "task2")
        assert tm.search(4, "a", 5) == []
        assert tm.filter_by_priority(4, 0, 100) == ["task1"]


class TestLevel3:
    def test_add_user_once(self):
        tm = TaskManager()
        assert tm.add_user(1, "ann", 2) is True
        assert tm.add_user(2, "ann", 5) is False

    def test_assign_and_list_user_tasks(self):
        tm = manager_with(("a", 1), ("b", 5))
        tm.add_user(2, "ann", 3)
        assert tm.assign_task(3, "task1", "ann") is True
        assert tm.assign_task(4, "task2", "ann") is True
        assert tm.get_user_tasks(5, "ann") == ["task2", "task1"]
        assert tm.get_user_tasks(5, "ghost") == []

    def test_quota_limits_active_assignments(self):
        tm = manager_with(("a", 1), ("b", 1), ("c", 1))
        tm.add_user(2, "ann", 2)
        tm.assign_task(3, "task1", "ann")
        tm.assign_task(3, "task2", "ann")
        assert tm.assign_task(4, "task3", "ann") is False

    def test_completing_frees_quota(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.add_user(2, "ann", 1)
        tm.assign_task(3, "task1", "ann")
        assert tm.complete_task(4, "task1", "ann") is True
        assert tm.assign_task(5, "task2", "ann") is True
        assert tm.get_user_tasks(6, "ann") == ["task2"]

    def test_deleting_frees_quota(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.add_user(2, "ann", 1)
        tm.assign_task(3, "task1", "ann")
        tm.delete_task(4, "task1")
        assert tm.assign_task(5, "task2", "ann") is True

    def test_assign_rules(self):
        tm = manager_with(("a", 1))
        tm.add_user(2, "ann", 5)
        tm.add_user(2, "bob", 5)
        assert tm.assign_task(3, "task9", "ann") is False
        assert tm.assign_task(3, "task1", "ghost") is False
        assert tm.assign_task(3, "task1", "ann") is True
        assert tm.assign_task(4, "task1", "bob") is False  # already assigned
        assert tm.assign_task(4, "task1", "ann") is False

    def test_complete_rules(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.add_user(2, "ann", 5)
        tm.add_user(2, "bob", 5)
        tm.assign_task(3, "task1", "ann")
        assert tm.complete_task(4, "task1", "bob") is False  # not theirs
        assert tm.complete_task(4, "task2", "ann") is False  # unassigned
        assert tm.complete_task(4, "task1", "ann") is True
        assert tm.complete_task(5, "task1", "ann") is False  # already done
        assert tm.assign_task(5, "task1", "bob") is False

    def test_completed_tasks_leave_search_but_stay_readable(self):
        tm = manager_with(("a", 1), ("ab", 2))
        tm.add_user(2, "ann", 5)
        tm.assign_task(3, "task2", "ann")
        tm.complete_task(4, "task2", "ann")
        assert tm.search(5, "a", 5) == ["task1"]
        assert tm.filter_by_priority(5, 0, 9) == ["task1"]
        assert tm.get_task(5, "task2") == "ab(2)"


class TestLevel4:
    def test_dependency_blocks_completion(self):
        tm = manager_with(("deploy", 1), ("build", 1))
        tm.add_user(2, "ann", 5)
        tm.assign_task(3, "task1", "ann")
        tm.assign_task(3, "task2", "ann")
        assert tm.add_dependency(4, "task1", "task2") is True
        assert tm.complete_task(5, "task1", "ann") is False
        assert tm.complete_task(6, "task2", "ann") is True
        assert tm.complete_task(7, "task1", "ann") is True

    def test_invalid_dependencies(self):
        tm = manager_with(("a", 1), ("b", 1))
        assert tm.add_dependency(2, "task1", "task1") is False
        assert tm.add_dependency(2, "task1", "task9") is False
        assert tm.add_dependency(2, "task9", "task1") is False
        assert tm.add_dependency(2, "task1", "task2") is True
        assert tm.add_dependency(3, "task1", "task2") is False  # duplicate

    def test_direct_cycle_rejected(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.add_dependency(2, "task1", "task2")
        assert tm.add_dependency(3, "task2", "task1") is False

    def test_transitive_cycle_rejected_diamond_allowed(self):
        tm = manager_with(("a", 1), ("b", 1), ("c", 1), ("d", 1))
        assert tm.add_dependency(2, "task1", "task2") is True
        assert tm.add_dependency(2, "task2", "task3") is True
        assert tm.add_dependency(2, "task3", "task1") is False  # 1 -> 2 -> 3 -> 1
        assert tm.add_dependency(2, "task1", "task4") is True
        assert tm.add_dependency(2, "task4", "task3") is True   # diamond, no cycle

    def test_completion_order_respects_dependencies(self):
        tm = manager_with(("deploy", 9), ("test", 5), ("build", 1))
        tm.add_dependency(2, "task1", "task2")
        tm.add_dependency(2, "task2", "task3")
        assert tm.completion_order(3) == ["task3", "task2", "task1"]

    def test_completion_order_breaks_ties_by_priority_then_creation(self):
        tm = manager_with(("a", 1), ("b", 5), ("c", 5), ("d", 9))
        tm.add_dependency(2, "task4", "task1")  # high-priority d waits for low-priority a
        # ready: b(5), c(5), a(1); d unlocks after a
        assert tm.completion_order(3) == ["task2", "task3", "task1", "task4"]

    def test_completion_order_skips_completed_tasks(self):
        tm = manager_with(("a", 1), ("b", 2))
        tm.add_user(2, "ann", 5)
        tm.add_dependency(2, "task2", "task1")
        tm.assign_task(3, "task1", "ann")
        tm.complete_task(4, "task1", "ann")
        assert tm.completion_order(5) == ["task2"]
        assert TaskManager().completion_order(1) == []

    def test_deleting_a_prerequisite_unblocks(self):
        tm = manager_with(("a", 1), ("b", 2))
        tm.add_user(2, "ann", 5)
        tm.add_dependency(2, "task2", "task1")
        tm.assign_task(3, "task2", "ann")
        tm.delete_task(4, "task1")
        assert tm.complete_task(5, "task2", "ann") is True

    def test_completed_task_cannot_gain_dependencies(self):
        tm = manager_with(("a", 1), ("b", 1))
        tm.add_user(2, "ann", 5)
        tm.assign_task(3, "task1", "ann")
        tm.complete_task(4, "task1", "ann")
        assert tm.add_dependency(5, "task1", "task2") is False
        assert tm.add_dependency(5, "task2", "task1") is True  # depending on done work is fine
