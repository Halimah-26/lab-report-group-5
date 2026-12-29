"""Unit tests for Stack, written before the implementation."""

import pytest

from src.stack import Stack


@pytest.fixture
def stack():
    return Stack()


@pytest.fixture
def filled_stack():
    filled = Stack()
    for item in (1, 2, 3):
        filled.push(item)
    return filled


def test_new_stack_is_empty(stack):
    assert stack.is_empty() is True
    assert stack.size() == 0


def test_push_adds_item(stack):
    stack.push("a")
    assert stack.is_empty() is False
    assert stack.size() == 1


def test_peek_returns_top_without_removing(filled_stack):
    assert filled_stack.peek() == 3
    assert filled_stack.size() == 3


def test_pop_returns_items_in_lifo_order(filled_stack):
    assert [filled_stack.pop() for _ in range(3)] == [3, 2, 1]
    assert filled_stack.is_empty()


@pytest.mark.parametrize("item", [0, "", None, False, [1, 2]])
def test_stack_stores_any_item(stack, item):
    stack.push(item)
    assert stack.peek() is item
    assert stack.pop() is item


@pytest.mark.parametrize("method", ["pop", "peek"])
def test_empty_stack_raises_index_error(stack, method):
    with pytest.raises(IndexError, match=f"{method} from an empty stack"):
        getattr(stack, method)()
