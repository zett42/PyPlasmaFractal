import math
import random

from PyPlasmaFractal.mylib.config.function_registry import *
from PyPlasmaFractal.mylib.config.serializable_config import SerializableConfig
from PyPlasmaFractal.mylib.named_tuples import Vec2
from PyPlasmaFractal.mylib.noise.fractal_noise_params import FractalNoiseParams
from PyPlasmaFractal.plasma_fractal_types import ShaderFunctionType


def _random_color():
    return [
        random.uniform(0, 1),
        random.uniform(0, 1),
        random.uniform(0, 1),
        random.uniform(0, 1),
    ]


def _random_bool():
    return bool(random.getrandbits(1))


def _randomize_param(param_range):
    # int, float, color, angle, noise_algorithm, fractal_noise_params
    match param_range.type.name:
        case "int":
            return random.randint(param_range.min, param_range.max)
        case "float":
            return random.uniform(param_range.min, param_range.max)
        case "color":
            return _random_color()
        case "angle":
            return random.uniform(param_range.min, param_range.max)
        case _:
            raise TypeError(f"unexpected parameter type {param_range.type.name}")


class PlasmaFractalParams(SerializableConfig):
    """
    Represents the parameters for a plasma fractal.
    This class stores various attributes that define the settings for a plasma fractal.
    """

    SPEED_MIN = 0.01
    SPEED_MAX = 10.0

    SCALE_MIN = 0.01
    SCALE_MAX = 100.0

    VARIANCE_MIN = 0.0
    VARIANCE_MAX = 1.0

    NUM_OCTAVES_MIN = 1
    NUM_OCTAVES_MAX = 12

    OCTAVE_GAIN_MIN = 0.1
    OCTAVE_GAIN_MAX = 1.0

    OCTAVE_POSITION_SCALE_MIN = 0.1
    OCTAVE_POSITION_SCALE_MAX = 10.0

    OCTAVE_ROTATION_MIN = -math.pi
    OCTAVE_ROTATION_MAX = math.pi

    OCTAVE_TIME_SCALE_MIN = 0.1
    OCTAVE_TIME_SCALE_MAX = 2.0

    OCTAVE_TIME_OFFSET_MIN = 0.0
    OCTAVE_TIME_OFFSET_MAX = 20.0

    def __init__(self, shader_function_registries: Dict[ShaderFunctionType, FunctionRegistry]):
        super().__init__()

        # Initialize private variables (not serialized)
        self._shader_function_registries = shader_function_registries
        self._noise_function_registry = shader_function_registries[ShaderFunctionType.NOISE]
        self._blend_function_registry = shader_function_registries[ShaderFunctionType.BLEND]
        self._warp_function_registry = shader_function_registries[ShaderFunctionType.WARP]
        self._color_function_registry = shader_function_registries[ShaderFunctionType.COLOR]

        # Initialize general settings
        self.speed = 1.0

        # Initialize basic noise parameters
        self.noise = FractalNoiseParams()
        self.noise.noise_algorithm = self._noise_function_registry.get_function_keys()[0]

        # Initialize warp noise parameters, with some different defaults
        self.warp_noise = FractalNoiseParams()
        self.warp_noise.noise_algorithm = self._noise_function_registry.get_function_keys()[0]
        self.warp_noise.gain = 0.3
        self.warp_noise.time_offset = 42.0  # Use different time offset, to ensure different appearance

        # Output settings for noise
        self.brightness = 1.0
        self.contrast_steepness = 10.0
        self.contrast_midpoint = 0.5

        # FEEDBACK

        self.enable_feedback = False
        self.show_only_warp_noise = False

        # Feedback blend function settings
        self.feedback_function = self._blend_function_registry.get_function_keys()[0]  # Default to first function
        self.feedback_params = self._blend_function_registry.get_all_param_defaults()

        # Feedback color adjust settings
        self.enable_feedback_color_adjust = False
        self.feedback_hue_shift = 0.0
        self.feedback_saturation = 0.0

        # Feedback blur settings
        self.enable_feedback_blur = False
        self.feedback_blur_radius = 2
        self.feedback_blur_radius_power = 1.0

        # Warp settings for feedback
        self.warp_function = self._warp_function_registry.get_function_keys()[0]  # Default to first function
        self.warp_params = self._warp_function_registry.get_all_param_defaults()

        # COLOR
        self.color_function = self._color_function_registry.get_function_keys()[0]  # Default to first function
        self.color_params = self._color_function_registry.get_all_param_defaults()

        # Directional warp settings
        self.directional_warp = Vec2(0.0, 0.0)

    def get_current_feedback_blend_function_info(self) -> FunctionInfo:
        """ Return the current blend function info. """
        return self._blend_function_registry.get_function_info(self.feedback_function)

    def get_current_warp_function_info(self) -> FunctionInfo:
        """ Return the current warp function info. """
        return self._warp_function_registry.get_function_info(self.warp_function)

    def get_current_color_function_info(self) -> FunctionInfo:
        """ Return the current color function info. """
        return self._color_function_registry.get_function_info(self.color_function)

    def get_current_feedback_params(self) -> List[Any]:
        """Get ordered parameter values for GLSL function call."""
        return list(self.feedback_params[self.feedback_function].values())

    def get_current_warp_params(self) -> List[Any]:
        """Get ordered parameter values for GLSL function call."""
        return list(self.warp_params[self.warp_function].values())

    def get_current_color_params(self) -> List[Any]:
        """Get ordered parameter values for GLSL function call."""
        return list(self.color_params[self.color_function].values())

    def apply_defaults(self) -> None:
        """ Reset all attributes to their default values. """
        self.__init__(self._shader_function_registries)

    def randomize(self):
        # self.speed = random.uniform(PlasmaFractalParams.SPEED_MIN, PlasmaFractalParams.SPEED_MAX)
        self.randomize_noise()
        self.randomize_feedback()
        self.randomize_color()

    def _randomize_noise(self, noise: FractalNoiseParams):
        noise.noise_algorithm = random.choice(self._noise_function_registry.get_function_keys())
        noise.speed = random.uniform(PlasmaFractalParams.SPEED_MIN, PlasmaFractalParams.SPEED_MAX)
        noise.scale = random.uniform(PlasmaFractalParams.SCALE_MIN, PlasmaFractalParams.SCALE_MAX)
        noise.variance = random.uniform(PlasmaFractalParams.VARIANCE_MIN, PlasmaFractalParams.VARIANCE_MAX)
        noise.octaves = random.randint(PlasmaFractalParams.NUM_OCTAVES_MIN, PlasmaFractalParams.NUM_OCTAVES_MAX)
        noise.gain = random.uniform(PlasmaFractalParams.OCTAVE_GAIN_MIN, PlasmaFractalParams.OCTAVE_GAIN_MAX)
        noise.position_scale_factor = random.uniform(
            PlasmaFractalParams.OCTAVE_POSITION_SCALE_MIN, PlasmaFractalParams.OCTAVE_POSITION_SCALE_MAX
        )
        noise.rotation_angle_increment = random.uniform(
            PlasmaFractalParams.OCTAVE_ROTATION_MIN, PlasmaFractalParams.OCTAVE_ROTATION_MAX
        )
        noise.time_scale_factor = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_SCALE_MIN, PlasmaFractalParams.OCTAVE_TIME_SCALE_MAX
        )
        noise.time_offset_increment = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_OFFSET_MIN, PlasmaFractalParams.OCTAVE_TIME_OFFSET_MAX
        )

    def randomize_noise(self):
        self._randomize_noise(self.noise)

    def randomize_feedback(self):
        # self.show_only_warp_noise = _random_bool()

        self.feedback_function = random.choice(self._blend_function_registry.get_function_keys())

        self.enable_feedback_blur = _random_bool()
        self.feedback_blur_radius = random.randint(1, 16)
        self.feedback_blur_radius_power = random.uniform(0.01, 20.0)

        self.directional_warp = Vec2(random.uniform(-0.01, 0.01), random.uniform(-0.01, 0.01))

        for function, params in self._blend_function_registry.get_all_param_ranges().items():
            for name, param_range in params.items():
                self.feedback_params[function][name] = _randomize_param(param_range)

        self._randomize_noise(self.warp_noise)

        for function, params in self._warp_function_registry.get_all_param_ranges().items():
            for name, param_range in params.items():
                self.warp_params[function][name] = _randomize_param(param_range)

    def randomize_feedback_old(self):
        # self.enable_feedback = _random_bool()

        # if self.enable_feedback:
        self.show_only_warp_noise = _random_bool()

        self.feedback_function = random.choice(self._blend_function_registry.get_function_keys())

        params = self.feedback_params
        params["linear"]["alpha"] = random.uniform(0, 1)
        params["additive"]["alpha"] = random.uniform(0, 1)
        params["sigmoid"]["alpha"] = random.uniform(0, 1)

        self.enable_feedback_blur = _random_bool()
        if self.enable_feedback_blur:
            self.feedback_blur_radius = random.randint(1, 16)
            self.feedback_blur_radius_power = random.uniform(0.01, 20.0)

        # todo: direction warp
        # offset x [-0.01, 0.01]
        # offset y [-0.01, 0.01]

        # warp noise settings: noise
        self._randomize_noise(self.warp_noise)

        # warp function settings:
        params = self.warp_params

        param = params["offset_deriv"]
        param["amplitude"] = random.uniform(0, 1)
        param["isolation_factor"] = random.uniform(0, 10)
        param["isolation_midpoint"] = random.uniform(0, 1)
        param["angle"] = random.uniform(-math.pi, math.pi)
        param["angle_modulation"] = random.uniform(-1, 1)

        params["offset"]["amplitude"] = random.uniform(0, 1)

        param = params["polar"]
        param["radial_strength"] = random.uniform(0, 1)
        param["rotation_factor"] = random.uniform(0, 1)

        param = params["kaleidoscope"]
        param["strength"] = random.uniform(-3, 3)
        param["sharpness"] = random.uniform(0.1, 10)
        param["distortion"] = random.uniform(0, 10)
        param["rotation"] = random.uniform(-math.pi, math.pi)
        param["noise_rotation"] = random.uniform(-math.pi, math.pi)
        param["border_size"] = random.uniform(0, 1)
        param["border_fade"] = random.uniform(0.1, 0.5)

        param = params["swirl"]
        param["radial_strength"] = random.uniform(0, 1)
        param["swirl_strength"] = random.uniform(0, 1)
        param["isolation_factor"] = random.uniform(0, 1)

        param = params["swirl_sigmoid"]
        param["radial_strength"] = random.uniform(0, 1)
        param["swirl_strength"] = random.uniform(0, 1)
        param["transition_sharpness"] = random.uniform(0, 1)
        param["transition_point"] = random.uniform(0, 1)

        param = params["swirl_sigmoid_distorted"]
        param["radial_strength"] = random.uniform(0, 1)
        param["swirl_strength"] = random.uniform(0, 1)
        param["transition_sharpness"] = random.uniform(0, 1)
        param["transition_point"] = random.uniform(0, 1)
        param["error_scale"] = random.uniform(0, 1)
        param["error_threshold"] = random.uniform(0, 1)
        param["error_midpoint"] = random.uniform(0, 1)
        param["error_strength"] = random.uniform(0, 1)
        param["error_speed"] = random.uniform(0, 1)

        param = params["swirl_hue"]
        param["radial_strength"] = random.uniform(0, 1)
        param["swirl_strength"] = random.uniform(0, 1)
        param["isolation_factor"] = random.uniform(0, 1)
        param["hue"] = _random_color()
        param["hue_range"] = random.uniform(0, 1)
        param["hue_base_factor"] = random.uniform(0, 1)

    def randomize_color(self):
        self.color_function = random.choice(self._color_function_registry.get_function_keys())

        # grayscale -- nothing to configure

        param = self.color_params["gradient2"]
        param["start_color"] = _random_color()
        param["end_color"] = _random_color()

        param = self.color_params["gradient3"]
        param["start_color"] = _random_color()
        param["mid_color"] = _random_color()
        param["end_color"] = _random_color()
        param["mid_position"] = random.uniform(0, 1)

        param = self.color_params["gradient2_noise"]
        param["start_color"] = _random_color()
        param["end_color"] = _random_color()
        param["hue_shift_factor"] = random.uniform(0, 10)
        param["noise_speed"] = random.uniform(PlasmaFractalParams.SPEED_MIN, PlasmaFractalParams.SPEED_MAX)
        param["noise_scale"] = random.uniform(PlasmaFractalParams.SCALE_MIN, PlasmaFractalParams.SCALE_MAX)
        param["noise_octaves"] = random.randint(
            PlasmaFractalParams.NUM_OCTAVES_MIN, PlasmaFractalParams.NUM_OCTAVES_MAX
        )
        param["noise_gain"] = random.uniform(PlasmaFractalParams.OCTAVE_GAIN_MIN, PlasmaFractalParams.OCTAVE_GAIN_MAX)
        param["noise_position_scale_factor"] = random.uniform(
            PlasmaFractalParams.OCTAVE_POSITION_SCALE_MIN, PlasmaFractalParams.OCTAVE_POSITION_SCALE_MAX
        )
        param["noise_rotation_angle_increment"] = random.uniform(
            PlasmaFractalParams.OCTAVE_ROTATION_MIN, PlasmaFractalParams.OCTAVE_ROTATION_MAX
        )
        param["noise_time_scale_factor"] = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_SCALE_MIN, PlasmaFractalParams.OCTAVE_TIME_SCALE_MAX
        )
        param["noise_time_offset_increment"] = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_OFFSET_MIN, PlasmaFractalParams.OCTAVE_TIME_OFFSET_MAX
        )

        param = self.color_params["gradient3_noise"]
        param["start_color"] = _random_color()
        param["end_color1"] = _random_color()
        param["end_color2"] = _random_color()
        param["end_color3"] = _random_color()
        param["noise_speed"] = random.uniform(PlasmaFractalParams.SPEED_MIN, PlasmaFractalParams.SPEED_MAX)
        param["noise_scale"] = random.uniform(PlasmaFractalParams.SCALE_MIN, PlasmaFractalParams.SCALE_MAX)
        param["noise_octaves"] = random.randint(
            PlasmaFractalParams.NUM_OCTAVES_MIN, PlasmaFractalParams.NUM_OCTAVES_MAX
        )
        param["noise_gain"] = random.uniform(PlasmaFractalParams.OCTAVE_GAIN_MIN, PlasmaFractalParams.OCTAVE_GAIN_MAX)
        param["noise_position_scale_factor"] = random.uniform(
            PlasmaFractalParams.OCTAVE_POSITION_SCALE_MIN, PlasmaFractalParams.OCTAVE_POSITION_SCALE_MAX
        )
        param["noise_rotation_angle_increment"] = random.uniform(
            PlasmaFractalParams.OCTAVE_ROTATION_MIN, PlasmaFractalParams.OCTAVE_ROTATION_MAX
        )
        param["noise_time_scale_factor"] = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_SCALE_MIN, PlasmaFractalParams.OCTAVE_TIME_SCALE_MAX
        )
        param["noise_time_offset_increment"] = random.uniform(
            PlasmaFractalParams.OCTAVE_TIME_OFFSET_MIN, PlasmaFractalParams.OCTAVE_TIME_OFFSET_MAX
        )

        if self.enable_feedback:
            self.enable_feedback_color_adjust = _random_bool()

            if self.enable_feedback_color_adjust:
                self.feedback_hue_shift = random.uniform(-1, 1)
                self.feedback_saturation = random.uniform(-1, 1)
