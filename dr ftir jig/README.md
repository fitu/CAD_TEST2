# DR FTIR axial roller jig

The jig locates either roller over the FTIR face, moves the roller lengthwise, and applies adjustable pressure above the test point. The end cradles carry the roller throughout indexing and testing. This keeps the roller level when the test point is away from its midpoint and keeps most of its weight off the FTIR face.

**Design limit for total force at the face is 2.5 kgf, approximately 24.5 N.** The face load includes any roller weight transferred to the face. The gauges described below measure that total by force balance.

## Layout and scan range

Use the center of the Ø61.9 mm face as X = Y = Z = 0. Y runs along the roller, X is transverse and Z is vertical. The STEP is rotated +90° about X. The modeled machine sits on a bench at Z = −243.5 mm and occupies 265 × 335 mm in plan. The two guides and the press line are centered at X = 0. [Machine STEP](../WEIGHT%20TEST/MACHINE.stp)

| Dimension | Large roller | Small roller |
|---|---:|---:|
| Body Ø × length | 72 × 770 mm | 40 × 330 mm |
| Outer journal Ø × length | 15 × 18 mm | 8 × 30 mm |
| Guide stations with the roller centered | Y = ±419 mm | Y = ±194 mm |
| Axial travel from center | ±345 mm | ±125 mm |
| Axial range of test locations | 690 mm | 250 mm |
| Distance from the last test point to a body end | 40 mm | 40 mm |
| Journal axis at contact | Z = 36 mm | Z = 20 mm |
| Roller lift for axial motion | 3.0 mm nominal | 3.0 mm nominal |
| Axial stop face on each rail | Y = ±803 mm | Y = ±358 mm |

The base is 1,720 × 610 mm in plan. Allow about 675 mm of height and additional room for hands and clamps. The 40 mm end margin lets the cylinder cover the complete Ø61.9 mm face at the last test station. The sign of the test position on the roller is opposite the carriage displacement. For example, a carriage move of +100 mm puts the point −100 mm from the roller midpoint over the optical center.

## How the jig works

Two HGR20 rails carry a pair of gantries. Link the gantries with two slotted profiles and adjust their spacing for the two journal sizes. A scale and a hand-operated brake set the axial position. The supports stop against adjustable blocks at the travel limits.

Each gantry suspends a metal yoke from a drawbar and compression spring. Change the journal inserts and set the drawbar heights when swapping rollers. Two vertical guide rods center each hanger with running clearance. The yoke's bottom insert carries the journal, and the metal window captures it. A nylon tip screw at each end sets a nominal 0.8 mm clearance to the end of the journal. The press stays fixed at X = Y = 0. Its screw acts through a spring, an inline force gauge and a common 90° V shoe with both contact faces centered over the roller.

The horizontal rail travel covers indexing. The end screws provide coarse vertical positioning, and the three springs provide a small elastic approach under force control. Set the end heights with a small positive gap before pressing. Pressing between the two supported journals increases the support reactions as the gap closes. The end yokes continue to carry the overhang moment at off-center test stations. With the nominal 0.20 mm approach gap and equal 10 N/mm end springs, the ideal force to close the gap is about 2–4 N across the scan range. Use the measured reactions for the actual setup.

## Measure the face load

Tare both end gauges with the yokes empty and free to settle. With the roller installed, the pressure shoe retracted and the roller clear of the face, record the left and right readings L₀ and R₀. They sum to the supported roller weight. Tare the top gauge with the shoe suspended clear in its operating orientation so the reading includes the force from the shoe as it settles. For a test, record the top downward force P and the two support reactions L and R.

**Face force = P − (L − L₀) − (R − R₀).**

All four reaction readings use newtons. For example, if the press reads 18.0 N and the end reactions increase by 1.4 N and 0.6 N from their off-face values, the calculated face force is 16.0 N. Use the lowest force that gives a repeatable reading and leave clearance to the 24.5 N limit for the uncertainty of the three channels. Use 24.5 N as the upper bound for the top gauge as well.

Calibrate the three channels with known forces. Check the end sum off-face before testing and after a size change. The calculation assumes the only vertical contacts are the two journal seats, the press shoe and the FTIR face. The guide rods need running clearance and free vertical motion. A change in the end sum while lifted, a rubbing guide, a lifted journal or contact with a housing shoulder invalidates the balance.

## Build

| Item | Quantity | Specification or interface |
|---|---:|---|
| Base profiles | 2 | 4080, 1,720 long, oriented 80 mm high |
| Base crossmembers | 2 | 4040, 340 long, at Y = ±820 |
| Press outriggers | 2 | 95 × 80 × 40 steel or stiff aluminum sections, bolted to the base sides |
| Press columns | 2 | 4080, 449.5 long, at X = ±285, 80 mm depth along Y |
| Press roof beams | 2 | 4040, 610 long, with centers at Y = ±27 |
| Main linear rails | 2 | HGR20, 1,720 long, centered at X = ±190 |
| Main linear blocks | 4 | HGH20CA. Top interface M5 with 32 × 36 mm hole pitch |
| Moving gantry columns | 4 | 4080, 298.5 long, 80 mm along Y |
| Moving gantry roof beams | 4 | 4040, 420 long, two per gantry at local Y = ±27 |
| Moving side links | 2 | 4040, 920 long. Four steel angle joints, one at each end of each link |
| Custom metal parts | 1 set | Blocks, hanger plates, crossheads, anchor plates, press plates and brake angle in the machined STEP folder |
| Journal inserts | 2 per size | Acetal preferred for repeated service. STEP and STL for both sizes |
| Common pressure shoe | 1 | Acetal or a stiff print with smooth contact faces |
| End height adjusters | 2 | 220 mm M10 × 1 threaded drawbars with fine nuts, jam nuts and steel spring seats |
| End suspension springs | 2 | Compression springs, nominal 8–12 N/mm, ID at least 13, OD up to 30. Select working stroke for measured end reactions |
| Hanger guide rods | 4 | Ø12 smooth steel with Ø10 tips into the anchor plates. Ø12.7 guide bores in the crossheads |
| End reaction gauges | 2 | Inline tension-capable transducers. CAD envelope 48 × 24 × 50 mm, axial fittings adapted to the selected sensor |
| Press force gauge | 1 | Inline compression-capable gauge around 0–50 N, with suitable resolution near 24.5 N. CAD envelope 40 × 23 × 46 mm |
| Press adjuster | 1 set | 200 mm M10 × 1 spindle and captive swivel thrust pad, two Ø12 guide rods, return cap with two Ø6 keeper pins, and a compression spring |
| Travel stops | 4 | Two per rail. Fabricate from the stop STEP. Bolt to the profile side slots and bear against the block adapters |
| Bench hold-downs | 4 | Clamps over the bolted steel tabs with throat depth matched to the bench |
| Axial stops and setup hardware | 1 set | Two M6 nylon tip screws with locknuts, T-nuts and bolts to match the selected profiles, scale and fixed pointer |

Choose the end sensors for the actual suspended load, including the yoke and any uneven loading during handling. A 500 N class sensor is a reasonable range to evaluate for a solid steel roller of the modeled size. Calibrate the resolution and repeatability of the complete indicator system. The transducer bodies and springs in CAD are layout envelopes. Match the threaded fittings, spring stroke and stiffness to the purchased parts. Use metal for the gantries, suspension, force joints and press structure. The smaller printed parts establish the contact geometry. Verify prints under the intended load or use the acetal parts. [HIWIN guideway catalog](https://hiwin.com/wp-content/uploads/2026/08/HIWIN-Linear-Guideway-Catalog-1.pdf)

The 8 mm steel or aluminum anchor plates bridge the middle gap between the two gantry roof beams. Fit the drawbar through that gap and put the compression spring and adjustment nut above the plate. The end gauge and hanger are below it in tension. On the press, fit the swivel pad between the fine screw and return cap. The two headed keeper pins let the cap lift the shoe when the screw retracts. Choose the press spring around 5–8 N/mm so small screw movements give a controllable pressure change, and verify its working deflection. Fasten the brake angle to the positive-right moving block adapter and use a sliding T-nut and M8 knob in the upper side slot of the base profile. Fit a rigid sleeve across the gap at the brake so tightening clamps the angle against the profile. Keep the rail raceways clear.

Align the two rails before fastening the gantries to the side links. Use the first rail as the datum and adjust the second until all four blocks move freely through the usable range. Square the base to the machine centerline. Clamp the frame to the bench with a continuous load path from the press outriggers to the bench clamps. The STEP uses the supplied bench height, nominal profiles and representative commercial hardware. Buy the actual metal sections and confirm mounting threads and available bench space before drilling plates.

## Use

1. Fit the matched journal inserts, set the gantry spread and position the stop blocks for the roller size. Retract the press. With suitable handling support, slide the gantries onto the outer journals and set the two end stops. Lock the gantries to the long links.
2. Lift the roller to the 3 mm indexing gap using both drawbars. Verify the gap and the guide freedom. Release the travel brake and slide the whole carriage to the required Y position. Lock the brake.
3. Adjust the two height nuts alternately to keep the roller level. Start the test with a **measured positive gap around 0.20 mm** and the press retracted. Verify the roller is fully carried by the two end yokes and record L₀ and R₀. Remove the gap gauge.
4. Advance the press slowly. The roller settles through the spring travel until it touches the measuring face at the center. Watch the three force readings and use the face force calculation above. Stop increasing force once the signal is repeatable or the force limit is reached. Keep both end reactions positive.
5. Retract the press, raise both end supports to the indexing gap, release the brake and move to the next location. Check the positive gap before any axial movement.

## Files and verification

- [Large contact](CAD/large_test.step), [large lifted](CAD/large_index.step) and [large near-end contact](CAD/large_end_test.step)
- [Small contact](CAD/small_test.step), [small lifted](CAD/small_index.step) and [small near-end contact](CAD/small_end_test.step)
- [Machined part STEP](CAD/machined) and [insert and shoe STEP/STL](CAD/print)
- [Manufacturing and setup drawings](Manufacturing%20drawings.pdf)
- [Build and CAD checks](build.py) · [Mechanical geometry](geometry.py) · [Drawing source](drawings.py)

The CAD checks cover the center and travel-limit poses of both rollers, positive lift for indexing, direct contact on the modeled annular face, and the moving-frame clearance to the fixed machine and press. The nominal contact assemblies show the touching pose. Commission the force calibration, range stops, spring stroke and roller clearance on the actual machine before testing.
