
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class PresetRegistry:
    def __init__(self, builtin_presets_dir: Path, user_presets_dir: Path):
        self._builtin_presets_dir = builtin_presets_dir
        self._user_presets_dir = user_presets_dir

        self._builtin = {}
        self._user = {}
        self._keys_cache = []
        self._preset_cache = {}
        self._initialized_keys_cache = False

        self.load_json()

    def load_json(self):
        for x in self._builtin_presets_dir.rglob("*.json"):
            self._builtin[x.stem] = x

        # todo: user presets

    def __getitem__(self, key: str):
        # todo: how should we handle a user preset with the same name as a builtin?
        if key not in self._preset_cache:
            self._load(key)

        return self._preset_cache[key]

    def _load(self, key):
        if key in self._user:
            path = self._user[key]
        elif key in self._builtin:
            path = self._builtin[key]
        else:
            raise KeyError(key)

        logger.debug(f"Loading {path}")

        with path.open("r") as fin:
            data = json.load(fin)
            self._preset_cache[key] = data


    def keys(self) -> list[str]:
        if not self._initialized_keys_cache:
            keys = list(self._builtin.keys())
            keys.extend(list(self._user.keys()))
            self._keys_cache = sorted(keys)
            self._initialized_keys_cache = True

        return self._keys_cache