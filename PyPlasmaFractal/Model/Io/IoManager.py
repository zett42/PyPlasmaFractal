
from pathlib import Path

from .ShaderRegistry import ShaderRegistry
from Model.TypeModel import ShaderFunctionType


class IoManager:
    # class that handles all filesystem operations

    def __init__(self):
        # types of things we'll read or write:
        # * configs
        #   * presets
        #   * fractal_config.json
        # * shaders
        # * shader descriptions
        # * fonts
        # * videos
        # * images

        # todo: make this work better with the possibility of running the program from different places
        self.root_dir = Path(".").resolve()

        self.resources_dir = self.root_dir / "resources"
        self.fonts_dir = self.resources_dir / "fonts"
        self.builtin_presets_dir = self.resources_dir / "presets"
        self.shaders_dir = self.resources_dir / "shaders"

        self._data = {e: ShaderRegistry(e, self.shaders_dir) for e in ShaderFunctionType}

        for s_type, func in self._data.items():
            print(s_type)
            for func_name, params in func._data.items():
                print("  ", func_name)
                print("    ", params)

            print()

        print()