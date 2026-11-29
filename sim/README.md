# SPICE checks for the thin build (pcb-thin/)

Run with ngspice 42 (`apt install ngspice`):

    ngspice -b sim/thin_power_path.cir
    ngspice -b sim/thin_charge_link.cir

* `thin_power_path.cir`: the nRFMicro-style power path (B5819W from VBUS to RAW, AO3401A from the switched cell
  to RAW, gate on VBUS with a pull-down). USB is plugged in at 5 ms and pulled at 200 ms with the cell at
  4.2 / 3.7 / 3.3 / 3.0 V and a 6 mA load with 20 mA radio bursts. It prints RAW (the nRF52840's VDDH) while on
  USB, its lowest point after the unplug and when it is back within 0.25 V of the cell, for both gate
  pull-down values (100k as first drawn, 10k now).
* `thin_charge_link.cir`: USB on one split half only, both TP4054s charging at 100 mA (one over the
  pogo link through the two PTC fuses and the contacts). It prints each charger's input voltage for
  VBUS 4.5 to 5.25 V and PTC resistance 0.6 to 2.6 ohm (the MF-NSMF020-2 range).

Results and what they mean are in [docs/thin-verification.md](../docs/thin-verification.md). The models are
generic (a 1N5819-class Schottky, a level-1 P-MOSFET with AO3401A's threshold), so read the numbers
to about 50 mV.
