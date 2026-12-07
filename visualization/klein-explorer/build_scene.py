"""Build the Klein diorama with Blender 4.3+."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, metal=0.0, glow=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = .32
    shader.inputs["Emission Color"].default_value = mat.diffuse_color
    shader.inputs["Emission Strength"].default_value = glow
    return mat


black = material("Midnight ceramic", (.023, .045, .065), .30)
trim = material("Dark titanium", (.065, .13, .17), .63)
amber = material("Amber | initial idea", (1, .21, .022), .15, .35)
mint = material("Mint | fresh pass", (.06, .85, .62), .16, .30)
ivory = material("Ivory | shared criteria", (.78, .88, .91), .10, .26)


def box(name, xyz, size, mat, bevel=.03, yaw=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = yaw
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def rail(name, start, end, width, mat):
    a, b = Vector(start), Vector(end)
    delta = b - a
    return box(name, (a + b) / 2, (delta.length, width, .055), mat,
               min(.012, width / 4), math.atan2(delta.y, delta.x))


def group(name, objects):
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    for obj in objects:
        obj.parent = root


def tile(name, x, y, mat, size=.62):
    body = box(name, (x, y, .30), (size, size, .32), trim, .075)
    lid = box(name + " cap", (x, y, .476), (size * .79, size * .79, .055), mat)
    return [body, lid]


deck = [box("Floating display base", (0, 0, -.20), (8.30, 5.65, .49), black, .20),
        box("Anodized top plate", (0, 0, .075), (8.0, 5.35, .15), trim, .07)]
for x in (-3.65, 3.65):
    for y in (-2.32, 2.32):
        deck.append(box("Deck fastener", (x, y, .17), (.19, .19, .05), ivory, .02))
group("00 | Display deck", deck)

origin = (0, -1.93)
a = (-2.25, -.72)
b = (2.25, -.72)
gate = (0, 1.14)
result = (0, 2.06)
group("01 | Goal and constraints", tile("Shared brief", *origin, ivory, .76))
for title, node, accent, side in (("02 | First idea", a, amber, -1),
                                    ("03 | Reframe from the brief", b, mint, 1)):
    next_node = (side * 1.54, .50)
    pieces = tile(title, *node, accent, .82) + tile("Candidate", *next_node, accent, .57)
    for start, end in ((origin, node), (node, next_node), (next_node, gate)):
        pieces.append(rail("Exploration route", (*start, .20), (*end, .20), .095, accent))
    for i in range(3):
        pieces.append(box("Candidate observation", (node[0] + (i - 1) * .25, node[1] + .65, .22),
                          (.13, .19, .11), accent, .02))
    group(title, pieces)

pieces = tile("Compare on evidence", *gate, ivory, .80)
pieces += tile("Provisional decision", *result, mint, .55)
pieces.append(rail("Evidence to decision", (*gate, .20), (*result, .20), .095, ivory))
for side in (-1, 1):
    pieces.append(box("Evidence lane", (side * .53, 1.14, .23), (.14, .54, .12), ivory))
group("04 | Evidence and decision", pieces)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=str(OUT / "klein-two-passes.glb"),
                          export_format="GLB", use_selection=True)
floor = material("Indigo backdrop", (.012, .022, .036))
box("Studio floor", (0, 0, -.79), (120, 120, .12), floor, 0)
bpy.ops.object.camera_add(location=(5.2, -8.5, 10.1))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, -.05, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 11.2
scene.camera = camera


def light(xyz, power, size, color):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    obj = bpy.context.object
    obj.data.energy = power
    obj.data.size = size
    obj.data.color = color
    obj.rotation_euler = (-obj.location).to_track_quat("-Z", "Y").to_euler()


light((0, -4, 8), 1550, 7, (.78, .86, 1))
light((-6, 2, 4), 1100, 5, (1, .44, .20))
light((4, 5, 6), 1800, 5, (.35, 1, .8))
scene.world = bpy.data.worlds.new("Studio ambient")
scene.world.color = (.12, .12, .12)
scene.render.engine = "CYCLES"
scene.cycles.samples = 56
scene.cycles.use_denoising = False
scene.render.resolution_x = 1200
scene.render.resolution_y = 870
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 88
scene.render.filepath = str(OUT / "klein-diorama.jpg")
bpy.ops.render.render(write_still=True)
