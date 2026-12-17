import copy
import math
from typing import (
    assert_never,
    assert_type,
)

from Model.Io.ShaderRegistry import ShaderRegistry
from Model.Parameter.Parameter import (
    AlgorithmParameter,
    AngleParameter,
    BoolParameter,
    ColorParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
)
from Model.TypeModel import ShaderType


class NoiseParameters:
    def __init__(self, registry):
        self._noise_registry = registry[ShaderType.NOISE]
        self._cache = {"perlin_3d": copy.deepcopy(self._noise_registry["perlin_3d"])}
        noise_desc = ""
        self._noise_algorithm = AlgorithmParameter("noise_algorithm", "Noise Algorithm", noise_desc, ShaderType.NOISE, self._cache["perlin_3d"])
        self._speed = FloatParameter("speed", "Speed", "", False, 0.01, 10.0, 1.0)
        self._scale = FloatParameter("scale", "Scale", "", True, 0.01, 100.0, 2.0)
        self._variance = FloatParameter("variance", "Variance", "", False, 0.0, 1.0, 0.0)
        self._octaves = IntParameter("octaves", "Octaves", "", 1, 12, 1)
        self._gain = FloatParameter("gain", "Gain", "", False, 0.1, 1.0, 0.5)
        self._position_scale_factor = FloatParameter("position_scale_factor", "Position Scale", "", False, 0.1, 10.0, 2.0)
        self._rotation = AngleParameter("rotation_angle_increment", "Rotation", "", True, -math.pi, math.pi, 0.0)
        self._time_scale = FloatParameter("time_scale_factor", "Time Scale", "", False, 0.1, 2.0, 1.0)
        self._time_offset = FloatParameter("time_offset_increment", "Time Offset", "", False, 0.0, 20.0, 0.0)


    @property
    def noise_algorithm(self):
        return self._noise_algorithm.value

    @noise_algorithm.setter
    def noise_algorithm(self, value):
        if value.name in self._cache:
            self._noise_algorithm = self._cache[value.name]
        else:
            self._cache[value.name] = copy.deepcopy(self._noise_registry[value.name])

    @property
    def gain(self):
        return self._gain

    @gain.setter
    def gain(self, value:float):
        assert_type(value, float)
        self._gain.value = value

    @property
    def time_offset(self):
        return self._time_offset

    @time_offset.setter
    def time_offset(self, value):
        self._time_offset.value = value

class WarpParameters:
    def __init__(self, registry):
        self._warp_registry = registry[ShaderType.WARP]
        self._noise = NoiseParameters(registry)
        self._noise.gain = 0.3
        self._noise.time_offset = 42.0

        self._enable_feedback = BoolParameter("enable_feedback", "Enable Feedback", "", False)
        self._show_only_warp_noise = BoolParameter("show_only_warp_noise", "Show Only Warp Noise", "", False)
        self._enable_blur = BoolParameter("enable_blur", "Enable Blur", "", False)
        self._blur_radius = IntParameter("blur_radius", "Blur Radius", "", 1, 16, 2)
        self._blur_power = FloatParameter("blur_power", "Blur Power", "", False, 0.1, 10.0, 1.0)

        # todo: direction warp and Vec2 parameter

    @property
    def noise(self):
        return self._noise

# class ShaderFunctionParameters:
#
#     @classmethod
#     def from_dict(cls, shader_type, registry, data):
#         parameters = ShaderFunctionParameters._process_parameters(shader_type.name, data)
#         params = ShaderFunctionParameters(shader_type, registry, parameters)
#         return params
#
#     @staticmethod
#     def _process_parameter(parameter_dict):
#         match parameter_dict["param_type"]:
#             case "int":
#                 return IntParameter.from_dict(parameter_dict)
#             case "float":
#                 return FloatParameter.from_dict(parameter_dict)
#             case "angle":
#                 return AngleParameter.from_dict(parameter_dict)
#             case "color":
#                 return ColorParameter.from_dict(parameter_dict)
#             case "function":
#                 return AlgorithmParameter.from_dict(parameter_dict)
#             case _ as unreachable:
#                 assert_never(unreachable)
#
#     @staticmethod
#     def _process_parameters(group_name, params):
#         parameters = ParameterGroup(group_name)
#
#         for x in params:
#             if "params" in x:
#                 group_name = x["display_name"]
#                 group_params = ShaderFunctionParameters._process_parameters(group_name, x["params"])
#                 parameters.insert(group_params)
#             else:
#                 param = ShaderFunctionParameters._process_parameter(x)
#                 parameters.insert(param)
#
#         return parameters
#
#     def __init__(self, shader_type, registry: ShaderRegistry, parameters):
#         self._registry = registry
#         self._shader_type = shader_type
#         self._parameters = parameters
#         self._cache = {}
#
#     def resolve(self):
#         for param in self._parameters:
#             if param.type_name == "function":
#                 shader = self._registry[param.function_type][param.value]
#                 if param.function_type is not self._shader_type:
#                     self._add_foreign_parameters(param.display_name, param.function_type)
#                     foreign_params = ParameterGroup(param.display_name)
