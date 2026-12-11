import json
from pathlib import Path

from Model.TypeModel import ShaderFunctionType

import logging

class ShaderRegistry:

    def __init__(self, shader_type: ShaderFunctionType, shaders_path: Path):
        self._descr_pattern = "*.descr.json"
        self._shader_type = shader_type
        self._path = shaders_path / self._shader_type.value
        self._data = {}
        self._description = None

        self._load_json()

    @property
    def shader_type(self):
        return self._shader_type

    def _load_json(self):
        if not self._path.exists():
            raise NotADirectoryError(f"Error: could not locate {self._path}")

        for x in self._path.glob(self._descr_pattern):
            with x.open("r") as fin:
                new_data = json.load(fin)

                if self._description is None and "description" in new_data:
                    self._description = new_data["description"]

                if "functions" in new_data:
                    self._data.update(new_data["functions"])

        if len(self._data) == 0:
            raise FileNotFoundError(f"Error: found no files matching pattern {self._descr_pattern} in {self._path}")

        if self._description is None:
            logging.warning(f"Missing description for {self.shader_type}")
