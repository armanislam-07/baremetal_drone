# Brushed quadcopter frame

[Print the v3 frame](dronebody-v3.stl) · [Test one motor mount](motor-fit.stl) · [Open the editable Blender mesh](dronebody-v3.blend)

![V3 frame with paired openings in each arm and a forward arrow in the center spine](frame-v3.jpg)

The v3 frame keeps the v2 motor centers and strap locations. Its **31.75 cm³** solid volume is **26.7% lower** than v2. The difference in printed mass depends on the material, walls and infill.

| File | Overall size in mm | Solid volume |
| --- | --- | --- |
| [Original](dronebody.stl) | 173.35 × 186.35 × 31.00 | 193.91 cm³ |
| [v2](dronebody-v2.stl) | 170.35 × 183.35 × 12.00 | 43.31 cm³ |
| [v3](dronebody-v3.stl) | 168.35 × 181.35 × 14.00 | 31.75 cm³ |

The front arrow points toward +Y. The 2.8 mm deck stays flat under the centered reference board. Each arm blends into the deck with 10 mm radii and ramps up to 5.4 mm. Two rounded openings leave a pair of side rails joined by a short crosspiece.

## Print and fit

Import both STLs in millimeters at 100% scale, flat side down. Print the [2.07 cm³ sample](motor-fit.stl) first with the material and settings intended for the full frame. It is a section of the front-right arm.

<img src="motor-fit.jpg" alt="Split motor collar with a recessed tie groove and a lead channel at the base" width="420">

1. Check that the motor seats on the shoulder 2.8 mm above the bed. If the fit needs adjustment, change `MOTOR_BORE` in [build_v3.py](build_v3.py) and regenerate both parts.
2. Pass the leads through the bottom exit, lay them in the 3.6 mm wide × 1.6 mm deep underside channel and bring them up through the nearest arm opening. Inspect the short bridge over the channel for sag or sharp edges. Secure the leads along a side rail.
3. Try a 2.5 mm wide cable tie in the 3.3 mm wide collar groove. Check for cracking, rotation and axial slip with the actual motor. The split collar and tie are an untested retention design.
4. On the full frame, align the board’s long axis front to back and check underside clearances with spacers in place.

## Parts and fit

| Part | Published dimensions and how they informed the model |
| --- | --- |
| BETAFPV 8520 brushed motor set | The documented CW/CCW set has nominal Ø8.50 × 20 mm cans. The frame uses Ø8.65 mm bores with a 0.7 mm entry chamfer, bottom seating shoulders, and Ø5.8 mm lead exits. The extra 0.15 mm is diametral print allowance. [BETAFPV specifications](https://betafpv.com/products/8-5x20mm-16000kv-brushed-motors-2cw-2ccw) |
| Ryze Tello 3044P propellers | Ryze specifies 3-inch propellers and two rotation variants. The original 153.35 × 166.35 mm motor-center pattern provides 77.15 mm nominal clearance between the nearest 76.2 mm propeller disks. [Ryze specifications](https://www.ryzerobotics.com/tello-edu/specs), [Tello manual](https://dl-cdn.ryzerobotics.com/downloads/Tello/20180212/Tello%20User%20Manual%20v1.0_EN_2.12.pdf) |
| ST NUCLEO-F103RB reference board | The MB1136 Nucleo-64 PCB outline is 70 × 82.5 mm. The 83 × 96 mm deck has four 3.5 × 14 mm strap slots at x = ±37.5 mm and y = ±20 mm. Use insulating spacers to clear solder joints and headers. The deck uses strap mounting so it can also take other board layouts. [ST board page](https://www.st.com/en/evaluation-tools/nucleo-f103rb.html), [UM1724, Figure 5](https://www.st.com/resource/en/user_manual/dm00105823.pdf) |

Before powering the assembly, check the printed bore fit and axial retention with the actual motors. Check that the lead exit passes the connector or unterminated leads as assembled, and keep the leads clear of the propellers. Verify the motor shaft and prop hub fit, and check motor current and thrust with the actual drivers and battery before flight testing. Physical fit, strength, and flight performance have yet to be tested.

## Regenerate

Run from this directory using Blender 5.2. The generator imports primitives and hardware dimensions from [build_frame.py](build_frame.py), the original v2 generator. Save manual edits to the Blender mesh under another name before rebuilding. The command overwrites the v3 Blender file and both v3 STLs.

```sh
blender -b --factory-startup --python-exit-code 1 --python build_v3.py
```

Before export the generator checks each part for a single connected shell, consistent normals, positive volume, degenerate triangles and intersections between nonadjacent faces. It also probes the bores, motor seats, collar splits, tie grooves, lead channels, strap slots and board clearance. These geometry checks do not measure stiffness or thrust margin.
