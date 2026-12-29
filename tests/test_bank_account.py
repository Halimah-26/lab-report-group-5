"""Unit tests for BankAccount."""

import pytest

from src.bank_account import BankAccount, InsufficientFundsError


# --- Normal cases -----------------------------------------------------------

def test_balance_returns_opening_balance(account):
    assert account.balance == 100


@pytest.mark.parametrize(
    "amount, expected",
    [(1, 101), (50, 150), (0.01, 100.01), (99.99, 199.99), (1_000_000, 1_000_100)],
)
def test_deposit_increases_balance(account, amount, expected):
    assert account.deposit(amount) == pytest.approx(expected)
    assert account.balance == pytest.approx(expected)


@pytest.mark.parametrize(
    "amount, expected",
    [(1, 99), (50, 50), (0.01, 99.99), (99.99, 0.01), (100, 0)],
)
def test_withdraw_decreases_balance(account, amount, expected):
    assert account.withdraw(amount) == pytest.approx(expected)
    assert account.balance == pytest.approx(expected)


def test_multiple_transactions_update_balance(account):
    account.deposit(50)
    account.withdraw(30)
    account.deposit(5)
    assert account.balance == 125


def test_balance_is_read_only(account):
    with pytest.raises(AttributeError):
        account.balance = 500
    assert account.balance == 100


# --- Boundary cases ---------------------------------------------------------

def test_default_opening_balance_is_zero(empty_account):
    assert empty_account.balance == 0


def test_deposit_into_empty_account(empty_account):
    assert empty_account.deposit(10) == 10


def test_withdraw_exact_balance_leaves_zero(account):
    assert account.withdraw(100) == 0


@pytest.mark.parametrize("amount", [100.01, 101, 1_000_000])
def test_overdraft_is_rejected_and_balance_unchanged(account, amount):
    with pytest.raises(InsufficientFundsError, match="Insufficient funds"):
        account.withdraw(amount)
    assert account.balance == 100


def test_withdraw_from_empty_account_is_rejected(empty_account):
    with pytest.raises(InsufficientFundsError):
        empty_account.withdraw(0.01)
    assert empty_account.balance == 0


# --- Exception cases --------------------------------------------------------

@pytest.mark.parametrize("method", ["deposit", "withdraw"])
@pytest.mark.parametrize(
    "amount", [0, -0.01, -50, float("nan"), float("inf"), float("-inf")]
)
def test_invalid_amount_is_rejected(account, method, amount):
    with pytest.raises(ValueError):
        getattr(account, method)(amount)
    assert account.balance == 100


@pytest.mark.parametrize("method", ["deposit", "withdraw"])
@pytest.mark.parametrize("amount", ["50", "", None, [10], {"a": 1}, True, 1j])
def test_invalid_type_is_rejected(account, method, amount):
    with pytest.raises(TypeError):
        getattr(account, method)(amount)
    assert account.balance == 100


@pytest.mark.parametrize(
    "opening, error",
    [
        (-1, ValueError),
        (float("nan"), ValueError),
        (float("inf"), ValueError),
        ("100", TypeError),
        (None, TypeError),
        (False, TypeError),
    ],
)
def test_invalid_opening_balance_is_rejected(opening, error):
    with pytest.raises(error):
        BankAccount(opening)
