# DR FTIR jig · Rev C

Rev C locates the Ø72 and Ø40 rollers at eight angles at every axial position. A keyed handwheel and a spring pin travel with the carriage. The journals sit on open bearing pairs so the roller can turn a full revolution in **INDEX**. **TEST** lowers the preset pressure shoe onto the roller over the FTIR face.

| Load | Set axial position | Set angle | Test |
|---|---|---|---|
| [![Loading with the head swung aside](views/01-load.jpg)](views/01-load.jpg) | [![Carriage with the axial knob released](views/02-axial.jpg)](views/02-axial.jpg) | [![Keyed wheel and angular pin at 45 degrees](views/03-angle.jpg)](views/03-angle.jpg) | [![Test shoe lowered with both positions locked](views/04-test.jpg)](views/04-test.jpg) |

The images are CAD renders. [Bench-side operator guide](Operator%20guide.pdf)

## Run a series

1. **Load once.** Fit the size-specific handwheel, latch the shoe up in **INDEX**, and slide to **LOAD (+125 mm on the carriage scale)**. Park and pin the arm. Lower the roller into the open bearings with a lifting aid, keyed end toward the angular pin. Swing back and pin the arm. Use the same LOAD detent for unloading.
2. **Set the axial station.** Pull the carriage pin, slide to the station, and release it into the hole. Leave it engaged while testing the eight angles at that station.
3. **Set an angle.** With the shoe raised, pull the angular knob, turn the handwheel, and release the pin into the marked detent. Check engagement. For continuous free rotation, pull and park the pin in its hold-out position. Release hold-out before testing.
4. **Read.** Move the lever to **TEST**, let the shoe settle, and take the reading. Return to **INDEX** before turning or sliding the roller. Work through the remaining angles, then move the carriage to the next station.

The same angle can stay locked while the carriage moves to another axial station. For an eight-reading pass, leave the axial pin in place and repeat **raise → turn and click → lower and read**.

## Angle and axial datums

**0° is keyway up.** Read clockwise looking into the keyed end from outside the jig. The remaining stops are 45°, 90°, 135°, 180°, 225°, 270° and 315°. At 0° the instrument contacts the underside opposite the keyway. At 180° the keyway points toward the FTIR face. Fit the keyed end at jig **+Y**. Read the mark at the fixed side pointer. [Angle layout and hardware drawings](Rotary%20index%20drawings.pdf)

| Item | Large | Small |
|---|---:|---:|
| Body Ø × length | 72 × 770 | 40 × 330 |
| Outer journal Ø × length | 15 × 18 | 8 × 30 |
| Journal support locations with carriage centered | ±419 | ±194 |
| Carriage travel | ±345 | ±125 |
| Standard axial pattern | 25 pitch plus ±345 endpoints | 25 pitch |
| Handwheel journal fit, example bore | Ø15.07 | Ø8.07 |
| Handwheel bearing land | Ø24 × 11 | Ø24 × 11 |
| Flat keyway design example, width × radial depth × usable length | 4 × 2 × 12 | 4 × 2 × 12 |

Notes and lengths are in mm unless given in degrees. The standard axial coordinate is carriage displacement. The position on the roller at the FTIR face has the opposite sign. The rails, unkeyed-side bridge, machine set-out, clamps, axial strip and gravity press use the Rev B layout. The keyed-side bridge has added clearance for the wheel. The machine rests on its own feet on a flat bench. The fixture clamps to the bench and the mounted rollers keep the same axial travel. [Machine STEP](../../WEIGHT%20TEST/MACHINE.stp) · [Base and pressure head](../Rev%20B)

Mark the existing +125 mm detent **LOAD**. Swing the arm only with the carriage latched at LOAD and the shoe in INDEX. This puts the journal towers clear of the pressure head's sweep for both roller sizes.

## Build and fit

| Qty in use | Part | Specification |
|---:|---|---|
| 1 | Size-specific keyed handwheel | 4140 prehard or equivalent, turned from one blank. Ø38 × 8 dial, eight 5.05 wide × 5.65 long radial slots on Ø27 pitch circle, 8.2 deep from the face. Knurl the rim and engrave the scale as shown. Maintain a smooth, continuous Ø24 bearing land and check its runout on the journal. |
| 1 | Replaceable drive key | Steel insert fitted to the actual keyseat. The example uses a 3.98 mm wide, 10 mm long insert and about 1.87 mm projection below the nominal shaft OD at its center. |
| 2 | Handwheel grub screws | M3 to retain the key and M3 brass tipped to retain the hub on the journal. The wheel applies drive through the key. |
| 1 | Angular indexing plunger | Pull-turn hold-out, Ø5 cylindrical steel nose, 9 mm or more usable stroke, M10 body or equivalent. Use 6 mm nominal engagement and 3 mm nominal retracted clearance from the dial face. Fit a long-stroke indexing plunger or machine a spring-return pin to this envelope. Lock the body after adjusting. |
| 4 | Journal support bearings | 624-ZZ/2Z shielded precision bearings, 4 × 13 × 5, two per end, outer races turning. Select at least 0.35 kN static rating per bearing and verify against measured end loads. |
| 4 | Bearing axles and spacers | Ø4 × 5.5 shoulder with M3 threaded end, Ø6.6 × 0.5 inner-race spacers and low heads bearing on inner races only. |
| 2 | Open yokes | Steel keyed and plain bearing yokes for the chosen size. Keep bearing axes parallel to the journal and square to the yoke reference. Use the same springs, load cells and guides as Rev B. |
| 1 | Keyed-side bridge | Steel, using the Rev C reliefs; 10 thick with a continuous outboard ligament. The plain end retains the Rev B transfer bridge. |
| 2 | Thrust brackets and pads | One rotary-pin bracket and one plain bracket. Attach with M4 screws. Fit M6 nylon axial stop screws to the bracket pilot holes and lock them at the modeled end gap. |

The supplied key sizes are the example dimensions. The CAD assumes a straight keyseat open to the tip of the **outer** journal. Measure the actual journal and use the shop drawing to size the bore and replaceable key. Fit the key on its flanks with bottom clearance. Use a smooth sliding bore fit. Sleeve-to-journal clearance and key fit determine how repeatably the scale is referenced to the roller. If the actual keyseat sits farther inboard, rework the key slot and retainer location to engage it, keeping the Ø24 running land continuous.

Turn the handwheel and socket in one setup. Cut the internal blind keyseat with sinker EDM or a keyseater with end relief. Finish the tangential slot flanks to fit the chosen pin. Fit a bright side pointer to the bracket at the line through the journal center and match its tip to the engraved scale.

Install the hub with the keyway visible and facing up. Slide the hub home, hold slight clockwise bias to seat the key against one flank, and snug its brass-tipped retention screw. Check for angular movement between hub and journal. Fit the axial pads with about 0.8 mm clearance at both ends. Use the hub's central outboard face as the keyed thrust surface. The bracket and pin rise and fall with the keyed cradle. The vertical slot at the engaged pin gives the shaft radial room as it settles while the slot flanks hold the angle. Set the pin to give at least 5 mm engagement and 2 mm clear when parked throughout the measured axial float. Keep at least 85 mm clear outboard of the keyed journal tip for the dial and hand access.

## Commissioning

- In **INDEX**, check the arm sweep at LOAD, then check 360° free rotation and confirm a positive gap at the FTIR face over the production axial positions. Start from the nominal 0.8 mm gap, accounting for support spring sag, roll runout and the hub's running fit. The rotor should turn easily by the rim while the axial pin is engaged.
- Check the angular datum independently with the physical keyway vertical. Verify the eight positions in clockwise order and check repeatability when returning to a stop from either direction. Confirm pin engagement at both ends of the axial float, and check free rotation with the pin parked.
- In **TEST**, verify contact at the intended center region of the Ø61.9 mm face. Check the outer stations and angles with highest runout for vertical tilt or poor contact. Re-level the cradles under the assembled roller and hub as part of setup.
- Keep total settled and transient contact force at or below **2.5 kgf (24.5 N)**. With calibrated readings, measure the downward shoe force P and summed reactions at the plain and keyed ends. At a given position, the face force is `P − (L − L₀) − (R − R₀)`, where L₀ and R₀ are recorded lifted at that same position. Qualify the preset and damping with the actual roller at the angles and axial extremes that give the largest force. See the Rev B setup for the pressure head.

The CAD checks cover the bearing contacts, all eight slots including ±0.25 mm radial motion at engagement, positive pin engagement at the axial stops, wheel clearance, the arm sweep and drop-in loading at LOAD, and centered contact in the nominal TEST poses. The as-built angle accuracy, rotation effort, face load and spectral response require bench verification.

## Files

- [STEP assemblies for both rollers](CAD) include loading, free turn, 45° test and the positive travel limit at 315°.
- [Machined STEP parts](CAD/machined) include both hubs and yoke sets, key examples, bridge and brackets.
- [Rotary index drawings](Rotary%20index%20drawings.pdf) and [operator guide](Operator%20guide.pdf).
- [Part geometry](indexing.py), [assembly and checks](build_rotary.py), [renders](render_rotary.py) and [drawing generator](draw_rotary.py). The generators reuse the adjacent Rev B fixture and the original machine STEP.
