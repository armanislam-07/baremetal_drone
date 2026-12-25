"""Build the v3 frame and a single-mount fit sample with Blender 5.2."""

import sys
from itertools import product
from math import acos, atan2, cos, hypot, pi, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_frame import (  # share v2 hardware interfaces and mesh primitives
    DECK_THICKNESS, MOTOR_SEAT, MOTOR_X, MOTOR_Y, WIRE_BORE,
    boolean, circle, convex_hull, prism, rounded_box, solid, validate,
)

MOTOR_BORE = 8.65  # Tune for your printer using motor-fit.stl.
DECK_WIDTH, DECK_LENGTH = 83, 96
SPAN = hypot(MOTOR_X, MOTOR_Y)
ARM_HEIGHT = 5.4
FOOT_RADIUS = 7.5
COLLAR_RADIUS = 6.85
HEIGHT = 14.0
TIE_RADIUS = 6.2
TIE_BOTTOM, TIE_TOP = 8.6, 11.9
LEAD_WIDTH, LEAD_DEPTH = 3.6, 1.6
CORNERS = list(product((-1, 1), repeat=2))


def hull(*disks):
    """Tangent lines between round ends avoid sharp inside corners."""
    return convex_hull([p for disk in disks for p in circle(*disk)])


def cut_deck(body):
    for sx, sy in CORNERS:
        # Leave a solid center, a cross, and a broad web at each arm root.
        opening = hull(*[(sx*x, sy*y, 4) for x, y in (
            (10, 19), (19, 8.5), (27.5, 8.5), (27.5, 23), (14, 38), (10, 38)
        )])
        boolean(body, prism('Deck window', opening, -1, 6), 'DIFFERENCE')
        strap = rounded_box('Strap', sx*37.5, sy*20, 3.5, 14, 1.75, -1, 6)
        boolean(body, strap, 'DIFFERENCE')

    # Through-cut points to +Y and remains visible from underneath.
    arrow = [(-1.4, 31), (1.4, 31), (1.4, 35), (3.5, 35),
             (0, 40), (-3.5, 35), (-1.4, 35)]
    boolean(body, prism('Front', arrow, -1, 6), 'DIFFERENCE')


def arm_outline(sx, sy):
    """Join the motor foot to the two deck edges with tangent 10 mm fillets."""
    def arc(x, y, radius, start, end, steps):
        angles = (start + (end-start)*i/steps for i in range(steps+1))
        return [(sx*(x + radius*cos(a)), sy*(y + radius*sin(a))) for a in angles]

    # The spar edges are common tangents of the foot and a Ø24.5 root at r=51.
    axis = atan2(MOTOR_Y, MOTOR_X)
    delta = acos((12.25 - FOOT_RADIUS) / (SPAN - 51))
    lower, upper = axis - delta, axis + delta
    radius = 10
    # Each blend center is one radius outside both the deck and the arm.
    side = DECK_WIDTH/2 + radius
    front = DECK_LENGTH/2 + radius
    offset = FOOT_RADIUS + radius
    side_y = MOTOR_Y + (offset - (side-MOTOR_X)*cos(lower))/sin(lower)
    front_x = MOTOR_X + (offset - (front-MOTOR_Y)*sin(upper))/cos(upper)
    return (arc(side, side_y, radius, pi, lower+pi, 16)
            + arc(MOTOR_X, MOTOR_Y, FOOT_RADIUS, lower, upper, 48)
            + arc(front_x, front, radius, upper-pi, -pi/2, 16))


def add_arm(body, sx, sy):
    """Use distance from the origin and transverse offset in each arm's plane."""
    x, y = sx*MOTOR_X, sy*MOTOR_Y
    u, v = x/SPAN, y/SPAN

    def xy(r, t=0):
        return (u*r - v*t, v*r + u*t)

    def lathe(name, profile):
        return solid(name, [[(a, b, z) for a, b in circle(x, y, radius)]
                            for z, radius in profile])

    outline = arm_outline(sx, sy)
    if sx != sy:
        outline.reverse()
    arm = prism('Arm', outline, 0, ARM_HEIGHT)
    # Ramp from the flat board area to full spar height.
    section = [(30, DECK_THICKNESS), (55, DECK_THICKNESS),
               (66, ARM_HEIGHT), (66, 7), (30, 7)]
    ramp = solid('Root ramp', [[(*xy(r, t), z) for r, z in section]
                               for t in (25, -25)])
    boolean(arm, ramp, 'DIFFERENCE')
    boolean(body, arm, 'UNION')
    for r1, a, r2, b in [(63, 6.1, 77, 4.9), (90, 4.1, SPAN-13, 3.1)]:
        slot = hull((*xy(r1), a), (*xy(r2), b))
        boolean(body, prism('Spar opening', slot, -1, 7), 'DIFFERENCE')

    # The lead pair runs under the seat and comes up in the outer arm window.
    channel = [xy(r, t) for r, t in (
        (SPAN-15, -LEAD_WIDTH/2), (SPAN, -LEAD_WIDTH/2),
        (SPAN, LEAD_WIDTH/2), (SPAN-15, LEAD_WIDTH/2)
    )]
    boolean(body, prism('Lead channel', channel, -1, LEAD_DEPTH), 'DIFFERENCE')

    slope = COLLAR_RADIUS - TIE_RADIUS
    collar = lathe('Tie collar', [
        (4, COLLAR_RADIUS), (TIE_BOTTOM-slope, COLLAR_RADIUS),
        (TIE_BOTTOM, TIE_RADIUS), (TIE_TOP, TIE_RADIUS),
        (TIE_TOP+slope, COLLAR_RADIUS), (HEIGHT-0.5, COLLAR_RADIUS),
        (HEIGHT, COLLAR_RADIUS-0.5),
    ])
    boolean(body, collar, 'UNION')
    bore = lathe('Motor and leads', [
        (-1, WIRE_BORE/2), (MOTOR_SEAT, WIRE_BORE/2),
        (MOTOR_SEAT, MOTOR_BORE/2), (HEIGHT-0.7, MOTOR_BORE/2),
        (HEIGHT, MOTOR_BORE/2+0.7), (HEIGHT+1, MOTOR_BORE/2+0.7),
    ])
    boolean(body, bore, 'DIFFERENCE')

    # Two opposing slits, with round ends above the arm.
    slit = hull((0, 6.9, 0.8), (0, HEIGHT+1, 0.8))
    saw = solid('Collar split', [[(*xy(SPAN+d, t), z) for d, z in slit]
                                 for t in (9, -9)])
    boolean(body, saw, 'DIFFERENCE')


def clean_mesh(body):
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.00002)
    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    bmesh.ops.dissolve_limit(mesh, angle_limit=0.0003, verts=list(mesh.verts), edges=list(mesh.edges))
    mesh.to_mesh(body.data)
    mesh.free()
    body.data.update()


def triangulate(body):
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.triangulate(mesh, faces=list(mesh.faces))
    mesh.to_mesh(body.data)
    mesh.free()
    body.data.update()


def sample_from(body):
    """Keep the actual front-right mount, including the mouth of the wire path."""
    part = body.copy()
    part.data = body.data.copy()
    part.name = 'Motor fit sample'
    bpy.context.collection.objects.link(part)
    u, v = MOTOR_X/SPAN, MOTOR_Y/SPAN
    clip = [(u*r-v*t, v*r+u*t) for r, t in (
        (SPAN-17, -12), (SPAN+10, -12), (SPAN+10, 12), (SPAN-17, 12)
    )]
    boolean(part, prism('Sample bounds', clip, -1, HEIGHT+1), 'INTERSECT')
    for vertex in part.data.vertices:
        vertex.co -= Vector((MOTOR_X, MOTOR_Y, 0))
    return part


def check_fit(body, sample=False):
    """Probe the finished triangles, including cuts that could silently fail."""
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    tree = BVHTree.FromBMesh(mesh)
    mesh.faces.ensure_lookup_table()
    for i, j in tree.overlap(tree):
        if i < j:
            assert set(mesh.faces[i].verts).intersection(mesh.faces[j].verts), (i, j)
    mesh.free()

    def top(x, y, expected):
        hit = tree.ray_cast((x, y, HEIGHT+1), (0, 0, -1))[0]
        actual = hit.z if hit is not None else None
        assert actual == expected or (actual is not None and expected is not None
                                      and abs(actual-expected) < 0.001), (x, y, actual, expected)

    if not sample:
        top(0, 0, DECK_THICKNESS)
        top(0, 35, None)
    for sx, sy in ([(1, 1)] if sample else CORNERS):
        u, v = sx*MOTOR_X/SPAN, sy*MOTOR_Y/SPAN
        x, y = (0, 0) if sample else (sx*MOTOR_X, sy*MOTOR_Y)
        top(x, y, None)
        top(x+3.6*u, y+3.6*v, MOTOR_SEAT)
        top(x+5.6*u, y+5.6*v, HEIGHT)
        top(x-13*u, y-13*v, None)
        for offset in (0.1-LEAD_WIDTH/2, 0, LEAD_WIDTH/2-0.1):
            start = (x-offset*v, y+offset*u, LEAD_DEPTH-0.05)
            assert tree.ray_cast(start, (-u, -v, 0), 13)[0] is None
        for direction in (-1, 1):
            assert tree.ray_cast((x, y, 7), (-direction*v, direction*u, 0), 9)[0] is None
            for z, radius in [(7, COLLAR_RADIUS), (10, TIE_RADIUS), (13, COLLAR_RADIUS)]:
                start = (x+9*direction*u, y+9*direction*v, z)
                distance = tree.ray_cast(start, (-direction*u, -direction*v, 0))[3]
                assert abs(9-distance-radius) < 0.005, (x, y, z, distance)
            for z, radius in [(2, WIRE_BORE/2), (3, MOTOR_BORE/2), (13, MOTOR_BORE/2)]:
                distance = tree.ray_cast((x, y, z), (direction*u, direction*v, 0))[3]
                assert abs(distance-radius) < 0.005, (x, y, z, distance)
        if not sample:
            for dy in (-6.95, -5.25, 0, 5.25, 6.95):
                top(sx*37.5, sy*(20+dy), None)
            for dx in (-1.7, 1.7):
                top(sx*(37.5+dx), sy*20, None)
            top(sx*35, sy*41.25, DECK_THICKNESS)
            top(70*u, 70*v, None)
            top(84*u, 84*v, ARM_HEIGHT)


def export(body, name):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.wm.stl_export(filepath=str(HERE / name), export_selected_objects=True)


def save_blend(body):
    """Save an editable mesh in mm with the whole frame in view."""
    units = bpy.context.scene.unit_settings
    units.system = 'METRIC'
    units.scale_length = 0.001
    units.length_unit = 'MILLIMETERS'
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    body.color = (0.045, 0.22, 0.31, 1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.region_3d.view_distance = 235
                view.region_3d.view_rotation = Vector((-45, 150, -205)).to_track_quat('-Z', 'Y')
                view.region_3d.view_perspective = 'ORTHO'
                view.shading.color_type = 'OBJECT'
                view.shading.show_cavity = True
                view.overlay.show_floor = False
                view.overlay.show_cursor = False
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'dronebody-v3.blend'), compress=True)


if __name__ == '__main__':
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    frame = rounded_box('Drone frame v3', 0, 0, DECK_WIDTH, DECK_LENGTH, 8, 0, DECK_THICKNESS)
    for corner in CORNERS:
        add_arm(frame, *corner)
    # Remove coplanar seams before the slot cutters cross the arm roots.
    clean_mesh(frame)
    cut_deck(frame)
    sample = sample_from(frame)
    clean_mesh(frame)
    clean_mesh(sample)
    editable = frame.data.copy()
    for part in (frame, sample):
        triangulate(part)
        print(part.name, list(part.dimensions))
        validate(part)
        check_fit(part, part == sample)
    export(frame, 'dronebody-v3.stl')
    export(sample, 'motor-fit.stl')

    bpy.data.objects.remove(sample, do_unlink=True)
    frame.data = editable
    save_blend(frame)
