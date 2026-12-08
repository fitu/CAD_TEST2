// Millimetres. Select assembly, frame, jaw, lever or pin.
part = "assembly";
closed = false;
$fn = 72;

axis_x = 31;
axis_y = 84;
cam_r = 8;
eccentricity = 2.4;
open_angle = 95;
closed_angle = 275;
jaw_open = 59;
stroke = eccentricity * (sin(open_angle) - sin(closed_angle));
follower_top = axis_y + eccentricity*sin(open_angle) - cam_r;
crown_top = 72.5;
guide_clearance = 0.30;
pin_r = 2.5;
bore_r = 2.70;
stop_slope = closed_angle - 80 - asin(1.5/27);
stop_height = axis_y + (11-axis_x)*tan(stop_slope) + 4/cos(stop_slope);

module block(x0,x1,y0,y1,z0,z1) {
    translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
}

module side_plate(outline,z0,z1) {
    translate([0,0,z0]) linear_extrude(z1-z0) polygon(outline);
}

module shaft_hole(z0,z1) {
    translate([axis_x,axis_y,z0]) cylinder(r=bore_r,h=z1-z0);
}

module frame() {
    difference() {
        union() {
            block(-10,0,-12,75,-10,10);
            block(-9,40,-12,-3,-10,10);
            block(23.5,38.5,-4,0,-7.5,7.5);
            block(-9,41,63,crown_top,-10,10);
            side_plate([[0,50],[0,64],[17,64]],-10,10);
            side_plate([[0,-4],[16,-4],[0,7]],-10,10);
            for (z0=[-10,5.6]) {
                hull() {
                    block(21,40,71,73,z0,z0+4.4);
                    translate([axis_x,axis_y,z0])
                        cylinder(r=6.8,h=4.4);
                }
            }
            // The handle rests on this stop five degrees past centre.
            block(7,11,71,stop_height,-4.8,4.8);
        }
        block(26-guide_clearance,36+guide_clearance,62.9,crown_top+0.1,
              -5-guide_clearance,5+guide_clearance);
        shaft_hole(-10.1,10.1);
    }
}

module jaw() {
    difference() {
        union() {
            block(23.5,38.5,jaw_open,62.5,-7.5,7.5);
            block(26,36,62.4,follower_top,-5,5);
            // Thumb tab for lifting the jaw after opening the lever.
            side_plate([[37.5,60],[43,60],[46,61.8],[46,62.5],[37.5,62.5]],-4,4);
            // A flexible barb retains the jaw in the rectangular guide.
            translate([0,5,0]) side_plate([[35.55,72.56],[37.05,72.56],[37.05,73.05],
                        [36,74.35],[35.55,74.35]],-4,4);
        }
        block(32.3,33.8,63.0,follower_top+0.2,-5.1,5.1);
    }
}

module lever() {
    difference() {
        union() {
            translate([eccentricity,0,-4.7]) cylinder(r=cam_r,h=9.4);
            rotate([0,0,-80]) hull() {
                translate([0,0,-4.7]) cylinder(r=4,h=9.4);
                translate([27,0,-4.7]) cylinder(r=2.5,h=9.4);
            }
        }
        translate([0,0,-4.8]) cylinder(r=bore_r,h=9.6);
    }
}

module pin() {
    difference() {
        union() {
            cylinder(r=4.4,h=1.6);
            translate([0,0,1.58]) cylinder(r=pin_r,h=20.53);
            translate([0,0,21.75]) cylinder(r1=pin_r,r2=2.91,h=.68);
            translate([0,0,22.42]) cylinder(r1=2.91,r2=2.2,h=1.65);
        }
        block(-.52,.52,-3.2,3.2,17.3,24.2);
    }
}

if (part=="frame") translate([10,12,10]) frame();
if (part=="jaw") translate([-23.5,7.5,-jaw_open]) rotate([90,0,0]) jaw();
if (part=="lever") translate([0,0,4.7]) lever();
if (part=="pin") pin();
if (part=="assembly") {
    frame();
    translate([0,closed ? -stroke : 0,0]) jaw();
    translate([axis_x,axis_y,0])
        rotate([0,0,closed ? closed_angle : open_angle]) lever();
    translate([axis_x,axis_y,-11.6]) pin();
}
