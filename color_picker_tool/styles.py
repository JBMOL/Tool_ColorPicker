"""Dark theme based on docs/UI_COLORS.md."""

import os

from maya import OpenMayaUI as omui

try:
    from PySide6 import QtCore, QtGui, QtWidgets
    from shiboken6 import wrapInstance
except ImportError:
    from PySide2 import QtCore, QtGui, QtWidgets
    from shiboken2 import wrapInstance


STYLE = """
QWidget { background-color: #0F1012; color: #F7F8F8; font-size: 11px; font-weight: 400; }
QLabel[role="appName"] { font-size: 14px; font-weight: 700; }
QLabel[role="sectionLabel"] { color: #8A8F98; font-size: 9px; font-weight: 600; }
QLabel[role="hint"] { color: #8A8F98; font-size: 10px; }
QPushButton { background-color: #1F2126; border: 1px solid #2C2E34; border-radius: 6px; padding: 0px 8px; min-height: 26px; }
QPushButton:hover { background-color: #26282D; }
QPushButton:focus, QPushButton:pressed { border: 2px solid #828FFF; }
QComboBox { background-color: #17181B; border: 1px solid #2C2E34; border-radius: 6px; padding: 0px 8px; min-height: 28px; }
QComboBox:focus { border: 2px solid #828FFF; }
QComboBox QAbstractItemView { background-color: #1F2126; selection-background-color: #252840; selection-color: #F7F8F8; }
"""


def _widget(control, window=False, kind=None):
    pointer = omui.MQtUtil.findWindow(control) if window else omui.MQtUtil.findControl(control)
    if not pointer:
        raise RuntimeError("Could not find Maya UI control: {}".format(control))
    return wrapInstance(int(pointer), kind or QtWidgets.QWidget)


def tag(control, role):
    _widget(control).setProperty("role", role)


def apply(window):
    _widget(window, window=True).setStyleSheet(STYLE)


def set_arrow_icons(left, right):
    path = os.path.join(os.path.dirname(__file__), "icons", "arrow.png")
    pixmap = QtGui.QPixmap(path)
    if pixmap.isNull():
        raise RuntimeError("Could not load arrow icon: {}".format(path))
    painter = QtGui.QPainter(pixmap)
    painter.setCompositionMode(QtGui.QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QtGui.QColor("#F7F8F8"))
    painter.end()
    left_pixmap = pixmap.transformed(QtGui.QTransform().rotate(180))
    for control, image in ((left, left_pixmap), (right, pixmap)):
        button = _widget(control, kind=QtWidgets.QPushButton)
        button.setIcon(QtGui.QIcon(image))
        button.setIconSize(QtCore.QSize(18, 18))


def set_swatches(menu, colors):
    """Shows each dropdown item as a color swatch instead of text"""
    combo = _widget(menu, kind=QtWidgets.QComboBox)
    combo.setIconSize(QtCore.QSize(96, 14))
    for index, rgb in enumerate(colors):
        pixmap = QtGui.QPixmap(96, 14)
        pixmap.fill(QtGui.QColor("#6B6F78"))
        painter = QtGui.QPainter(pixmap)
        painter.fillRect(1, 1, 94, 12, QtGui.QColor(*(round(component * 255) for component in rgb)))
        painter.end()
        combo.setItemIcon(index, QtGui.QIcon(pixmap))
        combo.setItemText(index, "")
