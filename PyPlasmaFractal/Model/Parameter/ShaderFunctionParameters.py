import math

from Model.Parameter.Parameter import (
    AlgorithmParameter,
    AngleParameter,
    BoolParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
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

        self.insert(AlgorithmParameter("algorithm", "Algorithm", noise_algorithm_desc, ShaderType.NOISE, noise_default))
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

        self.insert(BoolParameter("enable", "Enable Feedback", "", False))
        self.insert(BoolParameter("show_only_warp_noise", "Show Only Warp Noise", "", False))

        blend_params = ParameterGroup("blend", "Blend")
        blend_params.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.BLEND, blend_default))
        self.insert(blend_params)

        blur_params = ParameterGroup("blur", "Blur")
        blur_params.insert(BoolParameter("enable", "Enable Blur", "", False))
        blur_params.insert(IntParameter("radius", "Radius", "", 1, 16, 2))
        blur_params.insert(FloatParameter("power", "Strength", "", False, 0.1, 20.0, 1.0))
        self.insert(blur_params)

        self.insert(NoiseParameters("noise", f"{display_name} Noise", registry))

        warp = ParameterGroup("warp", "Warp")
        warp.insert(Vec2Parameter("offset", "Warp Offset", "", -1, 1, (0, 0)))
        warp.insert(AlgorithmParameter("algorithm", "Warp Algorithm", "", ShaderType.WARP, warp_default))
        self.insert(warp)

        # noinspection unresolved-references
        self.noise.gain.value = 0.3
        # noinspection unresolved-references
        self.noise.time_offset_increment.value = 42.0


class RecordingParameters:
    def __init__(self):
        pass

class ColorParameters(ParameterGroup):

    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._color_registry = registry[ShaderType.COLOR]
        colorization_default = self._color_registry["grayscale"]

        basic = ParameterGroup("basic", "Basic Settings")
        basic.insert(FloatParameter("brightness", "Brightness", "", False, 0.0, 2.0, 1.0))
        basic.insert(FloatParameter("contrast_steepness", "Contrast", "", False, 0.001, 50.0, 10.0))
        basic.insert(FloatParameter("contrast_midpoint", "Contrast Midpoint", "", False, 0.0, 1.0, 0.5))
        self.insert(basic)

        # todo: sigmoid contrast plot
        # f(x) = brightness * (1.0 / (1.0 + math.exp(-contrast_steepness * (x - contrast_midpoint))))

        #colorization = ParameterGroup("colorization_parameters", "Colorization Settings")
        self.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.COLOR, colorization_default))
        #self.insert(colorization)

        feedback = ParameterGroup("feedback", "Feedback Color Settings")
        feedback.insert(BoolParameter("enable_color_adjust", "Enable Color Adjustment", "", False))
        feedback.insert(FloatParameter("hue_shift", "Hue Shift", "", False, -1.0, 1.0, 0.0))
        feedback.insert(FloatParameter("saturation", "Saturation Adjust", "", False, -1.0, 1.0, 0.0))
        self.insert(feedback)


class RandomizationParameters:
    def __init__(self):
        pass

class ShaderParameters:
    def __init__(self, registry):
        self._noise = NoiseParameters("noise", "Noise", registry)
        self._feedback = FeedbackParameters("feedback", "Feedback", registry)
        self._color = ColorParameters("color", "Color", registry)

        self.speed = FloatParameter("speed", "Speed", "", True, 0.01, 10.0, 1.0)
        self.paused = BoolParameter("animation_paused", "Pause", "", False)

    @property
    def noise(self):
        return self._noise

    @property
    def feedback(self):
        return self._feedback

    @property
    def color(self):
        return self._color

    def randomize(self):
        print("ShaderParameters.randomize()")

    def reset(self):
        print("ShaderParamters.reset()")