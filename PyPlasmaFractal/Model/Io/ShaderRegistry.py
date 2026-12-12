import json
from pathlib import Path

from Model.Parameter.Shader import (
    BlendShader,
    ColorShader,
    NoiseShader,
    WarpShader,
)
from Model.TypeModel import ShaderType

import logging

class ShaderRegistry:

    def __init__(self, shader_type: ShaderType, shaders_path: Path):
        self._descr_pattern = "*.descr.json"
        self._shader_type = shader_type
        self._path = shaders_path / self._shader_type.value
        self._data = {}
        self._description = None

        self._load_json()

    @property
    def shader_type(self):
        return self._shader_type

    @property
    def shaders(self):
        return self._data

    def _load_json(self):
        if not self._path.exists():
            raise NotADirectoryError(f"Error: could not locate {self._path}")

        for x in self._path.glob(self._descr_pattern):
            data = {}
            with x.open("r") as fin:
                new_data = json.load(fin)

                if self._description is None and "description" in new_data:
                    self._description = new_data["description"]

                if "functions" in new_data:
                    data.update(new_data["functions"])


            match self.shader_type:
                case ShaderType.NOISE:
                    self._data = NoiseShader.collection_from_dict(data)
                case ShaderType.BLEND:
                    self._data = BlendShader.collection_from_dict(data)
                case ShaderType.WARP:
                    self._data = WarpShader.collection_from_dict(data)
                case ShaderType.COLOR:
                    self._data = ColorShader.collection_from_dict(data)
                case _ as unreachable:
                    assert_never(unreachable)

        if len(self._data) == 0:
            raise FileNotFoundError(f"Error: found no files matching pattern {self._descr_pattern} in {self._path}")



        if self._description is None:
            logging.warning(f"Missing description for {self.shader_type}")

    def __len__(self):
        return len(self.shaders)

    def __repr__(self) -> str:
        return f"ShaderRegistry({self.shader_type}: {len(self)})"