# Brushed quadcopter frame

![V3 frame with paired openings in each arm and a forward arrow in the center spine](frame-v3.jpg)

The v3 frame keeps the v2 motor centers and strap locations

| File | Overall size in mm | Solid volume |
| --- | --- | --- |
| [Original](dronebody.stl) | 173.35 × 186.35 × 31.00 | 193.91 cm³ |
| [v2](dronebody-v2.stl) | 170.35 × 183.35 × 12.00 | 43.31 cm³ |
| [v3](dronebody-v3.stl) | 168.35 × 181.35 × 14.00 | 31.75 cm³ |

## Print and fit


<img src="motor-fit.jpg" alt="Split motor collar with a recessed tie groove and a lead channel at the base" width="420">

## Parts and fit

| Part | Dimensions |
| --- | --- |
| BETAFPV 8520 brushed motor set | The documented CW/CCW set has nominal Ø8.50 × 20 mm. The frame uses Ø8.65 mm bores with a 0.7 mm entry chamfer, bottom seating shoulders, and Ø5.8 mm lead exits. The extra 0.15 mm is for print allowance. [BETAFPV specifications](https://betafpv.com/products/8-5x20mm-16000kv-brushed-motors-2cw-2ccw) |
| Ryze Tello 3044P propellers | Ryze specifies 3-inch propellers and two rotation variants. The original 153.35 × 166.35 mm motor-center pattern provides 77.15 mm nominal clearance between the nearest 76.2 mm propeller disks. [Ryze specifications](https://www.ryzerobotics.com/tello-edu/specs), [Tello manual](https://dl-cdn.ryzerobotics.com/downloads/Tello/20180212/Tello%20User%20Manual%20v1.0_EN_2.12.pdf) |
| ST NUCLEO-F103RB reference board | The MB1136 Nucleo-64 PCB outline is 70 × 82.5 mm. The 83 × 96 mm deck has four 3.5 × 14 mm strap slots at x = ±37.5 mm and y = ±20 mm. Use insulating spacers to clear solder joints and headers. The deck uses strap mounting so it can also take other board layouts. [ST board page](https://www.st.com/en/evaluation-tools/nucleo-f103rb.html), [UM1724, Figure 5](https://www.st.com/resource/en/user_manual/dm00105823.pdf) |

