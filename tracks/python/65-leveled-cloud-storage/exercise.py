class CloudStorage:
    """A cloud file store. File names are full paths like "/docs/a.txt"; sizes are ints >= 0.

    No timestamps: nothing in this spec depends on time.
    """

    def __init__(self) -> None:
        raise NotImplementedError

    # ---- level 1 ----

    def add_file(self, name: str, size: int) -> bool:
        """Add a file (owned by "admin" from level 3 on). False if the name already exists."""
        raise NotImplementedError

    def get_file_size(self, name: str) -> int | None:
        """The file's size, or None if it doesn't exist."""
        raise NotImplementedError

    def delete_file(self, name: str) -> int | None:
        """Delete the file and return its size, or None if it doesn't exist."""
        raise NotImplementedError

    # ---- level 2 ----

    def find_files(self, prefix: str, suffix: str) -> list[str]:
        """Files whose name starts with `prefix` AND ends with `suffix`, as "name(size)".

        Sorted by size descending, then name ascending.
        """
        raise NotImplementedError

    # ---- level 3 ----

    def add_user(self, user_id: str, capacity: int) -> bool:
        """Add a user with a storage capacity in bytes. False if the id exists ("admin" always does)."""
        raise NotImplementedError

    def add_file_by(self, user_id: str, name: str, size: int) -> int | None:
        """Add a file owned by `user_id`. Returns the user's remaining capacity.

        None if the user doesn't exist, the name is taken, or it would exceed the capacity.
        """
        raise NotImplementedError

    # ---- level 4 ----

    def backup_user(self, user_id: str) -> int | None:
        """Snapshot the user's files (replacing any earlier backup). Returns how many; None for an unknown user."""
        raise NotImplementedError

    def restore_user(self, user_id: str) -> int | None:
        """Delete the user's current files, then re-add the files from their last backup.

        Backed-up names now owned by someone else are skipped. No backup = restore to empty.
        Returns the number of files restored; None for an unknown user.
        """
        raise NotImplementedError
