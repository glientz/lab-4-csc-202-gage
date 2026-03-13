import sys
from dataclasses import dataclass
from typing import Any, Callable, Optional

sys.setrecursionlimit(300_000)


@dataclass(frozen=True)
class Node:
    value: Any
    left: Optional["Node"] = None
    right: Optional["Node"] = None


BinTree = Optional[Node]


@dataclass(frozen=True)
class BinarySearchTree:
    comes_before: Callable[[Any, Any], bool]
    tree: BinTree = None


def _equal(cb: Callable[[Any, Any], bool], a: Any, b: Any) -> bool:
    return (not cb(a, b)) and (not cb(b, a))


def lookup(bst: BinarySearchTree, x: Any) -> bool:
    return _lookup_tree(bst.comes_before, bst.tree, x)


def _lookup_tree(cb: Callable[[Any, Any], bool], t: BinTree, x: Any) -> bool:
    if t is None:
        return False
    if _equal(cb, x, t.value):
        return True
    if cb(x, t.value):
        return _lookup_tree(cb, t.left, x)
    else:
        return _lookup_tree(cb, t.right, x)


def insert(bst: BinarySearchTree, x: Any) -> BinarySearchTree:
    return BinarySearchTree(
        bst.comes_before, _insert_tree(bst.comes_before, bst.tree, x)
    )


def _insert_tree(cb: Callable[[Any, Any], bool], t: BinTree, x: Any) -> BinTree:
    if t is None:
        return Node(x)
    if _equal(cb, x, t.value):
        return t
    if cb(x, t.value):
        return Node(t.value, _insert_tree(cb, t.left, x), t.right)
    else:
        return Node(t.value, t.left, _insert_tree(cb, t.right, x))


def delete(bst: BinarySearchTree, x: Any) -> BinarySearchTree:
    return BinarySearchTree(
        bst.comes_before, _delete_tree(bst.comes_before, bst.tree, x)
    )


def _delete_tree(cb: Callable[[Any, Any], bool], t: BinTree, x: Any) -> BinTree:
    if t is None:
        return None

    if _equal(cb, x, t.value):
        if t.left is None and t.right is None:
            return None
        if t.left is None:
            return t.right
        if t.right is None:
            return t.left

        successor_value = _min_value(t.right)
        new_right = _delete_tree(cb, t.right, successor_value)
        return Node(successor_value, t.left, new_right)

    if cb(x, t.value):
        return Node(t.value, _delete_tree(cb, t.left, x), t.right)
    else:
        return Node(t.value, t.left, _delete_tree(cb, t.right, x))


def _min_value(t: BinTree) -> Any:
    assert t is not None
    current = t
    while current.left is not None:
        current = current.left
    return current.value


def height(bst: BinarySearchTree) -> int:
    return _height_tree(bst.tree)


def _height_tree(t: BinTree) -> int:
    if t is None:
        return 0
    lh = _height_tree(t.left)
    rh = _height_tree(t.right)
    return 1 + (lh if lh >= rh else rh)


def size(bst: BinarySearchTree) -> int:
    return _size_tree(bst.tree)


def _size_tree(t: BinTree) -> int:
    if t is None:
        return 0
    return 1 + _size_tree(t.left) + _size_tree(t.right)
