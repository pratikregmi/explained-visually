"""Emission materials: everything on the channel glows instead of being lit."""

import bpy


def emission_material(name, color, strength, brightness_from_object_color=False):
    """Create an emission material.

    With ``brightness_from_object_color`` the strength is multiplied by the
    red channel of ``obj.color``, so one material can flash per object:
    key ``obj.color`` (see animation.flash).
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = strength
    if brightness_from_object_color:
        info = nodes.new("ShaderNodeObjectInfo")
        split = nodes.new("ShaderNodeSeparateColor")
        multiply = nodes.new("ShaderNodeMath")
        multiply.operation = "MULTIPLY"
        multiply.inputs[1].default_value = strength
        links.new(info.outputs["Color"], split.inputs[0])
        links.new(split.outputs[0], multiply.inputs[0])
        links.new(multiply.outputs[0], emission.inputs["Strength"])
    links.new(emission.outputs[0], output.inputs["Surface"])
    return mat
