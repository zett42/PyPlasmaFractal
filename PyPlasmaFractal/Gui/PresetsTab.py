from imgui_bundle import (
    imgui,
    imgui_ctx,
)

from Model.Io.PresetRegistry import PresetRegistry
from Model.Parameter.ShaderFunctionParameters import ShaderParameters


class PresetsTab:
    def __init__(self, presets, params):
        self.presets = presets
        self.params = params

        self.index = 0
        self.key = presets.keys()[0]

    def show(self):
        with imgui_ctx.begin_list_box("##presets") as lb_presets:
            if lb_presets:
                for n, item in enumerate(self.presets.keys()):
                    clicked, _ = imgui.selectable(item, (n == self.index))

                    if clicked:
                        self.index = n
                        self.key = item

        if imgui.button("Load"):
            self.params.apply_preset(self.presets[self.key])