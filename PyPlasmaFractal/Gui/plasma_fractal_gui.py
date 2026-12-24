import random
from pathlib import Path


from imgui_bundle import (
    imgui,
    imgui_ctx,
)


from Model.Io import IoManager

from Model.Parameter.ShaderFunctionParameters import ShaderParameters



from .Common import (
    GuiNotification,
    confirm_dialog,

)
from .Common.ParameterControl import (
    parameter_control,
)
from .Managers import (
    NotificationManager,
    WindowFadeManager,
)
from .Tabs import (
    RecordingTab,
)

from .PresetsTab import PresetsTab


class PlasmaFractalGui:
    """
    Manages the user interface for PyPlasmaFractal.
      
    Attributes:
        animation_paused (bool): Indicates whether the plasma fractal animation is paused.
        actual_fps (float): The actual frames per second achieved by the plasma fractal visualization.
        desired_fps (float): The desired frames per second for the plasma fractal visualization.
        fade_manager (WindowFadeManager): Manages the fade effect for the control panel.
        notifications (NotificationManager[GuiNotification]): Manages notifications for the control panel.
    """

    # Notification types for the notification manager

    def __init__(
        self,
        ioman: IoManager,
        params: ShaderParameters
    ):
        random.seed()

        self.ioman = ioman
        self.registry = self.ioman.shaders
        self.presets = self.ioman.presets
        self.params = params

        self.animation_paused = False

        # FPS display
        self.actual_fps = 0.0
        self.desired_fps = 0.0

        # Initialize the fade manager for the control panel
        self.fade_manager = WindowFadeManager(alpha_active=0.85)

        # Initialize the notification manager
        self.notifications = NotificationManager[GuiNotification]()

        # Initialize tab objects
        self.presets_tab = PresetsTab(self.presets, self.params)
        self.recording_tab = RecordingTab(Path("./recordings"), 60, self.notifications)

    def update(self):
        """
        Updates the UI elements in the control panel for managing plasma fractal visualization settings.

        This method handles the layout and interaction logic for the control panel, organizing settings into
        tabs. It allows users to modify plasma fractal parameters directly through graphical controls like sliders and checkboxes.
        """
        with imgui_ctx.begin("Control Panel"):

            # Fade the control panel in or out based on mouse activity and window state
            self.fade_manager.update(
                imgui.get_mouse_pos(),
                True,
                #imgui.is_window_focused(imgui.FocusedFlags_.any_window),
                imgui.get_window_pos(),
                imgui.get_window_size()
            )

            self.show_main_controls()

            self.show_tabs()

    def show_main_controls(self):
        if imgui.button("Randomize"):
            self.params.randomize()

        imgui.same_line()

        # todo: confirm dialog
        if imgui.button("Reset"):
            self.params.reset()

        # todo: FPS display

        parameter_control(self.params.speed, self.registry, "main")
        parameter_control(self.params.paused, self.registry, "main")

        if imgui.button("Step"):
            print("STEP")

    def show_tabs(self):
        with imgui_ctx.begin_tab_bar("Control Tabs") as tab_bar:
            if tab_bar:
                with imgui_ctx.begin_tab_item("Noise") as tab_item_noise:
                    if tab_item_noise:
                        parameter_control(self.params.noise, self.registry, "Noise")

                with imgui_ctx.begin_tab_item("Feedback") as tab_item_feedback:
                    if tab_item_feedback:
                        parameter_control(self.params.feedback, self.registry, "Feedback")

                with imgui_ctx.begin_tab_item("Color") as tab_item_color:
                    if tab_item_color:
                        parameter_control(self.params.color, self.registry, "Color")

                with imgui_ctx.begin_tab_item("Presets") as tab_item_presets:
                    if tab_item_presets:
                        self.presets_tab.show()
                        #self.preset_tab.update(self.presets)

                with imgui_ctx.begin_tab_item("Recording") as tab_item_recording:
                    if tab_item_recording:
                        imgui.text("Recording Tab")
                        # self.recording_tab.update()

    def show_reset_button_and_confirm_dialog(self, params: PlasmaFractalParams):
        """
        Displays the "Reset to Defaults" button and handles the confirmation dialog.

        Args:
            params (PlasmaFractalParams): The parameters of the plasma fractal.
        """
        confirm_dialog_title = "Confirm Reset"

        if imgui.button("Reset"):
            imgui.open_popup(confirm_dialog_title)

        if confirm_dialog("Are you sure you want to reset all settings to their defaults?", confirm_dialog_title):
            params.apply_defaults()
            self.notifications.push_notification(GuiNotification.NEW_PRESET_LOADED)

    def display_fps_same_line(self):
        """
        Displays the current FPS in the same line as the "Reset to Defaults" button, right-aligned to the content area
        and color-coded based on the difference between actual and desired FPS.
        """
        if self.actual_fps:
            tolerance = 0.05 * self.desired_fps
            color = (
                0.2,
                1.0,
                0.2,
                1.0,
            ) if abs(self.actual_fps - self.desired_fps) <= tolerance else (
                1.0,
                0.9,
                0.2,
                1.0,
            )
            fps_text = f"FPS: {self.actual_fps:.0f}"
        else:
            color = (
                1.0,
                0.9,
                0.2,
                1.0,
            )
            fps_text = "FPS: N/A"

            # content_width = imgui.get_content_region_available_width()
            fps_text_width = imgui.calc_text_size(fps_text)[0]

            width = imgui.get_window_width()
            border_width = 1  # 1 pixel on each side
            item_inset = 7  # 7 pixels from the border

            total_inset = fps_text_width + border_width + item_inset - 1  # it's off by 1, idk why

            # Add spacing to align FPS text to the right
            # imgui.same_line(content_width - fps_text_width)
            imgui.same_line(width - total_inset)
            imgui.text_colored(color, fps_text)

            imgui.spacing()
