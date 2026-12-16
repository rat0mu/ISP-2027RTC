#!/usr/bin/env python3
"""Generate 2027RTC custom KiCad symbols/footprints from datasheet data.

Usage: python gen_rtc2027_lib.py OUT_DIR  (then: kicad-cli sym upgrade / fp upgrade to normalise to KiCad 10 format)
Sources: see hardware/libraries/README.md.
"""
import os, sys, uuid
OUT = sys.argv[1]
G = 2.54

def q(s): return '"' + s.replace('"', '\\"') + '"'

# ---------------- symbols ----------------
def sym(name, ref, fp, ds, desc, kw, left, right, top=(), bottom=(), extends=None):
    """left/right/top/bottom: lists of (num, name, etype, hidden_stack_bool) or None for gap."""
    if extends:
        return f'''\t(symbol {q(name)}
\t\t(extends {q(extends)})
\t\t(property "Reference" {q(ref)} (at 0 0 0) (effects (font (size 1.27 1.27))))
\t\t(property "Value" {q(name)} (at 0 0 0) (effects (font (size 1.27 1.27))))
\t\t(property "Footprint" {q(fp)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" {q(ds)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "ki_keywords" {q(kw)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t)
'''
    import math
    def rows(lst):
        return sum(1 for it in lst if it is None or not it[3])
    def nlen(lst):
        return max([len(it[1].replace('~{','').replace('}','')) for it in lst if it] + [0])
    cw = 1.1
    nl, nr, nt, nb = rows(left), rows(right), rows(top), rows(bottom)
    tm = math.ceil((nlen(top) * cw + 1.0) / G) if top else 1
    bm = math.ceil((nlen(bottom) * cw + 1.0) / G) if bottom else 1
    h = tm + max(nl, nr) + bm - 1
    w = max(math.ceil((nlen(left) + nlen(right)) * cw / G + 2), max(nt, nb) + 1, 6)
    w += w % 2
    x0, x1 = -w * G / 2, w * G / 2
    y0 = round(h * G / 2 / G) * G
    y1 = y0 - h * G
    ytop_row = y0 - tm * G
    pins = []
    def place(lst, side):
        k = 0; last = None
        for it in lst:
            if it is None:
                k += 1; continue
            num, pname, et, stacked = it
            if stacked and last is not None:
                px, py, rot = last; hide = True
            else:
                if side == 'L':
                    px, py, rot = x0 - G, ytop_row - G * k, 0
                elif side == 'R':
                    px, py, rot = x1 + G, ytop_row - G * k, 180
                elif side == 'T':
                    px, py, rot = x0 + G * (k + 1), y0 + G, 270
                else:
                    px, py, rot = x0 + G * (k + 1), y1 - G, 90
                k += 1; hide = False
                last = (px, py, rot)
            if side in 'TB' and not stacked:
                pass
            et2 = 'passive' if hide else et
            pins.append(f'\t\t\t(pin {et2} line (at {px:.2f} {py:.2f} {rot}) (length 2.54){" (hide yes)" if hide else ""}\n'
                        f'\t\t\t\t(name {q(pname)} (effects (font (size 1.27 1.27))))\n'
                        f'\t\t\t\t(number {q(num)} (effects (font (size 1.27 1.27))))\n\t\t\t)\n')
    # top/bottom centred
    def centre(lst):
        n = rows(lst)
        pad = (w - 1 - n) // 2
        return [None] * pad + list(lst)
    place(left, 'L'); place(right, 'R'); place(centre(top), 'T'); place(centre(bottom), 'B')
    return f'''\t(symbol {q(name)}
\t\t(exclude_from_sim no) (in_bom yes) (on_board yes)
\t\t(property "Reference" {q(ref)} (at {x0:.2f} {y0 + 3.81:.2f} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))
\t\t(property "Value" {q(name)} (at {x0:.2f} {y1 - 3.81:.2f} 0) (effects (font (size 1.27 1.27)) (justify left top)))
\t\t(property "Footprint" {q(fp)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" {q(ds)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Description" {q(desc)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "ki_keywords" {q(kw)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(symbol {q(name + "_0_1")}
\t\t\t(rectangle (start {x0:.2f} {y0:.2f}) (end {x1:.2f} {y1:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))
\t\t)
\t\t(symbol {q(name + "_1_1")}
{"".join(pins)}\t\t)
\t)
'''

P, I, O, B, N, PS = 'power_in', 'input', 'output', 'bidirectional', 'no_connect', 'passive'
def p(n, nm, t, s=False): return (str(n), nm, t, s)

L = 'RTC2027:'
symbols = []
symbols.append(sym('BMP390', 'U', L+'Bosch_LGA-10_2x2mm_P0.5mm',
    'https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp390-ds002.pdf',
    'Barometric pressure sensor, 300-1250 hPa, I2C/SPI, LGA-10 2.0x2.0 mm',
    'barometer pressure altitude Bosch',
    left=[p(6,'CSB',I), p(2,'SCK/SCL',I), p(4,'SDI/SDA',B), p(5,'SDO/SA0',B)],
    right=[p(7,'INT',O)],
    top=[p(10,'VDD',P), p(1,'VDDIO',P)],
    bottom=[p(3,'VSS',P), p(8,'VSS',PS,True), p(9,'VSS',PS,True)]))
symbols.append(sym('ADXL375', 'U', L+'ADI_LGA-14_3x5mm_P0.8mm',
    'https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL375.pdf',
    '3-axis +/-200 g MEMS accelerometer, I2C/SPI, LGA-14 3x5 mm',
    'accelerometer high-g shock ADI',
    left=[p(7,'~{CS}',I), p(14,'SCL/SCLK',I), p(13,'SDA/SDI/SDIO',B), p(12,'SDO/ALT',B), None, p(3,'RES',PS), p(11,'RES',PS)],
    right=[p(8,'INT1',O), p(9,'INT2',O), None, p(10,'NC',N)],
    top=[p(6,'VS',P), p(1,'VDDIO',P)],
    bottom=[p(2,'GND',P), p(4,'GND',PS,True), p(5,'GND',PS,True)]))
symbols.append(sym('LSM6DSO32', 'U', 'Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y',
    'https://www.st.com/resource/en/datasheet/lsm6dso32.pdf',
    '6-axis IMU, accelerometer +/-32 g, gyroscope +/-2000 dps, I2C/SPI/I3C, LGA-14L 2.5x3 mm',
    'IMU accelerometer gyroscope ST',
    left=[p(12,'CS',I), p(13,'SCL/SPC',I), p(14,'SDA/SDI',B), p(1,'SDO/SA0',B), None, p(2,'SDx',B), p(3,'SCx',B)],
    right=[p(4,'INT1',O), p(9,'INT2',B), None, p(10,'NC',N), p(11,'NC',N)],
    top=[p(8,'VDD',P), p(5,'VDDIO',P)],
    bottom=[p(6,'GND',P), p(7,'GND',PS,True)]))
symbols.append(sym('MMC5983MA', 'U', 'Package_LGA:LGA-16_3x3mm_P0.5mm',
    'https://www.memsic.com/Public/Uploads/uploadfile/files/20220119/MMC5983MADatasheetRevA.pdf',
    '3-axis magnetometer, +/-8 G, I2C/SPI, LGA-16 3x3 mm (land pattern same as MMC5883MA)',
    'magnetometer compass MEMSIC',
    left=[p(4,'~{SPI_CS}',I), p(1,'SCL/SPI_SCK',I), p(16,'SDA/SPI_SDI',B), p(5,'SPI_SDO',O)],
    right=[p(15,'INT',O), p(10,'CAP',PS), None, p(3,'NC',N), p(6,'NC',N), p(7,'NC',N), p(8,'NC',N), p(12,'NC',N), p(14,'NC',N)],
    top=[p(2,'VDD',P), p(13,'VDDIO',P)],
    bottom=[p(9,'GND',P), p(11,'GND',PS,True)]))
e22_ds = 'https://www.cdebyte.com/pdf-down.aspx?id=4216'
symbols.append(sym('E22-900M22S', 'U', L+'Ebyte_E22-xxxM22S',
    e22_ds,
    'Ebyte LoRa module, SX1262, 850-930 MHz, 22 dBm, SPI, 14x20 mm stamp-hole',
    'LoRa SX1262 Ebyte RF module 915 923',
    left=[p(19,'~{NSS}',I), p(18,'SCK',I), p(17,'MOSI',I), p(16,'MISO',O), None, p(15,'~{NRST}',I), p(14,'BUSY',O), p(13,'DIO1',B), p(8,'DIO2',B), None, p(6,'RXEN',I), p(7,'TXEN',I)],
    right=[p(21,'ANT',PS)],
    top=[p(9,'VCC',P)],
    bottom=[p(1,'GND',P)] + [p(n,'GND',PS,True) for n in (2,3,4,5,10,11,12,20,22)]))
e22_pins = dict(
    left=[p(19,'~{NSS}',I), p(18,'SCK',I), p(17,'MOSI',I), p(16,'MISO',O), None, p(15,'~{NRST}',I), p(14,'BUSY',O), p(13,'DIO1',B), p(8,'DIO2',B), None, p(6,'RXEN',I), p(7,'TXEN',I)],
    right=[p(21,'ANT',PS)],
    top=[p(9,'VCC',P)],
    bottom=[p(1,'GND',P)] + [p(n,'GND',PS,True) for n in (2,3,4,5,10,11,12,20,22)])
symbols.append(sym('E22-400M22S', 'U', L+'Ebyte_E22-xxxM22S', e22_ds,
    'Ebyte LoRa module, SX1268, 410-493 MHz, 22 dBm, SPI, 14x20 mm stamp-hole',
    'LoRa SX1268 Ebyte RF module 433', **e22_pins))

with open(os.path.join(OUT, 'RTC2027.kicad_sym'), 'w') as f:
    f.write('(kicad_symbol_lib\n\t(version 20211014)\n\t(generator "rtc2027_gen")\n')
    f.write(''.join(symbols))
    f.write(')\n')

# ---------------- footprints ----------------
def fp(name, descr, tags, pads, body, crt_margin=0.25, model=None, extra='', pin1_right=False, pin1_bottom=False):
    """pads: list of (num, x, y, w, h). body: (w, h) centred."""
    bw, bh = body
    xs = [x - w/2 for _, x, y, w, h in pads] + [x + w/2 for _, x, y, w, h in pads] + [-bw/2, bw/2]
    ys = [y - h/2 for _, x, y, w, h in pads] + [y + h/2 for _, x, y, w, h in pads] + [-bh/2, bh/2]
    def r(v, up):
        import math
        g = 0.01
        return (math.ceil(v/g - 1e-9) if up else math.floor(v/g + 1e-9)) * g
    cx0, cx1 = r(min(xs) - crt_margin, False), r(max(xs) + crt_margin, True)
    cy0, cy1 = r(min(ys) - crt_margin, False), r(max(ys) + crt_margin, True)
    s = [f'(footprint {q(name)}\n\t(version 20211014)\n\t(generator "rtc2027_gen")\n\t(layer "F.Cu")\n',
         f'\t(descr {q(descr)})\n\t(tags {q(tags)})\n\t(attr smd)\n',
         f'\t(fp_text reference "REF**" (at 0 {cy0 - 0.8:.2f}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n',
         f'\t(fp_text value {q(name)} (at 0 {cy1 + 0.8:.2f}) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n',
         f'\t(fp_text user "${{REFERENCE}}" (at 0 0) (layer "F.Fab") (effects (font (size {min(1, bw/4):.2f} {min(1, bw/4):.2f}) (thickness {min(0.15, bw/30):.2f}))))\n']
    # fab outline with chamfer at pin-1 corner (top-left)
    c = min(bw, bh) * 0.25 if min(bw, bh) < 4 else 1.0
    pts = [(-bw/2 + c, -bh/2), (bw/2, -bh/2), (bw/2, bh/2), (-bw/2, bh/2), (-bw/2, -bh/2 + c)]
    if pin1_right: pts = [(-px, py) for px, py in pts]
    if pin1_bottom: pts = [(px, -py) for px, py in pts]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        s.append(f'\t(fp_line (start {a[0]:.4f} {a[1]:.4f}) (end {b[0]:.4f} {b[1]:.4f}) (stroke (width 0.1) (type solid)) (layer "F.Fab"))\n')
    s.append(f'\t(fp_rect (start {cx0:.2f} {cy0:.2f}) (end {cx1:.2f} {cy1:.2f}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n')
    s.append(extra)
    for num, x, y, w, h in pads:
        s.append(f'\t(pad {q(str(num))} smd rect (at {x:.4f} {y:.4f}) (size {w:.4f} {h:.4f}) (layers "F.Cu" "F.Paste" "F.Mask"))\n')
    if model:
        s.append(f'\t(model {q(model)} (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n')
    s.append(')\n')
    os.makedirs(os.path.join(OUT, 'RTC2027.pretty'), exist_ok=True)
    with open(os.path.join(OUT, 'RTC2027.pretty', name + '.kicad_mod'), 'w') as f:
        f.write(''.join(s))

def silk_corners(bw, bh, pads, clr=0.2, pin1=None):
    """Silkscreen corner marks outside body and pads (>= clr from copper); pin1 = (x, y) dot."""
    out = []
    x = max([bw/2] + [abs(px) + w/2 for _, px, py, w, h in pads]) + clr
    y = max([bh/2] + [abs(py) + h/2 for _, px, py, w, h in pads]) + clr
    # simple corner L marks of length 0.3 or up to pad clearance
    L = min(0.4, bw/6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(((sx*x, sy*y), (sx*(x - L), sy*y)))
            out.append(((sx*x, sy*y), (sx*x, sy*(y - L))))
    s = ''.join(f'\t(fp_line (start {a[0]:.3f} {a[1]:.3f}) (end {b[0]:.3f} {b[1]:.3f}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))\n' for a, b in out)
    if pin1:
        s += f'\t(fp_circle (center {pin1[0]:.3f} {pin1[1]:.3f}) (end {pin1[0] + 0.1:.3f} {pin1[1]:.3f}) (stroke (width 0.2) (type solid)) (fill solid) (layer "F.SilkS"))\n'
    return s

# BMP390: Bosch DS002 rev1.7 fig.26; land pattern = bottom-view pad outline (1:1). Top view, pin 1 top-right.
e, pw = 0.7625, 0.275
pads = [(1, 0.25, -e, 0.25, 0.275), (2, -0.25, -e, 0.25, 0.275),
        (3, -e, -0.5, 0.275, 0.25), (4, -e, 0, 0.275, 0.25), (5, -e, 0.5, 0.275, 0.25),
        (6, -0.25, e, 0.25, 0.275), (7, 0.25, e, 0.25, 0.275),
        (8, e, 0.5, 0.275, 0.25), (9, e, 0, 0.275, 0.25), (10, e, -0.5, 0.275, 0.25)]
# Bosch puts pin-1 at the top-right corner (top view); fab chamfer is drawn top-left, so add explicit marker
fp('Bosch_LGA-10_2x2mm_P0.5mm',
   'Bosch LGA-10 2.0x2.0x0.75 mm (BMP390/BMP388), land pattern = pad outline per BST-BMP390-DS002 rev 1.7 Fig. 26/Sect. 7.2; pin 1 at top-right (top view)',
   'LGA BMP390 BMP388 Bosch', pads, (2.0, 2.0),
   extra=silk_corners(2.0, 2.0, pads, pin1=(1.45, -1.45)), pin1_right=True)

# ADXL375: ADI Rev.B Fig.38 recommended land pattern. Pin 1 top-left, 1-6 down left, 7 bottom centre, 8-13 up right, 14 top centre.
sx, pl, ph = 3.34/2 - 1.145/2, 1.145, 0.55
pads = [(i + 1, -sx, -2.0 + 0.8 * i, pl, ph) for i in range(6)]
pads += [(7, 0, 5.34/2 - 1.145/2, 0.55, 1.145)]
pads += [(8 + i, sx, 2.0 - 0.8 * i, pl, ph) for i in range(6)]
pads += [(14, 0, -(5.34/2 - 1.145/2), 0.55, 1.145)]
fp('ADI_LGA-14_3x5mm_P0.8mm',
   'ADI CC-14-1 LGA-14 3x5x1 mm (ADXL375/ADXL345), recommended land pattern per ADXL375 datasheet Rev. B Fig. 38',
   'LGA ADXL375 ADXL345 ADI', pads, (3.0, 5.0),
   extra=silk_corners(3.0, 5.0, pads, pin1=(-2.2, -2.95)),
   model='${KICAD10_3DMODEL_DIR}/Package_LGA.3dshapes/LGA-14_3x5mm_P0.8mm_LayoutBorder1x6y.step')

# Ebyte E22-xxxM22S: 14x20 mm, pads from Ebyte Altium lib (0.8 x 1.8 mm centred on board edge), positions from E22-M manual 3.2.
pads = []
ys_right = {1: 9.0, 2: 7.73, 3: 6.46}
for k in range(4, 12): ys_right[k] = 0.89 - (k - 4) * 1.27
ys_left = {12 + i: -8.0 + i * 1.27 for i in range(8)}
ys_left.update({20: 6.46, 21: 7.73, 22: 9.0})
for n, y in ys_right.items(): pads.append((n, 7.0, round(y, 4), 1.8, 0.8))
for n, y in ys_left.items(): pads.append((n, -7.0, round(y, 4), 1.8, 0.8))
pads.sort(key=lambda t: t[0])
fab_extra = ''.join(f'\t(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))\n' for a, b in [
    ((-7.1, -10.1), (7.1, -10.1)), ((-7.1, 10.1), (7.1, 10.1)),
    ((-7.1, -10.1), (-7.1, -8.6)), ((7.1, -10.1), (7.1, -8.6)),
    ((-7.1, 10.1), (-7.1, 9.6)), ((7.1, 10.1), (7.1, 9.6)),
    ((-7.1, 1.5), (-7.1, 5.85)), ((7.1, 1.5), (7.1, 5.85))])
fab_extra += '\t(fp_circle (center 8.3 9.0) (end 8.45 9.0) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS"))\n'
fab_extra += '\t(fp_text user "pin 1 = bottom-right; ANT = pin 21" (at 0 0 90) (layer "Cmts.User") (effects (font (size 0.8 0.8) (thickness 0.1))))\n'
fp('Ebyte_E22-xxxM22S',
   'Ebyte E22-400M22S / E22-900M22S LoRa module, 14x20 mm, 22 stamp-hole pads, P1.27 mm; positions per E22-M Series User Manual sect. 3.2, pad size per Ebyte Altium library (M22SPcb_E22)',
   'Ebyte E22 LoRa SX1262 SX1268 module', pads, (14.0, 20.0), extra=fab_extra, pin1_right=True, pin1_bottom=True)
print('ok')
