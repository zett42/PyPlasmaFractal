from abc import (
    ABC,
    abstractmethod,
)
from typing import (
    assert_never,
)

from Model.Parameter.Parameter import (
    AngleParameter,
    ColorParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
)
from Model.TypeModel import ShaderType


class Shader(ABC):

    @staticmethod
    def _process_parameter(parameter_dict):
        match parameter_dict["param_type"]:
            case "int":
                return IntParameter.from_dict(parameter_dict)
            case "float":
                return FloatParameter.from_dict(parameter_dict)
            case "angle":
                return AngleParameter.from_dict(parameter_dict)
            case "color":
                return ColorParameter.from_dict(parameter_dict)
            case _ as unreachable:
                assert_never(unreachable)

    @staticmethod
    def _process_parameters(group_name, group_display_name, params):
        parameters = ParameterGroup(group_name, group_display_name)

        for x in params:
            if "params" in x:
                group_name = x["name"]
                group_display_name = x["display_name"]
                group_params = Shader._process_parameters(group_name, group_display_name, x["params"])
                parameters.insert(group_params)
            else:
                param = Shader._process_parameter(x)
                parameters.insert(param)

        return parameters

    @classmethod
    def __class_getitem__(cls, item):
        match item:
            case ShaderType.BLEND:
                return BlendShader
            case ShaderType.COLOR:
                return ColorShader
            case ShaderType.NOISE:
                return NoiseShader
            case ShaderType.WARP:
                return WarpShader
            case _:
                raise KeyError(item)

    @classmethod
    @abstractmethod
    def from_dict(cls, obj):
        pass

    @abstractmethod
    def __init__(self):
        self._name = None
        self._display_name = None
        self._description = None

    @abstractmethod
    def __repr__(self) -> str:
        pass

    def __eq__(self, value: object) -> bool:
        if isinstance(value, Shader):
            return type(self) is type(value) and self.name == value.name
        else:
            return False

    @property
    def name(self):
        return self._name

    @property
    def display_name(self):
        return self._display_name

    @property
    def description(self):
        return self._description

    @property
    @abstractmethod
    def parameters(self):
        pass

    @property
    @abstractmethod
    def category(self):
        pass

    def keys(self):
        return self.parameters.keys()

    def __getitem__(self, key):
        return self.parameters[key]

    def default(self):
        return self.parameters.default()

    def __iter__(self):
        yield from self.parameters

    def _collect_params(self, parameter_group):
        params = []

        for param in parameter_group:
            if param.type_name == "parameter_group":
                params.extend(self._collect_params(param))
            else:
                params.append(param)

        return params

    def uniform_params(self):
        return self._collect_params(self.parameters)

    def reset(self):
        for param in self:
            param.reset()

    def randomize(self, randomization_parameters):
        for param in self:
            param.randomize(randomization_parameters)

    def apply_preset(self, preset):
        for param in self:
            param.apply_preset(preset["algorithm"]["params"])

class NoiseShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        minimum = obj["min"]
        maximum = obj["max"]
        parameters = Shader._process_parameters(name, display_name, obj["params"])
        return NoiseShader(name, display_name, description, minimum, maximum, parameters)

    def __init__(self, name, display_name, description, minimum, maximum, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._min = minimum
        self._max = maximum
        self._parameters = parameters

    @property
    def min(self):
        return self._min

    @property
    def max(self):
        return self._max

    @property
    def category(self):
        return "noise"

    @property
    def parameters(self):
        return self._parameters

    def __repr__(self) -> str:
        name = self.name
        return f"NoiseShader({name})"


class BlendShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        parameters = Shader._process_parameters(name, display_name, obj["params"])

        return BlendShader(name, display_name, description, parameters)

    def __init__(self, name, display_name, description, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._parameters = parameters

    @property
    def parameters(self):
        return self._parameters

    @property
    def category(self):
        return "blend"

    def __repr__(self) -> str:
        name = self.name
        return f"BlendShader({name=})"


class WarpShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        noise_variant = obj["fractal_noise_variant"]
        parameters = Shader._process_parameters(name, display_name, obj["params"])

        return WarpShader(name, display_name, description, noise_variant, parameters)

    def __init__(self, name, display_name, description, noise_variant, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._noise_variant = noise_variant
        self._parameters = parameters

    def __repr__(self) -> str:
        name = self.name
        return f"WarpShader({name})"

    @property
    def parameters(self):
        return self._parameters

    @property
    def category(self):
        return "warp"

    @property
    def noise_variant(self):
        return self._noise_variant


class ColorShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        parameters = Shader._process_parameters(name, display_name, obj["params"])

        return ColorShader(name, display_name, description, parameters)

    def __init__(self, name, display_name, description, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._parameters = parameters

    def __repr__(self) -> str:
        name = self.name
        return f"ColorShader({name})"

    @property
    def parameters(self):
        return self._parameters

    @property
    def category(self):
        return "color"
