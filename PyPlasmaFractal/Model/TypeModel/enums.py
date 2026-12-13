from enum import Enum
from typing import assert_never


class ShaderType(Enum):
    NOISE = 'noise'
    BLEND = 'blend'
    WARP = 'warp'
    COLOR = 'color'

    #@classmethod
    # def __getitem__(cls, key:str):
    #     match key.lower():
    #         case "noise":
    #             return ShaderType.NOISE
    #         case "blend":
    #             return ShaderType.BLEND
    #         case "warp":
    #             return ShaderType.WARP
    #         case "color":
    #             return ShaderType.COLOR
    #         case _:
    #             raise KeyError

