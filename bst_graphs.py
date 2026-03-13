import sys
import time
import random
from typing import List

import numpy as np
import matplotlib.pyplot as plt

from bst import *  # expects: BinarySearchTree, insert(bst, x), height(bst)

# If your BST/height is recursive, keep this reasonable.
# Setting it absurdly high can crash Python due to C stack limits.
sys.setrecursionlimit(300_000)

TREES_PER_RUN: int = int(1e4)
INSERTS_PER_TREE: int = 50  # use >1 to reduce perf_counter noise


def float_cb(a: float, b: float) -> bool:
    """Comparator for ascending floats."""
    return a < b


def random_tree(n: int) -> BinarySearchTree:
    """Generate a BST of size ~n containing random floats in [0,1)."""
    bst = BinarySearchTree(float_cb, None)
    for _ in range(n):
        bst = insert(bst, random.random())
    return bst


def avg_height_for_n(n: int, trees_per_run: int) -> float:
    total = 0.0
    for _ in range(trees_per_run):
        bst = random_tree(n)
        total += float(height(bst))
    return total / float(trees_per_run)


def avg_insert_time_for_n(
    n: int, trees_per_run: int, inserts_per_tree: int = INSERTS_PER_TREE
) -> float:
    """
    Average time to insert ONE value into a random tree of size n.
    To reduce timing noise, we time `inserts_per_tree` inserts and divide.
    Note: This measures insertion time only (not building the initial tree).
    """
    total_time = 0.0
    for _ in range(trees_per_run):
        bst = random_tree(n)

        t0 = time.perf_counter()
        for _ in range(inserts_per_tree):
            bst = insert(bst, random.random())
        t1 = time.perf_counter()

        total_time += (t1 - t0) / float(inserts_per_tree)

    return total_time / float(trees_per_run)


def _calibrate_n_max(work_fn, target_low: float = 1.5, target_high: float = 2.5) -> int:
    """
    Generic heuristic search for n_max so that calling `work_fn(n)` takes ~1.5–2.5 seconds.
    `work_fn(n)` should run the exact loop body you’ll use in the plot for one n.
    """
    n = 10
    while True:
        t0 = time.perf_counter()
        work_fn(n)
        elapsed = time.perf_counter() - t0

        if target_low <= elapsed <= target_high:
            return n

        if elapsed < target_low:
            n = int(n * 1.5) + 1
        else:
            # too slow, back off and stop (good enough)
            return max(1, int(n * 0.75))


def find_n_max_for_height(target_low: float = 1.5, target_high: float = 2.5) -> int:
    """
    Pick n_max so that: TREES_PER_RUN times (build random_tree(n_max) + compute height) takes ~1.5–2.5 sec.
    """

    def work(n: int) -> None:
        for _ in range(TREES_PER_RUN):
            bst = random_tree(n)
            _ = height(bst)

    return _calibrate_n_max(work, target_low, target_high)


def find_n_max_for_insert(target_low: float = 1.5, target_high: float = 2.5) -> int:
    """
    Pick n_max so that: TREES_PER_RUN times (build random_tree(n_max) + time INSERTS_PER_TREE inserts) takes ~1.5–2.5 sec.

    Important: This calibration matches what avg_insert_time_for_n() measures (insert-time only),
    while still accounting for the wall-clock cost of building the trees.
    """

    def work(n: int) -> None:
        for _ in range(TREES_PER_RUN):
            bst = random_tree(n)
            t0 = time.perf_counter()
            for _ in range(INSERTS_PER_TREE):
                bst = insert(bst, random.random())
            _ = (
                time.perf_counter() - t0
            )  # insert timing (ignored here; calibration uses wall time)

    return _calibrate_n_max(work, target_low, target_high)


def make_evenly_spaced_ns(n_max: int, samples: int = 50) -> List[int]:
    xs = np.linspace(1, n_max, samples)
    ns = sorted(set(int(round(x)) for x in xs))
    if not ns or ns[0] != 1:
        ns = [1] + ns
    if ns[-1] != n_max:
        ns.append(n_max)
    return ns


def graph_height_vs_n():
    n_max = find_n_max_for_height()
    ns = make_evenly_spaced_ns(n_max, 50)

    ys: List[float] = [avg_height_for_n(n, TREES_PER_RUN) for n in ns]

    x_np = np.array(ns, dtype=float)
    y_np = np.array(ys, dtype=float)

    plt.plot(x_np, y_np, label="avg height")
    plt.xlabel("N (tree size)")
    plt.ylabel(f"Average height over {TREES_PER_RUN} trees")
    plt.title("Height of Random BST as Function of N")
    plt.grid(True)
    plt.legend()
    plt.show()


def graph_insert_time_vs_n():
    n_max = find_n_max_for_insert()
    ns = make_evenly_spaced_ns(n_max, 50)

    ys: List[float] = [
        avg_insert_time_for_n(n, TREES_PER_RUN, INSERTS_PER_TREE) for n in ns
    ]

    x_np = np.array(ns, dtype=float)
    y_np = np.array(ys, dtype=float)

    plt.plot(
        x_np, y_np, label=f"avg insert time (sec), {INSERTS_PER_TREE} inserts/tree"
    )
    plt.xlabel("N (tree size)")
    plt.ylabel(f"Average insert time (sec) over {TREES_PER_RUN} trees")
    plt.title("Insert Time into Random BST as Function of N")
    plt.grid(True)
    plt.legend()
    plt.show()


if __name__ == "__main__":
    # Optional: seed for reproducibility
    # random.seed(0)

    graph_height_vs_n()
    graph_insert_time_vs_n()
