// Thin case for the PG1316S build (ergogen-thin/, pcb-thin/). OpenSCAD, mm, y up, same coordinates
// as the ergogen config. Outlines come from case/outlines-thin/ (ergogen-thin's DXFs).
//
//   openscad -D 'variant="left"' -D 'part="tray"'  -o stl-thin/tray_left.stl  case_thin.scad
//   openscad -D 'variant="left"' -D 'part="frame"' -o stl-thin/frame_left.stl case_thin.scad
// variant: "left" | "right" | "mono"     part: "tray" | "frame" | "assembly"
//
// Stack-up (z = 0 on the laptop's lower screen). Everything stays inside the stock keyboard's 7.8 mm,
// and the top is one flat plate with the keycaps 1.7 mm proud of it (thumb keys pressed with the side
// of the thumb). There's no nice!nano: the nRF52840 is a 2.05 mm module on the PCB, under a pocket in
// the plate's underside.
//   0.0 - 1.0  floor; 0.6 mm under the cell
//   0.6 - 4.6  403040 cell (4 x 30 x 40 mm) through a notch in the PCB's front corner
//   2.0 - 5.2  mid-mount USB-C, in a notch in the PCB's outer side edge
//   2.8 - 3.6  PCB (0.8 mm), on standoffs; screws from the top
//   3.6 - 5.65 MDBT50Q-1MV2 module; the plate above it is pocketed to a 0.3 mm skin
//   3.6 - 7.8  PG1316S switch + cap (4.2 mm): the key tops
//   5.3 - 6.1  flat top plate. Other top-side parts must stay under 1.5 mm (diodes, LEDs, side switch)

variant = "left";
part = "assembly";
odir = "outlines-thin/";

floor_t   = 1.0;
pcb_t     = 0.8;
key_top   = 7.8;                    // = the stock keyboard's overall thickness
cap_proud = 1.7;
pcb_top   = key_top - 4.2;          // 3.6
pcb_z     = pcb_top - pcb_t;        // 2.8
plate_t   = 0.8;
top_z     = key_top - cap_proud;    // 6.1: flat top
wall_top  = top_z - plate_t;        // 5.3: tray walls, plate underside
module_h  = 2.05;                   // Raytac MDBT50Q-1MV2
skin      = 0.3;                    // plate left over the module and the pogo connector
wall      = 2.0;
pcb_gap   = 0.5;
cx        = 131;
cy        = 18.6;

// hardware
insert_d   = 3.2;  boss_d = 5.6;                          // M2 heat-set inserts in floor standoffs
dock_mag_d = 6.2;  dock_mag_h = 1.6;  dock_skin = 0.4;    // 6 x 1.5 mm N52 discs, as the standard case
join_mag_d = 4.2;  join_mag_h = 2.1;  join_mag_z = 3.0;   // 4 x 2 mm N52 discs, 4 per face
dowel_d    = 2.1;  dowel_h    = 5.2;  dowel_z    = 2.4;   // 2 x 10 mm steel pins, inside the 5.5 mm join wall
cell_floor = 0.6;                                         // 403040 cell: 0.6 - 4.6

function mx(x) = 2 * cx - x;
holes_left  = [[-8,66],[-8,-28],[40,-24],[47.5,69],[98.8,63],[122.5,-30]];   // see ergogen-thin
holes_right = [for (h = holes_left) [mx(h[0]), h[1]]];
dock_left   = [[-9,71],[20,71],[40,71],[75,71],[110,71],
               [-10.5,40],[-10.5,15],    // clear of the USB-C notch in the outer edge
               [-10.5,-20],[46,-32.5],[110,-32.5],   // the front-left corner holds the cell
               [119,2],[96,38]];                     // the controller pocket moved one site
dock_right  = [for (p = dock_left) [mx(p[0]), p[1]]];
join_mag_y  = [-12, 8, 42, 56];
dowel_y     = [-24, 66];
link_y      = 28;

side_x   = function(x) variant == "right" ? mx(x) : variant == "mono" ? x + 18 : x;
// USB-C on the outer side edge (tools/make_thin.py USB_X/USB_Y/USB_R): origin = the inner end of its PCB notch
usb_o    = variant == "right" ? [262 + 14.15 - 5.5, 1.8] : [-14.15 + 5.5, 1.8];
usb_rot  = variant == "right" ? -90 : 90;
module at_usb() translate(usb_o) rotate(usb_rot) children();
module_xy = [side_x(106.3), 64.85];  // MDBT50Q-1MV2 centre
switch_y = -15;   // power switch on the outer side edge, below the USB-C (tools/make_thin.py SW_Y)
led_xy   = [for (y = [3, 6.5, 10]) [side_x(119.5), y]];

holes = variant == "left" ? holes_left : variant == "right" ? holes_right : concat(holes_left, holes_right);
dock  = variant == "left" ? dock_left  : variant == "right" ? dock_right  : concat(dock_left, dock_right);
env_file = str(odir, variant == "left" ? "envelope_left.dxf" : variant == "right" ? "envelope_right.dxf" : "envelope.dxf");
pcb_file = str(odir, variant == "left" ? "pcb_left.dxf" : variant == "right" ? "pcb_right.dxf" : "pcb_mono.dxf");

module envelope() import(env_file);
module pcb2d()    import(pcb_file);
module caps2d()   offset(delta = 0.5) import(str(odir, "caps.dxf"));
// battery notch in the PCB (see ergogen-thin pcb_mono): the cell drops through it onto the floor
module cell2d() {
    if (variant != "right") translate([-4.5, -35.5]) square([41, 32.5]);
    if (variant != "left")  translate([mx(36.5), -35.5]) square([41, 32.5]);
}
// the PCB's USB-C notch (ergogen-thin): the receptacle fills it, so the walls stay out of it
module usb2d() at_usb() translate([-4.57, 0]) square([9.14, 6]);
module cavity2d() offset(delta = pcb_gap) union() { pcb2d(); cell2d(); usb2d(); }
// the controller module (10.5 x 15.5 mm, antenna at the back edge)
module module2d() translate(module_xy) square([11.1, 16.1], center = true);

/* rounded outer edges, as on the standard case */
edge_r_bottom = 1.0; edge_r_top = 1.2; edge_steps = 6;
module env_inset(d) {
    if (variant == "mono") offset(r = -d) import(str(odir, "envelope.dxf"));
    else intersection() {
        offset(r = -d) import(str(odir, "envelope.dxf"));
        translate([variant == "left" ? cx - 500 : cx, -500]) square([500, 1000]);
    }
}
function fillet_inset(r, h) = r - sqrt(max(0, r*r - (r - h)*(r - h)));
module round_mask() {
    n = edge_steps; rb = edge_r_bottom; rt = edge_r_top;
    for (i = [0 : n - 1]) translate([0, 0, i * rb / n])
        linear_extrude(rb / n + 0.001) env_inset(fillet_inset(rb, (i + 0.5) * rb / n));
    translate([0, 0, rb]) linear_extrude(top_z - rb - rt + 0.001) env_inset(0);
    for (i = [0 : n - 1]) translate([0, 0, top_z - rt + i * rt / n])
        linear_extrude(rt / n + 0.001) env_inset(fillet_inset(rt, rt - (i + 0.5) * rt / n));
}

module tray() difference() {
    union() {
        linear_extrude(floor_t) envelope();
        linear_extrude(wall_top) difference() { envelope(); cavity2d(); }
        for (p = dock) translate([p[0], p[1], 0]) cylinder(d = dock_mag_d + 2.4, h = dock_skin + dock_mag_h, $fn = 32);
        for (h = holes) translate([h[0], h[1], 0]) cylinder(d = boss_d, h = pcb_z, $fn = 32);
    }
    for (h = holes) translate([h[0], h[1], floor_t - 0.4]) cylinder(d = insert_d, h = 10, $fn = 24);
    for (p = dock) translate([p[0], p[1], dock_skin]) cylinder(d = dock_mag_d, h = dock_mag_h + 0.01, $fn = 32);
    // pocket for the cell through the PCB notch
    translate([0, 0, cell_floor]) linear_extrude(floor_t) offset(delta = 0.3) cell2d();
    usb_cut();
    usb_notch();
    // side slide switch lever (top side of the PCB)
    translate([variant == "right" ? 262 + 14.15 + 7.4 : -14.15 - 7.4, switch_y, pcb_top + 0.75]) cube([20, 6, 2.0], center = true);
    if (variant != "mono") join_features();
}

// USB-C: the mid-mount receptacle straddles the PCB (pcb_top +/- 1.58 mm), its face at the PCB's outer edge,
// so it can be reached while the keyboard is docked. A plug's overmold is taller than the case, so the case
// gets a full-height 12.5 mm notch in its outer wall, down to the receptacle's face, plus a little room
// around the receptacle itself.
module usb_cut() at_usb() translate([0, 5.5, pcb_top]) cube([9.6, 4, 3.4], center = true);
module usb_notch() at_usb() translate([-6.25, 5.5 + 0.2, -1]) cube([12.5, 10, 20]);

module join_features() {
    s = variant == "left" ? -1 : 1;
    for (y = join_mag_y) translate([cx, y, join_mag_z]) rotate([0, s * 90, 0])
        translate([0, 0, -0.01]) cylinder(d = join_mag_d, h = join_mag_h, $fn = 32);
    for (y = dowel_y) translate([cx, y, dowel_z]) rotate([0, s * 90, 0]) {
        translate([0, 0, -0.01]) cylinder(d = dowel_d, h = dowel_h, $fn = 24);
        translate([0, 0, -0.01]) cylinder(d1 = dowel_d + 0.8, d2 = dowel_d, h = 0.4, $fn = 24);
    }
    // pogo connector slot, open at the top; the plate above is pocketed to 0.3 mm (see frame)
    translate([s < 0 ? cx - 6.1 : cx - 0.01, link_y - 3.3, pcb_top - 0.2]) cube([6.11, 6.6, top_z]);
}

module frame() difference() {
    union() {
        translate([0, 0, wall_top]) linear_extrude(plate_t) difference() { envelope(); caps2d(); }
        // locating rim inside the walls
        translate([0, 0, wall_top - 0.8]) linear_extrude(0.8) difference() {
            offset(delta = -0.15) cavity2d(); offset(delta = -1.15) cavity2d(); caps2d();
            offset(delta = 0.5) module2d(); offset(delta = 0.5) cell2d(); offset(delta = 1) usb2d();
            if (variant != "mono") translate([variant == "left" ? cx - 9 : cx, link_y - 4.5]) square([9, 9]);
        }
    }
    // pocket over the module, leaving a 0.3 mm skin
    translate([0, 0, wall_top - 1]) linear_extrude(1 + top_z - wall_top - skin) module2d();
    usb_cut();
    usb_notch();
    for (p = led_xy) translate([p[0], p[1], wall_top - 1]) cylinder(d = 2.2, h = 5, $fn = 24);   // LED light holes
    // room for the pogo connector's body under the plate (2.2 mm above the PCB)
    if (variant != "mono") translate([variant == "left" ? cx - 7 : cx - 0.01, link_y - 3.5, wall_top - 1])
        cube([7.01, 7, 1 + top_z - wall_top - skin]);
}

module tray_r()  intersection() { tray();  round_mask(); }
module frame_r() intersection() { frame(); round_mask(); }
if (part == "tray") tray_r();
else if (part == "frame") frame_r();
else {
    color("#555") tray_r();
    color("#bbb", 0.7) frame_r();
    color("green", 0.5) translate([0, 0, pcb_z]) linear_extrude(pcb_t) pcb2d();
}
