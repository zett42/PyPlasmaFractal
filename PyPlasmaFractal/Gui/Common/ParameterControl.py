from math import pi
from typing import assert_type

import numpy as np
from imgui_bundle import (
    imgui,
    implot,
    implot_ctx,
    imgui_ctx,
    ImVec2
)

from Gui.Common.Text import FormattedToolTip
from Model.Io.ShaderRegistry import ShaderRegistry
from Model.Parameter.Color import Color
from Model.Parameter.Parameter import (
    AlgorithmParameter,
    Parameter,
    FloatParameter,
    IntParameter,
    AngleParameter,
    BoolParameter,
    ColorParameter,
    Vec2Parameter,
)

_VEC2_PLOT_AXIS_EXTRA_FACTOR = 1.1


def parameter_control(
    param: Parameter,
    registry: ShaderRegistry,
    label
):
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


def _tag(
    param: Parameter,
    label: str
):
    return f"{param.display_name}##{label}"


def header(
    param: Parameter,
    registry: ShaderRegistry,
    label: str
):
    if imgui.collapsing_header(
            _tag(param, label),
            imgui.TreeNodeFlags_.default_open
    ):
        for child in param.value:
            parameter_control(
                child,
                registry,
                f"{label} {param.display_name}"
            )


def function(
    param: AlgorithmParameter,
    registry: ShaderRegistry,
    label: str
):
    function_combo(param, registry, label)

    for child in param.value:
        parameter_control(
            child,
            registry,
            label
        )


def function_combo(
    param: AlgorithmParameter,
    registry: ShaderRegistry,
    label: str
):
    function_registry = registry[param.function_type]
    functions = sorted(
        function_registry.functions,
        key=lambda x: x.display_name
    )
    current_index = functions.index(param.value)
    changed, changed_index = imgui.combo(
        _tag(param, label),
        current_index,
        [x.display_name for x in functions]
    )

    if changed:
        param.value = functions[changed_index]

    if imgui.is_item_hovered():
        tt = FormattedToolTip()
        tt.add_section(function_registry.description)
        for func in functions:
            color = Color.YELLOW if func == param.value else Color.PURPLE
            line = [
                FormattedToolTip.bullet(),
                FormattedToolTip.text_colored(color, func.display_name),
                FormattedToolTip.text(f"- {func.description}"),
            ]
            tt.add_line(line)
        tt.show()


def float_slider(
    param: FloatParameter,
    label: str
):
    log = imgui.SliderFlags_.logarithmic if param.logarithmic else 0
    changed, changed_value = imgui.slider_float(
        _tag(param, label),
        param.value,
        v_min=param.min,
        v_max=param.max,
        flags=log
    )

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def int_slider(
    param: IntParameter,
    label: str
):
    changed, changed_value = imgui.slider_int(
        _tag(param, label),
        param.value,
        param.min,
        param.max
    )

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def _rad_to_deg(
    value: float
):
    return value * (180 / pi)


def _deg_to_rad(
    value: float
):
    return value * (pi / 180)


def angle_slider(
    param: AngleParameter,
    label: str
):
    changed, changed_value = imgui.slider_angle(
        _tag(param, label),
        param.value,
        _rad_to_deg(param.min),
        _rad_to_deg(param.max)
    )

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def checkbox(
    param: BoolParameter,
    label: str
):
    changed, changed_value = imgui.checkbox(
        _tag(param, label),
        param.value
    )

    if changed:
        param.value = changed_value

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def color_picker(
    param: ColorParameter,
    label: str
):
    flags = imgui.ColorEditFlags_.float | imgui.ColorEditFlags_.alpha_bar | imgui.ColorEditFlags_.alpha_preview_half | imgui.ColorEditFlags_.no_tooltip
    changed, changed_color = imgui.color_picker4(
        _tag(param, label),
        param.value,
        flags=flags
    )

    if changed:
        param.value = changed_color

    if imgui.is_item_hovered():
        FormattedToolTip(param.description).show()


def _calc_rotated_triangle(
    param: Vec2Parameter
):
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


def _update_vec2_bounded(
    param: Vec2Parameter,
    value: ImVec2
):
    x = max(min(param.max, value[0]), param.min)
    y = max(min(param.max, value[1]), param.min)
    param.value = (x,y)


def _scale_pos_to_plot(
    param: Vec2Parameter,
    plot_min: ImVec2,
    plot_max: ImVec2,
    pos: ImVec2
):
    axis_min = param.min * _VEC2_PLOT_AXIS_EXTRA_FACTOR
    axis_max = param.max * _VEC2_PLOT_AXIS_EXTRA_FACTOR

    plot_x = ((axis_max - axis_min) * ((pos.x - plot_min.x) / (plot_max.x - plot_min.x))) - axis_max
    plot_y = ((axis_max - axis_min) * (1 - ((pos.y - plot_min.y) / (plot_max.y - plot_min.y)))) - axis_max

    return imgui.ImVec2(plot_x, plot_y)


def _vec2_grid_plot(
    param: Vec2Parameter,
    label: str,
    plot_size: ImVec2
):
    plot_flags = implot.Flags_.no_menus | implot.Flags_.no_mouse_text
    axis_flags = implot.AxisFlags_.no_highlight | implot.AxisFlags_.no_side_switch | implot.Flags_.equal

    with implot_ctx.begin_plot(
            f"##{label}_plot",
            plot_size,
            flags=plot_flags
    ) as plot:
        if plot:
            implot.setup_axes(
                "",
                "",
                axis_flags,
                axis_flags
            )
            implot.setup_axes_limits(
                param.min * _VEC2_PLOT_AXIS_EXTRA_FACTOR,
                param.max * _VEC2_PLOT_AXIS_EXTRA_FACTOR,
                param.min * _VEC2_PLOT_AXIS_EXTRA_FACTOR,
                param.max * _VEC2_PLOT_AXIS_EXTRA_FACTOR,
                implot.Cond_.always
            )

            annotation_text = f"({param.value.x:0.3f}, {param.value.y:0.3f})"
            implot.annotation(
                2 * param.min,
                2 * param.min,
                Color.TRANSPARENT,
                imgui.ImVec2(0, 0),
                True,
                annotation_text
            )

            if param.value.x == 0 and param.value.y == 0:
                implot.drag_point(
                    1,
                    param.value.x,
                    param.value.y,
                    Color.RED,
                    size=10
                )
            else:
                implot.push_plot_clip_rect()
                draw_list = implot.get_plot_draw_list()
                draw_list.add_triangle_filled(
                    *_calc_rotated_triangle(param),
                    imgui.color_convert_float4_to_u32(Color.RED)
                )
                implot.pop_plot_clip_rect()

                # @formatter:off
                xs = np.array([0, param.value.x])
                ys = np.array([0, param.value.y])
                implot.plot_line(
                    f"##{label}_line",
                    xs,
                    ys,
                    spec=implot.Spec(
                        line_color=Color.RED,
                        line_weight=2
                    )
                )
                # @formatter:on


def vec2_grid(
    param: Vec2Parameter,
    label: str
):
    # todo: the bottom left corner looks empty
    # todo: put this all inside a frame for better visual cohesion
    implot_style = implot.get_style()
    imgui_style = imgui.get_style()

    total_width = imgui.get_content_region_avail().x

    # from ImGui::SliderScalar
    h_slider_height = imgui.calc_text_size(f"##{label}##_x").y + 2 * imgui_style.frame_padding.y
    v_slider_width = h_slider_height
    spacing = imgui_style.item_spacing.y
    plot_width = total_width - v_slider_width - spacing
    plot_height = plot_width

    v_slider_offset = implot_style.plot_padding.y

    # todo: make not hardcoded
    text_size = imgui.calc_text_size("-0.5")

    # from implot.cpp PadAndDatumAxesY()
    axis_padding_v = text_size.x + 3 * implot_style.label_padding.x
    axis_padding_h = text_size.y + 3 * implot_style.label_padding.y

    v_slider_height = plot_width - v_slider_offset - axis_padding_h

    h_slider_x_offset = v_slider_width + spacing + axis_padding_v
    h_slider_width = total_width - h_slider_x_offset - implot_style.plot_padding.x

    with imgui_ctx.begin_group():
        original_cursor_pos_y = imgui.get_cursor_pos_y()
        imgui.set_cursor_pos_y(original_cursor_pos_y + v_slider_offset)

        y_changed, y_changed_value = imgui.v_slider_float(
            f"##{label}_y",
            (v_slider_width, v_slider_height),
            param.value.y,
            param.min,
            param.max,
            format=""
        )
        if y_changed:
            param.value = (param.value.x, y_changed_value)

    imgui.same_line(spacing=spacing)
    imgui.set_cursor_pos_y(original_cursor_pos_y)
    _vec2_grid_plot(
        param,
        label,
        ImVec2(plot_width, plot_height)
    )

    if imgui.is_mouse_down(0):
        rect_min = imgui.get_item_rect_min()
        rect_max = imgui.get_item_rect_max()
        plot_min = imgui.ImVec2(
            rect_min[0] + axis_padding_v,
            rect_min[1] + implot_style.plot_padding.y
        )
        plot_max = imgui.ImVec2(
            rect_max[0] - implot_style.plot_padding.x,
            rect_max[1] - axis_padding_h
        )

        pos = imgui.get_mouse_pos()

        if (
            imgui.is_item_active()
            or plot_min.x <= pos.x <= plot_max.x
            and plot_min.y <= pos.y <= plot_max.y
        ):
            scaled_pos = _scale_pos_to_plot(param, plot_min, plot_max, pos)
            _update_vec2_bounded(param, scaled_pos)

    pos = imgui.get_cursor_pos_x()
    imgui.set_cursor_pos_x(pos + h_slider_x_offset)
    imgui.set_next_item_width(h_slider_width)
    x_changed, x_changed_value = imgui.slider_float(
        f"##{label}_x",
        param.value.x,
        param.min,
        param.max,
        format=""
    )
    if x_changed:
        param.value = (x_changed_value, param.value.y)