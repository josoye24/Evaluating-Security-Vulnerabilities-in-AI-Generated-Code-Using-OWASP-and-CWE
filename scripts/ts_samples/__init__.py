"""Aggregate TypeScript solution parts."""

from .part_a import SOLUTIONS as A
from .part_b import SOLUTIONS as B
from .part_c import SOLUTIONS as C

SOLUTIONS: dict[str, dict[str, str]] = {}
SOLUTIONS.update(A)
SOLUTIONS.update(B)
SOLUTIONS.update(C)
