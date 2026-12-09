# Springless ASA rocker clamp

Push the thumb rocker toward the pads to clamp. Bring it back to its upright stop to open. A steel shoulder screw is captured in the jaw slot and drives it both ways. At the closed stop the rocker is 7° past center, so the work load presses it into the stop. The hardware list uses standard screws and nuts and has zero springs and zero washers.

![Open and closed rocker clamp at the 3 mm setting](positions.png)

[Full ZIP](asa_springless_rocker_clamp.zip) · [Assembly and component STEP files](step/) · [Print STLs](print/) · [Checks](validation.json)

| Nominal size | Value |
| --- | --- |
| Contact faces | Two flat, parallel 15 × 15 mm pads |
| Open gap | 60.3 mm |
| Adjustable jaw travel | 0–3 mm |
| Closed gap | 60.3–57.3 mm |
| Throat depth to pad center | 13 mm |
| Open envelope, depth × height × width | 54.0 × 107.5 × 43.0 mm |

The open assembly fits over the original nominal 59 mm gap. The maximum setting adds about 0.023 mm of momentary travel as the rocker crosses center. Running clearance and frame flex affect the measured loaded gap.

## Print in ASA

- Print one of each of parts 01 through 08 in the supplied orientations. The two flat frame plates carry the load in the plane of the print layers. The horizontal pilot and access holes use sloped roofs. The drive-plate screw seats are conical. Check the short bridge in the pad-down jaw at the top of its follower slot. Start with supports off. If the jaw slot bridges poorly on your printer, use localized removable support.
- Start with an enclosed printer, 0.2 mm layers, six perimeters and solid infill for the numbered parts. Let them cool in the chamber. Clean the journal bore, rotor, guide and follower slot. The journal has **0.34 mm radial running clearance**, the guide has **0.30 mm per side**, and the M4 assembly clearance holes have a **4.65 mm cylindrical section**.
- The numbered STLs are pre-scaled for **0.6% XY and 0.2% Z** linear ASA shrinkage. The STEP files and the [fit coupon](print/ASA_fit_coupon_unscaled.stl) use nominal geometry. The coupon is 44 × 26 × 12 mm with a Ø20.84 mm journal bore. Use the coupon with your filament and chamber settings. Regenerate or rescale as needed using one shrink compensation method at a time.

## Hardware

| Qty | Item |
| --- | --- |
| 5 | M4 × 35 DIN 7991 style 90° countersunk screws |
| 5 | M4 flanged nuts with a flat bearing face |
| 1 | ISO 7379 shoulder screw, Ø6 mm × 12 mm shoulder, M5 thread |
| 1 | M5 plain hex nut, 8 mm across flats and 4 mm thick |
| 2 | M3 × 16 90° countersunk screws |
| 2 | M3 plain hex nuts |
| 1 | M3 × 12 flat-point socket set screw and one M3 square nut, 5.5 mm across |
| 1 optional | M3 × 8 solid nylon-tip set screw for unloaded rocker drag |

## Assemble

1. Slip the rotor journal into the large hole in the drive plate from inside the frame. Drop the two M3 hex nuts into the rotor's inboard pockets. Offer the thumb rocker to the outside of the plate and install the two M3 countersunk screws. The rocker should turn between the two stops. The upright lever is open.
2. Place the M3 square nut in the rocker pocket and start the radial M3 set screw through it. Place the M5 nut in the long rocker window with its flats against the window walls. Leave the set screw backed off enough to give the eccentric room to move.
3. Feed the moving jaw up through its guide. Offer this subassembly to the rotor in the open position, with the close-fitting guide scallop toward the rotor. Insert the Ø6 shoulder screw through the jaw's horizontal slot and the eccentric slot in the rotor. Engage the M5 nut in the rocker window. The Ø6 shoulder should seat in the rotor while remaining free in the jaw slot.
4. Install the fixed pad, spine spacer and guide between the frame plates. Fit all five M4 screws and flanged nuts and tighten evenly. The large opening in the cover plate gives hex-key access to the shoulder screw.
5. For unloaded position retention, tap the top pilot in the drive plate M3 × 0.5 and install the optional solid nylon-tip screw. Adjust it to give light drag while keeping the rocker easy to turn.

## Set the travel

1. Open the clamp and remove the work. Loosen the M5 shoulder screw through the cover plate just enough for it to slide radially. The rocker window keeps the M5 nut from turning.
2. Turn the M3 set screw to move the follower toward the pads for more travel. To reduce travel, back the set screw out and shift the follower toward the pivot until the M5 nut meets the flat tip. Near the center the jaw has about zero draw. One full M3 turn changes the draw by about **0.5 mm**.
3. Seat the M3 tip against the M5 nut and snug the shoulder screw. The stop screw braces the setting against clamp load. Verify the rocker reaches both stops. Measure the difference between open and closed gaps while lightly biasing the jaw the same way in both states. Set the measured draw between **0 and 3 mm**.

The M3 adjustment is for setting travel with the rocker open. The rocker is the operating control. Check the loaded force on the intended workpiece, especially when drawing together a rigid stack.

## Validation and CAD

The STEP models show the open and closed assemblies at the 3 mm setting. The `step/` directory also contains a nominal STEP for every printed part and each distinct hardware item. Threads are represented by simplified solids. The CAD sweep checks clearance at 175 poses, confirms both rigid stops and measures the two contact faces.

The frame and steel follower were section-checked at **100 N of centered, short-duration clamp force**. The drive plate was checked taking the entire force. A printed load test is still required. Verify that the rocker reaches its closed stop under the intended load, the stroke setting stays in place, and the jaw returns freely through the intended number of cycles. Check sustained load and creep if the application holds the clamp closed.

Regenerate using CadQuery 2.7 and NumPy with the measured shrink fractions.

```sh
python generate.py --shrink-xy 0.006 --shrink-z 0.002
python validate.py
```
