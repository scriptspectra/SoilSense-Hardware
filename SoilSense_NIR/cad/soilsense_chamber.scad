// SoilSense NIR — Parametric 3D-Printable Optical Chamber & Sample Holders
// Print in MATTE-BLACK PLA or PETG (0.2 mm layers, >= 3 perimeters for light tightness)
// Set `part_to_render` to: "chamber", "soil_cup", "leaf_clip", "ptfe_cap", "cuvette_adapter", or "all"

part_to_render = "all"; // Change before exporting STL

$fn = 64;
working_dist = 25.0;
aperture_r   = 6.0;    // 12 mm diameter sample window
baffle_r     = 7.0;    // 14 mm ID detector well
led_bore_d   = 5.2;    // 5 mm LED slip fit
wall_t       = 3.0;
body_w       = 52.0;   // Fits 46x65mm Optical Head PCB

module chamber_body() {
    difference() {
        union() {
            // Main outer housing
            translate([-body_w/2, -body_w/2, 0])
                cube([body_w, body_w, working_dist + 6]);
            // Light-seal sample skirt at bottom
            cylinder(h = 4, r = 18);
        }
        // Hollow inner cone (expands upward from 12mm aperture to LED ring)
        translate([0, 0, -0.1])
            cylinder(h = working_dist + 0.2, r1 = aperture_r, r2 = 21.0);
        // Top pocket for Optical Head PCB (46x46mm active area)
        translate([-23.5, -23.5, working_dist])
            cube([47.0, 47.0, 7.0]);
        // 5x 45-degree LED mounting bores around ring (72 deg apart)
        for (i = [0 : 4]) {
            rotate([0, 0, i * 72])
            translate([16.5, 0, working_dist - 5.5])
            rotate([0, -45, 0])
                cylinder(h = 22, r = led_bore_d/2, center = true);
        }
        // 4x M3 corner mounting holes
        for (sx = [-21, 21], sy = [-21, 21]) {
            translate([sx, sy, working_dist - 6])
                cylinder(h = 14, r = 1.45); // M3 tap / heat-set
        }
    }
    // Central Matte-Black Detector Baffle Tube (stops direct LED->BPW34/AS7341 leak)
    difference() {
        translate([0, 0, 8.0])
            cylinder(h = working_dist - 8.0, r = baffle_r + 1.8);
        translate([0, 0, 7.9])
            cylinder(h = working_dist - 7.8, r = baffle_r);
    }
}

module soil_cup() {
    difference() {
        cylinder(h = 13, r = 14);
        translate([0, 0, 3])
            cylinder(h = 10.2, r = 10.0); // 20mm ID x 10mm deep sample cup
    }
}

module ptfe_ref_cap() {
    difference() {
        cylinder(h = 8, r = 19.5);
        translate([0, 0, 3])
            cylinder(h = 5.2, r = 18.2); // Mates over chamber bottom skirt; insert 2-3mm PTFE disc
    }
}

module leaf_clip_base() {
    difference() {
        translate([-18, -14, 0]) cube([36, 28, 6]);
        translate([0, 0, 4.0]) cylinder(h = 2.2, r = 10.0); // Glue matte-black foam pad here
    }
}

module cuvette_adapter() {
    // 10x10 mm standard cuvette sleeve aligning with 890nm LED & BPW34
    difference() {
        translate([-16, -16, 0]) cube([32, 32, 42]);
        translate([-5.3, -5.3, 4]) cube([10.6, 10.6, 40]); // 10mm cuvette slot
        translate([0, 0, 18]) rotate([0, 90, 0]) cylinder(h = 34, r = 2.6, center = true); // Optical path
    }
}

if (part_to_render == "chamber") chamber_body();
else if (part_to_render == "soil_cup") soil_cup();
else if (part_to_render == "ptfe_cap") ptfe_ref_cap();
else if (part_to_render == "leaf_clip") leaf_clip_base();
else if (part_to_render == "cuvette_adapter") cuvette_adapter();
else {
    chamber_body();
    translate([65, 0, 0]) soil_cup();
    translate([105, 0, 0]) ptfe_ref_cap();
    translate([65, 45, 0]) leaf_clip_base();
    translate([105, 45, 0]) cuvette_adapter();
}
