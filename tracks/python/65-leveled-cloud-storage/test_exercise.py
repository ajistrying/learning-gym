from exercise import CloudStorage


class TestLevel1:
    def test_add_and_get(self):
        s = CloudStorage()
        assert s.add_file("/a.txt", 10) is True
        assert s.get_file_size("/a.txt") == 10

    def test_add_existing_name_fails(self):
        s = CloudStorage()
        s.add_file("/a.txt", 10)
        assert s.add_file("/a.txt", 99) is False
        assert s.get_file_size("/a.txt") == 10

    def test_get_missing(self):
        assert CloudStorage().get_file_size("/nope") is None

    def test_delete_returns_size(self):
        s = CloudStorage()
        s.add_file("/a.txt", 10)
        assert s.delete_file("/a.txt") == 10
        assert s.get_file_size("/a.txt") is None
        assert s.delete_file("/a.txt") is None

    def test_name_can_be_reused_after_delete(self):
        s = CloudStorage()
        s.add_file("/a.txt", 10)
        s.delete_file("/a.txt")
        assert s.add_file("/a.txt", 5) is True
        assert s.get_file_size("/a.txt") == 5

    def test_zero_size_file(self):
        s = CloudStorage()
        assert s.add_file("/empty", 0) is True
        assert s.delete_file("/empty") == 0


class TestLevel2:
    def make(self) -> CloudStorage:
        s = CloudStorage()
        for name, size in [("/docs/b.txt", 50), ("/docs/a.txt", 50), ("/docs/c.md", 70),
                           ("/img/x.png", 300), ("/docs/big.txt", 900)]:
            s.add_file(name, size)
        return s

    def test_prefix_and_suffix_sorted_by_size_desc_then_name(self):
        assert self.make().find_files("/docs/", ".txt") == ["/docs/big.txt(900)", "/docs/a.txt(50)", "/docs/b.txt(50)"]

    def test_prefix_only(self):
        assert self.make().find_files("/docs/", "") == [
            "/docs/big.txt(900)", "/docs/c.md(70)", "/docs/a.txt(50)", "/docs/b.txt(50)"]

    def test_suffix_only(self):
        assert self.make().find_files("", ".png") == ["/img/x.png(300)"]

    def test_no_matches(self):
        assert self.make().find_files("/video/", "") == []
        assert CloudStorage().find_files("", "") == []

    def test_deleted_files_disappear(self):
        s = self.make()
        s.delete_file("/docs/big.txt")
        assert s.find_files("/docs/", ".txt") == ["/docs/a.txt(50)", "/docs/b.txt(50)"]

    def test_prefix_and_suffix_may_overlap(self):
        s = CloudStorage()
        s.add_file("ab", 1)
        assert s.find_files("ab", "b") == ["ab(1)"]
        assert s.find_files("ab", "ab") == ["ab(1)"]


class TestLevel3:
    def test_add_user_once(self):
        s = CloudStorage()
        assert s.add_user("u1", 100) is True
        assert s.add_user("u1", 500) is False
        assert s.add_user("admin", 10) is False  # admin always exists

    def test_add_file_by_returns_remaining_capacity(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        assert s.add_file_by("u1", "/f1", 30) == 70
        assert s.add_file_by("u1", "/f2", 70) == 0  # filling up exactly is fine
        assert s.get_file_size("/f2") == 70

    def test_over_capacity_is_refused(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/f1", 60)
        assert s.add_file_by("u1", "/f2", 41) is None
        assert s.get_file_size("/f2") is None

    def test_unknown_user_or_existing_name(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file("/taken", 1)
        assert s.add_file_by("ghost", "/f", 1) is None
        assert s.add_file_by("u1", "/taken", 1) is None

    def test_delete_frees_owner_capacity(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/f1", 80)
        s.delete_file("/f1")
        assert s.add_file_by("u1", "/f2", 100) == 0

    def test_users_have_separate_capacity(self):
        s = CloudStorage()
        s.add_user("u1", 50)
        s.add_user("u2", 50)
        s.add_file_by("u1", "/a", 50)
        assert s.add_file_by("u2", "/b", 50) == 0

    def test_level_one_files_belong_to_unlimited_admin(self):
        s = CloudStorage()
        assert s.add_file("/huge", 10**12) is True
        s.add_user("u1", 10)
        assert s.add_file_by("u1", "/small", 10) == 0
        assert s.find_files("/", "") == ["/huge(1000000000000)", "/small(10)"]


class TestLevel4:
    def test_backup_counts_user_files(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/a", 10)
        s.add_file_by("u1", "/b", 10)
        s.add_file("/admin-file", 10)
        assert s.backup_user("u1") == 2
        assert s.backup_user("ghost") is None

    def test_restore_returns_to_backup(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/a", 10)
        s.backup_user("u1")
        s.delete_file("/a")
        s.add_file_by("u1", "/b", 20)
        assert s.restore_user("u1") == 1
        assert s.get_file_size("/a") == 10
        assert s.get_file_size("/b") is None

    def test_restore_updates_capacity(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/a", 40)
        s.backup_user("u1")
        s.add_file_by("u1", "/b", 60)
        s.restore_user("u1")
        assert s.add_file_by("u1", "/c", 60) == 0

    def test_restore_without_backup_empties_user(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/a", 40)
        assert s.restore_user("u1") == 0
        assert s.get_file_size("/a") is None
        assert s.restore_user("ghost") is None

    def test_restore_skips_names_taken_by_others(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_user("u2", 100)
        s.add_file_by("u1", "/a", 10)
        s.add_file_by("u1", "/b", 10)
        s.backup_user("u1")
        s.delete_file("/a")
        s.add_file_by("u2", "/a", 99)
        assert s.restore_user("u1") == 1
        assert s.get_file_size("/a") == 99
        assert s.get_file_size("/b") == 10

    def test_restore_leaves_other_users_alone(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_user("u2", 100)
        s.backup_user("u1")
        s.add_file_by("u1", "/mine", 10)
        s.add_file_by("u2", "/theirs", 10)
        s.add_file("/admins", 10)
        assert s.restore_user("u1") == 0
        assert s.find_files("/", "") == ["/admins(10)", "/theirs(10)"]

    def test_new_backup_replaces_old(self):
        s = CloudStorage()
        s.add_user("u1", 100)
        s.add_file_by("u1", "/a", 10)
        s.backup_user("u1")
        s.add_file_by("u1", "/b", 10)
        s.backup_user("u1")
        s.delete_file("/a")
        s.delete_file("/b")
        assert s.restore_user("u1") == 2
