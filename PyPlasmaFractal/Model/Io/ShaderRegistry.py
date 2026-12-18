import json
import logging
from pathlib import Path
from typing import (
    assert_never,
    assert_type,
)

from Model.Parameter.Parameter import (
    AlgorithmParameter,
    AngleParameter,
    ColorParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
)
from Model.Parameter.Shader import (
    Shader,
)
from Model.TypeModel import (
    ParamRange,
    ShaderType,
)


def deep_update(dst: dict, src: dict):
    assert_type(dst, dict)
    assert_type(src, dict)

    for k, v in src.items():
        if k not in dst:
            dst[k] = v
        else:
            if isinstance(v, dict):
                deep_update(dst[k], v)
            elif isinstance(v, list):
                dst[k].extend(v)
            else:
                dst[k] = v


class ShaderRegistry:

    def __init__(self, shaders_path: Path):
        self._descr_pattern = "*.descr.json"
        self._path = shaders_path

        self._data = {}
        self._parameters = {}

        self._load_json()

    @property
    def shaders(self):
        return self._data

    def __getitem__(self, item):
        return self.shaders[item]

    def _load_json(self):
        if not self._path.exists():
            raise NotADirectoryError(f"Error: could not locate {self._path}")

        data = {}

        for file in self._path.rglob(self._descr_pattern):
            logging.info(f"Processing {file}")
            with file.open("r") as fin:
                new_data = json.load(fin)

                # for k, v in new_data.items():
                deep_update(data, new_data)

                # handle updating descriptions
                # for k, v in new_data["description"].items():  
                #     key = k.upper()
                #     if descriptions[ShaderType[key]] is None:
                #         descriptions[ShaderType[key]] = v

                # for k, v in new_data["functions"].items():
                #     key = k.upper()
                #     shader_type = ShaderType[key]
                #     for shader_def in v:
                #         new_shader = Shader[shader_type].from_dict(shader_def)
                #         self._data[shader_type].insert(new_shader)

        # for k, v in self._data.items():
        #     v.description = descriptions[k]

        if len(data) == 0:
            raise FileNotFoundError(f"Error: found no files matching pattern {self._descr_pattern} in {self._path}")

        for x in ShaderType:
            registry_dict = data["functions"][x.value]
            registry_description = data["description"][x.value]
            self._data[x] = ShaderFunctionRegistry.from_dict(x, registry_dict, registry_description)

    def __len__(self):
        return sum(len(s) for s in self.shaders.values())

    def __repr__(self) -> str:
        sizes = {k.name: len(v) for k, v in self.shaders.items()}
        return f"ShaderRegistry({sizes})"


class ShaderFunctionRegistry:

    @classmethod
    def from_dict(cls, shader_type, data, description):
        registry = ShaderFunctionRegistry(shader_type, description)
        for shader_def in data:
            shader = Shader[shader_type].from_dict(shader_def)
            registry.insert(shader)

        return registry

    def __init__(self, shader_type: ShaderType, description):
        self._parameters = ParameterGroup(f"{shader_type.value}_registry", f"{shader_type.value.capitalize()} Registry")
        self._shader_type = shader_type
        self._functions = []
        self._mapping = {}
        self._default = None
        self._description = description
        self._selected = None

    def __getitem__(self, key):
        try:
            return self._mapping[key]
        except KeyError:
            raise KeyError(key)

    def __contains__(self, item):
        if isinstance(item, str):
            return item in self._mapping
        else:
            return item in self._functions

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
            self._selected = value

    def shader_type(self):
        return self._shader_type

    @property
    def parameters(self):
        return self._parameters

    @property
    def default(self):
        return self._default

    @property
    def selected(self):
        return self._selected

    @selected.setter
    def selected(self, value):
        if value in self:
            if isinstance(value, str):
                self._selected = self[value]
            else:
                self._selected = value
        else:
            raise ValueError(f"{value} not a function")

    def get_default_parameters(self):
        return {x.name: x.default() for x in self}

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
