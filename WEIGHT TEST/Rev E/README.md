# One-piece roller positioning stands · Revision E

Print two identical freestanding support bodies. The large roller fits into their integral journal pockets. For the small roller, turn the bodies end for end and slide one printed adapter onto each. The pocket roofs and backstops are integral. The stands sit on rubber pads and their ballast is permanently bonded into the bases. The roller rests under its own weight on the machine's active face.

## 1. Machine geometry and measurement

The [machine STEP](../MACHINE.stp) defines the envelope and the Ø61.9 mm face. The user confirmed that the face is active and that nothing protrudes from the central opening. In the fixture CAD, X is transverse, Y runs along the roller and Z is vertical. The active face center is the origin. The supplied machine rotates +90° about X into this frame.

| Feature | Dimension |
|---|---:|
| Machine envelope, X × Y × height | 265 × 335 × 243.5 mm |
| Active measuring face | Ø61.9 mm at Z = 0 |
| Central opening | Ø3 mm, modeled 4.1 mm deep |
| Surrounding recess | Z = −4.1 mm |
| Highest adjacent shoulders | Z = −0.8 mm |
| Bench plane with the modeled machine bottom directly on the bench | Z = −243.5 mm |

On the nominal centerline the roller bears on two segments of the measuring face, from Y = −30.95 to −1.5 and +1.5 to +30.95 mm. The pocket floor, roof, sides and backstops stay clear in the centered measuring position. The two stands carry their own weight to the bench. Check for any roller contact with the machine shoulders, particularly if the real roller bends under its own weight.

## 2. Design choice

The linked Rev C frame controls the spacing between guides but uses long rails and individual mounting hardware. Rev D makes the stands independent with separate steel plates, extrusion masts and printed heads. Rev E consolidates the base, mast, large journal pocket and adapter track into one print. A permanently filled ballast base preserves the independent bench setup. A single small-roller adapter per stand replaces the separate head and bridge hardware.

```text
  support slides in → [pocket] · journal ━━ roller ━━ journal · [pocket] ← support slides in
                                             ↓
                                     active measuring face
```

The floor and roof limit vertical excursions. The side faces limit transverse motion and yaw. The end walls limit axial drift. These are clearance features during measurement. A stand or adapter contacting a journal indicates that the roller needs to be re-centered. The closed pockets require axial installation and removal.

## 3. Support body and slide-on adapter

Each body has a 246 × 220 × 52 mm integral base with R8 corners, a ribbed integral mast and two open ballast wells. The wells are 100 × 180 × 46 mm with a 6 mm floor. The four 45 × 45 × 4 mm non-marking rubber pads center at local X = ±98 and local Y = ±82.5 relative to the base center. With nominal pads on the modeled bench, the plastic base bottom is at Z = −239.5 mm.

The large pocket is 15.6 mm wide, from floor Z = 26 to roof Z = 49.5. Its entry begins at local Y = −5 and the backstop is at local Y = +12.8. Use the large guide plane as the stand placement datum. The printed roof captures the journal. A 6 × 2.8 mm opening over the end of the pocket admits a feeler gauge.

The small adapter is a single sliding print. The male dovetail runs from Z = −2 to +38 mm and is 26 mm wide at local Y = 18 and 31 mm wide at Y = 23. The female channel has about 0.30 mm normal flank clearance and 0.40 mm depth clearance. Its lead-in starts from below and its roof seats on the tongue at Z = 38. Slide the adapter down until that seat closes. Its main envelope lies at X = ±21, local Y = 18.3 to 47 and Z = −4 to +44. The Ø8 journal pocket is 8.6 mm wide, from floor Z = 13.5 to roof Z = 30. The entry is at local Y = +47 with a 0.8 mm lead-in, and the backstop is at local Y = +26.2. A 4.6 × 2.8 mm roof opening gives access to the tip clearance.

## 4. Large and small setups

| Nominal dimension | Large | Small |
|---|---:|---:|
| Roller body Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Overall roller length | 862 | 418 |
| Roller axis above measuring face | 36 | 20 |
| Roller axis above nominal bench | 279.5 | 263.5 |
| Guide plane Y | ±419 | ±194 |
| Body placement Y | ±419 | ±236 |
| Base center Y | ±329 | ±326 |
| Base footprint X × Y | 246 × 878 | 246 × 872 |
| Pocket width | 15.6 | 8.6 |
| Clearance to either side, centered | 0.30 | 0.30 |
| Journal floor clearance | 2.50 | 2.50 |
| Journal roof clearance | 6.00 | 6.00 |
| Axial tip clearance per end | 0.80 | 0.80 |

For the large setup, each body's base extends inward beneath its integral pocket. For the small setup, rotate each body 180° about Z relative to its large orientation. Move it to the small body location and slide the adapter down its track. The adapter projects inward toward the journal. The left and right stands use the same prints. The machine remains wider than the 246 mm bases. Allow at least another 28 mm at each end of the nominal footprint for docking travel, plus working space for lifting the roller.

## 5. Printing and ballast

Use PETG or ASA with an upright build volume of at least approximately 250 × 225 × 300 mm. Check printer margin for brims and keep clear of the head's travel limits. A 0.4–0.6 mm nozzle, 0.2–0.25 mm layers, five to six perimeters and at least five solid top and bottom layers are a practical starting point. Use 40% infill with dense or solid regions at the mast-to-base junction, well floors and walls, pocket roofs and dovetail. The body STL is upright with the base on the plate. The adapter STL is oriented with its journal mouth on the bed. Use removable supports at exterior ledges as needed and keep support residue off the dovetail flanks. Remove all supports and debris from the pockets and slide. Check bridge overhangs and ensure any support can be removed through the pocket opening. Fit the small adapter by hand before filling the body, and lightly deburr the slide if needed.

Permanently pot dry steel shot using an epoxy compatible with the print material. The modeled fill height is 40 mm. Leave the cured fill below the rim and keep it at or below 42 mm. At 40 mm fill depth the two wells hold 1.44 L total. Reaching 6.3 kg of cured ballast requires a bulk density of about 4.38 kg/L, so verify the shot-and-binder mix in a small known volume before filling. Use the epoxy supplier's lift-depth, cure and ventilation instructions. Fill in controlled thin pours to limit heat and distortion, and allow the material to cure fully.

Weigh the empty body and the finished body. **Each stand requires at least 6.3 kg of cured fill**, divided approximately equally between the two wells. A finished dry stand is typically around 7 kg, depending on the print. The fill should remain bonded without loose shot. Bond the pads to a clean, flat underside and recheck that all four touch on the bench.

## 6. Stability and verification

Ballast provides overturning resistance. The pads provide grip on the bench. A first estimate of sliding resistance is μW, with actual bench friction coefficient μ and the complete stand's weight W. For tipping the comparable estimate is Wb/h, where b is the distance from the center of mass to the support edge and h is the height of the horizontal pull. The conservative model gives a minimum tipping threshold of 15.4 N at the larger roller-axis height, using pad-center support lines and 6.3 kg of cured fill. This is a static tipping estimate for a nonsliding stand. Actual pad compression, print mass distribution and surface condition govern the installed result.

With no roller in the pockets, apply a slow **15 N horizontal pull** to each finished stand at its actual roller-axis height from +X, −X, +Y and −Y. Use the actual bench. Check for any movement, rocking or pad lift. Clean the bench and pads or correct foot contact, then repeat if either stand moves. The pocket roofs are travel limits. Impact and lifting capacity remain unverified.

CAD checked the machine and both rollers at their nominal positions, with the initial roller contact confined to the measuring face. It checked non-interference at combinations of ±2 mm vertical and ±0.8 mm axial roller offsets, as well as stages through 28 mm of axial stand approach. A physical installation check still determines whether the printed pocket, machine height, actual journal and bench allow the intended clearances.

## 7. Assembly and commissioning

1. Verify the machine's load rating and the roller's known mass. A solid steel example of the larger roller is about 25 kg. Use suitable handling assistance and secure the roller against unintended motion during setup.
2. Choose the stand orientation for the roller type and slide on the small adapters if required. Inspect the guide surfaces, ballast and pads. Stage the stands outside the journal tips and complete the pull proof individually before installing the roller.
3. Zero the empty machine using its normal procedure. Place the roller directly on the machine face with the roller center and axis centered over the sensor. Then move each stand toward the machine along Y so the pocket docks over the outer journal. Keep the stand upright and move it gently. If a journal contacts the pocket during docking, back the stand away and correct transverse position or height.
4. With the roller stationary and fully settled, set both tip gaps to 0.80 mm. Use a narrow feeler through each roof opening to check the end gap. A 4 mm-wide, 0.60 mm-thick blade has CAD clearance to reach the gap. When the supplied roller dimensions match, cross-check the visible distance from the Ø17/Ø15 shoulder to the pocket mouth on the large setup (1.0 mm), or from the Ø10/Ø8 shoulder to the adapter mouth on the small setup (10.0 mm). Adjust the setup dimensions if the actual journal lengths differ. Confirm the side, floor and roof gaps and check that the adapter seats are closed. Inspect the machine shoulder clearance and verify smooth rotation at several angles. Recheck the gaps after rotation.
5. Compare the force over at least three repeat setups at the same roller position. For a full load-path check, compare measured force with the roller's independently known mass times local gravity using the machine's acceptance limit.
6. Before removing or switching a roller, support it and slide both stands axially out of the journals. Remove the small adapters with the stands clear. Repeat alignment and pull checks at the other positions.

## 8. Bill of materials and deliverables

| Item | Qty. | Specification |
|---|---:|---|
| Common integral support body | 2 | Printed PETG or ASA, same part left and right |
| Small journal adapter | 2 | Printed PETG or ASA, use for the Ø40 roller |
| Permanent ballast | At least 12.6 kg total after cure | Dry steel shot potted in compatible epoxy, at least 6.3 kg per stand |
| Non-marking pads | 8 | NBR, 45 × 45 × 4 mm, adhesive compatible with polymer and rubber |

- [Large installed assembly](CAD/large_installed.step) and [small installed assembly](CAD/small_installed.step)
- [Large single stand](CAD/large_stand.step) and [small single stand](CAD/small_stand.step)
- [Fixture-only and exploded STEP assemblies](CAD)
- [Body and adapter STEP and STL files](CAD/print)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Assembly source](build.py), [adapter source](adapter.py) and [drawing source](drawings.py)
