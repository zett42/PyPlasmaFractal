from imgui_bundle import imgui

from Gui.Common.Text import FormattedToolTip
from Model.Io.ShaderRegistry import (
    ShaderFunctionRegistry,
    ShaderRegistry,
)
from Model.Parameter.Color import Color
from Model.Parameter.Parameter import (
    AlgorithmParameter,
    Parameter,
)


def function_settings(label: str):
    pass


def header(title):
    pass  # is_open = imgui.collapsing_header()


def function_combo(label: str, parameter: AlgorithmParameter, registry: ShaderRegistry):
    function_registry = registry[parameter.function_type]
    functions = sorted(function_registry.functions, key=lambda x: x.display_name)
    current_index = functions.index(parameter.value)
    changed, changed_index = imgui.combo(
        f"{label}##{parameter.name}", current_index, [x.display_name for x in functions]
    )

    if changed:
        parameter.value = functions[changed_index]

    if imgui.is_item_hovered():
        tt = FormattedToolTip()
        tt.add_section(function_registry.description)
        for func in functions:
            color = Color["yellow"] if func is parameter.value else Color["purple"]
            line = [
                FormattedToolTip.bullet(),
                FormattedToolTip.text_colored(color, func.display_name),
                FormattedToolTip.text(f"- {func.description}"),
            ]
            tt.add_line(line)
        tt.show()
