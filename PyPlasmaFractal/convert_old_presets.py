# todo: handle gradient2_noise and gradient3_noise having a different parameter layout

import json
from pathlib import Path


def load_json(path: Path) -> dict:
    data = None
    with path.open("r") as fin:
        data = json.load(fin)

    return data


def write_json(preset, dst):
    with dst.open("w") as fout:
        json.dump(preset, fout, indent=2, sort_keys=True)


def convert_preset(preset: Path) -> dict:
    old = load_json(preset)

    template = {
        "speed": old["speed"],
        "noise": {
            "algorithm": {
                "name": old["noise"]["noise_algorithm"],
                "params": {},
            },
            "variance": 0,
        },
        "feedback": {
            "enable": old["enable_feedback"],
            "show_only_warp_noise": False,
            "noise": {
                "algorithm": {
                    "name": old["warp_noise"]["noise_algorithm"],
                    "params": {},
                },
                "variance": 0,
            },
            "blend": {
                "algorithm": {
                    "name": old["feedback_function"],
                    "params": old["feedback_params"][old["feedback_function"]],
                },
            },
            "warp": {
                "offset": [
                    0.0,
                    0.0,
                ],
                "algorithm": {
                    "name": old["warp_function"],
                    "params": old["warp_params"][old["warp_function"]],
                },
            },
            "blur": {
                "enable": old["enable_feedback_blur"],
                "radius": old["feedback_blur_radius"],
                "power": old["feedback_blur_radius_power"],
            },
        },
        "color": {
            "brightness": old["brightness"],
            "contrast_steepness": old["contrast_steepness"],
            "contrast_midpoint": old["contrast_midpoint"],
            "algorithm": {
                "name": old["color_function"],
                "params": old["color_params"][old["color_function"]],
            },
            "feedback": {
                "enable": False,
                "hue_shift": 0.0,
                "saturation": 0.0,
            },
        },
    }

    direct_copy = [
        "octaves",
        "gain",
        "time_scale_factor",
        "position_scale_factor",
        "rotation_angle_increment",
        "time_offset_increment",
        "scale",
        "speed",
        "time_offset",
        "variance",
    ]

    for param in direct_copy:
        if param in old["noise"]:
            template["noise"][param] = old["noise"][param]

        if param in old["warp_noise"]:
            template["feedback"]["noise"][param] = old["warp_noise"][param]

    if "show_only_warp_noise" in old:
        template["feedback"]["show_only_warp_noise"] = old["show_only_warp_noise"]

    if "directional_warp" in old:
        template["feedback"]["warp"]["offset"] = old["directional_warp"]

    # color.feedback
    if "enable_feedback_color_adjust" in old:
        template["color"]["feedback"]["enable"] = old["enable_feedback_color_adjust"]
    if "feedback_hue_shift" in old:
        template["color"]["feedback"]["hue_shift"] = old["feedback_hue_shift"]
    if "feedback_saturation" in old:
        template["color"]["feedback"]["saturation"] = old["feedback_saturation"]

    # done
    return template


def convert_presets(root: Path) -> None:
    for preset in (root / "presets").glob("*.json"):
        converted_preset = convert_preset(preset)

        dst = root / "new_presets" / preset.name
        write_json(converted_preset, dst)


def main() -> None:
    root = Path("./resources")

    convert_presets(root)


if __name__ == "__main__":
    main()
