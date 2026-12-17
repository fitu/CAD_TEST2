# BRIO crossing gate

Print one [arm](arm.stl) flat and one [pin](pin.stl) head down, as exported. Start with 0.16 mm layers, four walls and solid infill. No supports required.

The 68 × 8 × 4 mm arm has a Ø4.2 mm through hole centred 4 mm from the hinge end and midway up the arm. The pin passes through the Ø4 near bore and arm, then steps down to Ø3 for the opposite bore.

| Pin feature | mm |
| --- | ---: |
| Head | Ø6 × 1.2 |
| Main shaft below head | Ø4 × 6.2 |
| Tip including lead-in | Ø3 × 2 |
| Overall length | 9.4 |

## Check before assembly

The model assumes a 2 mm near wall, a 4.2 mm gap between supports and 2 mm usable depth in the far bore. Measure your mount first. In [gate.scad](gate.scad), set near_wall to the wall thickness, play to the gap minus arm thickness and far_depth to the desired engagement. Select pin or arm, render with F6 and export STL.

The pin matches nominal bore diameters. Test the fit gently and check the arm swings freely. Printer tolerances affect retention. The pin has no locking feature. Keep loose parts away from children and ensure the pin is securely retained before use. This prototype has not been physically tested.
