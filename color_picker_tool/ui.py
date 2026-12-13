"""Maya interface for navigating preset colors."""

import maya.cmds as cmds

from . import core, styles
from .constants import PREDEFINED_COLORS, TOOL_AUTHOR, TOOL_DATE, TOOL_NAME, TOOL_VERSION, WINDOW_NAME


class ColorPicker:
    def __init__(self):
        self.color_index = 0

    def change_color(self, direction):
        if direction == "left":
            index = max(0, self.color_index - 1)
        elif direction == "right":
            index = min(len(PREDEFINED_COLORS) - 1, self.color_index + 1)
        else:
            index = self.color_index
        self.select_color(index)

    def select_color(self, index):
        self.color_index = index
        rgb = PREDEFINED_COLORS[self.color_index][1]
        core.apply_color(rgb)
        cmds.optionMenu(self.color_menu, edit=True, select=index + 1)
        cmds.text(self.rgb_label, edit=True, label="RGB: {}".format(rgb))

    def select_from_menu(self, *args):
        index = cmds.optionMenu(self.color_menu, query=True, select=True) - 1
        if index != self.color_index:
            self.select_color(index)

    def show(self):
        if cmds.window(WINDOW_NAME, exists=True):
            cmds.deleteUI(WINDOW_NAME)
        window = cmds.window(
            WINDOW_NAME,
            title="{} V{}".format(TOOL_NAME, TOOL_VERSION),
            widthHeight=(260, 180),
            sizeable=False,
        )
        cmds.columnLayout(adjustableColumn=True, columnOffset=("both", 12))
        cmds.separator(style="none", height=12)
        cmds.rowLayout(numberOfColumns=2, adjustableColumn=1, columnWidth2=(190, 46))
        styles.tag(cmds.text(label=TOOL_NAME, annotation="{} | {}".format(TOOL_AUTHOR, TOOL_DATE), align="left"), "appName")
        styles.tag(cmds.text(label="V{}".format(TOOL_VERSION), align="right"), "hint")
        cmds.setParent("..")
        cmds.separator(style="none", height=12)
        styles.tag(cmds.text(label="SELECT A COLOR", align="left"), "sectionLabel")
        cmds.separator(style="none", height=4)
        cmds.rowLayout(numberOfColumns=3, adjustableColumn=2, columnWidth3=(44, 132, 44), generalSpacing=8)
        left_button = cmds.button(label="", annotation="Previous color", width=44, height=28, command=lambda *args: self.change_color("left"))
        self.color_menu = cmds.optionMenu(width=132, height=28, changeCommand=self.select_from_menu)
        for _ in PREDEFINED_COLORS:
            cmds.menuItem(label=" ", parent=self.color_menu)
        right_button = cmds.button(label="", annotation="Next color", width=44, height=28, command=lambda *args: self.change_color("right"))
        cmds.setParent("..")
        cmds.separator(style="none", height=12)
        rgb = PREDEFINED_COLORS[self.color_index][1]
        self.rgb_label = cmds.text(label="RGB: {}".format(rgb), align="left")
        cmds.separator(style="none", height=12)
        cmds.button(label="Disable override", height=28, command=lambda *args: core.disable_override())
        cmds.separator(style="none", height=16)
        styles.apply(window)
        styles.set_arrow_icons(left_button, right_button)
        styles.set_swatches(self.color_menu, [color for _, color in PREDEFINED_COLORS])
        cmds.showWindow(window)
        return window


def show():
    return ColorPicker().show()
