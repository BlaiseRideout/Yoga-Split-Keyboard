// Yoga Book 9i Gen 9 low-profile keyboard case (OpenSCAD).
// Coordinates match the ergogen config (mm, y up). Outlines are imported from ergogen DXFs.
//
// Render one part at a time, e.g.:
//   openscad -D 'variant="left"'  -D 'part="tray"'  -o tray_left.stl  case.scad
//   openscad -D 'variant="right"' -D 'part="frame"' -o frame_right.stl case.scad
//   openscad -D 'variant="mono"'  -D 'part="tray"'  -o tray_mono.stl  case.scad
// variant: "left" | "right" | "mono"     part: "tray" | "frame" | "assembly"
// spacing: "choc" (18 x 17 mm, ergogen/) | "mx" (19.05 mm, ergogen-mx/)
// rows:    4 (default) | 3 (ergogen-3row/, case/stl-3row/; centre parts and holes as the Choc 4-row)
// display: "view" (nice!view window) | "leds" (status-LED holes, *_leds.stl)

variant = "left";
part = "assembly";
spacing = "choc";
display = "view";   // "view": nice!view window | "leds": three light holes for the 3 mm status LEDs
is_mx = spacing == "mx";
rows = 4;            // 4: number row (default) | 3: 3 x 6 + 3, key blocks angled inward (Choc only)
odir = is_mx ? "outlines-mx/" : rows == 3 ? "outlines-3row/" : "outlines/";

/* ---------- stack-up (z = 0 is the bottom face that sits on the laptop's lower screen) ---------- */
floor_t      = 1.0;   // case floor
gap_under    = 2.2;   // room under the PCB for the DO-35 diode bodies (1.9 mm), laid flat on the bottom
pcb_t        = 1.2;   // order the PCB at 1.2 mm to save height
pcb_z        = floor_t + gap_under;          // PCB bottom
pcb_top      = pcb_z + pcb_t;                // 4.4
deck_h       = 5.6;   // frame top sits this far above PCB top (clears nano + battery + nice!view headers)
frame_t      = 1.2;   // top frame thickness
wall_top     = pcb_top + deck_h - frame_t;   // tray wall height where the frame drops in
frame_top    = pcb_top + deck_h;             // overall case height (keycaps rise ~3 mm above this)
wall         = 2.0;   // outer wall thickness
pcb_gap      = 0.5;   // PCB to wall clearance (PCB outline already inset 2.5 from envelope)
cx           = is_mx ? 131.15 : 131;   // split line / board centre x
cy           = is_mx ? 22.2 : 18.6;

/* ---------- hardware ---------- */
insert_d     = 3.2;   // M2 heat-set insert hole (M2 x 3 mm insert, OD 3.2-3.5)
boss_d       = 5.6;
dock_mag_d   = 6.2;   // docking magnets: 6 x 1.5 mm N52 discs, pressed/glued from below
dock_mag_h   = 1.6;
dock_skin    = 0.4;   // plastic left under each docking magnet
join_mag_d   = 6.2;   // joining magnets: 6 x 3 mm N52 discs, axis across the split face
join_mag_h   = 3.1;
dowel_d      = 3.1;   // steel dowel pins, glued into the left half, slip fit in the right:
                      // 3 x 12 mm on Choc, 3 x 10 mm on MX (the nice!nano sits 1.6 mm from the join wall there)
dowel_h      = is_mx ? 5.6 : 6.2;   // pocket depth per half
dowel_z      = pcb_top + 1.9;   // pin axis above the PCB, so the pockets can run past the wall
dowel_boss   = 1.0;   // plastic around the pocket where it runs into the cavity

/* ---------- per-variant data (kept in sync with ergogen/config.yaml and ergogen-mx/config.yaml) ---------- */
function mx(x) = 2*cx - x;  // mirror across split line

holes_left  = is_mx ? [[-11.5,72],[0,-25],[40,-22],[47.6,73.6],[123.4,73.9],[123.4,-27]]
                    : [[-8,66],[4,-28],[40,-24],[47.5,69],[101.3,68],[122.5,-30]];
holes_right = [for (h = holes_left) [mx(h[0]), h[1]]];

// Candidate docking-magnet sites. Exact positions of the stock keyboard's magnets are NOT published:
// map them with magnetic viewing film and fill only the matching pockets (see docs/docking.md).
dock_left   = is_mx
            ? [[-9,74],[10,74],[25,74],[95,74],[112,74],      // back edge, clear of the hotswap sockets
               [-12,40],[-12,10],
               [10,-29.5],[20,-29.5],[46,-29.5],[110,-31],
               [119,2],[121,38]]
            : [[-9,71],[20,71],[40,71],[75,71],[110,71],
               [-10.5,40],[-10.5,10],
               [10,-32.5],[20,-32.5],[46,-32.5],[110,-32.5],
               [119,2],[121,38]];   // last two: centre area, under the battery / controller
dock_right  = [for (p = dock_left) [mx(p[0]), p[1]]];

nano_x      = is_mx ? (variant == "left" ? 115 : variant == "right" ? 147.3 : 131.15)
                    : (variant == "left" ? 113 : variant == "right" ? 149 : 131);
// power switch on the outer side wall, below the USB-C socket (see ergogen power); its lever's y
switch_y    = is_mx ? (variant == "right" ? -24.4 : -26.4) : -28;
reset_xy    = is_mx ? (variant == "left" ? [106,19] : variant == "right" ? [156.3,19] : [118,30])
                    : (variant == "left" ? [101.5,28] : variant == "right" ? [160.5,28] : [118,28]);
view_y      = is_mx ? 42.6 : 40.6;   // nice!view centre (display window)
nano_y      = is_mx ? 45 : 43;       // nice!nano centre; its USB-C port faces the back wall
// optional status LEDs (3 mm, R/G/B) in place of the nice!view, see ergogen led_r/led_g/led_b
led_x       = is_mx ? (variant == "left" ? [110, 113.8, 117.6] : variant == "right" ? [152.3, 148.5, 144.7]
                                                                 : [127.35, 131.15, 134.95])
                    : (variant == "left" ? [108.2, 112, 115.8] : variant == "right" ? [153.8, 150, 146.2]
                                                                 : [127.2, 131, 134.8]);
led_y       = is_mx ? 21.8 : 19.8;
// display opening in the frame: nice!view window, or three light holes the LED domes sit in
module display2d() {
    if (display == "leds") for (x = led_x) translate([x, led_y]) circle(d = 3.3, $fn = 32);
    else translate([nano_x - 7.3, view_y - 18.3]) square([14.6, 36.6]);
}

// USB-C on the outer side wall (reachable while docked): a 4-pin USB-C socket breakout lies on the PCB
// top with its receptacle through a slot in the wall; wires run from it to the usb_edge pads, and a short
// plug pigtail joins the usb_nano pads to the nice!nano (see ergogen usb_edge / usb_nano).
usb_y       = is_mx ? -14.5 : -16;              // socket centre along the wall, see ergogen usb_edge
pcb_edge_l  = is_mx ? -14.0 : -14.15;           // PCB outer (left) edge
usb_side_z  = pcb_top + 2.6;                    // receptacle centre: 1 mm breakout board + 3.2 mm shell
usb_recess  = 1.2;                              // plug-overmold recess in the 2 mm wall (0.8 mm left)

// pins at the two ends of the join (most leverage against twisting), magnets between them
join_mag_y  = is_mx ? [-5, 20, 50] : [-8, 18, 48];
dowel_y     = is_mx ? [-20, 70] : [-24, 66];
link_y      = is_mx ? 27 : 26.5;   // charge-link pogo connector (centre), see ergogen chg_link

env_file    = str(odir, variant == "left" ? "envelope_left.dxf"
            : variant == "right" ? "envelope_right.dxf" : "envelope.dxf");
pcb_file    = str(odir, variant == "left" ? "pcb_left.dxf"
            : variant == "right" ? "pcb_right.dxf" : "pcb_mono.dxf");
holes       = variant == "left" ? holes_left : variant == "right" ? holes_right
            : concat(holes_left, holes_right);
dock        = variant == "left" ? dock_left : variant == "right" ? dock_right
            : concat(dock_left, dock_right);

module envelope() import(env_file);

/* ---------- rounded edges ----------
   The plan-view corners are already R6 (ergogen envelope). These round the top and bottom outer
   edges too: the whole case is intersected with a stepped "pillow" whose outline shrinks toward the
   bottom face and the frame top. The split faces stay flat so the halves still mate flush. */
edge_r_bottom = 1.0;   // bottom outer edge (sits on the screen)
edge_r_top    = 2.0;   // top outer edge of the frame
edge_steps    = 6;     // slices per fillet (0.2-0.35 mm steps, below typical layer height x2)
module env_inset(d) {
    if (variant == "mono") offset(r = -d) import(str(odir, "envelope.dxf"));
    else intersection() {
        offset(r = -d) import(str(odir, "envelope.dxf"));
        translate([variant == "left" ? cx - 500 : cx, -500]) square([500, 1000]);
    }
}
function fillet_inset(r, h) = r - sqrt(max(0, r*r - (r - h)*(r - h)));   // h = distance from the face
module round_mask() {
    n = edge_steps; rb = edge_r_bottom; rt = edge_r_top;
    for (i = [0 : n - 1]) translate([0, 0, i * rb / n])
        linear_extrude(rb / n + 0.001) env_inset(fillet_inset(rb, (i + 0.5) * rb / n));
    translate([0, 0, rb]) linear_extrude(frame_top - rb - rt + 0.001) env_inset(0);
    for (i = [0 : n - 1]) translate([0, 0, frame_top - rt + i * rt / n])
        linear_extrude(rt / n + 0.001) env_inset(fillet_inset(rt, rt - (i + 0.5) * rt / n));
}
module pcb2d()    import(pcb_file);
module caps2d()   offset(delta = 0.5) import(str(odir, "caps.dxf"));

// cavity = PCB outline grown by the PCB clearance; walls are what's left of the envelope
module cavity2d() offset(delta = pcb_gap) pcb2d();

module tray() {
    difference() {
        union() {
            // floor
            linear_extrude(floor_t) envelope();
            // walls up to the frame ledge
            linear_extrude(wall_top) difference() { envelope(); cavity2d(); }
            // bosses around docking magnet pockets (top stays below the hotswap-socket gap)
            for (p = dock) translate([p[0], p[1], 0]) cylinder(d = dock_mag_d + 2.4, h = dock_skin + dock_mag_h, $fn = 32);
            // PCB standoffs with heat-set inserts
            for (h = holes) translate([h[0], h[1], 0]) cylinder(d = boss_d, h = pcb_z, $fn = 32);
            // dowel pockets run past the join wall: a small boss above the PCB edge closes them in
            if (variant != "mono") for (y = dowel_y) dowel_boss(y);
        }
        // insert holes
        for (h = holes) translate([h[0], h[1], floor_t - 0.4]) cylinder(d = insert_d, h = 10, $fn = 24);
        // docking magnet pockets: blind, opened from the inside so the bottom face stays smooth on the screen
        for (p = dock) translate([p[0], p[1], dock_skin]) cylinder(d = dock_mag_d, h = dock_mag_h + 0.01, $fn = 32);
        // USB-C socket in the outer side wall
        usb_side_cut();
        // power switch lever slot
        translate([variant == "right" ? mx(pcb_edge_l) + 7.4 : pcb_edge_l - 7.4, switch_y, pcb_top + 1.9])
            cube([20, 6, 3.6], center = true);   // C&K OS102011MA1Q / MSK-12C02 lever, through the outer side wall
        // split-face features
        if (variant != "mono") join_features();
    }
}

// receptacle slot through the outer wall, plus a recess so a cable's overmold can seat the plug fully
module usb_side_cut() {
    sides = variant == "right" ? [1] : [-1];   // the mono has one, on the left
    for (s = sides) {
        xo = s < 0 ? pcb_edge_l - pcb_gap - wall : mx(pcb_edge_l) + pcb_gap + wall;   // outer face
        translate([xo, usb_y, usb_side_z]) rotate([0, 0, s < 0 ? 0 : 180]) {
            // slot: 9.4 x 3.7 (USB-C shell 8.94 x 3.26), through the wall into the cavity
            translate([-1, -4.7, -1.85]) cube([wall + pcb_gap + 2, 9.4, 3.7]);
            // overmold recess, open at the top through the frame edge
            translate([-1, -6.25, -3.25]) cube([usb_recess + 1, 12.5, 20]);
        }
    }
}

module dowel_boss(y) {
    s = variant == "left" ? -1 : 1;
    r = dowel_d / 2 + dowel_boss;
    z0 = pcb_top + 0.2;                          // clears the PCB
    z1 = wall_top;                               // the frame's locating rim is cut back over the boss
    x0 = s < 0 ? cx - dowel_h - dowel_boss : cx; // from the face to just past the pocket end
    translate([x0, y - r, z0]) cube([dowel_h + dowel_boss, 2 * r, z1 - z0]);
}

// magnets + dowels on the split face (x = cx)
module join_features() {
    s = variant == "left" ? -1 : 1;  // direction into the half
    zc = wall_top / 2;
    for (y = join_mag_y)
        translate([cx, y, zc]) rotate([0, s * 90, 0]) translate([0,0,-0.01]) cylinder(d = join_mag_d, h = join_mag_h, $fn = 32);
    for (y = dowel_y) translate([cx, y, dowel_z]) rotate([0, s * 90, 0]) {
        translate([0,0,-0.01]) cylinder(d = dowel_d, h = dowel_h, $fn = 24);
        translate([0,0,-0.01]) cylinder(d1 = dowel_d + 1.0, d2 = dowel_d, h = 0.5, $fn = 24);   // lead-in chamfer
    }
    // slot for the 2-pin magnetic pogo connector that carries battery charge across the join.
    // Open at the top so the PCB drops in with the connector fitted; its face sits flush with x = cx.
    translate([s < 0 ? cx - 6.1 : cx - 0.01, link_y - 3.3, pcb_top - 0.2]) cube([6.11, 6.6, wall_top]);
}

module frame() {
    // sits on top of the tray walls, flush with the outside; a 1 mm rim drops inside the walls to locate it.
    // Covers controller, battery and the border; keycaps rise through the key opening.
    difference() {
    translate([0,0,wall_top]) linear_extrude(frame_t) difference() {
        envelope();
        caps2d();
        // nice!view: the whole 14 x 36 mm module sits in this opening, flush with the frame top
        display2d();
        // reset button access
        translate(reset_xy) circle(d = 3, $fn = 24);
    }
    usb_side_cut();
    }
    // locating rim
    translate([0,0,wall_top - rim_h]) linear_extrude(rim_h) difference() {
        offset(delta = -0.15) cavity2d();
        offset(delta = -1.15) cavity2d();
        caps2d();
        display2d();
        if (variant != "mono") for (y = dowel_y)
            translate([cx - 9, y - dowel_d / 2 - dowel_boss - 0.5]) square([18, dowel_d + 2 * dowel_boss + 1]);
        // cut back over the USB-C plug pigtail behind the nice!nano and over the side-wall socket
        translate([nano_x - 7, nano_y + 15]) square([14, 50]);
        for (x = variant == "right" ? [mx(pcb_edge_l)] : [pcb_edge_l])
            translate([x - 16, usb_y - 18]) square([32, 25]);   // and the power switch below it
    }
}
rim_h = 1.0;

module assembly() {
    color("#555") tray_r();
    color("#bbb", 0.6) frame_r();
    color("green", 0.5) translate([0,0,pcb_z]) linear_extrude(pcb_t) pcb2d();
}

module tray_r()  intersection() { tray();  round_mask(); }
module frame_r() intersection() { frame(); round_mask(); }

if (part == "tray") tray_r();
else if (part == "frame") translate([0,0,-wall_top]) frame_r();
else assembly();
