from pathlib import Path

from .PresetRegistry import PresetRegistry
from .ShaderRegistry import ShaderRegistry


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
        self.user_presets_dir = None

        self.shaders_dir = self.resources_dir / "shaders"

        self.shaders = ShaderRegistry(self.shaders_dir)
        self.presets = PresetRegistry(self.builtin_presets_dir, self.user_presets_dir)
