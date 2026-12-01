# PLA leaf spring v4 with a rounded zigzag

A single, two-wave spring is integrated into the original lock body. Its active length is 28.56 mm, width is 5 mm, and nominal thickness is 1.35–1.67 mm. A 6.82 × 5 mm heel joins the spring through tangent fillets. The integrated rounded contact pad has a 1.8 mm radius and a nominal free height of 15.29 mm.

## Force targets

Measure the contact height down from the underside of the original horizontal bridge at `Z = 17.5 mm` in the source coordinates.

| Contact height below the bridge | Modeled force | Equivalent tared scale reading |
| --- | ---: | ---: |
| 14.5 mm | 0.5 N | 51 g |
| 9 mm | 3.5 N | 357 g |

The nonlinear beam model assumes an effective printed PLA modulus of 2.4 GPa and freely sliding contact. The pad center matches the PLA v2 position at 9 mm below the bridge. CAD checks at 15 modeled compression states found no collision with the retained lock geometry. The blade stayed at least 0.31 mm clear of the contact plane behind the pad. Verify both forces, return to the free height, and force loss during a hold on the printed part.

## Printing and checking the part

Print at nominal size on the broad side using the supplied STL orientation. With a 0.4 mm nozzle, a 0.45 mm line width is a starting point. Inspect the slicer preview for three continuous adjacent extrusion paths through the thin portions and around both waves.

Support the bridge in a fixture independent of the scale. Tare a small, flat, smooth platen on the scale and align it to cover the tip path, approximately `Y = −4…+2.5 mm` in the original coordinates. Set the vertical distance from the bridge underside to the platen to 14.5 mm, then to 9 mm. Record the reaction at each height with the tip free to slide. Repeat on unloading to check for friction or permanent set.

## Files

- [Print-ready STL](print/lock_flat_spring_pla_v4_zigzag.stl)
- [STEP model](lock_flat_spring_pla_v4_zigzag.step)
- [Spring preview](spring_preview.png)
- [Validation report](validation.json)
- Run `python SPRING/PLA_v4_zigzag/generate.py` from the repository root in the CAD Python environment. The generator uses the prior files in `SPRING`. [Generator](generate.py)
