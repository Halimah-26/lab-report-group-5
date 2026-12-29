# Lab 6: Unit Testing with pytest

**Week 6 · Total marks: 5**

| | |
|---|---|
| Student name | [your name] |
| Matriculation number | [your number] |
| Course code and title | [course] |
| Lecturer | [lecturer] |
| Date | [submission date] |

---

## 1. Objectives
Write maintainable unit tests and practise Test-Driven Development (TDD).

## 2. Unit testing
A unit test checks one small piece of behaviour, such as a single method, in isolation. Good unit tests are fast, independent and repeatable. They catch defects early and make later changes safer.

## 3. pytest
pytest is a Python testing framework. It finds files named `test_*.py` and functions named `test_*`, uses plain `assert` statements, and reports the values involved when an assertion fails. It also provides fixtures, parametrization and `pytest.raises()`.

## 4. The BankAccount class
Rules:

- The opening balance defaults to 0 and cannot be negative.
- Deposits and withdrawals must be greater than zero, and return the new balance.
- Only finite `int` and `float` values are accepted. `bool`, NaN and infinity are rejected.
- A wrong type raises `TypeError`; a wrong value raises `ValueError`.
- An overdraft raises `InsufficientFundsError`, a subclass of `ValueError`.
- `balance` is a read-only property.

```python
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
```

Every check happens **before** the balance is changed, so a failed transaction leaves the account untouched.

Limitation: `float` cannot represent some decimal fractions exactly, so the tests use `pytest.approx`. A real banking system would use `decimal.Decimal` or integer minor units.

## 5. Normal, boundary and exception testing
- **Normal:** typical valid use (deposits, withdrawals, several transactions in a row).
- **Boundary:** values at the edges of the rules (zero, just below zero, exactly the balance, 0.01 above it, an empty account).
- **Exception:** invalid input must raise the right error and change nothing.

```python
@pytest.mark.parametrize("method", ["deposit", "withdraw"])
@pytest.mark.parametrize(
    "amount", [0, -0.01, -50, float("nan"), float("inf"), float("-inf")]
)
def test_invalid_amount_is_rejected(account, method, amount):
    with pytest.raises(ValueError):
        getattr(account, method)(amount)
    assert account.balance == 100
```

`pytest.raises(ValueError)` passes only if the block raises that error. The assertion after it confirms the balance did not change.

## 6. Parametrization
`@pytest.mark.parametrize` runs one test function once per dataset, and reports each run separately.

```python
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
```

| Group | Datasets |
|---|---|
| Successful deposits | 5 |
| Successful withdrawals | 5 |
| Overdrafts | 3 |
| Invalid amounts | 6 (each on 2 methods = 12 runs) |
| Invalid types | 7 (each on 2 methods = 14 runs) |
| Invalid opening balances | 6 |

This is well above the required 10 datasets. Stacking two decorators produces every combination of the two lists.

## 7. Fixtures
A fixture prepares something a test needs. A test asks for it by naming it as a parameter. Fixtures in `conftest.py` are shared automatically, with no import.

```python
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
```

## 8. Setup and teardown
In `account`, the code before `yield` is setup and the code after it is teardown. Teardown runs after the test, even if the test fails. Here it checks that the balance never became negative. The fixture scope is per function, so each test gets a new account and tests cannot affect each other.

## 9. The Stack class
A stack is last-in, first-out: the last item pushed is the first popped. It provides `push`, `pop`, `peek`, `is_empty` and `size`. Calling `pop` or `peek` on an empty stack raises `IndexError`, matching Python lists.

```python
class Stack(Generic[T]):
    """A LIFO collection: the last item pushed is the first one popped."""

    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        """Place ``item`` on top of the stack."""
        self._items.append(item)

    def pop(self) -> T:
        """Remove and return the top item.

        Raises:
            IndexError: If the stack is empty.
        """
        self._ensure_not_empty("pop")
        return self._items.pop()

    def peek(self) -> T:
        """Return the top item without removing it.

        Raises:
            IndexError: If the stack is empty.
        """
        self._ensure_not_empty("peek")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return ``True`` if the stack holds no items."""
        return not self._items

    def size(self) -> int:
        """Return the number of items in the stack."""
        return len(self._items)

    def _ensure_not_empty(self, operation: str) -> None:
        if self.is_empty():
            raise IndexError(f"{operation} from an empty stack")
```

## 10. Test-Driven Development
### RED
`tests/test_stack.py` was written and committed before `src/stack.py` existed. Running pytest failed while importing the test module:

```text
E   ModuleNotFoundError: No module named 'src.stack'
ERROR tests/test_stack.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
=============================== 1 error in 0.08s ===============================
```

The failure is a collection error, so no Stack test could run. This is the expected result when the implementation is missing.

### GREEN
The simplest implementation that satisfies the tests was added:

```python
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if len(self.items) == 0:
            raise IndexError("pop from an empty stack")
        return self.items.pop()

    def peek(self):
        if len(self.items) == 0:
            raise IndexError("peek from an empty stack")
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)
```

Result: `63 passed in 0.04s`

### REFACTOR
The behaviour was kept and the code improved: the duplicated empty check moved into `_ensure_not_empty`, `items` became the private `_items`, and type hints and docstrings were added. The final code is shown in section 9.

Result: `63 passed in 0.04s`

## 11. Git commit history
The history when this report was generated (newest first), before the documentation commit:

```text
d3eea56 REFACTOR: Improve Stack implementation
d04e8a6 GREEN: Implement Stack to pass tests
7734f02 RED: Add Stack tests before implementation
3d2e633 Add BankAccount with parametrized tests and fixtures
```

## 12. Test execution results
Actual output of `python -m pytest -v` on the final code:

```text
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python
rootdir: /home/claude/lab6_pytest
configfile: pytest.ini
testpaths: tests
plugins: platformdirs-4.13.5, anyio-4.15.1
collecting ... collected 63 items

tests/test_bank_account.py::test_balance_returns_opening_balance PASSED  [  1%]
tests/test_bank_account.py::test_deposit_increases_balance[1-101] PASSED [  3%]
tests/test_bank_account.py::test_deposit_increases_balance[50-150] PASSED [  4%]
tests/test_bank_account.py::test_deposit_increases_balance[0.01-100.01] PASSED [  6%]
tests/test_bank_account.py::test_deposit_increases_balance[99.99-199.99] PASSED [  7%]
tests/test_bank_account.py::test_deposit_increases_balance[1000000-1000100] PASSED [  9%]
tests/test_bank_account.py::test_withdraw_decreases_balance[1-99] PASSED [ 11%]
tests/test_bank_account.py::test_withdraw_decreases_balance[50-50] PASSED [ 12%]
tests/test_bank_account.py::test_withdraw_decreases_balance[0.01-99.99] PASSED [ 14%]
tests/test_bank_account.py::test_withdraw_decreases_balance[99.99-0.01] PASSED [ 15%]
tests/test_bank_account.py::test_withdraw_decreases_balance[100-0] PASSED [ 17%]
tests/test_bank_account.py::test_multiple_transactions_update_balance PASSED [ 19%]
tests/test_bank_account.py::test_balance_is_read_only PASSED             [ 20%]
tests/test_bank_account.py::test_default_opening_balance_is_zero PASSED  [ 22%]
tests/test_bank_account.py::test_deposit_into_empty_account PASSED       [ 23%]
tests/test_bank_account.py::test_withdraw_exact_balance_leaves_zero PASSED [ 25%]
tests/test_bank_account.py::test_overdraft_is_rejected_and_balance_unchanged[100.01] PASSED [ 26%]
tests/test_bank_account.py::test_overdraft_is_rejected_and_balance_unchanged[101] PASSED [ 28%]
tests/test_bank_account.py::test_overdraft_is_rejected_and_balance_unchanged[1000000] PASSED [ 30%]
tests/test_bank_account.py::test_withdraw_from_empty_account_is_rejected PASSED [ 31%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[0-deposit] PASSED [ 33%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[0-withdraw] PASSED [ 34%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-0.01-deposit] PASSED [ 36%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-0.01-withdraw] PASSED [ 38%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-50-deposit] PASSED [ 39%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-50-withdraw] PASSED [ 41%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[nan-deposit] PASSED [ 42%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[nan-withdraw] PASSED [ 44%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[inf-deposit] PASSED [ 46%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[inf-withdraw] PASSED [ 47%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-inf-deposit] PASSED [ 49%]
tests/test_bank_account.py::test_invalid_amount_is_rejected[-inf-withdraw] PASSED [ 50%]
tests/test_bank_account.py::test_invalid_type_is_rejected[50-deposit] PASSED [ 52%]
tests/test_bank_account.py::test_invalid_type_is_rejected[50-withdraw] PASSED [ 53%]
tests/test_bank_account.py::test_invalid_type_is_rejected[-deposit] PASSED [ 55%]
tests/test_bank_account.py::test_invalid_type_is_rejected[-withdraw] PASSED [ 57%]
tests/test_bank_account.py::test_invalid_type_is_rejected[None-deposit] PASSED [ 58%]
tests/test_bank_account.py::test_invalid_type_is_rejected[None-withdraw] PASSED [ 60%]
tests/test_bank_account.py::test_invalid_type_is_rejected[amount3-deposit] PASSED [ 61%]
tests/test_bank_account.py::test_invalid_type_is_rejected[amount3-withdraw] PASSED [ 63%]
tests/test_bank_account.py::test_invalid_type_is_rejected[amount4-deposit] PASSED [ 65%]
tests/test_bank_account.py::test_invalid_type_is_rejected[amount4-withdraw] PASSED [ 66%]
tests/test_bank_account.py::test_invalid_type_is_rejected[True-deposit] PASSED [ 68%]
tests/test_bank_account.py::test_invalid_type_is_rejected[True-withdraw] PASSED [ 69%]
tests/test_bank_account.py::test_invalid_type_is_rejected[1j-deposit] PASSED [ 71%]
tests/test_bank_account.py::test_invalid_type_is_rejected[1j-withdraw] PASSED [ 73%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[-1-ValueError] PASSED [ 74%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[nan-ValueError] PASSED [ 76%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[inf-ValueError] PASSED [ 77%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[100-TypeError] PASSED [ 79%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[None-TypeError] PASSED [ 80%]
tests/test_bank_account.py::test_invalid_opening_balance_is_rejected[False-TypeError] PASSED [ 82%]
tests/test_stack.py::test_new_stack_is_empty PASSED                      [ 84%]
tests/test_stack.py::test_push_adds_item PASSED                          [ 85%]
tests/test_stack.py::test_peek_returns_top_without_removing PASSED       [ 87%]
tests/test_stack.py::test_pop_returns_items_in_lifo_order PASSED         [ 88%]
tests/test_stack.py::test_stack_stores_any_item[0] PASSED                [ 90%]
tests/test_stack.py::test_stack_stores_any_item[] PASSED                 [ 92%]
tests/test_stack.py::test_stack_stores_any_item[None] PASSED             [ 93%]
tests/test_stack.py::test_stack_stores_any_item[False] PASSED            [ 95%]
tests/test_stack.py::test_stack_stores_any_item[item4] PASSED            [ 96%]
tests/test_stack.py::test_empty_stack_raises_index_error[pop] PASSED     [ 98%]
tests/test_stack.py::test_empty_stack_raises_index_error[peek] PASSED    [100%]

============================== 63 passed in 0.05s ==============================
```

## 13. Challenges and solutions
| Challenge | Solution |
|---|---|
| `bool` is a subclass of `int`, so `True` would pass a simple type check | Reject `bool` explicitly |
| NaN compares false with everything and would slip past range checks | Check with `math.isfinite` |
| Floating-point rounding | Compare with `pytest.approx` |
| Tests need to import from `src` | Set `pythonpath = .` in `pytest.ini` |

## 14. Conclusion
The project meets the lab objectives. BankAccount is tested for normal, boundary and exception behaviour using parametrization and fixtures, and the Stack was developed through separate RED, GREEN and REFACTOR commits.
