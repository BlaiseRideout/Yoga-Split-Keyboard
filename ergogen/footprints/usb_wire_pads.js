// Four through-hole solder pads, 2.54 mm apart, for one end of a USB-C pigtail (wire-lead socket or plug):
// VBUS (square), D-, D+, GND, labelled on both sides. Holes 1.0 mm for 24-28 AWG wire.
module.exports = {
  params: { designator: 'J', label: 'USB', vbus: {type: 'net', value: 'VBUS'}, dm: {type: 'net', value: 'USB_DM'},
            dp: {type: 'net', value: 'USB_DP'}, gnd: {type: 'net', value: 'GND'} },
  body: p => {
    const pads = [['5V', p.vbus], ['D-', p.dm], ['D+', p.dp], ['G', p.gnd]]
    return `
  (module USB_Wire_Pads_1x04 (layer F.Cu) (tedit 6500000)
    ${p.at}
    (attr through_hole)
    (fp_text reference "${p.ref}" (at 0 -2.4 ${p.r}) (layer F.SilkS) hide (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text value "${p.label} pigtail pads" (at 0 2.4 ${p.r}) (layer F.Fab) (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text user "${p.label}" (at 0 -2.0 ${p.r}) (layer F.SilkS) (effects (font (size 0.7 0.7) (thickness 0.12))))
    (fp_line (start -5.08 -1.27) (end 5.08 -1.27) (layer F.CrtYd) (width 0.05))
    (fp_line (start 5.08 -1.27) (end 5.08 1.27) (layer F.CrtYd) (width 0.05))
    (fp_line (start 5.08 1.27) (end -5.08 1.27) (layer F.CrtYd) (width 0.05))
    (fp_line (start -5.08 1.27) (end -5.08 -1.27) (layer F.CrtYd) (width 0.05))
${pads.map(([t, n], i) => `    (fp_text user ${t} (at ${(i - 1.5) * 2.54} 2.0 ${p.r}) (layer F.SilkS) (effects (font (size 0.6 0.6) (thickness 0.1))))
    (fp_text user ${t} (at ${(i - 1.5) * 2.54} 2.0 ${p.r}) (layer B.SilkS) (effects (font (size 0.6 0.6) (thickness 0.1)) (justify mirror)))
    (pad ${i + 1} thru_hole ${i ? 'circle' : 'rect'} (at ${(i - 1.5) * 2.54} 0 ${p.r}) (size 1.7 1.7) (drill 1.0) (layers *.Cu *.Mask) ${n})`).join('\n')}
  )`
  }
}
