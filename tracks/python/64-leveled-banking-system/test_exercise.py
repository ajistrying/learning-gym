from exercise import Bank


def bank_with(*accounts: tuple[str, int]) -> Bank:
    """Accounts created and funded at t=1."""
    bank = Bank()
    for account_id, amount in accounts:
        bank.create_account(1, account_id)
        if amount:
            bank.deposit(1, account_id, amount)
    return bank


class TestLevel1:
    def test_create_account_once(self):
        bank = Bank()
        assert bank.create_account(1, "a") is True
        assert bank.create_account(2, "a") is False

    def test_deposit_returns_new_balance(self):
        bank = bank_with(("a", 0))
        assert bank.deposit(2, "a", 100) == 100
        assert bank.deposit(3, "a", 50) == 150

    def test_deposit_to_unknown_account(self):
        assert Bank().deposit(1, "ghost", 10) is None

    def test_transfer_moves_money(self):
        bank = bank_with(("a", 100), ("b", 0))
        assert bank.transfer(2, "a", "b", 30) == 70
        assert bank.deposit(3, "b", 0) == 30

    def test_transfer_of_entire_balance_is_allowed(self):
        bank = bank_with(("a", 100), ("b", 0))
        assert bank.transfer(2, "a", "b", 100) == 0

    def test_transfer_insufficient_funds(self):
        bank = bank_with(("a", 100), ("b", 0))
        assert bank.transfer(2, "a", "b", 101) is None
        assert bank.deposit(3, "a", 0) == 100

    def test_transfer_invalid_accounts(self):
        bank = bank_with(("a", 100))
        assert bank.transfer(2, "a", "ghost", 10) is None
        assert bank.transfer(3, "ghost", "a", 10) is None
        assert bank.transfer(4, "a", "a", 10) is None
        assert bank.deposit(5, "a", 0) == 100


class TestLevel2:
    def test_ranks_by_outgoing_desc(self):
        bank = bank_with(("a", 100), ("b", 100), ("c", 100))
        bank.transfer(2, "a", "b", 10)
        bank.transfer(3, "c", "a", 40)
        bank.transfer(4, "b", "a", 20)
        assert bank.top_spenders(5, 3) == ["c(40)", "b(20)", "a(10)"]

    def test_ties_broken_by_account_id(self):
        bank = bank_with(("zed", 100), ("amy", 100), ("bob", 100))
        bank.transfer(2, "zed", "amy", 10)
        bank.transfer(3, "amy", "zed", 10)
        assert bank.top_spenders(4, 3) == ["amy(10)", "zed(10)", "bob(0)"]

    def test_n_larger_than_accounts(self):
        bank = bank_with(("a", 0), ("b", 0))
        assert bank.top_spenders(2, 10) == ["a(0)", "b(0)"]

    def test_deposits_and_incoming_do_not_count(self):
        bank = bank_with(("a", 500), ("b", 0))
        bank.transfer(2, "a", "b", 5)
        assert bank.top_spenders(3, 1) == ["a(5)"]

    def test_failed_transfers_do_not_count(self):
        bank = bank_with(("a", 10), ("b", 0))
        bank.transfer(2, "a", "b", 50)
        assert bank.top_spenders(3, 2) == ["a(0)", "b(0)"]

    def test_empty_bank(self):
        assert Bank().top_spenders(1, 3) == []


class TestLevel3:
    def test_payment_ids_are_sequential(self):
        bank = bank_with(("a", 100), ("b", 100))
        assert bank.schedule_payment(2, "a", 10, 5) == "payment1"
        assert bank.schedule_payment(3, "b", 10, 5) == "payment2"
        assert bank.schedule_payment(4, "ghost", 10, 5) is None

    def test_payment_runs_at_exactly_due_time(self):
        bank = bank_with(("a", 100))
        bank.schedule_payment(2, "a", 30, 10)  # due at 12
        assert bank.deposit(11, "a", 0) == 100
        assert bank.deposit(12, "a", 0) == 70

    def test_payment_counts_as_spending(self):
        bank = bank_with(("a", 100), ("b", 100))
        bank.schedule_payment(2, "a", 60, 1)
        assert bank.top_spenders(3, 2) == ["a(60)", "b(0)"]

    def test_payment_skipped_on_insufficient_funds(self):
        bank = bank_with(("a", 50))
        bank.schedule_payment(2, "a", 80, 3)
        assert bank.deposit(5, "a", 0) == 50
        assert bank.deposit(6, "a", 100) == 150  # it does not retry later
        assert bank.cancel_payment(7, "a", "payment1") is False

    def test_due_payments_run_before_the_call_at_same_time(self):
        bank = bank_with(("a", 100), ("b", 0))
        bank.schedule_payment(2, "a", 70, 3)          # due at 5
        assert bank.transfer(5, "a", "b", 50) is None  # only 30 left once the payment ran

    def test_payments_run_by_due_time_then_creation_order(self):
        bank = bank_with(("a", 100))
        bank.schedule_payment(2, "a", 80, 10)  # payment1, due 12
        bank.schedule_payment(3, "a", 50, 9)   # payment2, due 12 (created later)
        bank.schedule_payment(4, "a", 40, 4)   # payment3, due 8
        # payment3 (due 8): 100 -> 60; payment1 (due 12, older): 80 > 60 skipped; payment2: 60 -> 10
        assert bank.deposit(20, "a", 0) == 10

    def test_cancel_payment(self):
        bank = bank_with(("a", 100))
        pid = bank.schedule_payment(2, "a", 30, 5)
        assert bank.cancel_payment(3, "a", pid) is True
        assert bank.cancel_payment(4, "a", pid) is False
        assert bank.deposit(10, "a", 0) == 100

    def test_cancel_rules(self):
        bank = bank_with(("a", 100), ("b", 100))
        pid = bank.schedule_payment(2, "a", 30, 5)  # due at 7
        assert bank.cancel_payment(3, "b", pid) is False          # wrong owner
        assert bank.cancel_payment(3, "a", "payment99") is False  # unknown
        assert bank.cancel_payment(7, "a", pid) is False          # already ran at 7
        assert bank.deposit(8, "a", 0) == 70


class TestLevel4:
    def test_merge_combines_balance_and_spending(self):
        bank = bank_with(("a", 100), ("b", 50), ("c", 0))
        bank.transfer(2, "b", "c", 20)
        assert bank.merge_accounts(3, "a", "b") is True
        assert bank.deposit(4, "a", 0) == 130
        assert bank.top_spenders(5, 2) == ["a(20)", "c(0)"]

    def test_merged_account_is_gone(self):
        bank = bank_with(("a", 100), ("b", 50))
        bank.merge_accounts(2, "a", "b")
        assert bank.deposit(3, "b", 10) is None
        assert bank.create_account(4, "b") is True

    def test_merge_invalid(self):
        bank = bank_with(("a", 100))
        assert bank.merge_accounts(2, "a", "a") is False
        assert bank.merge_accounts(3, "a", "ghost") is False
        assert bank.merge_accounts(4, "ghost", "a") is False

    def test_pending_payments_move_to_merged_account(self):
        bank = bank_with(("a", 100), ("b", 50))
        p1 = bank.schedule_payment(2, "b", 30, 10)  # due 12
        p2 = bank.schedule_payment(2, "b", 5, 10)
        bank.merge_accounts(3, "a", "b")
        assert bank.cancel_payment(4, "b", p2) is False
        assert bank.cancel_payment(4, "a", p2) is True
        assert bank.deposit(12, "a", 0) == 120
        assert p1 == "payment1"

    def test_balance_at_past_timestamp(self):
        bank = Bank()
        bank.create_account(5, "a")
        bank.deposit(10, "a", 100)
        bank.deposit(20, "a", 50)
        assert bank.get_balance(30, "a", 4) is None   # did not exist yet
        assert bank.get_balance(30, "a", 5) == 0
        assert bank.get_balance(30, "a", 9) == 0
        assert bank.get_balance(30, "a", 10) == 100
        assert bank.get_balance(30, "a", 19) == 100
        assert bank.get_balance(30, "a", 30) == 150
        assert bank.get_balance(30, "ghost", 30) is None

    def test_balance_history_across_merge(self):
        bank = bank_with(("a", 100), ("b", 50))
        bank.merge_accounts(10, "a", "b")
        assert bank.get_balance(20, "a", 9) == 100
        assert bank.get_balance(20, "a", 10) == 150
        assert bank.get_balance(20, "b", 9) == 50
        assert bank.get_balance(20, "b", 10) is None

    def test_balance_history_includes_payments_at_due_time(self):
        bank = bank_with(("a", 100))
        bank.schedule_payment(2, "a", 40, 8)  # due at 10
        assert bank.get_balance(50, "a", 9) == 100
        assert bank.get_balance(50, "a", 10) == 60

    def test_multiple_changes_at_one_timestamp_use_the_last(self):
        bank = bank_with(("a", 100), ("b", 0))
        bank.transfer(5, "a", "b", 10)
        bank.transfer(5, "a", "b", 10)
        assert bank.get_balance(6, "a", 5) == 80
        assert bank.get_balance(6, "b", 5) == 20
