import math
from typing import (
    Any,
    assert_type,
)

from imgui_bundle import imgui, imgui_ctx

from Gui.Common.Text import FormattedToolTip
from Model.Io.ShaderRegistry import (
    ShaderFunctionRegistry,
    ShaderRegistry,
)
from Model.Parameter.Color import Color
from Model.Parameter.Parameter import (
    AlgorithmParameter,
    Parameter,
    ParameterGroup,
)
from Model.Parameter.ShaderFunctionParameters import (
    FeedbackParameters,
    NoiseParameters,
)


def noise_controls(params:NoiseParameters, registry:ShaderRegistry):
    parameter_control(params, registry, "Noise")

    # for param in params:
    #     parameter_control(param, registry, "Noise")

def parameter_control(param, registry:ShaderRegistry, label):
    match param.type_name:
        case "parameter_group":
            header(param, registry, label)
        case "function":
            function(param, registry, label)
        case "float":
            float_slider(param, label)
        case "int":
            int_slider(param, label)
        case "angle":
            angle_slider(param, label)
        case "bool":
            checkbox(param, label)
        case "color":
            color_picker(param, label)
        case "vec2":
            vec2_slider(param, label)
        case _:
            raise ValueError(f"Unsupported parameter type {param.type_name}")


def _tag(param, label):
    return f"{param.display_name}##{label}"

def header(param, registry, label):
    if imgui.collapsing_header(_tag(param, label), imgui.TreeNodeFlags_.default_open):
        for child in param.value:
            parameter_control(child, registry, f"{label} {param.display_name}")


def function(param, registry, label):
    function_combo(param, registry, label)

    for child in param.value:
        parameter_control(child, registry, label)

def function_combo(param: AlgorithmParameter, registry: ShaderRegistry, label):
    function_registry = registry[param.function_type]
    functions = sorted(function_registry.functions, key=lambda x: x.display_name)
    current_index = functions.index(param.value)
    changed, changed_index = imgui.combo(
        _tag(param, label), current_index, [x.display_name for x in functions]
    )

    if changed:
        param.value = functions[changed_index]

    if imgui.is_item_hovered():
        tt = FormattedToolTip()
        tt.add_section(function_registry.description)
        for func in functions:
            color = Color["yellow"] if func == param.value else Color["purple"]
            line = [
                FormattedToolTip.bullet(),
                FormattedToolTip.text_colored(color, func.display_name),
                FormattedToolTip.text(f"- {func.description}"),
            ]
            tt.add_line(line)
        tt.show()

def float_slider(param, label):
    log = imgui.SliderFlags_.logarithmic if param.logarithmic else 0
    changed, changed_value = imgui.slider_float(_tag(param, label), param.value, v_min=param.min, v_max=param.max, flags=log)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()

def int_slider(param, label):
    changed, changed_value = imgui.slider_int(_tag(param, label), param.value, param.min, param.max)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()

def _rad_to_deg(value):
    return value * (180 / math.pi)

def _deg_to_rad(value):
    return value * (math.pi / 180)

def angle_slider(param, label):
    changed, changed_value = imgui.slider_angle(_tag(param, label), param.value, _rad_to_deg(param.min), _rad_to_deg(param.max))

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def checkbox(param, label):
    changed, changed_value = imgui.checkbox(_tag(param, label), param.value)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()

def color_picker(param, label):
    imgui.text(f"color picker {param.display_name}")

def vec2_slider(param, label):
    changed, changed_value = imgui.slider_float2(_tag(param, label), param.value, param.min, param.max)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()