import sys
import unittest
from dataclasses import dataclass
from typing import Any, Callable, Optional

sys.setrecursionlimit(10**9)

import bst  # your implementation module


# ---- support type used by tests ----
@dataclass(frozen=True)
class Point2D:
    x: float
    y: float


def dist2(p: Point2D) -> float:
    return p.x * p.x + p.y * p.y


class BSTTests(unittest.TestCase):
    def test_strings_alphabetical(self):
        def cb(a: str, b: str) -> bool:
            la = [ord(c) for c in a]
            lb = [ord(c) for c in b]
            m = min(len(la), len(lb))

            for i in range(m):
                if la[i] < lb[i]:
                    return True
                if la[i] > lb[i]:
                    return False
            return len(la) < len(lb)

        tree = bst.BinarySearchTree(cb, None)

        for w in ["delta", "alpha", "charlie", "bravo", "alpha"]:
            tree = bst.insert(tree, w)

        self.assertTrue(bst.lookup(tree, "alpha"))
        self.assertTrue(bst.lookup(tree, "bravo"))
        self.assertFalse(bst.lookup(tree, "echo"))

        tree2 = bst.delete(tree, "charlie")
        self.assertFalse(bst.lookup(tree2, "charlie"))

        tree3 = bst.delete(tree2, "echo")
        self.assertTrue(bst.lookup(tree3, "alpha"))

    def test_points_by_distance(self):
        def cb(a: Point2D, b: Point2D) -> bool:
            da = dist2(a)
            db = dist2(b)

            if da < db:
                return True
            if da > db:
                return False

            if a.x < b.x:
                return True
            if a.x > b.x:
                return False

            return a.y < b.y

        tree = bst.BinarySearchTree(cb, None)

        pts = [Point2D(1, 1), Point2D(0, 2), Point2D(3, 4), Point2D(0, 0)]
        for p in pts:
            tree = bst.insert(tree, p)

        self.assertTrue(bst.lookup(tree, Point2D(0, 0)))
        self.assertTrue(bst.lookup(tree, Point2D(3, 4)))
        self.assertFalse(bst.lookup(tree, Point2D(10, 10)))

        tree2 = bst.delete(tree, Point2D(1, 1))
        self.assertFalse(bst.lookup(tree2, Point2D(1, 1)))
        self.assertTrue(bst.lookup(tree2, Point2D(0, 0)))

    def test_reverse_ints(self):
        def cb(a: int, b: int) -> bool:
            return a > b  # reverse order

        tree = bst.BinarySearchTree(cb, None)

        for v in [5, 1, 9, 10, 7, 7]:
            tree = bst.insert(tree, v)

        self.assertTrue(bst.lookup(tree, 10))
        self.assertTrue(bst.lookup(tree, 1))
        self.assertFalse(bst.lookup(tree, 2))

        tree2 = bst.delete(tree, 9)
        self.assertFalse(bst.lookup(tree2, 9))
        self.assertTrue(bst.lookup(tree2, 10))
        self.assertTrue(bst.lookup(tree2, 5))


if __name__ == "__main__":
    unittest.main()
