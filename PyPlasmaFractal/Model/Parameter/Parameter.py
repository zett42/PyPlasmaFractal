from __future__ import annotations

from abc import (
    ABC,
    abstractmethod,
)
from math import (
    atan2,
    cos,
    sin,
)
from typing import (
    Generic,
    SupportsFloat,
    SupportsInt,
    Tuple,
    TypeVar,
    assert_type,
)

from imgui_bundle.imgui import (
    ImColor,
)

from Model.Parameter.Color import Color


class ParameterGroup:
    def __init__(self, name):
        self._name = name
        self._parameters = []
        self._mapping = {}

    @property
    def name(self):
        return self._name

    @property
    def parameters(self):
        return self._parameters

    def insert(self, parameter: Parameter | ParameterGroup):
        self._parameters.append(parameter)
        if isinstance(parameter, ParameterGroup):
            self._mapping.update(parameter._mapping)
        else:
            self._mapping[parameter.name] = parameter

    def __getitem__(self, key):
        try:
            return self._mapping[key]
        except KeyError:
            raise KeyError(key)

    def __len__(self):
        return len(self._parameters)

    def __repr__(self):
        return f"ParameterGroup({self.name}: {len(self)})"

    def __iter__(self):
        for param in self.parameters:
            if isinstance(param, ParameterGroup):
                yield from param
            else:
                yield param

    def keys(self):
        return self._mapping.keys()

    def defaults(self):
        return {x.name: x.default for x in self}


T = TypeVar("T")


class Parameter(ABC, Generic[T]):

    @classmethod
    @abstractmethod
    def from_dict(cls, obj):
        pass

    @abstractmethod
    def __init__(self):
        self._value = None
        self._default = None
        self._description = None
        self._display_name = None
        self._name = None

    @property
    @abstractmethod
    def value(self) -> T:
        pass

    @value.setter
    @abstractmethod
    def value(self, value) -> None:
        pass

    @property
    def name(self) -> str:
        return self._name

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def description(self) -> str:
        return self._description

    @property
    def default(self) -> T:
        return self._default

    @property
    @abstractmethod
    def type_name(self) -> str:
        pass

    @abstractmethod
    def __repr__(self) -> str:
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass


class IntParameter(Parameter, SupportsInt):

    @classmethod
    def from_dict(cls, obj):
        args = [
            obj["name"],
            obj["display_name"],
            obj["description"],
            obj["min"],
            obj["max"],
            obj["default"],
        ]

        return cls(*args)

    def __init__(
            self, name: str, display_name: str, description: str, minimum: int, maximum: int, default: int
    ):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._minimum = minimum
        self._maximum = maximum
        self._default = default
        self._value = default

    def __int__(self) -> int:
        return int(self._value)

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"IntParameter({name=}, {value=})"

    def __str__(self) -> str:
        return str(self.value)

    @property
    def value(self):
        return int(self)

    @value.setter
    def value(self, value: int):
        assert_type(value, int)
        self._value = value

    @property
    def type_name(self) -> str:
        return "int"

    @property
    def min(self):
        return self._minimum

    @property
    def max(self):
        return self._maximum


class FloatParameter(Parameter, SupportsFloat):

    @classmethod
    def from_dict(cls, obj):
        args = [
            obj["name"],
            obj["display_name"],
            obj["description"],
            obj["logarithmic"] if "logarithmic" in obj else False,
            obj["min"],
            obj["max"],
            obj["default"],
        ]

        return cls(*args)

    def __init__(
            self,
            name: str,
            display_name: str,
            description: str,
            logarithmic: bool,
            minimum: float | int,
            maximum: float | int,
            default: float | int
    ):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._logarithmic = logarithmic

        self._minimum = minimum
        self._maximum = maximum

        self._default = default

        self._value = default

    def __float__(self) -> float:
        return self._value

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"FloatParameter({name=}, {value=})"

    def __str__(self) -> str:
        return str(self.value)

    @property
    def value(self) -> float | int:
        return float(self)

    @value.setter
    def value(self, value: float | int):
        assert_type(value, float)
        self._value = value

    @property
    def name(self) -> str:
        return self._name

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def description(self) -> str:
        return self._description

    @property
    def default(self) -> float | int:
        return self._default

    @property
    def type_name(self) -> str:
        return "float"

    @property
    def min(self):
        return self._minimum

    @property
    def max(self):
        return self._maximum

    @property
    def logarithmic(self):
        return self._logarithmic


class AngleParameter(FloatParameter):

    @classmethod
    def normalize_angle(cls, value):
        return atan2(sin(value), cos(value))

    def __init__(
            self,
            name: str,
            display_name: str,
            description: str,
            logarithmic: bool,
            minimum: float | int,
            maximum: float | int,
            default: float | int
    ):
        normalized_default = AngleParameter.normalize_angle(default)

        super().__init__(
            name,
            display_name,
            description,
            logarithmic,
            AngleParameter.normalize_angle(minimum),
            AngleParameter.normalize_angle(maximum),
            normalized_default
        )

        # self.value = normalized_default

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"AngleParameter({name=}, {value=})"

    @property
    def value(self):
        return super().value

    @value.setter
    def value(self, value):
        cls = super()
        cls.value = AngleParameter.normalize_angle(value)

    @property
    def type_name(self) -> str:
        return "angle"


# class Color:


# def __init__(self, red, green, blue, alpha):
#     super().__init__()
#     self._red = max(min(red, 1.0), 0.0)
#     self._green = max(min(green, 1.0), 0.0)
#     self._blue = max(min(blue, 1.0), 0.0)
#     self._alpha = max(min(alpha, 1.0), 0.0)


# @property
# def red(self):
#     return self._red
#
# @red.setter
# def red(self, value: float):
#     assert_type(value, float)
#     self._red = max(min(value, 1.0), 0.0)
#
# @property
# def green(self):
#     return self._green
#
# @green.setter
# def green(self, value: float):
#     assert_type(value, float)
#     self._green = max(min(value, 1.0), 0.0)
#
# @property
# def blue(self):
#     return self._blue
#
# @blue.setter
# def blue(self, value: float):
#     assert_type(value, float)
#     self._blue = max(min(value, 1.0), 0.0)
#
# @property
# def alpha(self):
#     return self._alpha
#
# @alpha.setter
# def alpha(self, value: float):
#     assert_type(value, float)
#     self._alpha = max(min(value, 1.0), 0.0)
#
# def list(self):
#     return [
#         self.red,
#         self.green,
#         self.blue,
#         self.alpha,
#     ]
#
# def __iter__(self):
#     return iter(self.list())
#
# def __str__(self) -> str:
#     return f"[{self.red}, {self.green}, {self.blue}, {self.alpha}]"
#
# def __repr__(self) -> str:
#     return f"Color({self.red}, {self.green}, {self.blue}, {self.alpha})"


# Color.YELLOW = Color(1.0, 1.0, 0.0, 1.0)

# class ColorMeta(type(Parameter), type(Color)):
#   pass

class ColorParameter(Parameter, Color):  # , metaclass=ColorMeta):

    @classmethod
    def from_dict(cls, obj):
        args = [
            obj["name"],
            obj["display_name"],
            obj["description"],
            obj["default"],
        ]

        return cls(*args)

    def __new__(cls, name, display_name, description, default):
        return super().__new__(cls, *default)

    def __init__(self, name: str, display_name: str, description: str, default: Tuple[float, float, float, float]):
        # Color.__init__(self, *default)
        super().__init__()
        self._name = name
        self._display_name = display_name
        self._description = description
        self._default = Color(*default)

    @property
    def value(self) -> T:
        return Color(self.red, self.green, self.blue, self.alpha)

    # @value.setter
    # def value(self, value: Color):
    #     assert_type(value, Color)
    #     self.red = value.red
    #     self.green = value.green
    #     self.blue = value.blue
    #     self.alpha = value.alpha

    @property
    def type_name(self) -> str:
        return "color"

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"ColorParameter({name=}, {value=})"

    def __str__(self) -> str:
        return Color.__str__(self)
