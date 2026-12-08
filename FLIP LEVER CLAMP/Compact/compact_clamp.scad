// Dimensions in mm. X runs from the spine to the mouth, Y between the jaws.
part = "assembly"; // [assembly,frame,jaw,slide,pin]
position = 0;      // [0:0.01:1] 0 = open, 1 = clamped
$fn = 64;

pad_size = 15;
open_gap = 60.3;
jaw_travel = 4;
throat = 12.5;
thumb_travel = 13;

frame_back = -7;
frame_front = 29.55;
frame_half_width = 10;
frame_bottom = -7;
head_bottom = open_gap + 3.25;
roof = open_gap + 20.65;

jaw_half_x = 4.75;
jaw_half_z = 6.9;
fork_half_gap = 3.52;
guide_clearance = 0.24;
jaw_bore = 2.52;
pin_open_y = open_gap + 12.1;
pin_closed_y = pin_open_y - jaw_travel;

blade_half_width = 3.23;
blade_floor = open_gap + 4.50;
blade_end = 3.8;
flange_half_width = 7.90;
flange_bottom = open_gap + 16.16;
flange_top = open_gap + 18.42;
rail_clearance = 0.24;
thumb_half_width = 4.10;
roof_slot = 4.42;
slot_radius = 2.54;
ramp_start = 1.8;
ramp_end = 11.5;
ramp_ease = 1.2;

detent_x = -1.40;
detent_y = (flange_bottom + flange_top) / 2;
detent_tip_z = 8.62;

pin_radius = 2.30;
pin_flat = 2.10;
head_radius = 3.54;
head_half_x = 2.98;
head_thickness = 1.15;
head_recess = 1.24;
tip_recess = 1.67;
pin_start = -frame_half_width + head_recess - head_thickness;
tip_seat = frame_half_width - tip_recess - pin_start;
barb_base = tip_seat + 0.14;
barb_peak = barb_base + 0.28;
pin_length = barb_peak + 1.16;
side_slot_radius = 2.64;

function cam_x(t) = thumb_travel * (1 - t);
function slide_x(t) = throat - cam_x(t);

function ramp(x) =
    x < ramp_ease ? x*x / (2*ramp_ease) :
    x > ramp_end-ramp_start-ramp_ease ?
        ramp_end-ramp_start-ramp_ease - pow(ramp_end-ramp_start-x, 2)/(2*ramp_ease) :
        x - ramp_ease/2;

function track_y(x) =
    pin_closed_y + jaw_travel *
    ramp(min(ramp_end-ramp_start, max(0, x-ramp_start))) /
    (ramp_end-ramp_start-ramp_ease);

function jaw_y(t) = track_y(cam_x(t)) - pin_open_y;

module block(x0, x1, y0, y1, z0, z1) {
    translate([x0, y0, z0]) cube([x1-x0, y1-y0, z1-z0]);
}

module profile_xy(points, z0, z1) {
    translate([0, 0, z0]) linear_extrude(z1-z0) polygon(points);
}

module profile_xz(points, y0, y1) {
    translate([0, y1, 0]) rotate([90, 0, 0])
        linear_extrude(y1-y0) polygon(points);
}

module capsule_y(x, low, high, radius, z0, z1) {
    hull() {
        for (y = [low, high])
            translate([x, y, z0]) cylinder(r=radius, h=z1-z0);
    }
}

module detent_pocket(x) {
    profile_xz([
        [x-1.30, 7.99], [x+1.30, 7.99],
        [x+0.52, 8.80], [x-0.52, 8.80]
    ], detent_y-0.83, detent_y+0.83);
}

module roof_label(label, x) {
    translate([x, roof+0.01, -7.19]) rotate([90, 0, 0])
        linear_extrude(0.43)
            mirror([1, 0, 0])
                text(label, size=2.65, font="Liberation Sans:style=Bold",
                     halign="center", valign="center");
}

module frame(markings=true) {
    guide_left = throat-jaw_half_x-guide_clearance;
    guide_right = throat+jaw_half_x+guide_clearance;
    guide_side = jaw_half_z+guide_clearance;

    difference() {
        union() {
            profile_xy([
                [frame_back+1, frame_bottom], [20.7, frame_bottom],
                [21.5, frame_bottom+0.8], [21.5, -1.9], [0, -1.9],
                [0, head_bottom+1.0], [frame_back, head_bottom+1.0],
                [frame_back, frame_bottom+1.0]
            ], -frame_half_width, frame_half_width);
            block(throat-pad_size/2, throat+pad_size/2, -2.05, 0,
                  -pad_size/2, pad_size/2);
            profile_xy([[-0.25, -2], [5.5, -2], [-0.25, 6.0]],
                       -frame_half_width, frame_half_width);
            profile_xy([[-0.25, head_bottom+0.1], [4.45, head_bottom+0.1],
                        [-0.25, head_bottom-7.0]], -frame_half_width, frame_half_width);
            block(frame_back, frame_front, head_bottom, roof,
                  -frame_half_width, frame_half_width);
        }

        // The slide enters axially. The T flanges bear on the two roof lips.
        block(frame_back-0.1, frame_front+0.1, blade_floor-0.24, flange_bottom+0.1,
              -blade_half_width-rail_clearance, blade_half_width+rail_clearance);
        block(frame_back-0.1, frame_front+0.1,
              flange_bottom-rail_clearance, flange_top+rail_clearance,
              -flange_half_width-rail_clearance, flange_half_width+rail_clearance);
        block(frame_back-0.1, frame_front+0.1, flange_top+rail_clearance-0.02,
              roof+0.1, -roof_slot, roof_slot);

        // Two side walls of the rectangular sleeve keep the pad from turning.
        block(guide_left, guide_right, head_bottom-0.1, flange_bottom-rail_clearance+0.08,
              -guide_side, guide_side);
        hull() {
            block(guide_left-0.42, guide_right+0.42, head_bottom-0.12, head_bottom-0.08,
                  -guide_side-0.42, guide_side+0.42);
            block(guide_left, guide_right, head_bottom+0.47, head_bottom+0.51,
                  -guide_side, guide_side);
        }

        // Oversize the frame windows so they do not carry the cam follower load.
        capsule_y(throat, pin_closed_y-0.31, pin_open_y+0.31, side_slot_radius,
                  -frame_half_width-0.1, frame_half_width+0.1);
        intersection() {
            capsule_y(throat, pin_closed_y-0.36, pin_open_y+0.36, head_radius+0.22,
                      -frame_half_width-0.1, -frame_half_width+head_recess);
            block(throat-head_half_x-0.21, throat+head_half_x+0.21,
                  pin_closed_y-4.4, pin_open_y+4.4,
                  -frame_half_width-0.2, -frame_half_width+head_recess+0.1);
        }
        capsule_y(throat, pin_closed_y-0.36, pin_open_y+0.36, 3.13,
                  frame_half_width-tip_recess, frame_half_width+0.1);

        detent_pocket(slide_x(0)+detent_x);
        detent_pocket(slide_x(1)+detent_x);
        if (markings) {
            roof_label("OPEN", slide_x(0)+6.9);
            roof_label("CLAMP", slide_x(1)+6.9);
        }
    }
}

module jaw() {
    difference() {
        union() {
            block(throat-pad_size/2, throat+pad_size/2, open_gap, open_gap+2.85,
                  -pad_size/2, pad_size/2);
            block(throat-jaw_half_x, throat+jaw_half_x, open_gap+2.80,
                  pin_open_y+3.72, -jaw_half_z, jaw_half_z);
        }
        block(throat-jaw_half_x-0.1, throat+jaw_half_x+0.1,
              open_gap+3.85, pin_open_y+3.85, -fork_half_gap, fork_half_gap);
        translate([throat, pin_open_y, -jaw_half_z-0.1])
            cylinder(r=jaw_bore, h=jaw_half_z*2+0.2);
    }
}

module cam_slot() {
    linear_extrude(2*blade_half_width+0.2, center=true)
        union() {
            for (i = [0:51]) {
                x0 = thumb_travel*i/52;
                x1 = thumb_travel*(i+1)/52;
                hull() {
                    translate([x0, track_y(x0)]) circle(r=slot_radius);
                    translate([x1, track_y(x1)]) circle(r=slot_radius);
                }
            }
        }
}

module thumb_grip() {
    profile_xy([
        [1.7, flange_top-0.08], [12.1, flange_top-0.08],
        [12.1, roof+0.18], [10.85, roof+1.05],
        [2.95, roof+1.05], [1.7, roof+0.18]
    ], -thumb_half_width, thumb_half_width);
    for (x = [3.45, 5.15, 6.85, 8.55, 10.25])
        profile_xy([[x-0.46, roof+1.02], [x+0.46, roof+1.02],
                    [x+0.20, roof+1.39], [x-0.20, roof+1.39]],
                   -thumb_half_width+0.38, thumb_half_width-0.38);
}

module detent_bead() {
    profile_xz([
        [detent_x-1.30, 7.61], [detent_x+1.30, 7.61],
        [detent_x+0.28, detent_tip_z], [detent_x-0.28, detent_tip_z]
    ], detent_y-0.54, detent_y+0.54);
}

module slide(detent=true) {
    difference() {
        union() {
            profile_xy([
                [-blade_end, blade_floor+0.55], [-blade_end+0.6, blade_floor],
                [2.8, blade_floor], [thumb_travel-2.0, blade_floor+3.9],
                [thumb_travel+blade_end-0.6, blade_floor+3.9],
                [thumb_travel+blade_end, blade_floor+4.45],
                [thumb_travel+blade_end, flange_top-0.06],
                [-blade_end, flange_top-0.06]
            ], -blade_half_width, blade_half_width);
            block(-blade_end, thumb_travel+blade_end, flange_bottom, flange_top,
                  -flange_half_width, flange_half_width);
            thumb_grip();
            if (detent) detent_bead();
        }
        cam_slot();

        // Rounded relief at the root of the lateral PETG detent spring.
        hull() {
            for (x = [-blade_end-0.04, 9.55])
                translate([x, flange_top+0.13, 5.77]) rotate([90, 0, 0])
                    cylinder(r=0.47, h=flange_top-flange_bottom+0.26);
        }
        block(-blade_end-0.1, -2.93, flange_bottom-0.1, flange_top+0.1,
              5.73, flange_half_width+0.1);
    }
}

module pin_section(z, radius_x, radius_y) {
    translate([0, 0, z]) scale([radius_x, radius_y, 1]) cylinder(r=1, h=0.02);
}

module pin() {
    difference() {
        union() {
            intersection() {
                cylinder(r=head_radius, h=head_thickness);
                block(-head_half_x, head_half_x, -head_radius, head_radius,
                      -0.01, head_thickness+0.01);
            }
            translate([0, 0, head_thickness-0.05])
                cylinder(r=pin_radius, h=barb_base-head_thickness+0.08);
            // Oval barb: it squeezes across X and stays within the bore in Y.
            hull() {
                pin_section(barb_base, pin_radius, pin_radius);
                pin_section(barb_peak, 2.90, 2.25);
            }
            hull() {
                pin_section(barb_peak, 2.90, 2.25);
                pin_section(pin_length-0.02, 1.86, 1.86);
            }
        }
        block(-0.55, 0.55, -3.75, 3.75, barb_peak-7.4, pin_length+0.1);
        block(-4, 4, -4, -pin_flat, -0.1, pin_length+0.1);
    }
}

module mounted_jaw(t) {
    translate([0, jaw_y(t), 0]) jaw();
}

module mounted_slide(t, detent=true) {
    translate([slide_x(t), 0, 0]) slide(detent);
}

module mounted_pin(t) {
    translate([throat, pin_open_y+jaw_y(t), pin_start]) pin();
}

module assembly(t) {
    color("#647784") frame();
    color("#D2E3E5") mounted_jaw(t);
    color("#F0A640") mounted_slide(t);
    color("#ADBDC3") mounted_pin(t);
}

if (part == "assembly") assembly(position);
if (part == "frame")
    translate([-frame_back, -frame_bottom, frame_half_width]) frame();
if (part == "jaw")
    translate([-throat+pad_size/2, pad_size/2, -open_gap]) rotate([90, 0, 0]) jaw();
if (part == "slide")
    translate([blade_end, -blade_floor, flange_half_width]) slide();
if (part == "pin")
    translate([head_half_x, pin_length, pin_flat]) rotate([90, 0, 0]) pin();
