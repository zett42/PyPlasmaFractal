import json
import math
import random
from pathlib import Path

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

        self._registry = registry[ShaderType.NOISE]
        noise_default = self._registry["perlin_3d"]

        noise_algorithm_desc = "The algorithm used to generate the noise.\nDifferent algorithms produce different patterns."
        speed_desc = "The speed of the noise.\nHigher values result in faster movement of the pattern."
        scale_desc = "The scale of the noise.\nHigher values result in smaller details."
        variance_desc = "The variance of the noise.\nHigher values result in more variation in the pattern."
        octaves_desc = "The number of noise octaves for fractal generation.\nHigher values increase detail but can be computationally intensive."
        gain_desc = "The gain applied to the noise produced in each octave."
        pos_scale_desc = "The position scale applied to each octave."
        rotation_desc = "The rotation applied to each octave."
        time_scale_desc = "The time scaling factor applied to each octave."
        time_offset_increment_desc = "The time offset applied to each octave."
        time_offset_desc = "The initial offset applied to noise generation -- NOT IMPLEMENTED"

        self.algorithm:AlgorithmParameter
        self.speed: FloatParameter
        self.scale: FloatParameter
        # self.variance: FloatParameter
        self.octaves: IntParameter
        self.gain: FloatParameter
        self.position_scale_factor: FloatParameter
        self.rotation_angle_increment: AngleParameter
        self.time_scale_factor: FloatParameter
        self.time_offset_increment: FloatParameter
        self.time_offset: FloatParameter



        self.insert(AlgorithmParameter("algorithm", "Algorithm", noise_algorithm_desc, ShaderType.NOISE, noise_default))
        self.insert(FloatParameter("speed", "Speed", speed_desc, False, 0.01, 10.0, 1.0))
        self.insert(FloatParameter("scale", "Scale", scale_desc, True, 0.01, 100.0, 2.0))
        # self.insert(FloatParameter("variance", "Variance", variance_desc, False, 0.0, 1.0, 0.0))
        self.insert(IntParameter("octaves", "Octaves", octaves_desc, 1, 12, 1))
        self.insert(FloatParameter("gain", "Gain", gain_desc, False, 0.1, 1.0, 0.5))
        self.insert(FloatParameter("position_scale_factor", "Position Scale", pos_scale_desc, False, 0.1, 10.0, 2.0))
        self.insert(AngleParameter("rotation_angle_increment", "Rotation", rotation_desc, True, -math.pi, math.pi, 0.0))
        self.insert(FloatParameter("time_scale_factor", "Time Scale", time_scale_desc, False, 0.1, 2.0, 1.0))
        self.insert(FloatParameter("time_offset_increment", "Time Offset Increment", time_offset_increment_desc, False, 0.0, 20.0, 0.0))
        self.insert(FloatParameter("time_offset", "Time Offset", time_offset_desc, False, 0.0, 100.0, 0.0))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)

class BlendParameters(ParameterGroup):

    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.BLEND]
        blend_default = self._registry["linear"]

        self.algorithm: AlgorithmParameter

        self.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.BLEND, blend_default))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        for param in self:
            param.randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)


class BlurParameters(ParameterGroup):

    def __init__(self, name, display_name):
        super().__init__(name, display_name)

        self.enable:BoolParameter
        self.radius: IntParameter
        self.power: FloatParameter

        self.insert(BoolParameter("enable", "Enable Blur", "", False))
        self.insert(IntParameter("radius", "Radius", "", 1, 16, 2))
        self.insert(FloatParameter("power", "Strength", "", False, 0.1, 20.0, 1.0))


class WarpParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.WARP]

        warp_default = self._registry["offset_deriv"]

        self.offset: Vec2Parameter
        self.algorithm: AlgorithmParameter

        self.insert(Vec2Parameter("offset", "Warp Offset", "", -1, 1, (0, 0)))
        self.insert(AlgorithmParameter("algorithm", "Warp Algorithm", "", ShaderType.WARP, warp_default))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)

class FeedbackParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self.enable: BoolParameter
        self.show_only_warp_noise: BoolParameter

        self.blend: BlendParameters
        self.blur: BlurParameters
        self.noise: NoiseParameters
        self.warp: WarpParameters

        self.insert(BoolParameter("enable", "Enable Feedback", "", False))
        self.insert(BoolParameter("show_only_warp_noise", "Show Only Warp Noise", "", False))

        self.insert(BlendParameters("blend", "Blend", registry))
        self.insert(BlurParameters("blur", "Blur"))
        self.insert(NoiseParameters("noise", "Noise", registry))
        self.insert(WarpParameters("warp", "Warp", registry))

        # self.noise.gain.value = 0.3
        # self.noise.time_offset_increment.value = 12.0


class RecordingParameters:
    def __init__(self):
        pass


class FeedbackColorParameters(ParameterGroup):

    def __init__(self, name, display_name):
        super().__init__(name, display_name)

        self.enable: BoolParameter
        self.hue_shift: FloatParameter
        self.saturation: FloatParameter

        self.insert(BoolParameter("enable", "Enable", "", False))
        self.insert(FloatParameter("hue_shift", "Hue Shift", "", False, -1.0, 1.0, 0.0))
        self.insert(FloatParameter("saturation", "Saturation Adjust", "", False, -1.0, 1.0, 0.0))


class ColorParameters(ParameterGroup):

    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.COLOR]
        colorization_default = self._registry["grayscale"]

        self.brightness: FloatParameter
        self.contrast_steepness: FloatParameter
        self.contrast_midpoint: FloatParameter
        self.algorithm: AlgorithmParameter

        self.feedback: FeedbackColorParameters

        self.insert(FloatParameter("brightness", "Brightness", "", False, 0.0, 2.0, 1.0))
        self.insert(FloatParameter("contrast_steepness", "Contrast", "", False, 0.001, 50.0, 10.0))
        self.insert(FloatParameter("contrast_midpoint", "Contrast Midpoint", "", False, 0.0, 1.0, 0.5))
        # todo: sigmoid contrast plot
        # f(x) = brightness * (1.0 / (1.0 + math.exp(-contrast_steepness * (x - contrast_midpoint))))
        self.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.COLOR, colorization_default))

        self.insert(FeedbackColorParameters("feedback", "Feedback Color Adjust"))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)

class RandomizationParameters:

    def __init__(self):
        pass


class ShaderParameters:
    def __init__(self, registry):
        self._registry = registry
        self._noise = NoiseParameters("noise", "Noise", registry)
        self._feedback = FeedbackParameters("feedback", "Feedback", registry)
        self._color = ColorParameters("color", "Color", registry)
        
        self._randomization = RandomizationParameters()

        self.speed = FloatParameter("speed", "Speed", "", True, 0.01, 10.0, 1.0)
        self.paused = BoolParameter("paused", "Pause", "", False)

    @property
    def noise(self):
        return self._noise

    @property
    def feedback(self):
        return self._feedback

    @property
    def color(self):
        return self._color
    
    @property
    def randomization(self):
        return self._randomization

    def randomize(self):
        self.noise.randomize(self.randomization)
        self.feedback.randomize(self.randomization)
        self.color.randomize(self.randomization)

    def reset(self):
        self.noise.reset()
        self.feedback.reset()
        self.color.reset()
        self.speed.reset()


    def apply_preset(self, preset: dict):
        self.reset()

        # todo: exception handling
        self.speed.value = preset["speed"]

        self.noise.apply_preset(preset)
        self.feedback.apply_preset(preset)
        self.color.apply_preset(preset)



