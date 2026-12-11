import sys
from pathlib import Path


# todo: rewrite all this nonsense
def resource_path(relative_path: str) -> Path:
    """ Get absolute path to resource, works for dev and for PyInstaller.
    Assumes that this script is located within a sub directory relative to the main script. """
    x = Path(relative_path).resolve()
    return x  # try:  #     # PyInstaller creates a temp folder and stores path in _MEIPASS  #     base_path = Path(sys._MEIPASS) / 'PyPlasmaFractal'  # except AttributeError:  #     # In development, the base path is the directory of the current script  #  #     base_path = Path(__file__).resolve().parent  #  # return base_path / relative_path
