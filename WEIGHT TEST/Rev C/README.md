# Roller positioning fixture · Revision C

Revision C is a freestanding guide for positioning the two rollers on the measuring machine under their own weight. The frame stands on rubber pads on the bench and requires no holes in the bench or machine. One frame and pair of masts serve both rollers. The size-specific journal guides change with the roller.

## 1. Machine geometry and load path

The active measuring face and central opening come from [MACHINE.stp](../MACHINE.stp) and the user's confirmation that the opening has no protrusion. In these assemblies X is transverse, Y is along the roller axis and Z is vertical. The face center is the origin. The supplied source geometry rotates +90° about X into this coordinate system.

| Feature | Dimension |
|---|---:|
| Machine envelope, X × Y × height | 265 × 335 × 243.5 mm |
| Active measuring face at Z = 0 | Ø61.9 mm |
| Central opening | Ø3.0 mm, extending 4.1 mm below the face in the model |
| Surrounding recess | Z = −4.1 mm |
| Highest adjacent shoulders | Z = −0.8 mm |
| Bench plane with the modeled machine bottom directly on the bench | Z = −243.5 mm |

There are no dedicated fixture mounting holes in the STEP. The nearest side-rail faces sit at X = ±145, giving 12.5 mm nominal clearance to the machine housing. The small-roller crossmembers clear the machine end faces by 16.5 mm nominal. The closest printed shoe clears by 3.5 mm in that configuration. Center the frame from the measuring datum and verify the actual gap.

The roller rests on the active face. The central opening divides the nominal bottom contact line into two segments, Y = −30.95 to −1.5 and +1.5 to +30.95 mm. The roller transfers its self-weight directly into the face. The journal guides and frame stay clear of the roller and machine during a valid reading. Check the 0.8 mm shoulder margin with the actual roller, especially if it bows under its own weight.

## 2–3. Fixture options and selection

```text
A  [weighted tower]     machine      [weighted tower]
B  [bench-edge clamp]   machine      [bench-edge clamp]
C  [guide] ═══ joined freestanding frame ═══ [guide]
                          machine
```

| Concept | Advantages | Limitations |
|---|---|---|
| A. Two independent weighted towers | Easiest to place and store. | Can drift or tip individually. Alignment resets if either tower moves. |
| B. Bench-edge clamps | High holding force without drilling. | Requires accessible, suitable bench edges at both guide locations. |
| C. Joined ladder frame | Resists independent tower movement. Common bench footprint and two indexed crossmember locations. | Uses full-length rails and needs a clean, flat supporting area. |

Use the joined ladder frame. The two longitudinal rails and transverse beams register both journal towers relative to each other. Only four rubber pads touch the bench. Moving the same crossmembers between marked stations provides an economical changeover without drilling.

## 4. Frame and journal guides

Two 4040 heavy aluminum rails, each 860 mm long, sit at X = ±165. Two common 2040 transverse beams, each 290 mm long, sit 40 mm high with 20 mm depth along Y. Metal top joining plates connect the transverse beams to the long rails. The rails and beams share a top elevation of Z = −199.5 with the modeled 4 mm pads fitted. Mark both crossmember positions on the rails using a square and a common midpoint datum.

A keyed 100 × 46 × 12 mm printed shoe attaches each mast to the middle of a transverse beam. Two Ø5.5 mm holes at 76 mm pitch along X take M5 bolts and slot-6 T-nuts. The 40.6 mm square shoe pocket is 2.5 mm deep. The 194 mm mast extends from Z = −190 to Z = +4. Cut it slightly short if the face-to-bench dimension is uncertain, then shim with hard, flat stock to the measured datum. The guide head locates on a 40.6 mm square × 6 mm pocket. Two side bolts through Ø5.5 mm holes in the skirts fasten it to the mast T-slots, leaving the journal slot clear for installation. Each guide head has a vertical slot through the outer journal and a removable M4-mounted bridge. The guide walls limit transverse movement and yaw. A soft-tip M5 stop at each end limits axial movement. The slot floor and bridge leave the roller free to settle and rotate. Under normal load the roller also remains clear of both axial stops.

The frame footprint is 370 mm across X × 860 mm along Y for both rollers. The large installed assembly extends to 898 mm along Y at the guide heads and stops. Allow space beyond both rail ends for handling and removing the bridges.

## 5–6. Roller configurations

| Nominal dimension | Large | Small |
|---|---:|---:|
| Roller body Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Total length | 862 | 418 |
| Roller center height above measuring face | 36 | 20 |
| Beam, mast and guide center Y | ±419 | ±194 |
| Guide slot width | 15.6 | 8.6 |
| Guide axial thickness | 10 | 10 |

All mast centerlines are at X = 0. In the large configuration the slot spans Y = 414–424 at the positive end, within the Ø15 outer journal span of Y = 413–431. The slot is mirrored at the other end. Check the shoulder clearance with the actual roller at both axial limits. If needed, adjust the large crossmembers slightly outboard on their slots while keeping the guide entirely within each Ø15 section. The small configuration has more axial room around the guide.

## 7–8. Critical settings and stability

| Setting | Nominal value |
|---|---:|
| Transverse journal clearance | 0.30 mm per side |
| Journal-to-slot-floor gap | 2.50 mm |
| Journal-to-bridge gap | 6.00 mm |
| Journal-tip clearance to axial stop | 0.80 mm per end |
| Rail-to-machine housing gap | 12.50 mm |

The slots use the nominal journal OD plus 0.60 mm. Confirm the actual journal diameters and tune the printed slots as required. The fixture establishes a position window, so set the roller visually or with an indicator at the window midpoint for repeatable measurements. Adjust with the roller resting on the face, then tighten and recheck. No hand pressure should be needed to get the roller into the correct settled position.

Use a flat, clean bench of sufficient size and capacity for the complete machine, roller and fixture. Check that all four rubber pads contact without rocking and that no bench features contact the frame or roller. A simple stability estimate uses frame weight W, pad friction coefficient μ, lateral distance b from the frame center of gravity to the support edge and pull height h. Incipient sliding is approximately μW and tipping is approximately Wb/h. For illustration, a 5 kg frame with b = 165 mm and h = 280 mm tips at about 29 N, and slides at about 17 N if μ = 0.35. The actual bench, pads and frame determine these values.

Use a spring scale to confirm at least 15 N horizontal pull resistance at roller-axis height in each direction before installing a roller. Increase force gradually and stop at the first sign of rail movement, racking or pad lift. Recheck the housing gap afterward. The 15 N check is a practical setup target. Impact and lifting capacity remain unverified. If the frame moves, clean or replace the pads and correct rocking, then repeat the check.

## 9. Printing and manufacturing

Use PETG or ASA, dry filament, 0.2–0.25 mm layers, five to six perimeters and five or more solid layers at the top and bottom. Use around 40% infill with dense or solid material in bolt seats, guide roots and shoe interfaces. Use metal crossmember plates and compatible T-nuts for the two profile types. Verify at least 4 mm screw engagement into the nuts without bottoming. Print the bridge flat. Orient the guide and shoe to get continuous perimeters through the connecting walls. Follow the CAD for the keyed mating surfaces and keep support residue clear of them. Deburr and fit the slots with calipers and feeler gauges. Choose heat-set inserts to match the pilot and polymer. Clean pads and bearing surfaces before setup.

## 10. Bill of materials

| Item | Qty. | Specification |
|---|---:|---|
| Side rails | 2 | 4040 heavy extrusion, 860 mm, slot 8 |
| Crossmembers | 2 | 2040 extrusion, 290 mm, slot 6, 40 mm dimension vertical |
| Masts | 2 | 4040 extrusion, slot 8, 194 mm, M8 bottom end tap |
| Rubber pads | 4 | 40 × 60 × 4 mm non-marking NBR, adhered to rail undersides at X = ±165, Y = ±400 |
| Crossmember top joining plates | 4 | 5 mm aluminum L-plates from 74 × 67 blanks, four Ø5.5 mm holes each |
| Joining plate hardware | 16 sets | M5 × 12 button screws and washers, eight slot-8 and eight slot-6 M5 T-nuts |
| Keyed mast shoes | 2 | Printed, common |
| Shoe-to-crossmember hardware | 4 sets | M5 × 18 bolts, washers and slot-6 M5 T-nuts. Adjust bolt length to the actual nut depth. |
| Shoe-to-mast screws | 2 | M8 × 20 button head |
| Journal guides | 2 per size | Printed, 15.6 mm or 8.6 mm slot |
| Guide-to-mast hardware | 4 sets | M5 × 14 button heads, washers and slot-8 M5 T-nuts. Preinstall nuts if they require end entry. |
| Journal bridges | 2 | Printed, common |
| Bridge hardware | 4 sets | M4 × 12 socket heads and heat-set inserts matched to Ø5.5 × 6 mm pilots |
| Axial stops | 2 sets | M5 × approximately 18 mm soft-tip screws, jam nuts and inserts matched to Ø6.4 × 6 mm pilots |
| Hard shims | As needed | Thin flat metal for setting the mast height |

The 5 mm plate is cut from a 74 × 67 mm blank. From the lower-left corner, the outline vertices are (0,47), (50,47), (50,0), (74,0), (74,67) and (0,67). The centers of the four Ø5.5 holes are (62,15), (62,39), (9,57) and (29,57). Use the [joining plate STEP](CAD/fabrication/frame_joining_plate.step) to lay out and orient the plate. Mirror the placement at the other corners.

## 11. Assembly and commissioning

1. Remove the roller from the area. Lay the rail frame out around the machine with the longitudinal midpoint and X center aligned to the active face. Fit the rubber pads and square the frame with the metal joining plates. Maintain the housing clearance.
2. Set the transverse beams to the correct station pair and fit the mast shoes, masts and matching guide heads. Back out the axial stops and remove both bridges. Do the bench pull check before installing the roller.
3. Verify the machine's rated capacity against the intended roller mass. A solid steel roller at the larger dimensions weighs approximately 25 kg. Use suitable handling assistance and lower the roller onto the face without levering against the guides.
4. Center the roller. Adjust the frame and guide alignment to open both transverse clearances. Set the axial stop tips 0.80 mm away at each end. Fit and tighten the bridges, then verify the floor, bridge and machine shoulder gaps. Check that the roller turns freely at several clock positions.
5. Zero the empty machine with its normal procedure. Run at least three reinstallation cycles at the same roller position and compare readings. For a check of the complete load path, compare the measured force with the roller's independently measured mass times local gravity. Use the machine's accuracy and reference procedure as the acceptance basis. Maintain all gaps through rotation and reinstallation.
6. When changing rollers, remove the roller first. Slide and lock both transverse beams at the other marks, swap the guide heads, then reset and verify the clearances.

## 12. CAD and drawings

- [Large installed assembly](CAD/large_installed.step) and [small installed assembly](CAD/small_installed.step)
- [STEP fixture assemblies, exploded views and print exports](CAD)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Parametric assembly source](build.py), [frame source](frame.py) and [drawing source](drawings.py)

Both STEP configurations passed nominal interference checks. The heads, bridges and axial stops cleared the roller when checked at ±2 mm vertical travel, including at the ±0.8 mm axial limits. A small downward perturbation confirmed that initial machine contact is confined to the active face. Use the physical pull test and load check to verify stability and the real load path on the bench.
