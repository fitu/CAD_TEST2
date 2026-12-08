# Compact thumb-slide clamp

Slide the ribbed thumb pad **toward the jaws to clamp**. Slide it **back toward the spine to open**. The captured cam track drives the jaw in both directions, so opening also retracts the jaw. The slider clicks into a detent at each end. The closed end of the cam track is flat, which directs jaw load into the frame rails and lets the slider stay at the end of its stroke.

![Clamp shown in the open and clamped positions](positions.png)

| Nominal CAD dimension | Size |
| --- | --- |
| Grip faces, square and parallel | 15 × 15 mm each |
| Gap, open | 60.3 mm |
| Gap, clamped | 56.3 mm |
| Jaw travel | 4.0 mm |
| Thumb travel | 13 mm |
| Envelope, depth × height × width | about 37 × 89 × 20 mm |
| Throat from inside spine to pad center | 12.5 mm |

The opening gives insertion clearance over a nominal 59 mm starting gap. The work must be able to move toward the clamped gap. Clearance in the printed mechanism and deflection under load affect the measured gap and force. The compact throat is shallower than the original flip-lever model.

## Print

Print one each of the [frame](print/frame.stl), [jaw](print/jaw.stl), [thumb slide](print/slide.stl), and [pin](print/pin.stl) in millimetres. All four parts are printed. PETG is the starting material for the flexing detent and snap pin. Start with 0.2 mm layers, four to five walls, and at least 35% infill for the frame. Print the slide, jaw, and pin with solid infill.

The STLs are oriented on the bed. Support the overhangs in the frame head using removable supports and clear them through the open rail ends and the jaw guide. For the slide, support the underside of the thin cam plate from the build plate. Keep support clear of the detent slit and cam slot where possible. The jaw and pin are designed to print without support. A small brim helps hold the pin and slide to the bed. Clear all grooves and check that the slider and jaw move freely before installing the pin.

## Assemble

1. Feed the thumb slide into the rails from the spine end. Keep the ribbed pad up and the spring bead toward the unmarked rail. Stop at the first click next to **OPEN**.
2. Feed the moving jaw up from inside the clamp opening. Its two ears go on either side of the cam plate. Line up the jaw holes with the frame windows and the open end of the cam slot.
3. Push the pin in from the side beneath the **OPEN** and **CLAMP** markings. Orient its split along the jaw’s up-down travel and its flat underside toward the fixed pad. Push until the head sits in its recess and the split tip expands into the opposite recess.
4. Cycle the slider a few times with the clamp empty. Check for a click at both ends and confirm that the jaw rises as the slider returns to **OPEN**. Check fit and force on the intended workpiece before relying on the clamp.

## CAD and checks

Open [compact_clamp.scad](compact_clamp.scad) in OpenSCAD. Set `position` from `0` (open) to `1` (clamped) to view the motion. The preview displays the detent spring in its relaxed shape. Select `frame`, `jaw`, `slide`, or `pin` with `part` to regenerate an individual STL.

All four STL meshes are watertight. The rigid parts were checked for interference at 41 positions across the stroke. The snap features were checked as elastic fits in CAD. Print fit, thumb force, holding force, and wear are unverified on physical parts.
