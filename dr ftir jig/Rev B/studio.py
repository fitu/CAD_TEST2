"""Blender scene for photo-style engineering views. Run via render.py."""

import json
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


PALETTE = {
    "machine": ((.27, .34, .40), .35, .43),
    "roller": ((.73, .76, .81), .82, .28),
    "aluminum": ((.62, .68, .73), .74, .37),
    "steel": ((.15, .20, .25), .66, .34),
    "insert": ((.95, .48, .10), .02, .37),
    "spring": ((.45, .51, .57), .69, .31),
    "sensor": ((.12, .31, .58), .42, .37),
    "press": ((.025, .22, .24), .62, .36),
    "lever": ((.91, .32, .055), .04, .38),
    "weight": ((.39, .47, .52), .84, .27),
    "lifting": ((.97, .52, .14), 0., .61),
    "bench": ((.43, .48, .49), .08, .51),
    "leg": ((.20, .26, .29), .54, .42),
    "floor": ((.43, .46, .48), .04, .68),
}

CAMERAS = {
    "01-load": ((-1.76, -1.58, 1.32), (0, 0, .29), 49),
    "02-index": ((-1.57, -.95, .92), (-.04, .07, .20), 52),
    "03-test": ((-1.17, -.84, .98), (.045, .06, .28), 52),
}


def make_material(name, color, metal, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = roughness
    return mat


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def solid_mesh(name, points, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def cube(name, center, size, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    if bevel:
        modifier = obj.modifiers.new("Edge radius", "BEVEL")
        modifier.width, modifier.segments = bevel, 3
        obj.modifiers.new("Surface normals", "WEIGHTED_NORMAL")
    return obj


def strap(y, z_axis, material):
    # Lifting aid shown only for the loading illustration.
    radius = .038
    points = [(-.009, z_axis + .224), (-.038, z_axis + .012)]
    points.extend((radius*cos(t), z_axis+radius*sin(t))
                  for t in (pi + step*pi/36 for step in range(37)))
    points.extend([(.038, z_axis + .012), (.009, z_axis + .224)])
    vertices = [(x, y+offset, z) for x, z in points for offset in (-.012, .012)]
    faces = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(points)-1)]
    obj = solid_mesh("Illustrative web sling", vertices, faces, material)
    thickness = obj.modifiers.new("Strap thickness", "SOLIDIFY")
    thickness.thickness = .002


def setup_scene(label, payload):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials = {name: make_material(name, *values) for name, values in PALETTE.items()}
    for entry in payload["parts"]:
        obj = solid_mesh(entry["name"], entry["vertices"], entry["triangles"], materials[entry["role"]])
        if entry["role"] in ("roller", "weight", "spring", "sensor"):
            for poly in obj.data.polygons:
                poly.use_smooth = True
        # A tiny edge treatment improves readable silhouettes without changing the CAD.
        if entry["role"] in ("aluminum", "press", "lever"):
            bevel = obj.modifiers.new("Render edge radius", "BEVEL")
            bevel.width, bevel.segments = .00033, 2
    cube("Bench top", (0, 0, -.023), (.92, 1.97, .046), materials["bench"], .007)
    for x in (-.38, .38):
        for y in (-.86, .86):
            cube("Bench leg", (x, y, -.318), (.078, .078, .59), materials["leg"], .003)
    cube("Studio floor", (0, 0, -.632), (200, 200, .03), materials["floor"])
    if label == "01-load":
        for y in (-.232, .232):
            strap(y, .2435 + .036 + .0008 + .075, materials["lifting"])
        cube("Illustrative hoist spreader", (0, 0, .586), (.036, .53, .026), materials["steel"], .004)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Soft workshop ambient")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.47, .52, .59, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .42
    for label_light, location, target, power, size in (
            ("Large window", (-1.65, -.45, 2.3), (0, 0, .20), 310, 2.1),
            ("Soft fill", (.70, -.95, 1.65), (0, 0, .18), 155, 1.5),
            ("Back light", (.35, 1.75, 1.9), (0, 0, .25), 235, 1.75)):
        data = bpy.data.lights.new(label_light, "AREA")
        obj = bpy.data.objects.new(label_light, data)
        scene.collection.objects.link(obj)
        obj.location = location
        data.energy, data.shape, data.size = power, "DISK", size
        aim(obj, target)
    pos, target, lens = CAMERAS[label]
    cam = bpy.data.objects.new("Operator camera", bpy.data.cameras.new("Operator camera"))
    scene.collection.objects.link(cam)
    cam.location, cam.data.lens = pos, lens
    aim(cam, target)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .07
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 1260, 840
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = -.7
    return scene


def main():
    cache, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    for label in CAMERAS:
        payload = json.loads((cache / f"{label}.json").read_text())
        scene = setup_scene(label, payload)
        scene.render.filepath = str(output / f"{label}.jpg")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
