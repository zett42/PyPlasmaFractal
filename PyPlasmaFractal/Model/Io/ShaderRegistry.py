import json
from pathlib import Path

from Model.Parameter.Shader import (
    Shader,
)
from Model.TypeModel import (
    ParamRange,
    ShaderType,
)


class ShaderFunctionRegistry:
    def __init__(self, shader_type: ShaderType):
        self._shader_type = shader_type
        self._functions = []
        self._mapping = {}
        self._default = None
        self._description = None

    def __getitem__(self, key):
        try:
            return self._mapping[key]
        except KeyError:
            raise KeyError(key)

    def __len__(self):
        return len(self._functions)

    def __repr__(self) -> str:
        return f"ShaderFunctionRegistry({self.shader_type}: {len(self)})"

    @property
    def functions(self):
        return self._functions

    def keys(self):
        return self._mapping.keys()

    def __iter__(self):
        yield from self._functions

    def insert(self, value: Shader):
        self._functions.append(value)
        self._mapping[value.name] = value
        if len(self) == 1:
            self._default = value

    def shader_type(self):
        return self._shader_type

    @property
    def default(self):
        return self._default

    def get_default_parameters(self):
        return {x.name: x.defaults() for x in self}

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        self._description = value

    def get_all_param_ranges(self):
        return {func.name: {
            param.name: ParamRange(param.min, param.max, param.type_name) if param.type_name != "color" else ParamRange(
                0, 1, param.type_name
            ) for param in func.parameters} for func in self}


class ShaderRegistry:

    def __init__(self, shaders_path: Path):
        self._descr_pattern = "*.descr.json"
        self._path = shaders_path

        self._data = {e: ShaderFunctionRegistry(e) for e in ShaderType}

        self._load_json()

    @property
    def shaders(self):
        return self._data

    def __getitem__(self, item):
        return self.shaders[item]

    def _load_json(self):
        if not self._path.exists():
            raise NotADirectoryError(f"Error: could not locate {self._path}")

        descriptions = {e: None for e in ShaderType}

        for file in self._path.rglob(self._descr_pattern):

            with file.open("r") as fin:
                new_data = json.load(fin)

                # handle updating descriptions
                for k, v in new_data["description"].items():
                    key = k.upper()
                    if descriptions[ShaderType[key]] is None:
                        descriptions[ShaderType[key]] = v

                for k, v in new_data["functions"].items():
                    key = k.upper()
                    shader_type = ShaderType[key]
                    for shader_def in v:
                        new_shader = Shader[shader_type].from_dict(shader_def)
                        self._data[shader_type].insert(new_shader)

        for k, v in self._data.items():
            v.description = descriptions[k]

        if len(self._data) == 0:
            raise FileNotFoundError(f"Error: found no files matching pattern {self._descr_pattern} in {self._path}")

    def __len__(self):
        return sum(len(s) for s in self.shaders.values())

    def __repr__(self) -> str:
        sizes = {k.name: len(v) for k, v in self.shaders.items()}
        return f"ShaderRegistry({sizes})"
