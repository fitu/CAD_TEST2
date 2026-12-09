# One-piece tripod roller stands · Revision G

Print two identical tripods. The large roller uses their built-in journal pockets. The small roller uses the same tripods turned around, with one printed adapter sliding onto each. Each stand sits on three integral feet on the flat bench.

| Configuration | Printed parts per end |
|---|---|
| Large Ø72 roller | One common tripod |
| Small Ø40 roller | One common tripod and one slide-on adapter |

## Fit and layout

The roller rests directly on the Ø61.9 mm measuring face. In the CAD, X is transverse, Y is along the roller, and Z is vertical. The machine's original STEP is rotated +90° about X. The center of the active face is (0, 0, 0), and the nominal bench is at Z = −243.5 mm. The Ø3 opening and the 0.8 mm minimum adjacent shoulder relief are carried over from the supplied geometry. [Machine STEP](../MACHINE.stp)

| Nominal dimension | Large roller | Small roller |
|---|---:|---:|
| Body Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Overall roller length | 862 | 418 |
| Axis height above measuring face | 36 | 20 |
| Axis height above nominal bench | 279.5 | 263.5 |
| Stand datum on bench Y | ±419 | ±236 |
| Journal guide center Y | ±419 | ±194 |
| Bench footprint of both tripods, X × Y | 234 × 962 | 234 × 824 |
| Closest CAD stand-to-machine clearance | 75.5 | 6.5 |
| Pocket width | 15.60 | 8.60 |
| Journal side clearance, each side | 0.30 | 0.30 |
| Floor clearance | 2.50 | 2.50 |
| Roof clearance | 6.00 | 6.00 |
| Tip clearance at each end | 0.80 | 0.80 |

All stand datums are at X = 0. For the large roller, face the built-in pocket toward the roller tip. For the small roller, rotate each stand by 180° in plan, move it to the small-roller datum and lower the adapter over the dovetail until it seats. The adapter pocket extends 42 mm inward from the stand datum. Both guides have an integral roof and axial stop, with a witness opening to reach the tip gap.

Each tripod's contact pad centers are at local (X, Y) = (0, −158) and (±96, +46). The two front feet measure 42 × 32 mm, and the rear foot measures 44 × 36 mm. Their flat surfaces share one bench plane. In both configurations the vertical projection of the journal guide is inside the triangle formed by the foot centers. The installed machine is wider than the stands. Allow up to 28 mm more bench space at each end for axial docking.

## Stability and measurement

The tripods guide the journals during hands-off measurement. Their own weight and their three-foot stance provide passive resistance to movement. Keep the journals clear of the pocket sides, floor, roof and tip stops during the reading. Verify clearance at the machine shoulder with the actual roller, especially if the roller bends under its own weight.

The uniform-density CAD center of mass falls **55.3 mm** inside the nearest foot-center edge for the large setup and **54.3 mm** for the small setup. An approximate tipping force for a level bench is F = m × g × b / h, where m is the finished mass of one stand, b is its center-of-mass margin, and h is the height of the horizontal pull. With the nominal geometry this is **1.94 N per kg** at large-roller axis height and **2.02 N per kg** for the small setup. For example, a 0.70 kg large stand gives roughly 1.36 N before tipping in this idealized calculation. The actual print's mass distribution and bench friction govern whether it slides or tips first.

Test each finished stand on the actual bench with the roller clear. Use the same light handling forces expected in measurement and check for rocking, slip or foot lift. Use suitable lifting assistance to position the roller separately. The modeled guide clearances and passive stability estimate apply to a settled roller, with physical fit and handling capability to be verified on the bench.

## Print and set up

The body prints upright as one solid model, with all three pads on the build plate. Its nominal envelope is **234 × 238 × 299 mm**, so check build height and leave space for a brim. The adapter STL is oriented with the journal mouth on the bed. PETG or ASA, five or six perimeters, 0.2–0.25 mm layers and about 40% infill are reasonable starting points. Use a brim around the feet and removable support where needed at the journal roof or short overhangs. Keep the three first-layer contact pads flat. Clear the journal pockets, witness openings and slide surfaces after printing.

1. Clean and level the bench, check that all three feet of each stand sit flat and choose the correct stand orientation. For the small roller, slide both adapters onto the stands before offering them to the roller.
2. Check the machine's rating against the mass of the actual roller. Center and settle the roller on the measuring face while supporting it during handling.
3. Move each stand axially over the outer journal. Set the 0.80 mm tip gap using a slim feeler through the roof opening. Check the other gaps and verify free rotation with the roller settled.
4. Read the machine with the roller centered and the guide gaps open. Compare repeat setups with the roller at the same angle and position.
5. To change rollers, secure the roller and withdraw both stands axially. Turn and reposition them and fit or remove the small adapters.

If the actual bench-to-face height differs enough to close the guide gaps, set BENCH_Z in [tripod.py](tripod.py) to the negative of the measured height and regenerate the CAD.

## Files

- [Large](CAD/large_installed.step) and [small](CAD/small_installed.step) installed STEP assemblies
- [One large stand](CAD/large_stand.step) and [one small stand with adapter](CAD/small_stand.step)
- [Support and adapter STEP and STL files](CAD/print)
- [Exploded and fixture-only assemblies](CAD)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Model generator](build.py), [tripod geometry](tripod.py), [adapter geometry](adapter.py) and [drawing generator](drawings.py)

CAD verified direct initial contact with the measuring face, clear pockets with ±2 mm of vertical journal travel at ±0.8 mm of axial offset, the adapter's slide-on motion, and axial installation in both configurations.
