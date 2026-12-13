from abc import (
    ABC,
    abstractmethod,
)

from typing import (
    Generic,
    SupportsFloat,
    SupportsInt,
    Tuple,
    TypeVar,
    assert_never,
    assert_type,
)

from Model.Parameter.Parameter import (
    AngleParameter,
    ColorParameter,
    FloatParameter,
    IntParameter,
)
from Model.TypeModel import ShaderType


class ParameterGroup:
    def __init__(self, name, parameters):
        self._name = name
        self._parameters = parameters

    @property
    def name(self):
        return self._name

    @property
    def parameters(self):
        return self._parameters

    def __len__(self):
        return len(self._parameters)

    def __repr__(self):
        return f"ParameterGroup({self.name}: {len(self)})"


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
    def _process_parameters(params):
        parameters = []

        for x in params:
            if "params" in x:
                # handle param_group
                group_name = x["display_name"]
                group_params = Shader._process_parameters(x["params"])
                parameters.append(ParameterGroup(group_name, group_params))
            else:
                param = Shader._process_parameter(x)
                parameters.append(param)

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
                raise KeyError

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


class NoiseShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        parameters = Shader._process_parameters(obj["params"])
        return NoiseShader(name, display_name, description, parameters)


    def __init__(self, name, display_name, description, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._parameters = parameters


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
        parameters = Shader._process_parameters(obj["params"])

        return BlendShader(name, display_name, description, parameters)


    def __init__(self, name, display_name, description, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._parameters = parameters

    @property
    def parameters(self):
        return self._parameters

    def __repr__(self) -> str:
        name=self.name
        return f"BlendShader({name=})"

class WarpShader(Shader):

    @classmethod
    def from_dict(cls, obj):
        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        noise_variant = obj["fractal_noise_variant"]
        parameters = Shader._process_parameters(obj["params"])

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
    def noise_variant(self):
        return self._noise_variant

class ColorShader(Shader):

    @classmethod
    def from_dict(cls, obj):

        name = obj["name"]
        display_name = obj["display_name"]
        description = obj["description"]
        parameters = Shader._process_parameters(obj["params"])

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