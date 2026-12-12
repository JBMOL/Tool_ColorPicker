"""Operations on Maya object and shape color overrides."""

import maya.cmds as cmds


def apply_color(rgb):
    for obj in cmds.ls(selection=True) or []:
        shapes = cmds.listRelatives(obj, shapes=True) or []
        for item in [obj] + shapes:
            cmds.setAttr(item + ".overrideEnabled", 1)
            cmds.setAttr(item + ".overrideRGBColors", 1)
            cmds.setAttr(item + ".overrideColorR", rgb[0])
            cmds.setAttr(item + ".overrideColorG", rgb[1])
            cmds.setAttr(item + ".overrideColorB", rgb[2])


def disable_override():
    selected = cmds.ls(selection=True)
    if not selected:
        cmds.warning("No objects selected.")
        return
    for obj in selected:
        shapes = cmds.listRelatives(obj, shapes=True) or []
        for item in [obj] + shapes:
            if cmds.attributeQuery("overrideEnabled", node=item, exists=True):
                cmds.setAttr(item + ".overrideEnabled", 0)
