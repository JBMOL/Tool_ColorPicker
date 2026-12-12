# Color Picker

**Maya Utility Tool**  
**Version 0.8**

Color Picker is a Maya utility for quickly assigning preset RGB override colors to selected objects, such as rig controls and curves.
Step through the presets with the arrow buttons or pick one from the color-swatch dropdown. The color is applied immediately.

## Author

- **JaimeBM**
- https://github.com/JBMOL

## Features

- Apply 33 preset colors to the selected objects and their shapes.
- Step through the presets with the `<--` and `-->` buttons.
- Pick a preset from the color-swatch dropdown between the arrows; it stays in sync with the arrows.
- See the RGB value of the current color.
- Disable the color override on the selected objects and their shapes.

## Screenshot

<img src="color_picker_tool/images/colorPickerToolV0.8.png" alt="Color Picker V0.8 interface" width="360">

## Module Structure

```text
color_picker_tool/
    constants.py  - Tool metadata and preset colors
    core.py       - Color override logic
    styles.py     - Dark UI theme
    ui.py         - Maya UI

ColorPicker_Launcher.py
    Standalone launcher for running the tool

main.py
    Launcher for running the tool after installation
```

## Installation

1. Open Maya.
2. Drag `install_color_picker.py` into the Maya viewport.
3. The installer copies `ColorPicker_Launcher.py` and the `color_picker_tool` package into Maya's user scripts folder.
4. A Color Picker shelf button is added to the currently selected shelf.

Keep `install_color_picker.py`, `ColorPicker_Launcher.py` and the complete `color_picker_tool` folder together.
The installer can be run again to update the installed files.

It will not overwrite an unrelated `color_picker_tool` package or launcher.

## Running the Tool

Click the Color Picker shelf button.

Or run in the Script Editor:

```python
import ColorPicker_Launcher
ColorPicker_Launcher.launch()
```

If the shelf button cannot be created, use the Script Editor command to launch the tool.

## Compatibility

Tested with:
Autodesk Maya 2027

Requires Maya with Python 3 and its graphical interface.

## License

This project is licensed under the MIT License.

Copyright (c) 2026 JBMOL

See the LICENSE file included in this package.
