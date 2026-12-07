"""Build an editable Blender scene, a GLB and a cover render.

Run with Blender 4.3 or later:
    blender -b -t 8 --python-exit-code 1 --python visualization/build_scene.py
"""
from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

OUTPUT = Path(__file__).resolve().parent
RNG = Random(17)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
model = bpy.data.collections.new("Sapiens | Four conceptual layers")
scene.collection.children.link(model)
studio = bpy.data.collections.new("Render studio")
scene.collection.children.link(studio)


def layer(name):
    collection = bpy.data.collections.new(name)
    model.children.link(collection)
    return collection


def group_for_export(collection):
    root = bpy.data.objects.new(collection.name, None)
    collection.objects.link(root)
    for obj in collection.objects:
        if obj != root:
            obj.parent = root


def move_to(obj, collection, name):
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)
    obj.name = name
    return obj


def color(value):
    channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4
              for v in channels], 1.0)


def material(name, hex_color, metallic=0.0, roughness=0.42, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = color(hex_color)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Emission Color"].default_value = mat.diffuse_color
    shader.inputs["Emission Strength"].default_value = emission
    return mat


housing = material("Graphite anodized aluminum", "243146", .58, .32)
surface = material("Satin ceramic", "29394C", .14)
shadow = material("Carbon composite", "111927", .32)
grid = material("Etched tracks", "3F5870", .50)
violet = material("Ultraviolet", "AB91FB", .22, .30, .28)
lavender = material("Pale lavender", "DECEFF", .15, .34, .30)
teal = material("Sea glass", "55DAC0", .25, .32, .28)
amber = material("Signal amber", "FFB577", .20, .35, .28)


def box(group, name, xyz, size, mat, rounding=.045):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    obj = move_to(bpy.context.object, group, name)
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if rounding:
        bevel = obj.modifiers.new("Machined edges", "BEVEL")
        bevel.width = rounding
        bevel.segments = 3
        bevel.harden_normals = True
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def gem(group, name, xyz, radius, mat, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2 if smooth else 1,
                                         radius=radius, location=xyz)
    obj = move_to(bpy.context.object, group, name)
    obj.data.materials.append(mat)
    if smooth:
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    return obj


def trace(group, name, points, mat, thickness=.020, closed=False):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, xyz in zip(spline.points, points):
        point.co = (*xyz, 1)
    spline.use_cyclic_u = closed
    obj = bpy.data.objects.new(name, curve)
    group.objects.link(obj)
    curve.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def shelf(group, z, accent):
    box(group, "Machined housing", (0, 0, z), (4.75, 2.75, .22), housing, .10)
    box(group, "Inset ceramic", (0, 0, z + .123), (4.49, 2.48, .08), surface)
    box(group, "Underside", (0, 0, z - .14), (4.40, 2.41, .11), shadow)
    box(group, "Front signal strip", (-.47, -1.366, z + .013), (2.27, .027, .054), accent, .012)
    for index in range(4):
        box(group, "Front vent", (1.31 + .17 * index, -1.368, z + .008),
            (.085, .020, .028), grid, .007)
    for x in (-2.06, 2.06):
        for y in (-1.07, 1.07):
            gem(group, "Corner fastener", (x, y, z + .17), .043, accent)
    return z + .17


raw = layer("01 | Pre-linguistic thought")
z = shelf(raw, 6.5, violet)
for index in range(50):
    x = RNG.uniform(-1.83, 1.80)
    y = RNG.uniform(-.89, .89)
    height = RNG.uniform(.13, .83) + .17 * cos(x)
    gem(raw, "Unformed fragment", (x, y, z + height),
        RNG.uniform(.034, .109), lavender if index % 7 == 0 else violet, index % 5 != 0)

concept = layer("02 | Conceptual articulation")
z = shelf(concept, 4.68, lavender)
clusters = [
    [(-1.74, -.59, .28), (-1.33, .38, .55), (-.95, -.42, .74), (-.66, .29, .33)],
    [(-.25, -.58, .44), (.08, .27, .79), (.36, -.10, .45), (.63, .59, .28)],
    [(.99, -.54, .43), (1.19, .25, .72), (1.54, -.10, .37), (1.80, .58, .46)],
]
for cluster in clusters:
    nodes = [(x, y, z + h) for x, y, h in cluster]
    for source, target in ((0, 1), (1, 2), (2, 3), (0, 2)):
        trace(concept, "Named relationship", (nodes[source], nodes[target]), violet, .017)
    for index, node in enumerate(nodes):
        gem(concept, "Concept", node, .13 if index == 1 else .092, lavender)

structured = layer("03 | Structured cognition")
z = shelf(structured, 2.86, teal)
junction = (0, .56, z + .48)
for index, x in enumerate((-1.43, 0, 1.43)):
    trace(structured, "Explicit relationship",
          (junction, (0, .02, z + .48), (x, .02, z + .48), (x, -.49, z + .48)), teal)
    box(structured, ("Assumption", "Constraint", "Open question")[index],
        (x, -.58, z + .29), (.88, .54, .27), housing)
    box(structured, "Inspectable facet", (x, -.58, z + .439), (.68, .36, .055), teal, .018)
box(structured, "Structured representation", junction, (1.15, .62, .44), teal)
for offset in (-.26, 0, .26):
    box(structured, "Record field", (offset, .55, z + .711), (.14, .31, .018), shadow, .006)

execution = layer("04 | Agentic execution")
z = shelf(execution, 1.04, amber)
box(execution, "Delegation console", (0, .54, z + .22), (1.29, .64, .44), shadow)
box(execution, "Console status panel", (0, .54, z + .46), (.99, .42, .042), amber, .018)
for x in (-1.42, 0, 1.42):
    trace(execution, "Delegated work", ((0, .38, z + .075), (0, .10, z + .075),
          (x, .10, z + .075), (x, -.51, z + .075)), amber, .019)
    box(execution, "Worker enclosure", (x, -.60, z + .25), (.83, .62, .50), housing, .075)
    box(execution, "Worker face", (x, -.917, z + .28), (.60, .045, .27), shadow, .021)
    for offset in (-.13, .13):
        gem(execution, "Worker activity indicator", (x + offset, -.946, z + .29), .055, amber)
    box(execution, "Output slot", (x, -.91, z + .14), (.30, .042, .026), grid, .009)

links = layer("Inter-layer connections")
for upper, lower, accent in ((6.5, 4.68, violet), (4.68, 2.86, lavender), (2.86, 1.04, teal)):
    for x in (-1.9, 1.9):
        trace(links, "Structural standoff", ((x, 1.01, lower + .15), (x, 1.01, upper - .12)),
              grid, .037)
    points = [(0, .87, lower + .18), (0, .87, upper - .14)]
    trace(links, "Conceptual transition", points, accent, .022)
    for fraction in (.33, .56, .79):
        gem(links, "Transition marker",
            (0, .87, lower + fraction * (upper - lower)), .047, accent)

for collection in model.children:
    group_for_export(collection)

# Export only the model. The camera, floor and graphic labels belong to the render.
bpy.ops.object.select_all(action="DESELECT")
for obj in model.all_objects:
    obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUTPUT / "sapiens-layers.glb"),
                          use_selection=True, export_format="GLB", export_extras=False)

background = material("Studio backdrop", "101B2A", .06, .74)
box(studio, "Studio floor", (0, 0, -.10), (200, 200, .15), background, 0)
bpy.ops.object.camera_add(location=(9.1, -15.5, 9.9))
camera = move_to(bpy.context.object, studio, "Orthographic cover")
camera.rotation_euler = (Vector((0, 0, 3.75)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 14.0
camera.data.shift_x = .105
scene.camera = camera
bpy.context.view_layer.update()


def screen_label(name, body, x, y, size, tint):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    emission = mat.node_tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = color(tint)
    emission.inputs["Strength"].default_value = 1.25
    mat.node_tree.links.new(emission.outputs[0], mat.node_tree.nodes["Material Output"].inputs["Surface"])
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = body
    curve.size = size
    curve.space_character = 1.05
    curve.materials.append(mat)
    obj = bpy.data.objects.new(name, curve)
    studio.objects.link(obj)
    obj.location = camera.matrix_world @ Vector((x, y, -8))
    obj.rotation_euler = camera.rotation_euler
    obj.visible_shadow = False


screen_label("Series", "S A P I E N S   /   S K I L L S", 3.04, 4.10, .23, "68E2C9")
screen_label("Title", "The shape of an idea", 3.04, 3.56, .48, "F6FBF7")
for label, sub, y, accent in (
        ("01   Pre-linguistic thought", "Intuitions, images and fragments", 2.53, "BCA6FF"),
        ("02   Conceptual articulation", "Name the pieces and their links", 1.06, "DECEFF"),
        ("03   Structured cognition", "Make relationships and uncertainties explicit", -.45, "68E2C9"),
        ("04   Agentic execution", "Delegate a structured brief and inspect the work", -1.94, "FFBA87")):
    screen_label(label, label, 3.04, y, .29, accent)
    screen_label(sub, sub, 3.04, y - .37, .200, "B8C7D4")
screen_label("Scope", "CEP covers layers 01-03. Execution follows.", 3.04, -3.57, .20, "EEF4F3")
screen_label("Model context", "A conceptual model for human practice", 3.04, -3.88, .19, "B8C7D4")


def light(name, xyz, power, size, tint, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    data.color = color(tint)[:3]
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


light("Softbox", (1, -5, 11), 1750, 6.5, "EDF4FF", (0, 0, 3))
light("Purple rim", (-5, 4, 9), 1900, 5, "CAB6FF", (0, 0, 4))
light("Blue fill", (6, 3, 5), 1050, 5, "86DFFF", (0, 0, 3))
world = bpy.data.worlds.new("Studio ambient")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.07, .10, .17, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .40
scene.world = world
scene.render.engine = "CYCLES"
scene.cycles.samples = 80
scene.cycles.use_denoising = False
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x = 1440
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 90
scene.render.filepath = str(OUTPUT / "sapiens-layers.jpg")
bpy.ops.render.render(write_still=True)
