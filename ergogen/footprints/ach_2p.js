// JST ACH BM02B-ACHSS-GAN-ETF (LCSC C5118738): 2-pin 1.2 mm SMD header for the slim build's LiPo.
// The plug (ACHR-02V) drops in from above and its wires leave sideways, out of the end opposite the
// contacts (local +y here), so the mated pair is only 1.4 mm tall and fits under the plate (1.7 mm above
// the PCB). Cells don't ship with ACH plugs: splice a pre-crimped ACHR-02V lead (AWG 28-32) to the cell.
// Pads and outline from KiCad's JST_ACH_BM02B-ACHSS-GAN-ETF_1x02-1MP_P1.20mm_Vertical; the MP pads are
// mechanical (no net).
module.exports = {
  params: { designator: 'BT', side: 'F', pos: undefined, neg: undefined },
  body: p => `
  (module JST_ACH_BM02B-ACHSS-GAN-ETF (layer ${p.side}.Cu) (tedit 6500000)
    ${p.at}
    (attr smd)
    (fp_text reference "${p.ref}" (at 0 -3.5 ${p.r}) (layer ${p.side}.SilkS) ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text value "BM02B-ACHSS-GAN-ETF LiPo" (at 0 3.5 ${p.r}) (layer ${p.side}.Fab) (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text user + (at -1.6 -3.2 ${p.r}) (layer ${p.side}.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_text user - (at 1.6 -3.2 ${p.r}) (layer ${p.side}.SilkS) (effects (font (size 0.8 0.8) (thickness 0.12))))
    (fp_line (start -2.1 -2) (end 2.1 -2) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start 2.1 -2) (end 2.1 2.3) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start 2.1 2.3) (end -2.1 2.3) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start -2.1 2.3) (end -2.1 -2) (layer ${p.side}.Fab) (width 0.1))
    (fp_line (start -2.21 1.24) (end -2.21 -2.11) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start -2.21 -2.11) (end -1.16 -2.11) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start 2.21 1.24) (end 2.21 -2.11) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start 2.21 -2.11) (end 1.16 -2.11) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start -1.14 2.41) (end 1.14 2.41) (layer ${p.side}.SilkS) (width 0.12))
    (fp_line (start -2.6 -2.8) (end 2.6 -2.8) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start 2.6 -2.8) (end 2.6 2.8) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start 2.6 2.8) (end -2.6 2.8) (layer ${p.side}.CrtYd) (width 0.05))
    (fp_line (start -2.6 2.8) (end -2.6 -2.8) (layer ${p.side}.CrtYd) (width 0.05))
    (pad 1 smd roundrect (at -0.6 -1.875 ${p.r}) (size 0.6 0.85) (layers ${p.side}.Cu ${p.side}.Paste ${p.side}.Mask) (roundrect_rratio 0.25) ${p.pos})
    (pad 2 smd roundrect (at 0.6 -1.875 ${p.r}) (size 0.6 0.85) (layers ${p.side}.Cu ${p.side}.Paste ${p.side}.Mask) (roundrect_rratio 0.25) ${p.neg})
    (pad "" smd roundrect (at -1.75 1.9 ${p.r}) (size 0.7 0.8) (layers ${p.side}.Cu ${p.side}.Paste ${p.side}.Mask) (roundrect_rratio 0.25))
    (pad "" smd roundrect (at 1.75 1.9 ${p.r}) (size 0.7 0.8) (layers ${p.side}.Cu ${p.side}.Paste ${p.side}.Mask) (roundrect_rratio 0.25))
  )`
}
