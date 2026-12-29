"""Shared pytest fixtures."""

import pytest

from src.bank_account import BankAccount


@pytest.fixture
def account():
    """An account with 100, checked again after each test."""
    bank_account = BankAccount(100)  # setup
    yield bank_account               # the test runs here
    assert bank_account.balance >= 0  # teardown: invariant still holds


@pytest.fixture
def empty_account():
    """An account with a zero opening balance."""
    return BankAccount()
