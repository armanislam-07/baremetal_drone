"""Generate dronebody-v2.stl with Blender 5.2 in background mode."""

from itertools import product
from math import cos, hypot, pi, sin
from pathlib import Path

import bmesh
import bpy

# Dimensions are in millimeters. Centers were measured from dronebody.stl.
MOTOR_X = 76.6764
MOTOR_Y = 83.1764
MOTOR_BORE = 8.65
MOTOR_SEAT = 2.8
COLLAR_HEIGHT = 12.0
COLLAR_RADIUS = 8.5
WIRE_BORE = 5.8
DECK_THICKNESS = 2.8
ARM_THICKNESS = 4.5
CIRCLE_SEGMENTS = 96


def circle(x, y, radius):
    return [
        (x + radius * cos(2 * pi * i / CIRCLE_SEGMENTS),
         y + radius * sin(2 * pi * i / CIRCLE_SEGMENTS))
        for i in range(CIRCLE_SEGMENTS)
    ]


def convex_hull(points):
    def half(sequence):
        boundary = []
        for point in sequence:
            while len(boundary) >= 2:
                a, b = boundary[-2:]
                if (b[0] - a[0]) * (point[1] - a[1]) > (b[1] - a[1]) * (point[0] - a[0]):
                    break
                boundary.pop()
            boundary.append(point)
        return boundary[:-1]

    ordered = sorted(set(points))
    return half(ordered) + half(reversed(ordered))


def solid(name, rings):
    count = len(rings[0])
    vertices = [vertex for ring in rings for vertex in ring]
    faces = [tuple(reversed(range(count)))]
    for layer in range(len(rings) - 1):
        lower = layer * count
        upper = lower + count
        for i in range(count):
            j = (i + 1) % count
            faces.append((lower + i, lower + j, upper + j, upper + i))
    faces.append(tuple(range(len(vertices) - count, len(vertices))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def prism(name, outline, bottom, top):
    return solid(name, [[(x, y, z) for x, y in outline] for z in (bottom, top)])


def rounded_box(name, x, y, width, length, radius, bottom, top):
    points = []
    for sx, sy in product((-1, 1), repeat=2):
        points.extend(circle(x + sx * (width / 2 - radius),
                             y + sy * (length / 2 - radius), radius))
    return prism(name, convex_hull(points), bottom, top)


def boolean(body, tool, operation):
    bpy.context.view_layer.objects.active = body
    modifier = body.modifiers.new(tool.name, 'BOOLEAN')
    modifier.object = tool
    modifier.operation = operation
    modifier.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    body = rounded_box('Brushed quad frame', 0, 0, 83, 96, 8, 0, DECK_THICKNESS)
    for sx, sy in product((-1, 1), repeat=2):
        x, y = sx * MOTOR_X, sy * MOTOR_Y
        arm = convex_hull(circle(sx * 26, sy * 30, 13) + circle(x, y, COLLAR_RADIUS))
        boolean(body, prism('Tapered arm', arm, 0, ARM_THICKNESS), 'UNION')
        collar = prism('Motor collar', circle(x, y, COLLAR_RADIUS - 0.25), 3.5, COLLAR_HEIGHT)
        boolean(body, collar, 'UNION')

        # The horizontal shoulder supports the motor and leaves a lead exit.
        profile = [
            (-1, WIRE_BORE / 2),
            (MOTOR_SEAT, WIRE_BORE / 2),
            (MOTOR_SEAT, MOTOR_BORE / 2),
            (COLLAR_HEIGHT - 0.7, MOTOR_BORE / 2),
            (COLLAR_HEIGHT, MOTOR_BORE / 2 + 0.7),
            (COLLAR_HEIGHT + 1, MOTOR_BORE / 2 + 0.7),
        ]
        rings = [[(px, py, z) for px, py in circle(x, y, radius)]
                 for z, radius in profile]
        boolean(body, solid('Stepped motor bore', rings), 'DIFFERENCE')

        window = rounded_box('Deck opening', sx * 17, sy * 21, 25, 29, 4, -1, 6)
        boolean(body, window, 'DIFFERENCE')
        strap = rounded_box('Strap slot', sx * 37.5, sy * 20, 3.5, 14, 1.75, -1, 6)
        boolean(body, strap, 'DIFFERENCE')

    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.00002)
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    mesh.to_mesh(body.data)
    mesh.free()
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    modifier = body.modifiers.new('Triangulate for STL', 'TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    return body


def validate(body):
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    assert all(edge.is_manifold and edge.is_contiguous for edge in mesh.edges)
    assert min(face.calc_area() for face in mesh.faces) > 1e-10
    pending = [next(iter(mesh.verts))]
    visited = set(pending)
    while pending:
        vertex = pending.pop()
        for edge in vertex.link_edges:
            neighbor = edge.other_vert(vertex)
            if neighbor not in visited:
                visited.add(neighbor)
                pending.append(neighbor)
    assert len(visited) == len(mesh.verts)
    assert mesh.calc_volume(signed=True) > 0
    print(f'Frame volume {mesh.calc_volume() / 1000:.2f} cm³')
    print(f'Opposing motor centers {2 * hypot(MOTOR_X, MOTOR_Y):.2f} mm')
    mesh.free()


if __name__ == '__main__':
    frame = build()
    validate(frame)
    bpy.ops.wm.stl_export(
        filepath=str(Path(__file__).with_name('dronebody-v2.stl')),
        export_selected_objects=True,
    )
