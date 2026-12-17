// BRIO crossing arm, millimetres
part = "assembly"; // [assembly,arm,pin]
length = 68;
height = 8;
thickness = 4;
shaft = 4;
tip = 3;
clearance = 0.2; // diametral, arm only
near_wall = 2;
far_depth = 2;
play = 0.2;
head_d = 6;
head_h = 1.2;
$fn = 64;
shoulder = head_h + near_wall + thickness + play;
assert(height > shaft + clearance && length >= height);
module arm(){
    linear_extrude(thickness)
    difference(){
        hull() for(x=[height/2,length-height/2])
            translate([x,height/2]) circle(d=height);
        translate([height/2,height/2]) circle(d=shaft+clearance);
    }
}
module pin(){
    rotate_extrude() polygon([
        [0,0],[head_d/2,0],[head_d/2,head_h],
        [shaft/2,head_h],[shaft/2,shoulder],
        [tip/2,shoulder],[tip/2,shoulder+far_depth-0.25],
        [tip/2-0.25,shoulder+far_depth],[0,shoulder+far_depth]]);
}
if(part=="arm") arm();
else if(part=="pin") pin();
else {
    color("Firebrick") arm();
    color("Silver") translate([height/2,height/2,-head_h-near_wall-play/2]) pin();
}
