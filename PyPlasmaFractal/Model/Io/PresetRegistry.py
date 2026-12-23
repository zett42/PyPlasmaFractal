import json
from pathlib import Path

class PresetRegistry:
    def __init__(self, builtin_presets_dir: Path, user_presets_dir: Path):
        self.builtin_presets_dir = builtin_presets_dir
        self.user_presets_dir = user_presets_dir

        self.builtin = {}
        self.user = {}

        for x in builtin_presets_dir.rglob("*.json"):
            self.builtin[x.stem] = x

        # todo: user presets

    def __getitem__(self, key: str):
        # todo: how should we handle a user preset with the same name as a builtin?
        if key in self.user:
            return self.user[key]
        elif key in self.builtin:
            return self.builtin[key]
        else:
            raise KeyError(key)

    def keys(self) -> list[str]:
        keys = list(self.builtin.keys())
        keys.extend(list(self.user.keys()))

        return keys

    def values(self)  -> list[Path]:
        values = list(self.builtin.values())
        values.extend(list(self.user.values()))

        return values

    def items(self):
        return zip(self.keys(), self.values())

    def load(self, key):
        x = self[key]

        data = None

        with x.open("r") as fin:
            data = json.load(fin)

        return data