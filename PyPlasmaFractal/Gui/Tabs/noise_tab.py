from imgui_bundle import imgui

from Gui.Common.common_controls import function_combo
from PyPlasmaFractal.Gui.Common import (
    imgui_helper as ih,
    noise_controls,
)
from PyPlasmaFractal.Model.Params import PlasmaFractalParams
from PyPlasmaFractal.Model.Storage import FunctionRegistry


class NoiseTab:
    """
    Manages the UI controls for adjusting noise-related settings in the plasma fractal visualization.
    """

    def __init__(self, noise_function_registry: FunctionRegistry):

        self.noise_function_registry = noise_function_registry
        self.noise_settings_open = True

    def update(self, params: PlasmaFractalParams):

        with ih.resized_items(-160):
            if ih.collapsing_header("Noise Settings", self, attr='noise_settings_open'):
                if imgui.button("Randomize"):
                    params.randomize_noise()

                noise_controls(params.noise, 'NoiseTab', self.noise_function_registry)
