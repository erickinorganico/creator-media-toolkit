# Scale, units and LDraw in one page

## LDraw in a minute

- A `.ldr` file is text. Each part is one line: `1 <colour> x y z a b c d e f g h i <part>.dat` (position in LDU, then a 3x3 rotation matrix).
- **Units.** 1 stud pitch = 20 LDU = 8 mm. A brick is 24 LDU high (9.6 mm); a plate or tile is 8 LDU (3.2 mm). 1 LDU = 0.4 mm.
- **y points down** in LDraw: negative y is higher. Bricks and plates have their origin at the top centre, so a part at y = -24 sits on top of another at y = 0.
- **Conversion to Blender.** `blender = (x, z, -y) * 0.0004` metres (z up). Imported parts face -Y. Keep the figure facing -Y and the cameras at -Y looking toward +Y.
- **Hidden trap.** Imported LDraw objects carry a -90 degree X rotation. To lie a tile flat, rotate it 90 degrees; names carry a numeric prefix (`00003_3626b.dat.001`), so find parts by substring, and sort by that number if you pair meshes with a metadata list (assert the lengths match).
- **Common colour codes:** 0 black, 15 white, 14 yellow, 25 orange, 4 red, 320 dark red, 1 blue, 272 dark blue, 322 sky blue, 2 green, 70 reddish brown, 28 dark tan, 19 tan, 71 light grey, 72 dark grey, 379 bluish grey, 484 dark orange. The full table is in `LDConfig.ldr`. Translucent orange is 57 (an invented code breaks the import).
- **Useful parts:** baseplate 3811; tiles 3070b (1x1), 3069b (1x2), 2431 (1x4), 6636 (1x6), 4162 (1x8); bricks 3005, 3004, 3010, 3001, 3003; plates 3020, 3022, 3023, 3024, 3034; round 3941 (2x2), 6141 (1x1 round, LED), 98138 (round tile); grille 2412b; cone 4589; technic with hole 3700; plate 2x10 3832; tools 4006 (wrench), 55300 (screwdriver), 4522 (hammer); cup 3899; plant 6064; lamp shade 3942c.
- For other parts search the first line of each `.dat` (`0 Brick 2 x 4`).

## Figure assembly (validated, do not change by hand)

| Part | Position | Notes |
|---|---|---|
| Torso (e.g. 973p0l) | y = -72 | |
| Head (plain 3626b for a face decal) and hair | torso - 24 in y | printed head 3626bp85 is the reference for eye spacing |
| Right arm **3818** | x = -15.552, y = 8.88, Rz(+9.791 degrees) | the 3818 is the RIGHT arm and sits at negative x; the 3819 is its mirror at +15.552 |
| Hands 3820 | arm + R_arm @ (-/+5, 19, -10), with R_arm @ Rx(45) | local x of the right hand must be -5, otherwise the clip goes through the arm |
| Hips 3815 | y + 32 | |
| Legs 3816 / 3817 | y + 44 | |

Part-name prefixes used to classify meshes after import: 973 and 76382 torso, 3626 head, 3818 right arm, 3819 left arm, 3815 hips, 3816 right leg, 3817 left leg; a 3820 whose parent contains 3818 is the right hand.

## Real scale in Blender

- Blender unit = metre. ImportLDraw `realScale=1.0` gives 1 LDU = 0.4 mm.
- ImportLDraw options that sell "plastic": baked bevels, gaps between parts, LGEO colours, high-resolution primitives (p/48), curved walls, stud logos off unless you want them, no ground plane.
- A figure is about 40 mm tall; its face centre is about 31–36 mm above the floor.
- Floor = top of the studs, not the plate: `8 * 0.0004 + 0.0017` m over a base of plates.
- The head of a standard figure turns only about Z (stiff neck). Do not nod it more than about 2 degrees.

## Loose parts at rest

To leave a loose piece resting on a surface without floating or clipping: measure its world bounding box in the pose it will rest in, move it so the lowest point equals the surface height. Never assume the origin is the centre of the piece.
