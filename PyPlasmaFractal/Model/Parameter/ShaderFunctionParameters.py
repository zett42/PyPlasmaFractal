
import math



from Model.Parameter.Parameter import (
    AlgorithmParameter,
    AngleParameter,
    BoolParameter,
    ColorParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
    Vec2,
    Vec2Parameter,
)
from Model.TypeModel import ShaderType

class NoiseParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._noise_registry = registry[ShaderType.NOISE]
        noise_default = self._noise_registry["perlin_3d"]

        noise_algorithm_desc = "The algorithm used to generate the noise.\nDifferent algorithms produce different patterns."
        speed_desc = "The speed of the noise.\nHigher values result in faster movement of the pattern."
        scale_desc = "The scale of the noise.\nHigher values result in smaller details."
        variance_desc = "The variance of the noise.\nHigher values result in more variation in the pattern."
        octaves_desc = "The number of noise octaves for fractal generation.\nHigher values increase detail but can be computationally intensive."
        gain_desc = "The gain applied to the noise produced in each octave."
        pos_scale_desc = "The position scale applied to each octave."
        rotation_desc = "The rotation applied to each octave."
        time_scale_desc = "The time scaling factor applied to each octave."
        time_offset_desc = "The time offset applied to each octave."

        self.insert(AlgorithmParameter("noise_algorithm", "Algorithm", noise_algorithm_desc, ShaderType.NOISE, noise_default))
        self.insert(FloatParameter("speed", "Speed", speed_desc, False, 0.01, 10.0, 1.0))
        self.insert(FloatParameter("scale", "Scale", scale_desc, True, 0.01, 100.0, 2.0))
        self.insert(FloatParameter("variance", "Variance", variance_desc, False, 0.0, 1.0, 0.0))
        self.insert(IntParameter("octaves", "Octaves", octaves_desc, 1, 12, 1))
        self.insert(FloatParameter("gain", "Gain", gain_desc, False, 0.1, 1.0, 0.5))
        self.insert(FloatParameter("position_scale_factor", "Position Scale", pos_scale_desc, False, 0.1, 10.0, 2.0))
        self.insert(AngleParameter("rotation_angle_increment", "Rotation", rotation_desc, True, -math.pi, math.pi, 0.0))
        self.insert(FloatParameter("time_scale_factor", "Time Scale", time_scale_desc, False, 0.1, 2.0, 1.0))
        self.insert(FloatParameter("time_offset_increment", "Time Offset", time_offset_desc, False, 0.0, 20.0, 0.0))

class FeedbackParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._warp_registry = registry[ShaderType.WARP]
        self._blend_registry = registry[ShaderType.BLEND]

        warp_default = self._warp_registry["offset_deriv"]
        blend_default = self._blend_registry["linear"]

        self.insert(BoolParameter("enable_feedback", "Enable Feedback", "", False))
        self.insert(BoolParameter("show_only_warp_noise", "Show Only Warp Noise", "", False))

        blend_params = ParameterGroup("blend_parameters", "Blend")
        blend_params.insert(AlgorithmParameter("blend_algorithm", "Algorithm", "", ShaderType.BLEND, blend_default))
        self.insert(blend_params)

        blur_params = ParameterGroup("blur_parameters", "Blur")
        blur_params.insert(BoolParameter("enable_blur", "Enable Blur", "", False))
        blur_params.insert(IntParameter("blur_radius", "Radius", "", 1, 16, 2))
        blur_params.insert(FloatParameter("blur_power", "Strength", "", False, 0.1, 20.0, 1.0))
        self.insert(blur_params)

        # todo: direction warp and Vec2 parameter
        offset = ParameterGroup("warp_offset_parameters", "Warp Offset")
        offset.insert(Vec2Parameter("warp_offset", "Warp Offset", "", -1, 1, (0, 0)))
        self.insert(offset)

        self.insert(NoiseParameters(f"noise", f"{display_name} Noise", registry))

        warp = ParameterGroup("warp_parameters", "Warp")
        warp.insert(AlgorithmParameter("warp_algorithm", "Warp Algorithm", "", ShaderType.WARP, warp_default))

        # noinspection unresolved-references
        self.noise.gain = 0.3
        # noinspection unresolved-references
        self.noise.time_offset = 42.0


class RecordingParameters:
    def __init__(self):
        pass

class ColorParameters:
    def __init__(self):
        pass

class RandomizationParameters:
    def __init__(self):
        pass

class ShaderParameters:
    def __init__(self, registry):
        self._noise = NoiseParameters("noise", "Noise", registry)
        self._warp = FeedbackParameters("warp", "Warp", registry)

    @property
    def noise(self):
        return self._noise

    @property
    def warp(self):
        return self._warp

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
