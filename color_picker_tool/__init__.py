"""Color Picker for Autodesk Maya."""


def show():
    from .ui import show as show_ui
    return show_ui()
