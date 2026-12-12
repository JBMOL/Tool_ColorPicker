import importlib
import os
import sys
import tempfile
import types
import unittest
from unittest import mock


maya = types.ModuleType("maya")
maya.__path__ = []
cmds = mock.MagicMock()
mel = mock.MagicMock()
maya.cmds = cmds
maya.mel = mel
sys.modules["maya"] = maya
sys.modules["maya.cmds"] = cmds
sys.modules["maya.mel"] = mel

from color_picker_tool import core
from color_picker_tool.constants import PREDEFINED_COLORS
import install_color_picker as installer


class CoreTests(unittest.TestCase):
    def setUp(self):
        cmds.reset_mock()
        cmds.ls.return_value = ["control"]
        cmds.listRelatives.return_value = ["controlShape"]
        cmds.attributeQuery.return_value = True

    def test_apply_and_disable_include_object_and_shapes(self):
        core.apply_color((1, 0.5, 0))
        self.assertEqual(cmds.setAttr.call_count, 10)
        cmds.setAttr.assert_any_call("control.overrideColorG", 0.5)
        cmds.setAttr.assert_any_call("controlShape.overrideColorG", 0.5)
        core.disable_override()
        cmds.setAttr.assert_any_call("control.overrideEnabled", 0)
        cmds.setAttr.assert_any_call("controlShape.overrideEnabled", 0)

    def test_disable_warns_when_nothing_selected(self):
        cmds.ls.return_value = []
        core.disable_override()
        cmds.warning.assert_called_once_with("No objects selected.")
        cmds.setAttr.assert_not_called()

    def test_navigation_clamps_and_updates_rgb_label(self):
        styles = types.ModuleType("color_picker_tool.styles")
        with mock.patch.dict(sys.modules, {"color_picker_tool.styles": styles}):
            ui = importlib.import_module("color_picker_tool.ui")
            picker = ui.ColorPicker()
            picker.color_menu = "colorMenu"
            picker.rgb_label = "rgb"
            with mock.patch.object(ui, "styles", styles), mock.patch.object(core, "apply_color") as apply:
                picker.change_color("left")
                apply.assert_called_with(PREDEFINED_COLORS[0][1])
                picker.color_index = len(PREDEFINED_COLORS) - 1
                picker.change_color("right")
                apply.assert_called_with(PREDEFINED_COLORS[-1][1])
                cmds.text.assert_called_with("rgb", edit=True, label="RGB: {}".format(PREDEFINED_COLORS[-1][1]))

    def test_window_navigation_callback_applies_and_displays_color(self):
        styles = types.ModuleType("color_picker_tool.styles")
        styles.tag = mock.Mock()
        styles.apply = mock.Mock()
        styles.set_swatches = mock.Mock()
        with mock.patch.dict(sys.modules, {"color_picker_tool.styles": styles}):
            ui = importlib.import_module("color_picker_tool.ui")
            cmds.window.return_value = "window"
            cmds.button.side_effect = ["left", "right", "disable"]
            cmds.text.side_effect = ["title", "version", "section", "rgb", None, None]
            try:
                with mock.patch.object(ui, "styles", styles), mock.patch.object(core, "apply_color") as apply:
                    picker = ui.ColorPicker()
                    picker.show()
                    right = cmds.button.call_args_list[1].kwargs["command"]
                    right()
                    apply.assert_called_once_with(PREDEFINED_COLORS[1][1])
                    cmds.text.assert_called_with("rgb", edit=True, label="RGB: {}".format(PREDEFINED_COLORS[1][1]))
            finally:
                cmds.button.side_effect = None
                cmds.text.side_effect = None

    def test_dropdown_applies_preset_and_arrows_continue_from_it(self):
        styles = types.ModuleType("color_picker_tool.styles")
        styles.tag = mock.Mock()
        styles.apply = mock.Mock()
        styles.set_swatches = mock.Mock()
        with mock.patch.dict(sys.modules, {"color_picker_tool.styles": styles}):
            ui = importlib.import_module("color_picker_tool.ui")
            cmds.window.return_value = "window"
            cmds.optionMenu.return_value = "colorMenu"
            cmds.button.side_effect = ["left", "right", "disable"]
            cmds.text.side_effect = ["title", "version", "section", "rgb", None, None]
            try:
                with mock.patch.object(ui, "styles", styles), mock.patch.object(core, "apply_color") as apply:
                    picker = ui.ColorPicker()
                    picker.show()
                    count = len(PREDEFINED_COLORS)
                    self.assertEqual(cmds.menuItem.call_count, count)
                    styles.set_swatches.assert_called_once_with("colorMenu", [rgb for _, rgb in PREDEFINED_COLORS])
                    callback = cmds.optionMenu.call_args_list[0].kwargs["changeCommand"]
                    cmds.optionMenu.side_effect = lambda *a, **k: count if k.get("query") else "colorMenu"
                    callback("")
                    apply.assert_called_with(PREDEFINED_COLORS[-1][1])
                    self.assertEqual(picker.color_index, count - 1)
                    cmds.text.assert_called_with("rgb", edit=True, label="RGB: {}".format(PREDEFINED_COLORS[-1][1]))
                    cmds.optionMenu.assert_called_with("colorMenu", edit=True, select=count)
                    callback("")
                    self.assertEqual(apply.call_count, 1)
                    picker.change_color("left")
                    apply.assert_called_with(PREDEFINED_COLORS[-2][1])
                    cmds.optionMenu.assert_called_with("colorMenu", edit=True, select=count - 1)
            finally:
                cmds.button.side_effect = None
                cmds.text.side_effect = None
                cmds.optionMenu.side_effect = None


class InstallerTests(unittest.TestCase):
    def setUp(self):
        cmds.reset_mock()

    def test_install_and_reinstall_copy_files_and_icon(self):
        with tempfile.TemporaryDirectory() as scripts_dir:
            cmds.internalVar.return_value = scripts_dir
            original_path = sys.path[:]
            try:
                installer._install_files()
                installer._install_files()
                for name in installer.PACKAGE_FILES:
                    self.assertTrue(os.path.isfile(os.path.join(scripts_dir, installer.PACKAGE_NAME, name)))
                self.assertTrue(os.path.isfile(os.path.join(scripts_dir, installer.LAUNCHER_NAME)))
                self.assertTrue(os.path.isfile(os.path.join(scripts_dir, installer.PACKAGE_NAME, "icons", installer.ICON_NAME)))
            finally:
                sys.path[:] = original_path

    def test_install_does_not_replace_unrelated_package(self):
        with tempfile.TemporaryDirectory() as scripts_dir:
            cmds.internalVar.return_value = scripts_dir
            package = os.path.join(scripts_dir, installer.PACKAGE_NAME)
            os.mkdir(package)
            marker = os.path.join(package, "__init__.py")
            with open(marker, "w", encoding="utf-8") as file:
                file.write("unrelated\n")
            with self.assertRaises(RuntimeError):
                installer._install_files()
            with open(marker, encoding="utf-8") as file:
                self.assertEqual(file.read(), "unrelated\n")

    def test_shelf_replaces_matching_button_after_creation(self):
        cmds.shelfTabLayout.return_value = "shelf"
        cmds.shelfLayout.side_effect = lambda *args, **kwargs: True if kwargs.get("exists") else ["old"]
        cmds.shelfButton.side_effect = lambda *args, **kwargs: (
            True if kwargs.get("exists") else
            installer.SHELF_ANNOTATION if kwargs.get("query") else "new"
        )
        installer._create_shelf_button("icon.png")
        create = cmds.shelfButton.call_args_list[-1]
        self.assertEqual(create.kwargs["image"], "icon.png")
        self.assertEqual(create.kwargs["bgc"], (1.0, 1.0, 1.0))
        self.assertIn("ColorPicker_Launcher.launch()", create.kwargs["command"])
        cmds.deleteUI.assert_called_once_with("old")


if __name__ == "__main__":
    unittest.main()
