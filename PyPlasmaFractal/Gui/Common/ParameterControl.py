
from math import cos, sin, atan, pi
from typing import (
    Any,
    assert_type,
)

import numpy as np

from imgui_bundle import imgui, implot, implot_ctx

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
    return value * (180 / pi)

def _deg_to_rad(value):
    return value * (pi / 180)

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

def vec2_grid(param, label):
    implot.create_context()

    flags = implot.Flags_.no_menus | implot.Flags_.no_mouse_text | implot.Flags_.equal

    with implot_ctx.begin_plot("test", flags=flags) as plot:
        if plot:
            axis_flags = implot.AxisFlags_.no_highlight | implot.AxisFlags_.no_side_switch
            implot.setup_axes("x", "y", axis_flags, axis_flags)
            implot.setup_axes_limits(param.min * 1.1, param.max * 1.1, param.min * 1.1, param.max * 1.1, implot.Cond_.always)

            if param.value.x == param.value.y == 0:
                point_flags = implot.DragToolFlags_.no_inputs
                implot.drag_point(1,
                                  param.value.x,
                                  param.value.y,
                                  [
                                      1.0,
                                      0.0,
                                      0.0,
                                      1.0
                                  ],
                                  point_flags
                                  )
            else:
                #a = implot.plot_to_pixels(param.value)
                length = 0.1

                points = [(-0.866, -0.5), (0.866, -0.5), (0, 1)]
                if param.value.y == 0:
                    theta = 0
                else:
                    theta = atan(param.value.x / param.value.y)

                def rotate(x,y):
                    x_1 = x * cos(theta) - y * sin(theta)
                    y_1 = x * sin(theta) + y * cos(theta)
                    return implot.Point(x_1+param.x, y_1+param.y)

                points = [implot.plot_to_pixels(rotate(*point)) for point in points]


                # a = implot.plot_to_pixels(implot.Point(0, 0))
                # b = implot.plot_to_pixels(implot.Point(length / 2, length * (math.sqrt(3) / 2)))
                # c = implot.plot_to_pixels(implot.Point(length, 0))

                implot.push_plot_clip_rect()
                draw_list = implot.get_plot_draw_list()
                draw_list.add_triangle_filled(*points, imgui.IM_COL32(255, 0, 0, 255))
                implot.pop_plot_clip_rect()

                xs = np.array([0, param.value.x])
                ys = np.array([0, param.value.y])
                implot.plot_line("##whatever", xs, ys)



            # if changed:
            #     changed_value_x = min(max(changed_value_x, param.min), param.max)
            #     changed_value_y = min(max(changed_value_y, param.min), param.max)
            #     param.value = (changed_value_x, changed_value_y)



def vec2_slider(param, label):
    vec2_grid(param, label)

    imgui.spacing()

    changed, changed_value = imgui.slider_float2(_tag(param, label), param.value, param.min, param.max)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()