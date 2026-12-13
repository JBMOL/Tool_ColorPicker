"""Drag this file from the complete Color Picker folder into Maya's viewport."""

import importlib
import os
import shutil
import sys

import maya.cmds as cmds
import maya.mel as mel


PACKAGE_NAME = "color_picker_tool"
LAUNCHER_NAME = "ColorPicker_Launcher.py"
ICON_NAME = "colorPicker.png"
ARROW_ICON_NAME = "arrow.png"
PACKAGE_MARKER = '"""Color Picker for Autodesk Maya."""'
LAUNCHER_MARKER = '"""Launcher for Color Picker."""'
SHELF_ANNOTATION = "Open Color Picker"
SHELF_ICON_BACKGROUND = (1.0, 1.0, 1.0)
PACKAGE_FILES = ("__init__.py", "constants.py", "core.py", "styles.py", "ui.py")


def _check_marker(path, marker):
    if not os.path.isfile(path):
        raise RuntimeError("The destination is not a Color Picker installation: {}".format(path))
    with open(path, "r", encoding="utf-8") as file:
        if file.readline().strip() != marker:
            raise RuntimeError("The destination is not a Color Picker installation: {}".format(path))


def _copy_file(source, destination):
    if os.path.normcase(os.path.abspath(source)) != os.path.normcase(os.path.abspath(destination)):
        shutil.copy2(source, destination)


def _install_files():
    source_dir = os.path.dirname(os.path.abspath(__file__))
    scripts_dir = os.path.normpath(cmds.internalVar(userScriptDir=True))
    source_package = os.path.join(source_dir, PACKAGE_NAME)
    source_launcher = os.path.join(source_dir, LAUNCHER_NAME)
    source_icon_dir = os.path.join(source_package, "icons")
    if (
        not os.path.isfile(source_launcher)
        or not all(os.path.isfile(os.path.join(source_icon_dir, name)) for name in (ICON_NAME, ARROW_ICON_NAME))
        or not all(os.path.isfile(os.path.join(source_package, name)) for name in PACKAGE_FILES)
    ):
        raise RuntimeError(
            "Keep install_color_picker.py, {} and the complete {} folder together.".format(
                LAUNCHER_NAME, PACKAGE_NAME
            )
        )

    destination_package = os.path.join(scripts_dir, PACKAGE_NAME)
    destination_launcher = os.path.join(scripts_dir, LAUNCHER_NAME)
    if os.path.exists(destination_package):
        _check_marker(os.path.join(destination_package, "__init__.py"), PACKAGE_MARKER)
    if os.path.exists(destination_launcher):
        _check_marker(destination_launcher, LAUNCHER_MARKER)

    os.makedirs(destination_package, exist_ok=True)
    for name in PACKAGE_FILES:
        _copy_file(os.path.join(source_package, name), os.path.join(destination_package, name))
    _copy_file(source_launcher, destination_launcher)
    destination_icon_dir = os.path.join(destination_package, "icons")
    os.makedirs(destination_icon_dir, exist_ok=True)
    for name in (ICON_NAME, ARROW_ICON_NAME):
        _copy_file(os.path.join(source_icon_dir, name), os.path.join(destination_icon_dir, name))

    if scripts_dir in sys.path:
        sys.path.remove(scripts_dir)
    sys.path.insert(0, scripts_dir)
    importlib.invalidate_caches()
    for name in (
        "color_picker_tool.ui", "color_picker_tool.core", "color_picker_tool.styles",
        "color_picker_tool.constants", "color_picker_tool", "ColorPicker_Launcher",
    ):
        sys.modules.pop(name, None)
    return scripts_dir


def _create_shelf_button(icon_path):
    try:
        shelf = cmds.shelfTabLayout("ShelfLayout", query=True, selectTab=True)
    except RuntimeError:
        shelf = None
    if not shelf:
        shelf_top = mel.eval("$tmp = $gShelfTopLevel")
        shelf = cmds.shelfTabLayout(shelf_top, query=True, selectTab=True)
    if not shelf or not cmds.shelfLayout(shelf, exists=True):
        raise RuntimeError("The selected Shelf could not be found.")
    old_buttons = [
        child for child in (cmds.shelfLayout(shelf, query=True, childArray=True) or [])
        if cmds.shelfButton(child, exists=True)
        and cmds.shelfButton(child, query=True, annotation=True) == SHELF_ANNOTATION
    ]
    command = (
        "import sys, importlib\n"
        "import maya.cmds as cmds\n"
        "scripts_dir = cmds.internalVar(userScriptDir=True)\n"
        "if scripts_dir not in sys.path:\n"
        "    sys.path.insert(0, scripts_dir)\n"
        "import ColorPicker_Launcher\n"
        "importlib.reload(ColorPicker_Launcher)\n"
        "ColorPicker_Launcher.launch()"
    )
    cmds.shelfButton(
        parent=shelf,
        label="Color Picker",
        annotation=SHELF_ANNOTATION,
        image=icon_path,
        bgc=SHELF_ICON_BACKGROUND,
        sourceType="python",
        command=command,
    )
    for button in old_buttons:
        cmds.deleteUI(button)


def install():
    scripts_dir = _install_files()
    icon_path = os.path.join(scripts_dir, PACKAGE_NAME, "icons", ICON_NAME)
    try:
        _create_shelf_button(icon_path)
        shelf_message = "\nA Color Picker button was added to the selected Shelf."
    except RuntimeError as error:
        shelf_message = (
            "\nFiles were installed, but the Shelf button could not be created: {}"
            "\nLaunch from the Script Editor with: "
            "import ColorPicker_Launcher; ColorPicker_Launcher.launch()"
        ).format(error)
    cmds.confirmDialog(
        title="Color Picker Installer",
        message="Color Picker installed successfully.\n\nLocation: {}".format(scripts_dir) + shelf_message,
        button=["OK"],
        defaultButton="OK",
    )
    return True


def onMayaDroppedPythonFile(*args):
    """Maya calls this when the installer is dropped onto the viewport."""
    try:
        return install()
    except (OSError, RuntimeError, UnicodeError) as error:
        cmds.confirmDialog(
            title="Color Picker Installation Error",
            message="Installation failed:\n{}".format(error),
            button=["OK"],
            defaultButton="OK",
        )
        raise
