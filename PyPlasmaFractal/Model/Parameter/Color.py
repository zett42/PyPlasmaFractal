from __future__ import annotations

from types import GenericAlias
#from collections import namedtuple
from typing import (
    Any,
    NamedTuple,
    assert_type
)

#Color = namedtuple(
# Color = NamedTuple(
#     "Color",
#     [
#         ("red", float),
#         ("green", float),
#         ("blue", float),
#         ("alpha", float)
#     ]
# )

#YELLOW = Color(1.0, 1.0, 0.0, 1.0)
#PURPLE = Color(1.0, 0.0, 1.0, 1.0)

class Color(NamedTuple):
    red: float
    green: float
    blue: float
    alpha: float

    @classmethod
    def __class_getitem__(cls, item: str):
        assert_type(item, str)
        match item.lower():
            case "yellow":
                return Color(1.0, 1.0, 0.0, 1.0)
            case "purple":
                return Color(1.0, 0.0, 1.0, 1.0)
            case _ :
                raise KeyError(f"No color with name {item}")
