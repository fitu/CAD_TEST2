# Ballast-free roller stands · Revision F

Two independent stands position the rollers on the Ø61.9 mm measuring face. Each stand uses one printed support body and two reusable twist-lock suction cups. The large roller fits the body directly. For the small roller, turn each stand around and add one printed slide-on adapter. The cups lock to the flat bench without drilling.

**Bench surface required** · The cups need a smooth, clean, nonporous surface, such as glass, smooth sealed laminate or smooth sheet metal. Verify the seal on your bench before installing a roller. [RAM cup specifications](https://rammount.com/products/rap-224-1u) · [RAM installation instructions](https://images.rammount.com/files/pdf/instructions/RPR-INS-224-1.pdf)

## 1. Machine and measurement geometry

X is transverse, Y is along the roller and Z is vertical. The coordinate origin is the center of the measuring face. The assembly rotates the supplied machine +90° about X. [MACHINE.stp](../MACHINE.stp)

| Feature | Dimension |
|---|---:|
| Machine envelope, X × Y × height | 265 × 335 × 243.5 mm |
| Active face | Ø61.9 mm at Z = 0 |
| Center opening | Ø3 mm, 4.1 mm deep in the model |
| Surrounding recess | Z = −4.1 mm |
| Highest adjacent housing shoulders | Z = −0.8 mm |
| Bench plane with machine directly on its modeled bottom | Z = −243.5 mm |

The machine receives the roller's weight directly. The guide pockets limit sideways, vertical and axial excursions with clearance around the journal at rest. Measured loads are valid when the journal gaps are clear and the roller rests on the active face. Confirm the 0.8 mm machine shoulder clearance with the actual roller, especially if it bends under its own weight.

## 2. Selected design

The open, ribbed base carries two independently operated vacuum cups. Their tension resists overturning and sliding. Four thin rubber pads under the printed rails establish the height and spread the compressive reaction over the bench. The cup stations are open at the sides for access to the twist grips and release tabs. Rev F replaces the deep base of Rev E with a shallow, open structure.

| Option | Practical effect |
|---|---|
| Wide base with rubber pads | The stand relies on its own mass and footprint for resistance to tipping and sliding. A lightweight print has a small restoring moment at journal height. |
| Bench-edge clamps | Provide a positive grip where both stands can reach a suitable exposed edge. |
| Twin vacuum mounts | Hold the stand at any suitable sealed location on the bench. Each stand releases and moves individually. Use this arrangement for Rev F. |

## 3. Roller configurations

| Nominal dimension | Large roller | Small roller |
|---|---:|---:|
| Roller body Ø × length | 72 × 770 | 40 × 330 |
| Inner journals Ø × length, each end | 17 × 28 | 10 × 14 |
| Outer journals Ø × length, each end | 15 × 18 | 8 × 30 |
| Total roller length | 862 | 418 |
| Roller axis Z above face | 36 | 20 |
| Roller axis height above nominal bench | 279.5 | 263.5 |
| Body placement datum Y | ±419 | ±236 |
| Journal guide center Y | ±419 | ±194 |
| Cup centers along bench Y | ±265, ±377 | ±278, ±390 |
| Footprint across both stand bases, X × Y | 196 × 896 | 196 × 890 |
| Journal pocket width | 15.6 | 8.6 |
| Journal side clearance, each side | 0.30 | 0.30 |
| Journal floor clearance | 2.50 | 2.50 |
| Journal roof clearance | 6.00 | 6.00 |
| Axial tip clearance | 0.80 per end | 0.80 per end |

Stand centerlines are at X = 0. Orient the large pockets inward on each end. For the small roller, rotate each body 180° about Z, move it to the small placement datum and slide the adapter down to its positive seat. The small pocket is 42 mm inboard of the body datum. Both pockets close over the journal and therefore slide onto the ends along Y. Allow 28 mm additional bench space at each end for docking, plus lifting and handling space.

The printed support measures 196 × 238 × 295 mm. Its overall height above the modeled bench with pads is 299 mm. The dovetail and guide geometry carry over from Rev E. The two types use the same support and cup hardware.

## 4. Fit the vacuum hardware

Use two **RAM RAP-224-1U Twist-Lock Suction Cup Bases** per stand. The cup diameter is 3.3 in (83.82 mm). The two-hole AMPS pitch is 1.912 in (48.56 mm). The stand places cups at local X = 0 and Y = −154 and −42. Each station has two Ø5.5 mm screw holes at X = ±24.28 with Ø11 × 6 mm head counterbores. The depth remaining under the counterbores is 6 mm. Always keep the ring and seal release tab accessible. [RAM product and hardware specifications](https://rammount.com/products/rap-224-1u)

1. **Measure the locked cup height.** Clean the bench, activate one cup following its instructions, and measure height H from the bench to the two flat upper screw lands. Check both cups per stand. The CAD models a **38 mm reference envelope**, since the manufacturer does not specify the installed height. It is a layout reference.
2. **Set the two cup stations.** The underside of the printed screw lugs sits 55 mm above the bench with the nominal 4 mm pads. Use two equal-length rigid spacer sleeves per cup, with starting length **55 mm − H**. Check the fit with your actual pads. For example, a measured 38 mm cup uses 17 mm sleeves. The CAD has clearance for a Ø92 mm actuation envelope up to the lug underside. Check the actual lock-grip sweep below the mount ears.
3. **Fit the mounting screws.** The supplied cup hardware uses #10 × ¾ in sheet-metal screws into the manufacturer's pilots. With spacers, select the same screw type and a length that clears the 6 mm web and spacer while preserving the manufacturer's intended penetration into the cup. Check available pilot depth so the screw tightens against the stack without bottoming or interfering with the mechanism. Hand-tighten following the cup manufacturer's instructions. [RAM installation instructions](https://images.rammount.com/files/pdf/instructions/RPR-INS-224-1.pdf)
4. **Adjust in place.** With the stand unloaded, close each cup while pressing as specified by the manufacturer. Confirm the four pad contacts remain even and the guide stays level. Adjust the rigid spacer stack if the ring cannot lock with the pads seated. Check the actual bench-to-face height and support position before inserting a roller. The released CAD uses the machine’s modeled bench height. If the actual bench-to-face height differs enough to close the guide gaps, set the measured negative height in BENCH_Z in [vacuum.py](vacuum.py) and regenerate the CAD. MOUNT_HEIGHT sets the lug height independently if extra cup stack height is required.

## 5. Stability check

The test case is a **15 N horizontal pull at the journal height** on an empty stand. On the large setup that gives about 4.2 N·m of overturning moment. Ignoring the helpful stand weight and pad friction, the mount geometry calls for up to 27.4 N of hold-down at the farther cup for a pull along the roller, or 50.5 N total hold-down across the two cups for a transverse pull. The corresponding small-setup demands are 25.8 N and 47.6 N. The front cup can also see approximately 26.2 N of shear in the small setup because the journal is forward of the cup pair. These are design forces from the CAD layout. Actual cup holding force depends on the surface, seal and installation.

Test **each stand independently** with both cups locked and the roller clear. Pull slowly along ±X and ±Y at the journal height, using a spring scale. Check for pad lift, shifting, loss of vacuum or permanent displacement. Repeat after a dwell at least as long as the planned measurement session on that bench. Verify the seals before and during use. The cup/pad system is for positioning during measurement. Use suitable handling assistance and support for roller installation.

## 6. Fabrication and assembly

Print the two bodies upright in PETG or ASA. Allow a usable build region of at least 205 × 250 × 300 mm plus brim margin. Start with 0.2–0.25 mm layers, five to six perimeters, at least five solid top and bottom layers, and 40% infill. Add solid infill at the front pedestal, vacuum mounting lugs and guide pocket. Use removable supports under the cup lugs and other exterior overhangs where the slicer requires them. Clean out both screw holes and head recesses. Keep support residue clear of the dovetail and guide pocket. The adapter STL is oriented with its journal mouth on the bed.

1. Check the roller's actual mass against the machine rating. Arrange lifting assistance as needed. Align the stands for the correct roller and do the bench stability check.
2. Release both cups on each stand before relocating it. Center the roller on the active face. With suitable support during setup, bring each unlocked stand axially onto its outer journal. Keep the pockets aligned and move slowly.
3. Position and lock both cups on each stand. Use a slender feeler through the top witness openings to check the 0.80 mm tip clearance. Check the side, floor and roof gaps at both ends after locking. Confirm free rotation before taking measurements, and check that any small adapter remains fully seated.
4. Repeat the setup a few times and compare readings at the same roller position. For a load-path check, compare the measured force to the independently known roller mass times local gravity, within the machine's specified accuracy.
5. To remove or change the roller, secure it, release the cups and withdraw both stands along Y. Turn and reposition the bodies for the other roller and repeat the fit checks.

## 7. Parts and CAD

| Item | Quantity for two stands | Specification |
|---|---:|---|
| Common support body | 2 | Same printed part for both ends and both rollers |
| Small-roller adapter | 2 | One slide-on printed adapter per stand for the Ø40 roller |
| Vacuum mounts | 4 | RAM RAP-224-1U, two per stand |
| Rigid spacer sleeves | 8 | Two equal per cup, approx. 12 mm OD, Ø5.5 mm through; length set from the measured interface |
| Cup mounting screws | 8 | #10 pan-head thread-forming sheet-metal type matched to cup; length matched to stack |
| Non-marking pads | 8 | 24 × 24 × 4 mm NBR or equivalent, bonded to the supports only |

- [Large installed assembly](CAD/large_installed.step) and [small installed assembly](CAD/small_installed.step)
- [Large single stand](CAD/large_stand.step) and [small single stand](CAD/small_stand.step)
- [All fixture, installed and exploded STEP assemblies](CAD)
- [Support and adapter STEP and STL files](CAD/print)
- [Manufacturing drawings](Manufacturing%20drawings.pdf)
- [Build source](build.py), [vacuum layout source](vacuum.py), [adapter source](adapter.py) and [drawing source](drawings.py)

Both CAD setups were checked for initial contact on the measuring face, ±2 mm of vertical journal travel at ±0.8 mm axial offset, and stand docking up to 28 mm. The printed body clears the nominal cup actuation envelope. Bench holding force and the cup's actual stack height require physical verification.
