from math import (
    cos,
    sin,
    atan,
    pi,
    atan2,
)
from typing import (
    Any,
    assert_type,
)

import numpy as np

from imgui_bundle import (
    imgui,
    implot,
    implot_ctx,
    imgui_ctx,
)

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
            vec2_grid(param, label)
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


def _calc_rotated_triangle(param):
    scale = 0.05

    # @formatter:off
    points = [[-1.5, 0.866], [-1.5, -0.866], [0, 0]]
    # @formatter:on

    theta = np.atan2(param.value.y, param.value.x)
    c, s = np.cos(theta), np.sin(theta)

    # @formatter:off
    rotation_matrix = np.array([[c, -s], [s, c]])
    scale_matrix = np.array([[scale, 0], [0, scale]])
    transposition = np.array([[param.value.x, param.value.y]])
    rotated = [rotation_matrix @ point for point in points]
    scaled = [scale_matrix @ point for point in rotated]
    transposed = np.add(scaled, transposition)
    points = [implot.plot_to_pixels(implot.Point(*point)) for point in transposed]
    # @formatter:on

    return points

def _vec2_grid_plot(param, label, plot_size):
    color = [
        1.0,
        0.0,
        0.0,
        1.0
    ]
    int_color = imgui.IM_COL32(*[int(255 * val) for val in color])

    plot_flags = implot.Flags_.no_menus | implot.Flags_.no_mouse_text
    axis_flags = implot.AxisFlags_.no_highlight | implot.AxisFlags_.no_side_switch | implot.Flags_.equal
    point_flags = 0 #implot.DragToolFlags_.no_inputs

    with implot_ctx.begin_plot(f"##{label}_plot",
                               plot_size,
                               flags=plot_flags
                               ) as plot:
        if plot:

            implot.setup_axes("", "", axis_flags, axis_flags)
            implot.setup_axes_limits(param.min * 1.1,
                                     param.max * 1.1,
                                     param.min * 1.1,
                                     param.max * 1.1,
                                     implot.Cond_.always
                                     )

            # if param.value.x == param.value.y == 0:
            #
            #     implot.drag_point(1,
            #                       param.value.x,
            #                       param.value.y,
            #                       color,
            #                       point_flags
            #                       )
            # else:

            point_color = [1.0, 0.0, 0.0, 1.0]
            point_size = 10

            if param.value.x != 0 or param.value.y != 0:
                point_color[3] = 0.0
                point_size = plot_size[0]

            value_changed, value_changed_x, value_changed_y, *args = implot.drag_point(1, param.value.x, param.value.y, point_color, size=point_size)

            if value_changed:
                value_changed_x = max(min(param.max, value_changed_x), param.min)
                value_changed_y = max(min(param.max, value_changed_y), param.min)
                param.value = (value_changed_x, value_changed_y)

            if param.value.x != 0 or param.value.y != 0:
                implot.push_plot_clip_rect()
                draw_list = implot.get_plot_draw_list()
                draw_list.add_triangle_filled(*_calc_rotated_triangle(param), int_color)
                implot.pop_plot_clip_rect()

                # @formatter:off
                xs = np.array([0, param.value.x])
                ys = np.array([0, param.value.y])
                implot.plot_line(f"##{label}_line", xs, ys, spec=implot.Spec(line_color=color, line_weight=2))
                # @formatter:on

def vec2_grid(param, label):
    # todo: the bottom left corner looks empty
    # todo: the vertical slider's value display clips
    # todo: put this all inside a frame for better visual cohesion
    implot_style = implot.get_style()
    imgui_style = imgui.get_style()

    total_width = imgui.get_content_region_avail().x

    # from ImGui::SliderScalar
    h_slider_height = imgui.calc_text_size(f"##{label}##_x").y + 2*imgui_style.frame_padding.y
    v_slider_width = h_slider_height
    spacing = imgui_style.item_spacing.y
    plot_width = total_width - v_slider_width - spacing
    plot_height = plot_width

    v_slider_offset = implot_style.plot_padding.y

    text_size = imgui.calc_text_size("-0.5")

    # from implot.cpp PadAndDatumAxesY()
    axis_padding_y = text_size.x + 3*implot_style.label_padding.x
    axis_padding_x = text_size.y + 3*implot_style.label_padding.y

    v_slider_height = plot_width - v_slider_offset - axis_padding_x

    h_slider_x_offset = v_slider_width + spacing + axis_padding_y
    h_slider_width = total_width - h_slider_x_offset - implot_style.plot_padding.x

    with imgui_ctx.begin_group():
        original_cursor_pos_y = imgui.get_cursor_pos_y()
        imgui.set_cursor_pos_y(original_cursor_pos_y + v_slider_offset)

        y_changed, y_changed_value = imgui.v_slider_float(f"##{label}_y", (v_slider_width, v_slider_height), param.value.y, param.min, param.max)
        if y_changed:
            param.value = (param.value.x, y_changed_value)

        imgui.same_line(spacing=spacing)
        imgui.set_cursor_pos_y(original_cursor_pos_y)
        _vec2_grid_plot(param, label, (plot_width, plot_height))

        pos = imgui.get_cursor_pos_x()
        imgui.set_cursor_pos_x(pos + h_slider_x_offset)
        imgui.set_next_item_width(h_slider_width)
        x_changed, x_changed_value = imgui.slider_float(f"##{label}_x", param.value.x, param.min, param.max)
        if x_changed:
            param.value = (x_changed_value, param.value.y)



def vec2_slider(param, label):
    vec2_grid(param, label)

    imgui.spacing()

    changed, changed_value = imgui.slider_float2(_tag(param, label), param.value, param.min, param.max)

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()