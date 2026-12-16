import logging
import math
import os
import platform
from pathlib import Path
from typing import *

from imgui_bundle import imgui

from Gui.Common import imgui_helper as ih
from Model.Io.ShaderRegistry import ShaderFunctionRegistry
from Model.Parameter import Color
from Model.Params import PlasmaFractalParams
from Model.Storage import (
    FunctionParam,
    FunctionRegistry,
)
from .Text import FormattedToolTip
from .icons import Icons


def noise_controls(noise_params: Any, unique_id: str, noise_registry: FunctionRegistry):
    """
    Creates the GUI controls for noise parameters.

    Args:
        noise_params: The noise parameters object to modify
        unique_id: Used to create unique control IDs
        noise_registry: The registry containing noise functions
    """

    function_combo(f"Noise Algorithm##{unique_id}", noise_params, 'noise_algorithm', noise_registry)

    ih.slider_float(
        "Speed##{unique_id}",
        noise_params,
        'speed',
        min_value=PlasmaFractalParams.SPEED_MIN,
        max_value=PlasmaFractalParams.SPEED_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the speed of the noise.",
            "Higher values result in faster movement of the noise pattern.",
        ]
        FormattedToolTip(*lines).show()


    ih.slider_float(
        "Scale##{unique_id}",
        noise_params,
        'scale',
        min_value=PlasmaFractalParams.SCALE_MIN,
        max_value=PlasmaFractalParams.SCALE_MAX,
        flags=imgui.SliderFlags_.logarithmic
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the scale of the noise.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Variance##{unique_id}",
        noise_params,
        'variance',
        min_value=PlasmaFractalParams.VARIANCE_MIN,
        max_value=PlasmaFractalParams.VARIANCE_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the variance of the noise.",
            "Higher values result in more variation in the noise pattern.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_int(
        "Num. Octaves##{unique_id}",
        noise_params,
        'octaves',
        min_value=PlasmaFractalParams.NUM_OCTAVES_MIN,
        max_value=PlasmaFractalParams.NUM_OCTAVES_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Set the number of noise octaves for fractal generation.",
            "Higher values increase detail but can be computationally intensive.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Gain/Octave##{unique_id}",
        noise_params,
        'gain',
        min_value=PlasmaFractalParams.OCTAVE_GAIN_MIN,
        max_value=PlasmaFractalParams.OCTAVE_GAIN_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the gain applied to the noise value produced by each octave.",
            "A typical value is 0.5, which reduces the influence of higher octaves.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Pos. Scale/Octave##{unique_id}",
        noise_params,
        'position_scale_factor',
        min_value=PlasmaFractalParams.OCTAVE_POSITION_SCALE_MIN,
        max_value=PlasmaFractalParams.OCTAVE_POSITION_SCALE_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the position scale applied to each octave.",
            "A typical value is 2.0, which allows each octave to contribute smaller details.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Rotation/Octave##{unique_id}",
        noise_params,
        'rotation_angle_increment',
        min_value=PlasmaFractalParams.OCTAVE_ROTATION_MIN,
        max_value=PlasmaFractalParams.OCTAVE_ROTATION_MAX,
        flags=imgui.SliderFlags_.logarithmic
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the rotation angle increment applied to each octave.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Time Scale/Octave##{unique_id}",
        noise_params,
        'time_scale_factor',
        min_value=PlasmaFractalParams.OCTAVE_TIME_SCALE_MIN,
        max_value=PlasmaFractalParams.OCTAVE_TIME_SCALE_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the time scale factor applied to each octave.",
            "Higher values speed up the temporal changes of each octave.",
        ]
        FormattedToolTip(*lines).show()

    ih.slider_float(
        "Time Offset/Octave##{unique_id}",
        noise_params,
        'time_offset_increment',
        min_value=PlasmaFractalParams.OCTAVE_TIME_OFFSET_MIN,
        max_value=PlasmaFractalParams.OCTAVE_TIME_OFFSET_MAX
    )
    if imgui.is_item_hovered():
        lines = [
            "Adjust the time offset increment applied to each octave,",
            "to increase noise variation.",
        ]
        FormattedToolTip(*lines).show()


def function_combo(combo_label: str, params: Any, params_attr: str, registry: ShaderFunctionRegistry):
    """
    Displays a combo box for selecting a function from the registry by display name,
    and updates the specified parameter in params with the selected function key.

    Args:
        combo_label (str): The label to display for the combo box.
        params (object): The object to update with the selected function key.
        params_attr (str): The attribute of the params object to update.
        registry (FunctionRegistry): The function registry containing the functions.
    """

    functions = sorted(registry.functions, key=lambda x: x.display_name)
    current_function = getattr(params, params_attr)
    current_index = functions.index(current_function) if current_function in functions else 0
    changed, selected_index = imgui.combo(
        f"{combo_label}##{params_attr}", current_index, [x.display_name for x in functions]
    )

    if changed:
        setattr(params, params_attr, functions[selected_index])

    if imgui.is_item_hovered():
        tt = FormattedToolTip()
        tt.add_line(
            [
                FormattedToolTip.section(registry.description),
            ]
        )

        for func in functions:
            color = Color.YELLOW if func is current_function else Color.PURPLE
            line = [
                FormattedToolTip.bullet(),
                FormattedToolTip.text_colored(color, func.display_name),
                FormattedToolTip.text(f"- {func.description}"),
            ]
            tt.add_line(line)
        tt.show()


def function_settings(
        ui_state: object,
        header: str,
        header_attr: str,
        registry: FunctionRegistry,
        function_attr: str,
        params_attr: str,
        params: PlasmaFractalParams
):
    """
    Display the setting controls for a specific function.
    
    Args:
        ui_state: The object containing the UI state attributes.
        header: The header text to display.
        header_attr: The attribute name for the header state.
        registry: The function registry containing the function information.
        function_attr: The attribute name for the selected function key.
        params_attr: The attribute name for the function parameters dictionary.
        params: The PlasmaFractalParams object to update.    
    """

    if ih.collapsing_header(header, ui_state, attr=header_attr):

        if header == "Colorization Settings":
            if imgui.button("Randomize"):
                params.randomize_color()

        # Dropdown for the available functions 
        function_combo(f"Function##{function_attr}", params, function_attr, registry)

        selected_function = getattr(params, function_attr)
        # function_info = registry[selected_function]
        function_params_dict = getattr(params, params_attr)
        function_params = function_params_dict[selected_function.name]

        # Create unique attribute names for each group's header state
        group_state_prefix = f"{header_attr}_group_"

        for param in selected_function.parameters:
            param_control(param, function_params, header)

        # Display parameters by groups
        # for i, group in enumerate(function_info.param_groups):
        #
        #
        # If group name is empty, display parameters directly under the main header
        #     if not group.display_name:
        #         for param_info in group.params:
        #             param_control(param_info, function_params, header)
        #         continue
        #
        #     group_state_attr = f"{group_state_prefix}{i}"
        #     if not hasattr(ui_state, group_state_attr):
        #         setattr(ui_state, group_state_attr, True)
        # Initialize group state if not exists
        #
        #     with ih.indented(20):
        #         if ih.collapsing_header(
        #                 group.display_name, ui_state, attr=group_state_attr, flags=imgui.TREE_NODE_DEFAULT_OPEN
        #         ):
        #             for param_info in group.params:
        #                 param_control(param_info, function_params, header)


def param_control(param_info: FunctionParam, function_params: Dict, header: str):
    """Display the appropriate control for a parameter based on its type."""

    param_name = param_info.name

    match param_info.type_name:
        case 'int':
            changed, new_value = imgui.slider_int(
                f"{param_info.display_name}##{header}", function_params[param_name], param_info.min, param_info.max
            )
            if changed:
                function_params[param_name] = new_value

        case 'float':
            changed, new_value = imgui.slider_float(
                f"{param_info.display_name}##{header}",
                function_params[param_name],
                param_info.min,
                param_info.max,
                flags=imgui.SliderFlags_.logarithmic
            )
            if changed:
                function_params[param_name] = new_value

        case 'angle':
            # Convert stored radians to degrees for display
            current_degrees = math.degrees(function_params[param_name])
            min_degrees = math.degrees(getattr(param_info, 'min', 0))
            max_degrees = math.degrees(getattr(param_info, 'max', 360))

            changed, new_degrees = imgui.slider_float(
                f"{param_info.display_name}##{header}", current_degrees, min_degrees, max_degrees
            )

            if changed:
                # Store value back in radians
                function_params[param_name] = math.radians(new_degrees)

        case 'color':
            if isinstance(function_params[param_name], list):
                value = function_params[param_name]
            else:
                value = function_params[param_name]
            changed, new_value = imgui.color_edit4(
                f"{param_info.display_name}##{header}",
                value,
                flags=imgui.ColorEditFlags_.float | imgui.ColorEditFlags_.alpha_bar
            )
            if changed:
                #function_params[param_name] = list(new_value)

                function_params[param_name] = Color.Color(*new_value)

        case _:
            raise ValueError(f"Unsupported parameter type: {param_info.param_type}")

    if (description := getattr(param_info, 'description', None)) and imgui.is_item_hovered():
        FormattedToolTip(
            [
                FormattedToolTip.text(description),
            ]
        ).show()


def confirm_dialog(message: str, title: str) -> bool:
    """
    Displays a confirmation dialog with a message and Yes/No buttons.

    Args:
        message (str): The message to display in the dialog.
        title (str): The title of the dialog window.

    Returns:
        bool: True if user clicked Yes, False otherwise.
    """
    user_confirmed = False

    if imgui.begin_popup_modal(title, flags=imgui.WindowFlags_.always_auto_resize)[0]:
        imgui.spacing()
        imgui.text(f'{Icons.WARNING} {message}')
        imgui.spacing()

        if imgui.button("Yes"):
            user_confirmed = True
            imgui.close_current_popup()

        imgui.same_line()
        if imgui.button("No"):
            imgui.close_current_popup()

        imgui.end_popup()

    return user_confirmed


def open_folder_button(directory: Path):
    """
    Creates a button that opens the specified directory in the system's file explorer.

    Args:
        directory (Path): Directory to open
    """
    if imgui.button("Open Folder"):
        try:
            if platform.system() == "Windows":
                os.startfile(directory)
            elif platform.system() == "Darwin":  # macOS
                os.system(f'open "{directory}"')
            else:  # Assume Linux
                os.system(f'xdg-open "{directory}"')
        except Exception as e:
            logging.error(f"Failed to open directory: {e}")
