from exercise import InMemoryDB


class TestLevel1:
    def test_set_then_get(self):
        db = InMemoryDB()
        db.set(1, "user1", "name", "Ada")
        assert db.get(2, "user1", "name") == "Ada"

    def test_overwrite_field(self):
        db = InMemoryDB()
        db.set(1, "user1", "name", "Ada")
        db.set(2, "user1", "name", "Grace")
        assert db.get(3, "user1", "name") == "Grace"

    def test_missing_key_or_field_is_none(self):
        db = InMemoryDB()
        db.set(1, "user1", "name", "Ada")
        assert db.get(2, "nobody", "name") is None
        assert db.get(3, "user1", "email") is None

    def test_records_and_fields_are_independent(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.set(2, "a", "y", "2")
        db.set(3, "b", "x", "3")
        assert [db.get(4, "a", "x"), db.get(5, "a", "y"), db.get(6, "b", "x")] == ["1", "2", "3"]

    def test_delete_returns_whether_something_was_removed(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        assert db.delete(2, "a", "x") is True
        assert db.get(3, "a", "x") is None
        assert db.delete(4, "a", "x") is False
        assert db.delete(5, "missing", "x") is False

    def test_delete_leaves_other_fields(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.set(2, "a", "y", "2")
        db.delete(3, "a", "x")
        assert db.get(4, "a", "y") == "2"


class TestLevel2:
    def test_scan_sorted_by_field(self):
        db = InMemoryDB()
        db.set(1, "a", "zeta", "3")
        db.set(2, "a", "alpha", "1")
        db.set(3, "a", "mid", "2")
        assert db.scan(4, "a") == ["alpha(1)", "mid(2)", "zeta(3)"]

    def test_scan_unknown_key_is_empty(self):
        assert InMemoryDB().scan(1, "nope") == []

    def test_scan_after_deleting_every_field_is_empty(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.delete(2, "a", "x")
        assert db.scan(3, "a") == []

    def test_scan_by_prefix(self):
        db = InMemoryDB()
        for i, f in enumerate(["city", "country", "cc", "zip", "c"]):
            db.set(i, "addr", f, f.upper())
        assert db.scan_by_prefix(9, "addr", "co") == ["country(COUNTRY)"]
        assert db.scan_by_prefix(9, "addr", "c") == ["c(C)", "cc(CC)", "city(CITY)", "country(COUNTRY)"]

    def test_prefix_without_matches_and_empty_prefix(self):
        db = InMemoryDB()
        db.set(1, "a", "b", "1")
        db.set(2, "a", "a", "2")
        assert db.scan_by_prefix(3, "a", "q") == []
        assert db.scan_by_prefix(3, "a", "") == ["a(2)", "b(1)"]

    def test_scan_reflects_overwrites(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "old")
        db.set(2, "a", "x", "new")
        assert db.scan(3, "a") == ["x(new)"]


class TestLevel3:
    def test_ttl_field_lives_until_just_before_expiry(self):
        db = InMemoryDB()
        db.set_with_ttl(10, "a", "x", "1", 5)  # alive during [10, 15)
        assert db.get(10, "a", "x") == "1"
        assert db.get(14, "a", "x") == "1"

    def test_ttl_expires_exactly_at_timestamp_plus_ttl(self):
        db = InMemoryDB()
        db.set_with_ttl(10, "a", "x", "1", 5)
        assert db.get(15, "a", "x") is None
        assert db.get(100, "a", "x") is None

    def test_expired_fields_are_invisible_to_scan(self):
        db = InMemoryDB()
        db.set(1, "a", "keep", "k")
        db.set_with_ttl(1, "a", "temp", "t", 3)
        db.set_with_ttl(1, "a", "tmp2", "t2", 10)
        assert db.scan(3, "a") == ["keep(k)", "temp(t)", "tmp2(t2)"]
        assert db.scan(4, "a") == ["keep(k)", "tmp2(t2)"]
        assert db.scan_by_prefix(4, "a", "t") == ["tmp2(t2)"]

    def test_delete_of_expired_field_returns_false(self):
        db = InMemoryDB()
        db.set_with_ttl(1, "a", "x", "1", 2)
        assert db.delete(3, "a", "x") is False

    def test_plain_set_removes_ttl(self):
        db = InMemoryDB()
        db.set_with_ttl(1, "a", "x", "1", 2)
        db.set(2, "a", "x", "2")
        assert db.get(1000, "a", "x") == "2"

    def test_set_with_ttl_replaces_permanent_value(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.set_with_ttl(5, "a", "x", "2", 10)
        assert db.get(14, "a", "x") == "2"
        assert db.get(15, "a", "x") is None

    def test_reset_ttl_extends_life(self):
        db = InMemoryDB()
        db.set_with_ttl(1, "a", "x", "1", 5)
        db.set_with_ttl(4, "a", "x", "1", 5)
        assert db.get(8, "a", "x") == "1"
        assert db.get(9, "a", "x") is None

    def test_field_can_be_set_again_after_expiry(self):
        db = InMemoryDB()
        db.set_with_ttl(1, "a", "x", "1", 1)
        db.set(5, "a", "x", "2")
        assert db.scan(6, "a") == ["x(2)"]


class TestLevel4:
    def test_backup_returns_number_of_non_empty_records(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.set(2, "b", "x", "1")
        db.set_with_ttl(3, "c", "x", "1", 2)
        assert db.backup(4) == 3
        assert db.backup(5) == 2  # c expired at 5
        assert InMemoryDB().backup(1) == 0

    def test_restore_brings_back_state_at_backup(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.backup(2)
        db.set(3, "a", "x", "changed")
        db.set(4, "b", "y", "new")
        db.delete(5, "a", "x")
        assert db.restore(6, 2) is True
        assert db.get(7, "a", "x") == "1"
        assert db.get(7, "b", "y") is None

    def test_restore_picks_latest_backup_at_or_before(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "v1")
        db.backup(10)
        db.set(11, "a", "x", "v2")
        db.backup(20)
        db.set(21, "a", "x", "v3")
        db.restore(30, 19)
        assert db.get(31, "a", "x") == "v1"
        db.restore(32, 20)
        assert db.get(33, "a", "x") == "v2"

    def test_restore_without_matching_backup_is_a_noop(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.backup(10)
        db.set(11, "a", "x", "2")
        assert db.restore(12, 9) is False
        assert db.get(13, "a", "x") == "2"

    def test_restore_re_anchors_remaining_ttl(self):
        db = InMemoryDB()
        db.set_with_ttl(10, "a", "x", "1", 10)  # expires at 20, so 5 left at t=15
        db.backup(15)
        db.restore(100, 15)                     # now expires at 105
        assert db.get(104, "a", "x") == "1"
        assert db.get(105, "a", "x") is None

    def test_backup_is_a_snapshot_not_a_live_view(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.backup(2)
        db.set(3, "a", "y", "2")
        db.restore(4, 2)
        assert db.scan(5, "a") == ["x(1)"]
        db.set(6, "a", "z", "3")  # writing after a restore must not change the stored backup
        db.restore(7, 2)
        assert db.scan(8, "a") == ["x(1)"]

    def test_restore_keeps_permanent_fields_permanent(self):
        db = InMemoryDB()
        db.set(1, "a", "x", "1")
        db.backup(2)
        db.restore(3, 2)
        assert db.get(10_000, "a", "x") == "1"
