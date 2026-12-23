from __future__ import annotations

import random

from abc import (
    ABC,
    abstractmethod,
)
from copy import deepcopy
from math import (
    atan2,
    cos,
    sin,
)
from typing import (
    Generic,
    NamedTuple,
    SupportsFloat,
    SupportsInt,
    Tuple,
    TypeVar,
    assert_type,
    Any,
)

from imgui_bundle import (
    ImVec2,
    ImVec4,
)

T = TypeVar("T")


class Parameter(ABC, Generic[T]):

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

    def reset(self):
        self.value = self.default

    @abstractmethod
    def randomize(self, randomization_parameters):
        pass

    def apply_preset(self, preset):
        self.value = preset[self.name]

class ParameterGroup(Parameter):

    def __init__(self, name, display_name):
        self._name = name
        self._display_name = display_name
        self._parameters = []
        self._mapping = {}
        self._description = ""

    @property
    def name(self):
        return self._name

    @property
    def value(self) -> T:
        return self._parameters

    @property
    def type_name(self) -> str:
        return "parameter_group"

    def insert(self, parameter: Parameter | ParameterGroup):
        self._parameters.append(parameter)
        self._mapping[parameter.name] = parameter
        setattr(self, parameter.name, parameter)

    def __getitem__(self, key):
        try:
            return self._mapping[key]
        except KeyError:
            raise KeyError(key)

    def __len__(self):
        return len(self._parameters)

    def __repr__(self):
        name = self.name
        size = len(self)
        return f"ParameterGroup({name}: {size})"

    def __str__(self) -> str:
        return self.display_name

    def __iter__(self):
        yield from self.value

    def keys(self):
        return self._mapping.keys()

    def default(self):
        value = {}
        for param in self.value:
            value[param.name] = param.default

        return value

    def reset(self):
        for param in self:
            param.reset()

    def randomize(self, randomization_parameters):
        for param in self:
            param.randomize(randomization_parameters)

    def apply_preset(self, preset):
        for param in self:
            param.apply_preset(preset[self.name])

class AlgorithmParameter(Parameter):

    def __init__(
        self,
        name,
        display_name,
        description,
        function_type,
        default,
    ):
        self._cache = {}
        self._name = name
        self._display_name = display_name
        self._description = description
        self._function_type = function_type
        self._default = deepcopy(default)
        self._value = deepcopy(default)

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        # if we're setting it to the same thing, do nothing
        if value != self.value:
            # store the current shader in the cache
            self._cache[self._value.name] = self.value

            if value.name in self._cache:
                # we already have this shader cached
                self._value = self._cache[value.name]
            else:
                # create a new copy of it
                self._value = deepcopy(value)

    @property
    def function_type(self):
        return self._function_type

    @property
    def type_name(self) -> str:
        return "function"

    def __repr__(self) -> str:
        return f"AlgorithmParameter({self.value})"

    def __str__(self) -> str:
        return str(self.value)

    def reset(self):
        for shader in self._cache.values():
            shader.reset()

        self.value = self.default

    def randomize(self, randomization_parameters):
        # the choice of which algorithm is selected has to be handled outside this class
        self.value.randomize(randomization_parameters)

    def apply_preset(self, preset):
        # the application of the correct algorithm has to be handled outside this class
        self.value.apply_preset(preset)


class BoolParameter(Parameter):

    @classmethod
    def from_dict(cls, obj: dict) -> Parameter:
        args = [
            obj["name"],
            obj["display_name"],
            obj["description"],
            obj["default"],
        ]

        x = cls(*args)
        return x

    def __init__(
        self,
        name,
        display_name,
        description,
        default,
    ):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._default = default
        self._value = default

    @property
    def value(self) -> T:
        return self._value

    @value.setter
    def value(self, value: bool):
        assert_type(value, bool)
        self._value = value

    @property
    def type_name(self) -> str:
        return "bool"

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"BoolParameter({name=}, {value=})"

    def __str__(self) -> str:
        return str(self.value)

    def __bool__(self):
        return self.value

    def randomize(self, randomization_parameters):
        self.value = random.choice([False, True])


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

        x = cls(*args)
        return x

    def __init__(self, name: str, display_name: str, description: str, minimum: int, maximum: int, default: int):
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

    def randomize(self, randomization_parameters):
        self.value = random.randint(self.min, self.max)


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

        x = cls(*args)
        return x

    def __init__(
        self,
        name: str,
        display_name: str,
        description: str,
        logarithmic: bool,
        minimum: float | int,
        maximum: float | int,
        default: float | int,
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

    def randomize(self, randomization_parameters):
        self.value = random.uniform(self.min, self.max)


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


        super().__init__(
            name,
            display_name,
            description,
            logarithmic,
            minimum,
            maximum,
            default
        )

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"AngleParameter({name=}, {value=})"

    @property
    def value(self):
        return super().value

    @value.setter
    def value(
        self,
        value,
    ):
        self._value = value

    @property
    def type_name(self) -> str:
        return "angle"

class Vec2Parameter(Parameter):

    def __init__(self, name: str, display_name: str, description: str, minimum: float, maximum: float, default: tuple[float, float], ):
        self._min = minimum
        self._max = maximum
        self._description = description
        self._name = name
        self._display_name = display_name
        self._default = ImVec2(*default)
        self._value = ImVec2(*default)

    @property
    def x(self):
        return self._value[0]

    @property
    def y(self):
        return self._value[1]

    @property
    def value(self) -> T:
        return ImVec2(self.x, self.y)

    @value.setter
    def value(self, value):
        self._value = ImVec2(*value)

    @property
    def type_name(self) -> str:
        return "vec2"

    @property
    def min(self):
        return self._min

    @property
    def max(self):
        return self._max

    def __repr__(self) -> str:
        name = self.name
        value = self.value

        return f"Vec2Parameter({name=}, {value})"

    def __str__(self) -> str:
        return str(self.value)

    def randomize(self, randomization_parameters):
        x = random.uniform(self.min, self.max)
        y = random.uniform(self.min, self.max)

        self.value = (x, y)


class ColorParameter(Parameter):

    @classmethod
    def from_dict(cls, obj):
        args = [
            obj["name"],
            obj["display_name"],
            obj["description"],
            obj["default"],
        ]

        x = cls(*args)

        return x

    def __init__(self, name: str, display_name: str, description: str, default: Tuple[float, float, float, float]):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._default = ImVec4(*default)
        self._value = ImVec4(*default)

    @property
    def value(self) -> T:
        return self._value

    @value.setter
    def value(self, value):
        self._value = ImVec4(*value)

    @property
    def red(self):
        return self._value.x

    @property
    def green(self):
        return self._value.y

    @property
    def blue(self):
        return self._value.z

    @property
    def alpha(self):
        return self._value.w

    @property
    def type_name(self) -> str:
        return "color"

    def __repr__(self) -> str:
        name = self.name
        value = self.value
        return f"ColorParameter({name=}, {value=})"

    def __str__(self) -> str:
        return str(self.value)

    def randomize(self, randomization_parameters):
        r = random.uniform(0, 1)
        g = random.uniform(0, 1)
        b = random.uniform(0, 1)
        a = random.uniform(0, 1)

        self.value = (r, g, b, a)
