# Rear-seat phone holder • Rev B

![Cord routing and printed locking pin](installed.svg)

Print **one [cradle](holder.stl) and one [snap pin](pin.stl)**. Only the two plastic parts touch and retain the phone. Two lengths of ordinary 3–5 mm cord attach the frame to exposed headrest posts.

## Fit before printing

Designed around a **167 × 80 × 13 mm** cased phone in landscape orientation. Measure across the camera bump and buttons. The channel is 82 mm high and 14 mm deep. Each rail covers up to 6 mm of the opening. The gap between the lips is 70 mm. Smaller phones may rattle or escape. Check button clearance. Leave enough space on the right to slide the full phone in.

Cord holes have a 7.2 mm round seat and a pointed roof for printing. Each pair is 20 mm apart, centered on posts 140 mm apart. Check that the seat allows the frame to rest against it without interfering with the headrest locks or airbags.

Edit L, H, D and pitch in [holder.py](holder.py) for a different fit. Start with measured phone dimensions plus 1, 2 and 1 mm respectively. Run `python holder.py` with CadQuery 2.7. [STEP assembly](holder.step) includes both solids.

![Assembled CAD](holder.svg)

## FDM setup

- Use the supplied STL orientations. The cradle stands on its closed end, **20 × 118 mm footprint, 185 mm tall**. Use an 8–10 mm brim, low acceleration and good bed adhesion. The rails grow vertically. Preview the two short socket bridges in your slicer. Designed for supports off.
- Print the pin flat, solid, with the split in the bed plane so the legs flex within layers. Clear any brim from the split. Start with 0.4 mm nozzle, 0.2 mm layers, four walls and 20% infill for the body. Use a tough, heat-resistant filament such as ASA with an appropriate enclosure and ventilation. Avoid PLA in hot cars.
- Clear bridge sag and smooth cord holes. The 7 × 6 mm pin shaft has 0.4 mm nominal clearance per side. Test empty first. Both tips must spring apart below the lower rail and resist pulling up. Reject loose, cracked or sticking pins.

## Parked installation

1. Pass a cord from the back through one hole, across the front and back through its mate. Wrap around one post and tie the ends securely behind the plate with a knot suited to the cord. Repeat at the second post. Keep loops snug and tails tucked away. Check for slipping and swinging.
2. Slide a dummy phone in from the right behind both lips. Push the pin down through both rails until the shoulders emerge and spread. Check that the phone cannot shake or lift out. To release, support the phone, squeeze the split tips together, push up and withdraw the pin. Keep the loose pin away from children.
3. Confirm fit, cord security and latch action before using a real device. Keep clear of passenger impact zones. Remove before driving.

Digital checks cover closed STL volumes, STEP reimport and clearance along the insertion path. Printing, latch fatigue, heat, vibration and crash performance remain untested.
