"""A simple bank account with validated transactions."""

import math


class InsufficientFundsError(ValueError):
    """Raised when a withdrawal is larger than the available balance."""


class BankAccount:
    """A bank account whose balance can never be negative.

    Amounts must be finite ``int`` or ``float`` values. Deposits and
    withdrawals must be greater than zero.
    """

    def __init__(self, initial_balance: float = 0) -> None:
        self._validate_number(initial_balance)
        if initial_balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self._balance = initial_balance

    @property
    def balance(self) -> float:
        """Return the current balance (read-only)."""
        return self._balance

    def deposit(self, amount: float) -> float:
        """Add ``amount`` to the account and return the new balance."""
        self._validate_amount(amount)
        self._balance += amount
        return self._balance

    def withdraw(self, amount: float) -> float:
        """Remove ``amount`` from the account and return the new balance."""
        self._validate_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError("Insufficient funds")
        self._balance -= amount
        return self._balance

    @staticmethod
    def _validate_number(value: object) -> None:
        # bool is a subclass of int, so it must be rejected explicitly.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("Amount must be an int or a float")
        # NaN and infinity would silently corrupt the balance.
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("Amount must be finite")

    @classmethod
    def _validate_amount(cls, amount: object) -> None:
        cls._validate_number(amount)
        if amount <= 0:
            raise ValueError("Amount must be greater than zero")
