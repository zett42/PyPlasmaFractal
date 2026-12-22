from imgui_bundle import imgui

from Model.Parameter.Color import Color


class FormattedToolTip:
    def __init__(self, *lines):
        self.lines = []

        for line in lines:
            if isinstance(line, str):
                self.add_text(line)
            else:
                self.add_line(line)

    def __bool__(self):
        return any(any(part for part in line) for line in self.lines)

    def show(self):
        if not self:
            return

        _, item_min_y = imgui.get_item_rect_min()
        _, item_height = imgui.get_item_rect_size()

        window_pos_x, _ = imgui.get_window_pos()
        window_size_x, _ = imgui.get_window_size()

        tooltip_x = window_pos_x + window_size_x
        tooltip_y = item_min_y

        imgui.set_next_window_pos(
            (
                tooltip_x,
                tooltip_y,
            )
        )

        imgui.begin_tooltip()

        self.render()

        imgui.end_tooltip()

    def add_text(self, *text):
        for x in text:
            if x:
                self.add_line([FormattedToolTip.text(x)])

    def add_section(self, text):
        self.lines.append([FormattedToolTip.section(text)])

    def add_subsection(self, text):
        self.lines.append([FormattedToolTip.subsection(text)])

    def add_line(self, line):
        self.lines.append(line)

    def add_lines(self, *lines):
        self.lines.extend(lines)

    def clear(self):
        self.lines = []

    def render(self):
        for line in self.lines:
            for part in line:
                part()
                imgui.same_line()

            imgui.new_line()

    @staticmethod
    def text_colored(color, text):
        return lambda: imgui.text_colored(color, text)

    @staticmethod
    def text(text):
        return lambda: imgui.text(text)

    @staticmethod
    def bullet():
        return lambda: imgui.bullet()

    @staticmethod
    def section(text):

        return lambda: FormattedToolTip.text_glow(
            text,
            (
                1.0,
                1.0,
                1.0,
                1.0,
            )
        )()

    @staticmethod
    def subsection(text):
        return lambda: FormattedToolTip.text_glow(
            text,
            (
                0.5,
                1.0,
                1.0,
                1.0,
            )
        )()

    @staticmethod
    def text_glow(text, color, glow_alpha=0.03, strength=4):
        return lambda: FormattedToolTip._glow(text, color, glow_alpha, strength)

    @staticmethod
    def _glow(text: str, color:imgui.ImVec4, glow_alpha: float, glow_strength: int):
        original_pos = imgui.get_cursor_pos()

        max_offset = glow_strength * 2
        alpha_step = glow_alpha / max_offset

        # Render the glow effect
        for dx in range(-glow_strength, glow_strength + 1):
            for dy in range(-glow_strength, glow_strength + 1):
                if dx != 0 or dy != 0:
                    offset = abs(dx) + abs(dy)
                    alpha = max(glow_alpha - offset * alpha_step, 0.0)
                    glow_color_with_alpha = imgui.ImVec4(
                        *color[:3],
                        alpha,
                    )
                    imgui.set_cursor_pos(
                        (
                            original_pos.x + dx,
                            original_pos.y + dy,
                        )
                    )

                    imgui.text_colored(glow_color_with_alpha, text)
                    imgui.set_cursor_pos(original_pos)

        # Render the main text
        imgui.set_cursor_pos(original_pos)
        imgui.text_colored(color, text)
