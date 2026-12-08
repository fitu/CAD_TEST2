# Independent roller positioning stands · Revision D

Revision D uses two independent stands with solid steel bases. They sit on a flat bench and require no holes or attachments in the bench or measuring machine. Each roller rests directly on the measuring face under its own weight. The stands share a base, machined parts and standard hardware. Swap the size-specific guide heads to change rollers.

## 1. Machine geometry and force path

The assembly uses [MACHINE.stp](../MACHINE.stp) and the user's confirmation that the Ø61.9 mm face is the active surface and that nothing protrudes from the central hole. In the fixture coordinate system X is transverse, Y runs along the roller and Z is vertical. The active face center is (0, 0, 0). The supplied machine file rotates +90° about X into that system.

| Feature | Dimension |
|---|---:|
| Machine envelope, X × Y × height | 265 × 335 × 243.5 mm |
| Active measuring face at Z = 0 | Ø61.9 mm |
| Central opening | Ø3.0 mm, modeled to 4.1 mm below the face |
| Surrounding recess | Z = −4.1 mm |
| Highest adjacent shoulders | Z = −0.8 mm |
| Bench plane with machine bottom directly on the bench | Z = −243.5 mm |

The roller's lowest line contacts the measuring face. The nominal contact spans Y = −30.95 to −1.5 and +1.5 to +30.95 mm along the roller. The journals have vertical, side and end clearances. As long as those clearances are open, the roller transfers its own vertical load through the active face while each stand transfers its own weight to the bench. The 0.8 mm machine shoulder relief is small enough to verify against the real roller, particularly if its own weight causes bending.

## 2–3. Fixture approach

```text
[ballasted stand] ─ guide · journal ━━ roller ━━ journal · guide ─ [ballasted stand]
                                         ↓
                                 active measuring face
```

| Approach | Assessment |
|---|---|
| Independent unballasted printed towers | Easy to move and print, with limited resistance to sideways drag or impact. |
| Freestanding linked ladder frame | Retains alignment between guide stations and resists racking. Needs the connecting structure around the machine. |
| Independent weighted stands | Needs only local bench area at each end. Each stand can be picked up separately. Ballast and high-grip pads provide stability, and each stand must be aligned and checked individually. |

Use the independent weighted stands. The common steel plate offsets the mast 90 mm from its center. With the large roller, the offset limits each plate to 8 mm beyond the journal tip. Reversing the offset provides room between the plates and machine with the small roller.

## 4. Stand construction

Each 300 × 220 × 12 mm mild-steel plate has R8 corners and two M6 through taps. In local plate coordinates the taps are at X = ±38 and Y = +90. Four 45 × 45 × 4 mm non-marking NBR pads are bonded to the underside, centered at X = ±122.5 and Y = ±82.5. The steel top is at Z = −227.5 mm with the nominal pads in place.

A 100 × 46 × 12 mm printed shoe attaches to the plate with two M6 × 25 screws and 3 mm heavy washers through Ø6.6 mm holes at 76 mm pitch. The nominal steel thread engagement is 10 mm. Its key seats a 4040 mast with the nominal seat at Z = −218. The M8 bottom screw is recessed in the shoe. The common mast is 222 mm long with top at Z = +4. Check the actual machine height above the bench before cutting, and use hard shims under the mast inside the shoe to adjust the seat height if required.

Two side bolts fasten the guide head to the mast T-slots. Each head has a vertical slot for the outer journal and a removable top bridge. The pair of slots limits lateral motion and yaw. The M5 soft-tip stops limit axial travel. Floor and bridge clearance leave the journal free to settle onto the machine and rotate about its axis. Guide contact is a travel limit and invalidates a measurement.

## 5–6. Large and small setups

| Nominal dimension | Large | Small |
|---|---:|---:|
| Roller body Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Roller overall length | 862 | 418 |
| Roller axis above the face | 36 | 20 |
| Roller axis above nominal bench | 279.5 | 263.5 |
| Mast and slot center Y | ±419 | ±194 |
| Steel plate center Y | ±329 | ±284 |
| Guide slot width | 15.6 | 8.6 |
| Guide axial thickness | 10 | 10 |
| Nominal plate footprint, X × Y | 300 × 878 | 300 × 788 |

Both mast centers sit at X = 0. For the positive-Y large stand the plate taps point outboard, so a plate at Y = +329 places the mast at +419. For the positive-Y small stand rotate the same plate 180° so the taps point inboard and the mast sits at +194 with the plate at +284. Mirror those positions at the negative end. Always orient the guide head's axial stop outward.

In the small position the plate edge is at Y = ±174, giving a 6.5 mm steel-to-machine gap. The shoe's nearest edge is at Y = ±171, leaving 3.5 mm to the machine. In the large position the positive guide runs from Y = 414 to 424 on the outer journal, which starts at Y = 413. Confirm both steps clear the guide over the allowed axial motion. Allow additional bench space for a handhold, tool access and roller handling.

## 7–8. Clearances and independent stability

| Setting | Nominal clearance |
|---|---:|
| Journal to either slot wall, centered | 0.30 mm |
| Below the journal to the slot floor | 2.50 mm |
| Above the journal to the bridge | 6.00 mm |
| Journal tip to each axial stop | 0.80 mm |

Measure the actual journal OD and verify that each manufactured slot gives the intended running clearance. Align both empty stands to the active face and rotate the roller through several clock positions after installation. Check the axial stops and verify that a small feeler can pass through the clearance without pushing the roller away from its settled position. Confirm that the steel bases, shoes and pads stay clear of the housing.

The modeled bare steel plate weighs 6.208 kg. For an unloaded stand with measured weight W, a simple sliding estimate is μW on a level bench. For a horizontal pull at height h, the tipping threshold about a support edge is Wb/h, where b is the horizontal distance from the stand's center of mass to that edge. Use the pad-center lines at 122.5 mm transversely and 82.5 mm longitudinally from the plate center for a conservative estimate. Account for the mast offset when finding the combined center of mass. Real compressed pad contact, surface friction and center of mass vary with fabrication and bench condition.

As a scale check, the bare plate contributes about 5.0 N·m of longitudinal restoring moment at the pad-center line, equivalent to about 18.0 N at the large roller-axis height or 19.1 N at the small roller-axis height. With a conservative 1.5 kg allowance placed at the furthest Y point of each upper assembly, the model estimates a lower axial tipping threshold of 16.0 N for the large stand and 17.4 N for the small stand. These estimates assume a level bench and no sliding. Test each complete stand independently with a slow **15 N horizontal pull from each of four directions** at the actual roller-axis height, with no roller installed. Watch for rocking, lifting or slipping. If a stand shifts, clean and level the bench, correct pad contact and repeat the check. The guides are setup travel limits. Impact retention and lifting load capacity remain unverified.

## 9. Fabrication and printing

Produce the steel plates from flat 12 mm stock and drill and tap the two M6 locations in each plate. Deburr the edges, make the R8 corners and protect exposed surfaces against corrosion. Use a flat bench with room for the machine and all four pads under each stand. Clean and degrease the bonding areas before applying the NBR pads. Keep the bench dry and the pads free of chips or oil.

Print the guides, bridges and shoes in PETG or ASA with 0.2–0.25 mm layers, five to six perimeters, at least five solid top and bottom layers and around 40% infill. Use locally solid regions at the guide roots, fastener seats and mast keys. Orient the bridge flat. Orient the guides and shoes to keep continuous perimeters across their load-bearing walls. Remove supports, deburr contact recesses and check the fits by hand. Match heat-set insert pilots to the insert manufacturer's dimensions.

## 10. Bill of materials

| Item | Qty. | Specification |
|---|---:|---|
| Offset base plates | 2 | Mild steel, 300 × 220 × 12 mm, R8 corners, two M6 through taps per plate |
| Non-marking rubber pads | 8 | NBR, 45 × 45 × 4 mm, adhesive suitable for rubber and steel |
| Masts | 2 | 4040 slot-8 aluminum extrusion, 222 mm, M8 bottom end tap |
| Keyed mast shoes | 2 | Printed, size common |
| Shoe-to-plate screws | 4 | M6 × 25 button or socket heads and 3 mm DIN 7349 heavy washers or equivalent, 10 mm nominal steel engagement |
| Shoe-to-mast screws | 2 | M8 × 20 button heads |
| Size-specific journal guides | 2 per size | Printed, 15.6 mm or 8.6 mm wide slot |
| Guide-to-mast hardware | 4 sets | M5 × 14 button heads, washers and slot-8 M5 T-nuts |
| Journal bridges | 2 | Printed, size common |
| Bridge hardware | 4 sets | M4 × 12 socket heads and heat-set inserts matched to Ø5.5 × 6 mm pilots |
| Axial stops | 2 sets | M5 × approximately 18 mm soft-tip screws, jam nuts and inserts matched to Ø6.4 × 6 mm pilots |
| Hard shims | As needed | Flat metal for correcting the mast seat height |

## 11. Assembly and commissioning

1. Assemble each mast and shoe, then fasten the shoes to their bases. Fit both matching guide heads with the stop ends facing outward. Remove the bridges and back off the axial stops.
2. Locate the plates and guides on the bench using the machine face center and the matching table dimensions. Check the small-setup machine clearances. Confirm both stands sit level on all four pads and complete the independent four-direction pull checks with the bench dry.
3. Check the machine's rated load against the intended roller. A solid steel roller with the larger dimensions could weigh about 25 kg. Use suitable handling assistance and lower the roller gently onto the measuring face.
4. Center the roller above the face. Set both stands so the side and floor gaps remain open. Set both end stops 0.8 mm away from the journal tips. Refit the bridges and check all clearances at several roller angles. Keep the stands and roller free of hand contact while reading.
5. Mark the stand locations on the bench with removable tape once verified. Zero the empty measuring machine using its normal procedure. Compare readings over at least three reinstalls at the same roller position. Compare measured force with the independently measured roller mass times local gravity if checking the full load path. Use the machine's specified accuracy and reference procedure as the acceptance basis.
6. Remove the roller before moving a stand. For changeover, rotate and reposition both plates, install the other guide heads and repeat the alignment and pull checks.

## 12. CAD and manufacturing files

- [Large installed assembly](CAD/large_installed.step) and [small installed assembly](CAD/small_installed.step)
- [Single large stand](CAD/large_stand.step) and [single small stand](CAD/small_stand.step)
- [Fixture STEP assemblies, exploded views and printable parts](CAD)
- [Steel base STEP](CAD/fabrication/steel_base.step) and [fabrication folder](CAD/fabrication)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Parametric assembly source](build.py), [base source](base.py) and [drawing source](drawings.py)

Both CAD configurations passed clearance checks at nominal position and at combined journal travel limits of ±2 mm vertically and ±0.8 mm axially. A 0.02 mm virtual downward perturbation confirmed initial contact is confined to the measuring face.
