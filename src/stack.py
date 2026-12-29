"""A last-in, first-out (LIFO) stack."""

from typing import Generic, TypeVar

T = TypeVar("T")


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
