# Weight test fixture · Revision B

Revision B uses bench-mounted journal guides and a common captive V-saddle with rolling anti-tip guidance. It fits the two rollers specified in the [design brief](../Design%20brief.txt) and the supplied [machine model](../MACHINE.stp). Design load is up to 5 kg of cylindrical weights, maximum Ø70 mm, plus the saddle and roller self-weight. The design is for prototype fabrication. Commission each configuration on the actual machine before using it for measurement.

## 1. Machine geometry and load path

In the fixture CAD, X is transverse, Y runs along the roller and Z is vertical. The coordinate origin is the center of the measuring face. The supplied STEP's coordinates transform by a +90° rotation around X.

| Feature | Dimension from the supplied STEP |
|---|---:|
| Machine envelope, X × Y × height | 265 × 335 × 243.5 mm |
| Measuring face at Z = 0 | Ø61.9 mm |
| Central opening | Ø3.0 mm, modeled to 4.1 mm below the face |
| Surrounding recess | Z = −4.1 mm |
| Highest adjacent shoulders | Z = −0.8 mm |
| Bench plane with the modeled machine bottom directly on the bench | Z = −243.5 mm |

The user confirmed that the Ø61.9 face is active and that the sensor opening has no protrusion. The machine STEP represents a single solid and shows no fixture mounting holes. The fixture anchors to the bench. Use the actual face-to-bench height when laying out the posts.

The roller rests on the active face along its bottom generatrix. With the roller centered, the central opening separates the contact into two nominal segments from Y = −30.95 to −1.50 and from +1.50 to +30.95 mm. The applied load passes from the cylindrical weights through the saddle and roller into this face. The 0.8 mm shoulder clearance and all guide clearances must remain open under actual load. CAD establishes nominal geometry. The physical load check establishes the response of the machine, roller and fixture together.

```text
  Applied mass
       ↓
   Captive saddle     ↔ horizontal guide reactions if the saddle tips
       ↓
     Roller           … journal guide clearances
       ↓
  Ø61.9 active face   → sensor
```

## 2. Fixture concepts

```text
A  [movable tower] ←── bench rail ──→ [movable tower]   removable saddle
B  [large / small] ────── bench ────── [large / small]  dedicated holders
C  [cartridge] ── indexed bench posts ── [cartridge]    captive common saddle
```

| Concept | Positioning, attachment and loading | Benefits and cost |
|---|---|---|
| A. Continuous adjustment | Sliding journal towers on a bench rail, movable guides in height and a common saddle. | Fits other sizes. Requires measuring and locking four settings at changeover and leaves a long rail around the machine. |
| B. Dedicated towers and holders | Fixed bench bolt patterns and separate journal towers and saddle for each roller. | Few setup decisions. Doubles most fixture parts and adds parts storage. |
| C. Indexed posts and interchangeable guides | Common extrusion posts relocate between bench hole patterns. Fixed-dimension journal guides change with the roller. Both sizes use the same captive V-saddle in an adjustable anti-tip frame. | Repeatable positions, shared hardware and a defined measurement load path. Adds rolling followers and alignment at the loading station. |

## 3. Selection

Use concept C. Keep the original two independent, bench-mounted journal stations and replace the free-rocking weight saddle with a captive saddle. The weight stack's center of gravity is above the roller axis. A saddle that follows the roller can tip even with a centered stack. Revision B uses two elevations of opposed rolling followers to limit that rotation. Their nominal contact forces are horizontal and the saddle can move vertically as the roller settles. Independent catches support the saddle only after a fault. This approach retains the clearance-based roller support of the first design and addresses its main stability weakness.

## 4. Detailed design

One 4040 extrusion post at each journal supports a removable guide body and top bridge. The post centers sit beyond the roller tips. Each guide has an open vertical slot and a clearance above the journal floor. Set the M5 nylon axial screws with the roller centered and settled. The common journal bridge closes each slot above the journal. The two lateral slots limit X translation and yaw. The two axial stops limit Y translation. Vertical travel and small installation pitch remain available within the clearances. Rotation about the roller axis is available with the saddle removed. Read forces with the roller stationary.

The saddle's opposed followers contact nearly vertical faces as the saddle tilts. Two separated follower heights allow the carrier guides to react an overturning couple as opposed horizontal forces. The followers roll in Z, with a small running clearance and no preload. The saddle's separate catch ears sit above bench-mounted ledges. A closed catch gap indicates a parallel load path and invalidates the reading.

## 5–6. Large and small configurations

| Nominal dimension | Large | Small |
|---|---:|---:|
| Main roller Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Total length | 862 | 418 |
| Roller-axis height Z | 36 | 20 |
| Guide plane Y | ±422 | ±194 |
| Journal post center Y | ±456 | ±234 |
| Journal guide slot width | 15.6 | 8.6 |
| V apex Z above the active face | 86.91 | 48.28 |
| Approximate footprint X × Y including base plates | 450 × 980 | 450 × 536 |

All journal posts are centered at X = 0. The two central guide posts are centered at X = ±180, Y = 0. Their cut length is 435 mm, and the bearing arms and catches adjust on the post T-slots. The bearing and catch elevations change by 38.63 mm between rollers. The journal post seat is Z = −234 and its cut length is 242 mm for the nominal machine and foot geometry. Use hard shims and alignment clearance when the bench surface or machine feet change the actual datum. With both journals centered in their slots, the midpoint of each roller is directly above the machine origin.

## 7. Weight holder

The common saddle has a 90° V measuring 68 across X × 62 along Y. It contacts the roller on two lines, at X = ±25.46 mm for the large roller and ±14.14 mm for the small roller. The 128 × 110 mm saddle plate has a Ø72 × 15 mm recess with its floor 14 mm above the V apex. The removable keeper and two M5 × 210 mm threaded rods restrain the stack. The rods stand at X = 0 and Y = ±48. The keeper adjusts for a provisional stack height range of approximately 12–180 mm. The underside of the keeper is relieved 4 mm around the Ø54 contact boss so the crossbar clears the saddle rim at the short end of the range. Check the actual stack against the physical clearances and confirm that the keeper clamps it securely, especially when mixing diameters. Use the three M4 nylon-tip screws to center the bottom weight. Fit a close-fitting centering sleeve or spacer for substantially smaller or mixed weights. Check the keeper and rods remain centered and fully captive. The saddle, keeper and screws travel with the roller and their mass contributes to the measurement.

The saddle follows the roller vertically within the roller-guide and anti-tip guide clearances. Two smooth steel strips on the saddle provide the bearing tracks. Their outer faces are at X = ±55. The Ø16 mm followers have centerlines at X = ±63.3 and Y = 0, at heights 38 and 88 mm above the V apex. Set the gaps before tightening the bearing arms. Keep the bearing faces and keeper clear of the adjacent hardware. A 31 mm opening between the catch lips around 28 mm tabs limits saddle drift in Y to ±1.5 mm. Stop loading if either fault catch is supporting the saddle or if the keeper contacts the guide frame. Remove the saddle to turn or lift the roller.

## 8. Critical dimensions, fitting and measurement error

| Feature | Design clearance or setting |
|---|---|
| Journal to each slot wall when centered | 0.30 mm nominal |
| Journal to slot floor | 2.5 mm nominal |
| Journal to retainer underside | 6 mm nominal |
| Journal tip to axial stop | 0.8 mm nominal per end, set in place |
| Central rolling guide | 0.30 mm per side nominal, set at both follower levels |
| Catch ledges | 2.5 mm vertical gap nominal, set throughout the measurement stroke |

The slot dimension is the measured journal OD plus 0.60 mm. Correct measured undersize at the guide face or reprint. Verify both side gaps with feeler strips after tightening the posts and verify remaining gaps at four roller clock positions. Uneven bench level can introduce pitch or yaw. Shim the posts, set the axle level and align the center with the face using a rule, indicator or straightedge. Check actual machine travel and roller deflection before adding the full load.

An anti-tip force example uses 5 kg of weight, 1 mm transverse eccentricity, 150 mm height from roller axis to combined weight center and 0.012 rad of carrier tilt. The 0.60 mm total follower gap over 50 mm allows approximately this much angular movement about the guide center in an idealized opposed-contact case. A follower can engage sooner when the saddle rolls about the roller axis. Check the journal gaps with the carrier biased in both directions, since a single engaged track can cause a lateral reaction at the roller. The overturning moment is about 0.14 N·m. With 50 mm effective follower spacing that is about 2.7 N on each diagonally opposed contact. Use actual geometry and combine the saddle and stack masses when estimating a specific case. If each track is 0.5° from vertical the vertical component could be about 0.05 N in total in this example, before bearing drag. Printed waviness, follower seal drag, contamination and vertical guide misalignment increase the observed error. Confirm actual hysteresis on the machine. The user's permissible instrument error and the available resolution set the acceptance limit.

## 9. Printing and fitting

Use PETG or ASA with dry filament and 0.2–0.25 mm layers. Use five to six perimeters, at least five solid top and bottom layers and 40% infill, with locally solid bolt seats and 60% or higher at bearing blocks, catch roots and saddle ears. Print the foot and bridge flat. Print the keeper with its flat top against the bed and the contact boss facing up. Orient the journal guide so its continuous perimeters span the slot walls and connections. Print the saddle on an axial end with supports where required and preserve the V faces. Use metal extrusion and metal fasteners at all major connections. Ream mating holes and install threaded inserts as required. Allow the parts to cool flat after printing, inspect bearing mounts and check the keeper for creep after repeated use. Remove weights between tests.

## 10. Bill of materials

Quantities are per working configuration unless stated otherwise.

| Item | Qty. | Specification |
|---|---:|---|
| Journal guide body | 2 | Printed, one pair for each journal diameter |
| Journal bridge | 2 | Printed, common |
| Bench feet | 4 | Printed, common |
| Journal posts | 2 | 4040 aluminum extrusion, nominal 242 mm, M8 end taps |
| Bench bolts, washers and locknuts | 16 sets | M6, length to match bench thickness. Foot adjustment slots are 11.8 × 6.8 mm. |
| Foot-to-post screws | 4 | Recessed M8 × 20 button head |
| Journal guide-to-post screws | 2 | M8 × 16 button head |
| Journal bridge fasteners | 4 sets | M4 × 12 screws and M4 heat-set inserts matched to the Ø5.5 × 6 mm pilots |
| Axial stops | 2 sets | M5 soft-tip set screws, about 20–22 mm long, with jam nuts and inserts matched to the Ø6.4 × 6 mm pilots |
| Central guide posts | 2 | 4040 T-slot extrusion, cut length 435 mm, M8 bottom end tap |
| Bearing arms | 4 | Printed, two per side |
| Emergency catch ledges | 2 | Printed |
| Arm and catch fasteners | 12 sets | M6 × 16 button heads and matching T-nuts |
| Followers | 4 | 625-2Z deep-groove bearings, Ø16 × 5 mm with Ø5 mm bore |
| Bearing axles | 4 sets | M5 × 35 screws, 2 mm washers or spacers on both sides of the bearing, and nyloc nuts. Clamp only the inner ring. |
| Guide strips | 2 | Smooth steel, 2 × 20 × 110 mm. Drill two Ø3.3 holes on the width centerline, 6 mm from each end, and countersink the running face for flush M3 heads. [STEP](CAD/steel_guide_strip.step) |
| Guide strip fasteners | 4 sets | M3 countersunk screws and matching inserts |
| Weight centering screws | 3 | M4 nylon-tip, clocked 30°, 150°, 270° |
| Common V-saddle and keeper | 1 set | Printed |
| Keeper threaded rods | 2 | M5 × 210 mm steel |
| Threaded rod hardware | 1 set | Four M5 hex nuts and washers, plus two M5 keeper nuts and washers. Use low-profile open hex nuts near the 180 mm stack limit and check full engagement. |
| Hard shims | As needed | Steel or aluminum |
| Centering sleeve | As needed | Match the actual weights |

## 11. Assembly and commissioning

1. Transfer the active-face center and roller axis to the bench. Lay out each journal-post pattern and the shared central guide post pattern. Bolt the feet and extrusions in place with the fasteners lightly snug.
2. Fit the correct pair of journal guides and back off the axial stops. Place the roller gently on the measuring face. Check its mass before lifting it. A solid steel roller of the larger dimensions is about 25 kg, so use a second person or lifting aid where needed.
3. Center the roller over the active face. Verify the guide side and vertical gaps while adjusting the posts. Set the axial clearance on each side, fit the bridges and tighten the bench bolts. Turn the unloaded roller by hand and check all gaps again.
4. Fit the saddle with the correct guide height setting. Verify both catch gaps and move the saddle through the needed vertical range by hand. Check the bearings turn freely and can accept the saddle without forcing it sideways. Plumb the tracks, set the running clearances, and lock the adjustments.
5. Center the actual weight stack and fit the keeper. Confirm the machine's rated load covers the roller, saddle and the full 5 kg applied mass. Test with smaller increments first. Check all journal, machine shoulder and catch gaps remain open.
6. Run at least three known load-up and load-down cycles, comparing each increment with the applied mass times local gravity. Separately check the roller and saddle baseline with independently known masses. Repeat while gently biasing the rolling guide to each side with a controlled, known eccentric placement within the stack pocket. Use the observed increment error and hysteresis against the machine's required accuracy. Check the guides for drag and lost clearance if this changes the reading.
7. With hand support and an unloaded saddle, verify both fault catches engage before the saddle can escape the guide. Use a controlled proof setup before relying on the catches with load. Confirm physical stack stability, repeatability and guide drag for both configurations.

## 12. CAD and manufacturing deliverables

- [Large installed assembly](CAD/large_installed.step) and [small installed assembly](CAD/small_installed.step).
- [Fixture-only and exploded STEP files](CAD).
- [Printable STL files and individual STEP files](CAD/print).
- [Manufacturing drawings](Manufacturing%20drawings.pdf).
- [Parametric assembly source](build.py), [carrier source](carrier.py), and [drawing source](drawings.py).

Use the assembly drawing coordinate system and print the matching size-specific guide bodies. See the drawings for interface dimensions and the notes above for the clearances to verify during commissioning.

CAD checks confirmed that the first machine contact occurs on the Ø61.9 face for both rollers, that their journals and the centered holder have ±2 mm of clear vertical travel, and that the followers and catches engage in their intended limiting directions. Carrier fits were checked at 12, 165 and 180 mm reference stack heights. These checks address geometry. Use the commissioning procedure to verify physical stability and measurement error.
