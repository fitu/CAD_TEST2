# ASA thumb-slide clamp

Push the ribbed slide toward the pads to clamp. Pull it back toward the spine to open. A spring retracts the jaw and a ball plunger holds the slide at either end. The adjuster sets how far the jaw moves during the same thumb stroke. The flat at the closed end of the cam transfers the clamp load into both frame rails.

![Clamp shown open and closed at the 3 mm setting](positions.png)

[Print and CAD ZIP](asa_thumb_slide_clamp.zip) · [STEP files](step/) · [Print STLs](print/) · [Validation](validation.json)

| Nominal CAD dimension | Value |
| --- | --- |
| Contact faces | Two flat, parallel 15 × 15 mm pads |
| Open gap at every setting | 60.3 mm |
| Adjustable jaw travel | 0–3.0 mm |
| Closed gap | 60.3–57.3 mm |
| Throat from the inside spine to the pad center | 13 mm |
| Assembled envelope, depth × height × width | 49.3 × 105.2 × 35.0 mm |

The 60.3 mm open gap provides room to fit over the original nominal 59 mm spacing. Set the travel to suit the motion and compliance of the work. Actual travel and loaded gap depend on print fit and frame deflection.

## Print in ASA

1. Print the [unscaled fit coupon](print/ASA_fit_coupon_unscaled.stl) with the intended chamber temperature, cooling, and filament. Check the 40 × 18 mm footprint, the 12 mm height, M4 clearance, and the horizontal teardrop hole. Measure above the first layer.
2. Print one each of numbered STLs 01 through 07 in the supplied orientations. The frame plates lie flat with their open rail grooves facing up. The jaw guide and the Allen-key access port have teardrop roofs. The countersinks and hole entrances are tapered. The moving jaw has a roughly 7.4 mm nut-pocket bridge. Start with supports off and inspect that bridge in your slicer. If your ASA cannot bridge it cleanly, support just the pocket roof with support you can pull out through the side.
3. Use an enclosed printer, 0.2 mm layers, six perimeters and solid infill for the numbered parts. Use a brim for the long plates and the upright slide if needed. Let parts cool in the chamber. Clear the conical seats, rails, nut slot and guide before assembly and check that the slide and jaw move freely.
4. Tap only the ball-plunger pilot in plate 02 to M4 × 0.7. If needed, use a 3.3 mm tap drill first. The other assembly bolt holes are clearance holes.

The numbered STLs already include linear shrink compensation for **0.6% XY and 0.2% Z** in their individual print orientations. The fit coupon and all STEP files use nominal geometry. The jaw guide has 0.30 mm clearance per side, the slide has 0.32 mm per side at its web, and the rail has 0.45 mm vertical clearance. The standard M4 through holes have a 4.65 mm circular section. Verify the actual fit in your ASA before assembling the clamp.

If the coupon measures differently, calculate the shrink fraction as `1 - measured/nominal` for each axis. Regenerate the STLs using the measured shrink, or use slicer compensation with nominal STLs generated with both shrink settings at zero. Use one compensation method per print.

## Hardware

| Qty | Part | Notes |
| --- | --- | --- |
| 5 | M4 × 35 countersunk screws | DIN 7991 style with 90° heads, length including head |
| 5 | M4 plain nuts | 7 mm across flats |
| 6 | M4 plain washers | OD 9 mm × 0.8 mm, one under the adjuster head |
| 1 | M4 × 16 low-head socket screw | DIN 7984 style, 0.7 mm pitch, head about Ø7 × 2.8 mm, fully threaded |
| 1 | M4 nyloc nut | 7 mm across flats, height about 5 mm. Fits the jaw pocket |
| 1 | M5 fender washer | OD 15 mm × 1.2 mm. Its center hole clears the M4 adjuster |
| 1 | Small compression spring | OD 6–7 mm, ID at least 4.6 mm, free length about 9.5 mm, solid height at most 3.0 mm. About 0.7–1.4 N/mm |
| 1 | M4 × 8 spring ball plunger | Light spring force, adjustable from the outside of plate 02 |

## Assemble and adjust

1. Lay the countersunk plate outside face down. Fit the fixed pad, spacer and jaw guide against its inner face, and orient both 15 mm pad faces toward the opening. The jaw guide's shallow circular washer recess faces up toward the slide.
2. Put the fender washer in the guide recess. Insert the nyloc into the jaw from the side, with the nylon ring facing the clamping face. Feed the jaw up through the guide from inside the clamp opening. Put the plain M4 washer under the adjuster head, add the compression spring below it, and thread the adjuster through the fender washer into the nyloc.
3. Before closing the frame, set the top of the adjuster head roughly **7.3 mm above the guide's upper surface** with the jaw seated in the fully open position. The screw should pass through the nylon ring. This is the initial zero-travel setting.
4. Set the slide in the rail with its thumb pad up and the Allen-key port toward the mouth. Close the frame with plate 02 and fit all five countersunk screws, washers and nuts. Seat the hardware evenly. Pull the slide back until the key port lines up with the adjuster. Turn in the ball plunger just far enough to feel the open and closed detents while keeping thumb motion free.
5. With the clamp empty, measure the open gap and move the slide forward to measure the closed gap. Put the slider back at **open** before adjusting through the key port. Establish zero where the gaps match and the cam just meets the screw in the closed position. From zero, turn the adjuster **counterclockwise** to increase the travel. One full turn adds about **0.70 mm**. Four and two-sevenths turns give **3 mm**. Measure the gap change after setting it. The calibrated adjustment limit is 3 mm to preserve the screw's engagement in the locking nut.

## Load check

The prototype was screened for **100 N of centered, short-duration clamp force** using solid ASA sections. The two thick side plates carry the bending in the plane of their print layers. The steel fasteners tie the plates together and the large seating surfaces carry the load in the closed position. The [validation report](validation.json) contains the section estimates, assumptions and CAD motion checks. The loaded gap changes with frame flex. This matters when clamping rigid work with very little draw.

Check the printed assembly with a force gauge before putting it into service. Use a centered test stack, start with a small travel setting, and increase only as needed to reach the intended force. At that force, verify that the slider reaches its flat closed section, both rails are bearing, and the rails and plates show no cracking or whitening. Check that the pads return to the original gap after release. Repeat for the intended dwell time and operating cycles. Printed strength, operating force, and creep have yet to be measured.

## CAD

The open and closed [assembly STEP files](step/) show the mechanism at its 3 mm setting and include the modeled hardware. Individual STEP files are provided for all seven printed components, the coupon, and each distinct fastener, washer, nut, spring and plunger. The steel models use simplified thread geometry.

To regenerate with CadQuery 2.7 and NumPy, run the following from this directory with your measured shrink fractions.

```sh
python generate.py --shrink-xy 0.006 --shrink-z 0.002
python validate.py
```
