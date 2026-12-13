import json
from pathlib import Path
from typing import assert_never

from Model.Parameter.Shader import (
    BlendShader,
    ColorShader,
    NoiseShader,
    Shader,
    WarpShader,
)
from Model.TypeModel import ShaderType

import logging

class ShaderRegistry:

    def __init__(self, shaders_path: Path):
        self._descr_pattern = "*.descr.json"
        self._path = shaders_path
        self._data = {}
        self._description = None
        self._data = {e:[] for e in ShaderType}
        self._descriptions = {e:None for e in ShaderType}

        self._load_json()

    @property
    def shaders(self):
        return self._data

    def __getitem__(self, item):
        return self.shaders[item]

    def _load_json(self):
        if not self._path.exists():
            raise NotADirectoryError(f"Error: could not locate {self._path}")

        for file in self._path.rglob(self._descr_pattern):
            data = {}
            with file.open("r") as fin:
                new_data = json.load(fin)

                # handle updating descriptions
                for k,v in new_data["description"].items():
                    key = k.upper()
                    if self._descriptions[ShaderType[key]] is None:
                        self._descriptions[ShaderType[key]] = v

                for k,v in new_data["functions"].items():
                    key = k.upper()
                    shader_type = ShaderType[key]
                    for shader_def in v:
                        self._data[shader_type].append(Shader[shader_type].from_dict(shader_def))


                #     match ShaderType[k]:
                #         case ShaderType.NOISE:
                #             cls = NoiseShader
                #             self._data[ShaderType.NOISE].extend(NoiseShader.collection_from_dict(v))
                #         case ShaderType.BLEND:
                #             cls = BlendShader
                #             self._data[ShaderType.BLEND].extend(BlendShader.collection_from_dict(data))
                #         case ShaderType.WARP:
                #             cls = WarpShader
                #             self._data[ShaderType.WARP].extend(WarpShader.collection_from_dict(data))
                #         case ShaderType.COLOR:
                #
                #             self._data[ShaderType.COLOR].extend(ColorShader.collection_from_dict(data))
                #         case _ as unreachable:
                #             assert_never(unreachable)
                #
                #     shader =
                #
                # if "functions" in new_data:
                #     data.update(new_data["functions"])




        if len(self._data) == 0:
            raise FileNotFoundError(f"Error: found no files matching pattern {self._descr_pattern} in {self._path}")

    def __len__(self):
        return sum(len(s) for s in self.shaders.values())

    def __repr__(self) -> str:
        sizes = {k.name:len(v) for k,v in self.shaders.items()}
        return f"ShaderRegistry({sizes})"