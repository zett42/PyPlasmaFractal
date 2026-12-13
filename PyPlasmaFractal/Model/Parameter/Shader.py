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


class Shader(ABC):

    @staticmethod
    def _process_parameters(params):
        parameters = []

        for x in params:
            match x["param_type"]:
                case "int":
                    parameters.append(IntParameter.from_dict(x))
                case "float":
                    parameters.append(FloatParameter.from_dict(x))
                case "angle":
                    parameters.append(AngleParameter.from_dict(x))
                case "color":
                    parameters.append(ColorParameter.from_dict(x))
                case _ as unreachable:
                    assert_never(unreachable)

        return parameters


    @classmethod
    @abstractmethod
    def collection_from_dict(cls, obj):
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
    def collection_from_dict(cls, obj):
        shaders = []
        for k,v in obj.items():
            name = k
            display_name = v["display_name"]
            description = v["description"]
            parameters = Shader._process_parameters(v["params"])

            s = NoiseShader(name, display_name, description, parameters)
            shaders.append(s)

        return shaders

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
        return f"NoiseShader({name=})"

class BlendShader(Shader):

    @classmethod
    def collection_from_dict(cls, obj):
        shaders = []
        for k, v in obj.items():
            name = k
            display_name = v["display_name"]
            description = v["description"]
            parameters = Shader._process_parameters(v["params"])

            s = BlendShader(name, display_name, description, parameters)
            shaders.append(s)

        return shaders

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
    def collection_from_dict(cls, obj):
        shaders = []
        for k, v in obj.items():
            name = k
            display_name = v["display_name"]
            description = v["description"]
            noise_variant = v["fractal_noise_variant"]
            parameters = Shader._process_parameters(v["params"])

            s = WarpShader(name, display_name, description, noise_variant, parameters)
            shaders.append(s)

        return shaders

    def __init__(self, name, display_name, description, noise_variant, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._noise_variant = noise_variant
        self._parameters = parameters

    def __repr__(self) -> str:
        name = self.name
        return f"WarpShader({name=})"

    @property
    def parameters(self):
        return self._parameters

    @property
    def noise_variant(self):
        return self._noise_variant

class ColorShader(Shader):
    @classmethod
    def collection_from_dict(cls, obj):
        shaders = []
        for k, v in obj.items():
            name = k
            display_name = v["display_name"]
            description = v["description"]
            if "param_groups" in v:
                parameter_groups = v["param_groups"]
            else:
                parameter_groups = {}

            parameters = Shader._process_parameters(v["params"])

            s = ColorShader(name, display_name, description, parameter_groups, parameters)
            shaders.append(s)

        return shaders

    def __init__(self, name, display_name, description, parameter_groups, parameters):
        self._name = name
        self._display_name = display_name
        self._description = description
        self._parameter_groups = parameter_groups
        self._parameters = parameters

    def __repr__(self) -> str:
        name = self.name
        return f"ColorShader({name=})"

    @property
    def parameters(self):
        return self._parameters