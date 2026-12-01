# PLA leaf spring v3

The active PLA v2 blade profile is scaled by 1.30 across its 26 mm span. The finished nominal thickness runs from **1.755 mm at the thin section to 2.138 mm at the root**. The 5 mm width, 15.349 mm unloaded contact height and 1.65 mm contact radius come from PLA v2. The 6.82 × 5 mm heel uses rebuilt tangent fillets at the thicker section.

Print the supplied STL at nominal size on the broad side. It uses the same orientation as PLA v2 for the 0.4 mm nozzle. Check continuous extrusion paths at the thin section in the slicer.

This revision is sized by thickness. Its verification covers unloaded fit and the geometry of the exported solid. Operating force, deflection and durability require validation on the printed part.

- [Print-ready STL](print/lock_flat_spring_pla_v3.stl)
- [CAD model](lock_flat_spring_pla_v3.step)
- [CAD checks and dimensions](validation.json)
- [Generator](generate.py), which reuses the PLA v2 geometry. Run `python SPRING/PLA_v3/generate.py` from the repository root with CadQuery, NumPy and SciPy installed.
