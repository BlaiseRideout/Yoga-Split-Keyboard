// PCB blank for the renders: ergogen PCB outline extruded to the board thickness, with the M2 holes
side = "left";
build = "3row";   // "3row" | "thin"
holes_left = build == "thin" ? [[-8,66],[-8,-28],[40,-24],[47.5,69],[98.8,63],[122.5,-30]]
                             : [[-8,66],[4,-28],[40,-24],[47.5,69],[101.3,68],[122.5,-30]];
holes = side == "left" ? holes_left : [for (h = holes_left) [262 - h[0], h[1]]];
t = build == "thin" ? 0.8 : 1.2;
difference() {
    linear_extrude(t) import(str("../../case/outlines-", build, "/pcb_", side, ".dxf"));
    for (h = holes) translate([h[0], h[1], -1]) cylinder(d = 2.2, h = 5, $fn = 32);
}
