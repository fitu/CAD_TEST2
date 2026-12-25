# DR FTIR jig · Rev B

Rev B is a drop-in fixture for repeated axial tests. The pressure head swings to the side for loading. Flared journal cradles guide the roller into the seats from above. A pull pin locates the carriage at each test position, and a two-position lever lifts or lowers a preset, gravity-loaded pressure shoe.

## Operator workflow

| Load once | Index | Test |
|---|---|---|
| [![Roller being lowered into open cradles](views/01-load.jpg)](views/01-load.jpg) | [![Carriage at the index strip with shoe raised](views/02-index.jpg)](views/02-index.jpg) | [![Pressure shoe sitting above the FTIR face](views/03-test.jpg)](views/03-test.jpg) |
| Swing the raised pressure head aside and lock it there. Lower both journals into the open cradles with a lifting aid. Swing back and pin the arm. | Latch the lever in **INDEX**. Pull the index knob, slide the carriage, and release the knob into the next hole. | Latch the lever in **TEST**. Let the damped shoe settle and take the reading. Return the lever to **INDEX** before moving the roller. |

These are CAD-based renderings. The slings in the loading view show how to handle the roller. [One-page operator guide](Operator%20guide.pdf)

## Layout and set-out

The same machine STEP and roller geometry are used as in Rev A. X is across the roller, Y is axial and Z is up. The Ø61.9 mm measuring face is at Z = 0 and the modeled bench is at Z = −243.5 mm. The press is centered at X = Y = 0 with its swing arm pinned for testing. [Machine STEP](../../WEIGHT%20TEST/MACHINE.stp)

| Nominal dimension | Large roller | Small roller |
|---|---:|---:|
| Body Ø × length | 72 × 770 | 40 × 330 |
| Outer journal Ø | 15 | 8 |
| Journal support locations at midpoint | Y = ±419 | Y = ±194 |
| Available axial travel | ±345 | ±125 |
| Test span | 690 | 250 |
| Standard index pattern | 25 mm plus ±345 mm endpoints | 25 mm |
| Body lift above face during indexing | 0.8 | 0.8 |
| Shoe lift between TEST and INDEX | 28 | 28 |
| Journal-end clearance to each axial stop | 0.8 | 0.8 |

Dimensions are in mm. The bench rails are 1,720 mm long and centered at X = ±190 mm. Use an available bench width of about 610 mm plus handling and clamping room. Install the fixed stop faces at Y = ±803 mm for the large roller and ±358 mm for the small one. The test coordinate on the roller has the opposite sign to the carriage displacement.

The steel index strip is replaceable. Drill custom hole locations if a production run uses a different test pattern. Keep the same zero center, end stops and roller limit. Lock the carriage links after setting the journal spacing.

## Pressure and setup

**Keep total settled force at the FTIR face at or below 2.5 kgf, approximately 24.5 N.** The end cradles support the roller's weight and the overhang moment at every test point. Two matched compression springs per cradle let the roller approach the face when the shoe descends.

The press lever lifts the follower from below. In TEST the fork clears the collar and the shoe is loaded by the weight of the free-moving head. Use a one-way oil dashpot with at least 30 mm working stroke and adjust for a smooth descent. The two-position latch holds the lever in INDEX while the carriage is moved. A separate captive pin locates the swing arm in the parked and working positions.

Weigh the complete hanging assembly, including the shoe, shaft, core, collar and attached fittings. Use a **2.5 kg maximum total moving mass**, with the preset selected during commissioning for the spectral response and measured face load. Trim the core or use retained steel shims to tune the load. The solid Ø80 × 38 mm CAD core is a starting part. Capture the core between the shoe and a shaft keeper. Use a retained Ø12 shaft with an M8 shoe connection. Select the actual preset with the roller and the FTIR face in place under controlled load.

Before a production run, lift the shoe and set the roller so the axis is level and the face gap stays positive at every intended index. Start with the modeled 0.8 mm gap and check the actual surface, runout and bench height. Use the spring perches and size-specific cradles to preset that height. The working collar uses the large and small shaft marks so the lever picks it up at the same height. Verify the arm swings clear in INDEX. Set the two journal tip stops and seat the two guides fully at their supports. With the shoe settled, verify contact at the intended center region of the measuring face at each production index. Check the outer stations for roller tilt from unequal end deflection.

For force calibration, record both end reactions with the roller lifted, L₀ and R₀. Each end reaction is the sum of its two compression cells. Record L and R at the same point with the shoe settled, and measure the steady downward shoe force P during commissioning. The face load is **P − (L − L₀) − (R − R₀)**. Verify it at the center and extreme test locations using calibrated readings. Allow for the uncertainty of the measurements and check for transient peaks while tuning the damper. The gravity preset is repeatable, while the actual face force also depends on the initial gap, geometry and spring deflection. Record the qualified operating readings if the spectrum is sensitive to pressure.

Once the size, gap and load are qualified, the repeating fixture movements are **lever to INDEX, pull and slide to a click, lever to TEST**. Use the FTIR controls for the reading. Recheck the preset after a roller, spring, pad or weight change.

## Parts and fabrication

| Item | Quantity | Specification |
|---|---:|---|
| Base profiles and ties | 2 of each | 4080 × 1,720 base runners and 4040 × 340 crossmembers |
| Rail and blocks | 2 rails, 4 blocks | HGR20 × 1,720 and HGH20CA. Block mounting 32 × 36 mm |
| Bridge uprights | 4 | 40 × 80 × 125, linked to the block plates and steel bridge |
| Low transfer bridges | 2 | 420 × 72 × 10 steel with relief under the open cradles |
| Moving ties and adapters | 2 ties, 4 adapters | 4040 × 920 ties with gussets to the uprights. Rev A block adapter plates |
| Open cradle weldments | 2 per roller size | Steel floor and cheek weldment with spring wings. Machined models in CAD |
| Matched journal inserts | 2 per size | Acetal for repeated use. Fit-check prints supplied |
| Compression reaction gauges | 4 | Two sensors at each end, summed as one reaction. Envelope Ø34 × 20; size for the measured end loads |
| Cradle springs and perches | 4 | Two matched guided springs at each cradle, nominal combined rate 4 N/mm per end. Select free length, stroke and working rating from actual end load. Ground seats and calibration shims |
| Upright guides | 4 | Ø12 smooth shaft × 145 with captive retainers. Vertically free running fit |
| Axial journal stops | 2 sets | M6 nylon-tip screw and locknut in the matching end bracket |
| Index strip and plunger | 1 set | Ø8 spring pull pin into Ø8.5 holes. Stainless steel or mild steel strip, 6 thick, with fixed support brackets |
| Travel stops | 4 | Adjustable end-stop blocks attached to the rail runner side slots |
| Swing press structure | 1 set | One 40 × 80 steel or heavy aluminum column, 356.5 long; 40-section swing arm with Ø16 pivot; Ø8 captured registration pin |
| Lift mechanism | 1 set | Steel fork and lever with positive Ø6 latch pin and two-position sector; two smooth shaft bushings and a lockable two-mark lift collar |
| Gravity head | 1 | Ø12 × 235 floating shaft, Ø80 × 38 steel core and common 90° V shoe. Retain any calibration shims to the head |
| Damping | 1 | One-way oil dashpot, minimum 30 mm stroke, without a return force into the shoe |
| Bench restraints | 4 | Removable clamps at the base ends or Rev A clamp tabs. Clamp to the bench, with the machine resting on its own feet |

Use steel for the transfer bridges, drop yokes, swing pivot and latch hardware. Give each compression spring a concentric telescopic guide or guided spring cartridge. Fit the purchased sensors and dashpot to their actual envelopes, mounts and threads. Their CAD bodies are layout references. Match height and stroke in the shop, then calibrate the assembled head. [Rail interface dimensions](https://hiwin.com/wp-content/uploads/2026/08/HIWIN-Linear-Guideway-Catalog-1.pdf)

## CAD and documents

- [Installation, INDEX and TEST assemblies for both rollers](CAD)
- [Machined part STEP files](CAD/machined) and [insert and shoe print files](CAD/print)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Bench-side operator guide](Operator%20guide.pdf)
- [CAD generator and fit checks](build.py), [fixture geometry](fixture.py), [image renderer](render.py) and [drawing source](manual.py)

The CAD checks cover vertical loading, the arm sweep with the shoe raised, axial clearance, the rail stops and contact on the modeled measuring face. Check the actual force, dashpot response, gauge calibration, hold-downs and journal clearance before using the jig on the instrument.
