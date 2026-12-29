# Rear-seat phone holder • Rev A

![Installation and strap routing around each headrest post](installed.svg)

![Cradle viewed from the passenger side](holder.svg)

One printed landscape cradle hangs from two exposed front headrest posts. The flat back rests against the seat. Two lower hooks support the phone and short side walls limit sideways motion. The top stays open for loading.

## Check fit

The part measures 178 × 120 × 23 mm. The nominal phone space is 168 × 82 × 14 mm including the case and camera bump. Allow clearance for the rounded corners and printer variation. Start with a cased phone around 166 × 80 × 12 mm. Add soft foam strips to take up play without pressing buttons. The hooks overlap the lower screen edge by 7 mm locally.

The two pairs of 5 × 21 mm slots are centered 140 mm apart. Measure post spacing and exposed height first. For other sizes edit the dimensions in holder.py and run `python holder.py` with CadQuery 2.7.0. Use holder.step for CAD or holder.stl for slicing in mm.

## Parked prototype check

1. Print flat back down in a heat-resistant material such as ASA. Start with four walls and supports under the two overhanging lips. Remove supports and smooth all contact edges.
2. Use two 16 mm wide hook-and-loop straps. Pass each from behind through one slot, across the front bridge and back through its partner. Wrap around the corresponding post and secure behind the plate. Keep clear of the headrest locks and seat airbags. Skip installation if the headrest cannot stay locked at the correct height or the plate swings.
3. Lower a dummy phone behind both lips. Stretch a separate snug elastic loop vertically around the phone and plate near one end to prevent upward escape. Check that it cannot slide off or push controls. Pull in every direction and check for slipping, cracks and strap wear before trying a real device.

CAD geometry only. No physical fit, hot-cabin, vibration or crash tests. Keep the prototype out of passenger impact zones and remove before driving.
