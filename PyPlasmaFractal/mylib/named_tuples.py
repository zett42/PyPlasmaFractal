from collections import namedtuple

Vec2 = namedtuple(
    'Vec2', [
        'x',
        'y',
    ]
)

Size2 = namedtuple(
    'Size', [
        'width',
        'height',
    ]
)

ParamRange = namedtuple(
    "ParamRange", [
        "min",
        "max",
        "type",
    ]
)
