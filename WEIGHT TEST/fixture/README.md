# Weight test fixture

All dimensions are in mm. This drawing and CAD package is for prototype fabrication and commissioning. Verify the machine's load rating, the real contact clearances and the weight stack before use.

## 1. Machine geometry and load path

The supplied STEP is a single solid. Its envelope is 265 across X, 335 along the roller axis and 243.5 high. The assembly rotates the supplied STEP so that Z is vertical and Y is along the roller. The origin is the center of the Ø61.9 measuring face at Z = 0. The central Ø3 opening extends 4.1 below the face. The surrounding recess is 4.1 below the face and the outer shoulders reach within 0.8 of the face. No mounting holes for the fixture are present in the model. The user identified the Ø61.9 face as the active surface and confirmed that nothing protrudes from the opening.

The holder, applied masses and roller transmit their weight through the roller's bottom generatrix into the active face. On the nominal centerline, the two contact segments run from Y = −30.95 to −1.5 and from +1.5 to +30.95. A CAD check at 0.02 penetration confirmed that the first machine contact is confined to the active face for each roller. This is a geometry check. Deflection, load-cell response and rated capacity require physical verification.

## 2–3. Concepts and selection

```text
A   [sliding guide] ←── bench rail ──→ [sliding guide]
B   [dedicated tower] ─── bench ─── [dedicated tower]
C   [swap guide] ─ [indexed post] … [indexed post] ─ [swap guide]
                        V-saddle → roller → active face
```

| Concept | Positioning and attachment | Tradeoff |
|---|---|---|
| A. Adjustable rails | Clamped sliding guide posts on bench-mounted rails. Open journal slots and common saddle. | Easy to tune but requires re-centering and locking after changeover. |
| B. Dedicated towers | Two fixed benches or sets of supports, sized for each roller. Open journal slots and common saddle. | Simple setup with more printed material and storage. |
| C. Indexed extrusion posts | Common 4040 posts move between two bench bolt patterns. Dedicated slot blocks bolt to the posts. The common saddle and guard arms transfer between setups. | Uses few custom parts and brings the posts back to nominal position without a full alignment. Selected. |

## 4. Selected assembly

The journal guides sit on separate bench posts with the post axes beyond the roller tips. Each split guide contacts only if the roller moves laterally, axially or lifts beyond its clearance. A removable top bridge captures the journal against lift. Set the journal slots midway around the journals with the roller settled and all bench bolts tight. Two outer journal stops limit Y movement. The journal slots limit X movement and yaw. Vertical translation and pitch remain available within the guide clearance so that the machine establishes the vertical position. Rotation about Y is free geometrically. Take load readings with the roller stationary and away from all guide faces.

The guard arms on separate bench posts intercept the weight saddle ears if the saddle rolls sideways. Normal measurement requires both ears to be clear. The CAD predicts catch engagement before 3° in either direction, assuming the saddle rotates about the roller axis. The guards limit motion in this fault mode. They do not establish universal retention for an impact, a sliding stack, or an off-center weight.

## 5–6. Configurations

| Nominal dimension | Large | Small |
|---|---:|---:|
| Roller body Ø × length | 72 × 770 | 40 × 330 |
| Inner journal Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journal Ø × length, each end | 15 × 18 | 8 × 30 |
| Overall roller length | 862 | 418 |
| Roller axis Z | 36 | 20 |
| Journal guide plane Y | ±422 | ±194 |
| Journal-post center Y | ±456 | ±234 |
| Guide width | 15.6 | 8.6 |
| Weight saddle V apex Z | 86.91 | 48.28 |
| Catch post cut length | 290.91 | 252.28 |
| Bench footprint across X × along Y | 450 × 980 | 450 × 536 |

All journal posts are centered at X = 0 and all catch posts are at X = ±180, Y = 0. Cut lengths assume a flat bench supporting the machine at its model bottom. The foot pocket seating plane is 9.5 above the bench. Use hard shims under the feet to correct bench height or flatness. Include the actual machine feet, if present, when measuring the bench-to-face height.

## 7. Weight holder and stability

The 90° V provides two axial contact lines on each roller. Relative to the center axis, these lines sit at X = ±25.46 on the large roller and ±14.14 on the small one. The saddle is 62 long along the roller at its contact faces. Align its transverse midpoint with Y = 0 using the 31 mm half-length and a scale or removable alignment template. The guard arms and saddle ears share that axial datum.

The Ø72 × 18 recess accepts cylindrical weights up to Ø70. Use the three equally spaced nylon screws to center the lowest cylinder or a close-fitting centering sleeve. Use a 25 mm cam-buckle strap through both saddle ears to clamp the full stack to the holder. Center every weight in the stack. Keep the strap and buckle balanced, with their mass near the center plane. A Ø70 steel cylinder 165 mm tall is roughly 5 kg. Verify any actual stack independently, since short narrow masses can require a taller stack. The saddle load and its own mass are measured by the machine.

A centered saddle with a tall loaded stack can tip about a freely rotating roller because the combined mass is above the roller axis. Load it progressively, keep both 2 mm witness gaps visible, and remove the weights if either gap closes. The zero-contact condition governs valid readings. Never rotate the roller with weights installed. Use the guard arms even for light loads. Use a close-fitting sleeve if the weight stack can slip sideways inside the pocket.

## 8. Critical dimensions and fitting

The modeled side clearance is 0.30 per side. The lower slot-floor clearance is 2.5 and the top bridge clearance is 6. The axial end gap is 0.75 per side. CAD verified journal clearance at both +2 and −2 roller displacement and zero fixture/machine interferences at nominal position. These are design clearances. The real journals, printer and bench determine the final fit.

Check the slot width with calipers and scrape or reprint any undersized guide. Check at a minimum of four roller angles. A 0.15 feeler strip should pass between each journal side and guide at the centered, settled position, with no friction holding the feeler. Confirm the end gaps and 2 mm nominal guard gaps after mounting. Use a machined rule or dial indicator to check alignment and settling through load changes. If the machine compresses or machine deflection exceeds the available 2.5 lower clearance, enlarge or lower the slot floor before use.

## 9. Printing

Use PETG or ASA, dry filament and a 0.4–0.6 nozzle. Use 5–6 perimeters, 0.2–0.25 layers, at least 5 top and bottom layers, and 40% infill. Use 60% or more at the saddle, arm roots and fastener bosses, with locally solid material at bolt seats. Print the arm flat along its length. Print the feet flat and the retainer bridges flat. Orient the guides so that continuous perimeters span the arms and stop wall. Print the saddle on an axial end with supports as needed, keeping support marks off the V faces. STL orientations are export orientations, and can be changed in the slicer. Deburr the load faces evenly and remove all supports. Protect the V faces with identical thin wear strips if needed, then recheck both guard gaps. Keep the parts free of sustained weight between tests.

## 10. BOM

| Item | Quantity | Specification |
|---|---:|---|
| Bench foot | 4 | Printed, common |
| Weight saddle | 1 | Printed, common |
| Catch arm | 2 | Printed, common |
| Journal guide | 2 per roller type | Printed, large or small |
| Removable journal retainer | 2 | Printed, common physical part. Kit contains both configuration files. |
| Journal posts | 2 | 4040 aluminum extrusion, length 242.0. Select extrusion accepting M8 end taps. |
| Catch posts | 2 per roller type | 4040 aluminum extrusion, see cut lengths. Tap both ends M8. |
| Post foot screws | 4 | M8 × 20 button heads |
| Journal guide screws | 2 | M8 × 16 button heads |
| Catch arm screws | 2 | M8 × 35 button heads |
| Retainer screws | 4 | M4 × 12 socket heads |
| Retainer inserts | 4 per roller type | M4 × approximately 6 long, select for the 5.5 pilot or modify the pilot for the insert |
| Centering screws | 3 | M4 nylon tipped, length suited to weight diameter. Tap the pilot bores. |
| Bench hardware | 16 sets | M6 through-bolts, washers and locknuts per installed configuration. Select length for the bench thickness. |
| Stack restraint | 1 | 25 mm cam-buckle strap, use a rated strap in good condition |
| Hard shims | As needed | Thin steel or aluminum stock for alignment |
| Weight sleeve | As needed | For cylindrical weights substantially below 70 mm OD, fit to actual weights |

The bench-hole pattern at each foot is 68 across X × 46 along Y. Set the guide post pattern for both configurations and install the appropriate pair. The catch post locations are common, with different post lengths.

## 11. Assembly and commissioning

1. Set the machine on its working bench. Transfer the measuring-face center and roller centerline onto the bench. Dry-fit the empty fixture around it.
2. Cut and tap the extrusion ends. Assemble the bench feet onto the posts with recessed M8 screws, then mount the guides and catch arms. Lightly clamp the bench fasteners and center each journal slot about the roller with the bridge removed.
3. Check the roller mass before lifting. Depending on material and construction, the large roller may require two people or a lift. Place it gently on the measuring face. Confirm it lies level and is centered longitudinally. Fasten the bridge, tighten bench hardware and recheck all journal gaps.
4. Set the saddle centered on the roller, both guard gaps open. Center and strap the actual weights. Add mass in stages. Verify the machine's rated load includes the roller and saddle as well as the full 5 kg of added weight.
5. Run the same known mass additions three times with all gaps open, including an unload cycle. Compare each force increment with the applied mass times local gravity, using the machine's required acceptance limit and its reference procedure. Independently check the baseline roller and holder mass. A low increment, directional hysteresis or variation with roller angle calls for a recheck of contact, centering, guide friction and deflection. Remove the weight immediately if a catch engages.
6. Verify the empty saddle catch function with a controlled hand tilt while supporting the saddle. Repeat with a suitably controlled proof setup before relying on the guards with load. Inspect the printed ears, arms, strap and anchors. Physical stability, creep, measurement repeatability and maximum permissible stack height remain commissioning checks.

## 12. CAD and drawings

- [Manufacturing drawings](Manufacturing%20drawings.pdf) include installed and exploded views, bench layout dimensions and printed-part views.
- [Complete installed and fixture-only STEP assemblies](CAD) for both rollers. Exploded STEP files and roller reference models are in the same directory.
- [Individual STEP and STL files](CAD/print) for all printed parts. Standard hardware is specified in the BOM. Extrusions are represented by their envelope solids.
- [Parametric CadQuery source](build.py) recreates the parts and STEP assemblies. Run it with CadQuery installed. [Drawing source](drawings.py) uses CadQuery and Matplotlib.
