// Ladestation v13 für ESP-Teelichter (38 mm)
// Korrekturen in v13:
// 1. ESP32-C6-Zero liegt jetzt mit der flachen Unterseite nach unten (Bauteile & RGB-LED nach oben!):
//    - Auflage-Pad im Deckel erhöht auf Z = 3.80 mm (Platine Z = 3.80 .. 5.40 mm)
//    - USB-C-Ausschnitt in der Rückwand angehoben auf Z = 5.10 .. 8.90 mm (bündig mit USB-C Buchse!)
// 2. Lichtleiter exakt mittig über der WS2812 RGB-LED bei (X = 0.00 mm, Y = +42.20 mm),
//    Schaft Ø 3.20 mm (passt berührungsfrei zwischen RST und BOOT bis Z = 6.50 mm).
// 3. Integrierte Federzunge (0.55 mm U-Spalt) mit Stößel auf dem Deck über dem RST-Taster!

$fn = 96;

teelicht_d      = 39.2;
front_r         = 25.0;
rear_w          = 37.0;
rear_y          = 54.0;
rear_corner_r   = 7.0;
dock_h          = 16.5;
mulden_boden_z  = 10.5;

// Separates Pogo-Inlay + freistehender M2-Dom
inlay_top_d     = 38.80;
inlay_flansch_d = 39.80;
inlay_pocket_d  = 40.20;
pogo_ges_l      = 18.70;
pogo_ges_b      = 4.40;
pogo_koerper_l  = 12.75;
pogo_koerper_b  = 4.30;
pogo_auflage_z  = 8.90;
pin_abstand     = 15.40;
pin_d           = 1.35;
pin_laenge      = 2.40;
y_dom_inlay     = -8.50;
m2_dom_inlay_d  = 6.20;

// Bolatus M2x3x3.2 / M2x4x3.2 Einschmelzgewinde
m2_kernloch_d   = 2.90;
m2_tiefe        = 4.70;
x_dom_dock      = 12.50;
y_dom_dock      = 21.50;

// Transparenter Lichtleiter (mittig über RGB-LED bei X = 0.00, Y = +42.20)
x_led           =  0.00;
y_led           = 42.20;
lp_top_d        =  2.80;
lp_bot_d        =  3.20;

// Standard Gummifüße (Ø 8 mm)
gummi_tasche_d  = 8.40;
gummi_tiefe     = 0.60;

// Waveshare ESP32-C6-Zero (flache Unterseite auf Pad Z = 3.80 mm)
esp_b           = 18.6;
esp_l           = 24.2;
esp_y_start     = 27.2;
usbc_b          = 9.8;
usbc_z_bot      = 5.10;
usbc_h          = 3.80;

module stadium_2d(l, w) {
    hull() {
        translate([-(l - w)/2, 0]) circle(d = w);
        translate([ (l - w)/2, 0]) circle(d = w);
    }
}

module sleek_profile(offset = 0) {
    r1 = front_r + offset;
    w2 = rear_w/2 + offset;
    yr = rear_y + offset;
    rc = max(1.5, rear_corner_r + offset);
    hull() {
        circle(r = r1);
        translate([ w2 - rc, yr - rc]) circle(r = rc);
        translate([-w2 + rc, yr - rc]) circle(r = rc);
    }
}

module chamfered_body() {
    hull() {
        linear_extrude(height = 0.01) sleek_profile(-0.6);
        translate([0, 0, 0.6]) linear_extrude(height = 14.6) sleek_profile(0);
        translate([0, 0, dock_h - 0.01]) linear_extrude(height = 0.01) sleek_profile(-1.3);
    }
}

module ladestation_dock_assembly() {
    union() {
        difference() {
            chamfered_body();

            translate([0, 0, -0.01])
                linear_extrude(height = 2.26) sleek_profile(-2.0);

            translate([0, 0, 2.24])
                cylinder(h = 9.00 - 2.24, d = inlay_pocket_d);
            translate([0, 0, 8.99])
                cylinder(h = 1.52, d1 = inlay_pocket_d, d2 = teelicht_d);

            translate([0, 0, mulden_boden_z - 0.01])
                cylinder(h = dock_h - mulden_boden_z + 0.1, d = teelicht_d);

            hull() {
                translate([-9.5, -front_r - 1.5, 16.49]) cube([19.0, 2.0, 0.2]);
                translate([-9.5, -teelicht_d/2 - 0.2, 12.20]) cube([19.0, 1.0, 0.1]);
            }

            translate([-5.5, 18.0, 2.24])
                cube([11.0, esp_y_start - 17.9, 9.00 - 2.24]);
            translate([-esp_b/2, esp_y_start, 2.24])
                cube([esp_b, esp_l, 9.00 - 2.24]);

            // USB-C Port hinten (angehoben auf Z = 5.10 .. 8.90 mm für Platinen-Unterseite unten)
            translate([-usbc_b/2, rear_y - 3.5, usbc_z_bot])
                cube([usbc_b, 4.0, usbc_h]);

            for (sx = [-1, 1]) {
                translate([sx * x_dom_dock, y_dom_dock, 2.24])
                    cylinder(h = m2_tiefe + 0.01, d = m2_kernloch_d);
            }

            // Lichtleiter-Durchführung mittig über RGB-LED (X = 0.00, Y = +42.20)
            translate([x_led, y_led, 8.99]) cylinder(h = 14.90 - 8.99, d = lp_bot_d + 0.30);
            translate([x_led, y_led, 14.89]) cylinder(h = 0.42, d1 = lp_bot_d + 0.30, d2 = lp_top_d + 0.30);
            translate([x_led, y_led, 15.29]) cylinder(h = 1.25, d = lp_top_d + 0.30);

            // Freiraum unter der RST-Federzunge (Z = 9.00 .. 15.10 mm)
            translate([-5.80, 35.00, 8.99])
                cube([3.95, 9.60, 15.10 - 8.99]);

            // U-förmiger Spalt (0.55 mm) durch das Top-Deck für RST-Taster (Z = 15.09 .. 16.51 mm)
            translate([-5.55, 35.20, 15.09]) cube([0.55, 9.15, 1.45]);
            translate([-2.65, 35.20, 15.09]) cube([0.55, 9.15, 1.45]);
            translate([-5.55, 43.80, 15.09]) cube([3.45, 0.55, 1.45]);
        }

        // Integrierter Druckstößel unter der RST-Federzunge (reicht bis Z = 7.00 mm über den RST-Knopf)
        translate([-3.80, 42.20, 7.00])
            cylinder(h = 15.10 - 7.00 + 0.1, d = 2.20);
    }
}

module pogo_inlay_assembly() {
    difference() {
        union() {
            difference() {
                union() {
                    translate([0, 0, 9.00]) cylinder(h = 1.50, d = inlay_top_d);
                    translate([0, 0, 7.20]) cylinder(h = 1.80, d = inlay_flansch_d);
                }
                translate([0, 0, 7.19])
                    linear_extrude(height = pogo_auflage_z - 7.19)
                        stadium_2d(pogo_ges_l, pogo_ges_b);
                translate([0, 0, pogo_auflage_z - 0.01])
                    linear_extrude(height = 10.50 - pogo_auflage_z + 0.02)
                        stadium_2d(pogo_koerper_l, pogo_koerper_b);
            }
            for (sx = [-1, 1]) {
                translate([sx * pin_abstand / 2, 0, pogo_auflage_z - pin_laenge])
                    cylinder(h = pin_laenge + 0.1, d = pin_d);
            }
            translate([0, y_dom_inlay, 2.30])
                cylinder(h = 4.95, d = m2_dom_inlay_d);
        }
        translate([0, y_dom_inlay, 2.29])
            cylinder(h = m2_tiefe + 0.01, d = m2_kernloch_d);
    }
}

module lichtleiter_assembly() {
    union() {
        translate([0, 0, 6.50]) cylinder(h = 14.90 - 6.50, d = lp_bot_d);
        translate([0, 0, 14.90]) cylinder(h = 0.40, d1 = lp_bot_d, d2 = lp_top_d);
        translate([0, 0, 15.30]) cylinder(h = 1.20, d = lp_top_d);
    }
}

module boden_deckel() {
    difference() {
        union() {
            hull() {
                linear_extrude(height = 0.01) sleek_profile(-2.65);
                translate([0, 0, 0.4]) linear_extrude(height = 1.8) sleek_profile(-2.25);
            }
            // Niederhalter-Pad auf Z = 3.80 mm (hebt Platine so an, dass USB-C bei Z = 5.40..8.60 mm sitzt)
            translate([-7.5, 28.5, 2.2])
                cube([15.0, 20.5, 1.60]);
            for (sx = [-1, 1]) {
                translate([sx * 14.5, 0, 2.2])
                    cylinder(h = 4.95, d = 4.8);
            }
        }
        for (pos = [[-x_dom_dock, y_dom_dock], [x_dom_dock, y_dom_dock], [0, y_dom_inlay]]) {
            translate([pos[0], pos[1], -0.01]) cylinder(h = 1.11, d1 = 4.20, d2 = 2.25);
            translate([pos[0], pos[1],  1.09]) cylinder(h = 1.20, d = 2.25);
        }
        for (pos = [[-10.5, -12.5], [10.5, -12.5], [-9.5, 45.0], [9.5, 45.0]]) {
            translate([pos[0], pos[1], -0.01])
                cylinder(h = gummi_tiefe + 0.01, d = gummi_tasche_d);
        }
    }
}

translate([0, 27, dock_h]) rotate([180, 0, 0]) ladestation_dock_assembly();
translate([54, 0, 10.50]) rotate([180, 0, 0]) pogo_inlay_assembly();
translate([106, -15, 0]) boden_deckel();
translate([54, 30, 16.50]) rotate([180, 0, 0]) lichtleiter_assembly();
