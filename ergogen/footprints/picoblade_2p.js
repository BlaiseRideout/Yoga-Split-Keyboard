// Molex PicoBlade 53048-0210: 2-pin 1.25 mm right-angle (side-entry) through-hole header for the LiPo.
// 3.5 mm tall, so it fits under the top frame (4.4 mm above the PCB). Mates the "JST 1.25" / Molex 51021-0200
// plug that many small cells come with; check the cell's polarity against the + mark before plugging in.
// Pads and outline from KiCad's Molex_PicoBlade_53048-0210_1x02_P1.25mm_Horizontal; the plug enters from +y.
module.exports = {
  params: { designator: 'BT', side: 'F', pos: undefined, neg: undefined },
  body: p => `
  (module Molex_PicoBlade_53048-0210 (layer ${p.side}.Cu) (tedit 6500000)
    ${p.at}
    (fp_text reference "${p.ref}" (at 0.62 -2.6 ${p.r}) (layer ${p.side}.SilkS) ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text value "53048-0210 LiPo" (at 0.62 5.6 ${p.r}) (layer ${p.side}.Fab) (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text user + (at -1.1 -1.9 ${p.r}) (layer ${p.side}.SilkS) (effects (font (size 1 1) (thickness 0.15))))
    (fp_text user - (at 2.35 -1.9 ${p.r}) (layer ${p.side}.SilkS) (effects (font (size 1 1) (thickness 0.15))))
    (fp_line (start -1.5 -1.05) (end 2.75 -1.05) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start 2.75 -1.05) (end 2.75 4.45) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start 2.75 4.45) (end -1.5 4.45) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start -1.5 4.45) (end -1.5 -1.05) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start -1.61 0.9) (end -1.61 4.56) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start -1.61 4.56) (end 2.86 4.56) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start 2.86 4.56) (end 2.86 0.9) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start -2 -1.55) (end 3.25 -1.55) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start 3.25 -1.55) (end 3.25 4.95) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start 3.25 4.95) (end -2 4.95) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start -2 4.95) (end -2 -1.55) (layer ${p.side}.CrtYd) (width 0.05))
    (pad 1 thru_hole rect (at 0 0 ${p.r}) (size 0.8 1.3) (drill 0.5) (layers *.Cu *.Mask) ${p.pos})
    (pad 2 thru_hole oval (at 1.25 0 ${p.r}) (size 0.8 1.3) (drill 0.5) (layers *.Cu *.Mask) ${p.neg})
  )`
}
