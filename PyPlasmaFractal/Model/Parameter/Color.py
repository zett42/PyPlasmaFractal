from __future__ import annotations

from collections import namedtuple

Color = namedtuple(
    "Color",
    [
        "red",
        "green",
        "blue",
        "alpha",
    ]
)

YELLOW = Color(1.0, 1.0, 0.0, 1.0)
PURPLE = Color(1.0, 0.0, 1.0, 1.0)
