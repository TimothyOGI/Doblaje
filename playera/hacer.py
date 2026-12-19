import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None

W, H = 3000, 3900
CX = W // 2
ORO, BLANCO, AZUL = (247, 181, 0), (255, 255, 255), (0, 94, 184)
F = "fuentes/"
oro = Image.new("L", (W, H), 0)
bla = Image.new("L", (W, H), 0)

def fuente(n, s): return ImageFont.truetype(F + n, s)
def borrar(m):
    global oro, bla
    inv = ImageChops.invert(m)
    oro = ImageChops.multiply(oro, inv); bla = ImageChops.multiply(bla, inv)
def poner(capa, m):
    return ImageChops.lighter(capa, m)
def engordar(m, r):
    return m.filter(ImageFilter.GaussianBlur(r / 2)).point(lambda v: 255 if v > 12 else 0).filter(ImageFilter.GaussianBlur(1.2))
def nueva(): return Image.new("L", (W, H), 0)

def texto(txt, fnt, cx, y, esp=0):
    m = nueva(); d = ImageDraw.Draw(m)
    anchos = [d.textlength(c, font=fnt) for c in txt]
    x = cx - (sum(anchos) + esp * (len(txt) - 1)) / 2
    for c, a in zip(txt, anchos):
        d.text((x, y), c, font=fnt, fill=255); x += a + esp
    return m

def texto_arco(txt, fnt, cx, cy, R, esp=0):
    """Texto sobre un arco (centro abajo), letras de pie hacia afuera."""
    m = nueva(); d = ImageDraw.Draw(m)
    anchos = [d.textlength(c, font=fnt) for c in txt]
    total = sum(anchos) + esp * (len(txt) - 1)
    ang = -total / 2 / R
    asc, desc = fnt.getmetrics()
    for c, a in zip(txt, anchos):
        th = ang + (a / 2) / R
        g = Image.new("L", (int(a) + 40, asc + desc + 40), 0)
        ImageDraw.Draw(g).text((20, 20), c, font=fnt, fill=255)
        g = g.rotate(-math.degrees(th), resample=Image.BICUBIC, expand=True)
        px = cx + R * math.sin(th); py = cy - R * math.cos(th)
        # el centro de la base de la letra queda sobre el arco
        ox = -math.sin(th) * (asc / 2) * -1; oy = -math.cos(th) * (asc / 2)
        m.paste(255, (int(px + ox - g.width / 2), int(py + oy - g.height / 2)), g)
        ang += (a + esp) / R
    return m

def estrella(d, x, y, r):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=255)

# ---------- IDEA PALMVIEW (blanco, en arco) + línea dorada
R = 3400; cy = 470 + R
bla = poner(bla, texto_arco("IDEA PALMVIEW", fuente("Graduate-Regular.ttf", 300), CX, cy, R, 6))
m = nueva(); d = ImageDraw.Draw(m)
R2 = R - 55; a = math.degrees(1180 / R2)
d.arc([CX - R2, cy - R2, CX + R2, cy + R2], 270 - a, 270 + a, fill=255, width=26)
oro = poner(oro, m)

# ---------- UIL (oro)
fu = fuente("AlfaSlabOne-Regular.ttf", 820)
m = texto("UIL", fu, CX, 525, 30)
bb = m.getbbox()
oro = poner(oro, m)
m = nueva(); d = ImageDraw.Draw(m)
ym = (bb[1] + bb[3]) // 2
for s in (-1, 1):
    x0 = CX + s * ((bb[2] - bb[0]) / 2 + 150)
    estrella(d, x0, ym - 60, 85)
bla = poner(bla, m)
m = nueva(); d = ImageDraw.Draw(m)
for s in (-1, 1):
    x0 = CX + s * ((bb[2] - bb[0]) / 2 + 150)
    d.rounded_rectangle([x0 - 150, ym + 110, x0 + 150, ym + 136], 13, fill=255)
oro = poner(oro, m)
UIL_BASE = bb[3]

# ---------- Cabeza del collie (del logo oficial)
logo = Image.open("Palmview_Aggies-2025.png").convert("RGBA")
AW = 1500 * 2
logo = logo.resize((AW, int(logo.height * AW / logo.width)), Image.LANCZOS)
a = np.asarray(logo).astype(int)
r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
ama = (r > 190) & (g > 150) & (b < 110) & (al > 128)
lab, n = ndi.label(ama)
hh = a.shape[0]
for i, sl in enumerate(ndi.find_objects(lab), 1):
    if sl[0].stop > 0.72 * hh: ama[lab == i] = False      # contornos de las letras AGGIES
ys = np.where(ama.any(1))[0]; y1 = ys.max() + 40
ama = ama[:y1]
S = ndi.binary_fill_holes(ndi.binary_closing(np.pad(ama, 60), iterations=22))[60:-60, 60:-60]
blanco_ojo = (r[:y1] > 225) & (g[:y1] > 225) & (b[:y1] > 225) & (al[:y1] > 128) & S
def aimg(x, esc=0.5):
    im = Image.fromarray((x * 255).astype("uint8"))
    return im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS)
cab_oro, cab_sil, cab_bla = aimg(ama), aimg(S), aimg(blanco_ojo)
HX, HY = CX - cab_oro.width // 2 + 10, UIL_BASE - 175
def en_lienzo(im):
    m = nueva(); m.paste(im, (HX, HY)); return m
sil = en_lienzo(cab_sil)
borrar(engordar(sil, 62))                                  # aire azul alrededor
bla = poner(bla, ImageChops.subtract(engordar(sil, 40), engordar(sil, 20)))
oro = poner(oro, en_lienzo(cab_oro)); bla = poner(bla, en_lienzo(cab_bla))
CAB_BASE = HY + cab_oro.height

# ---------- Laureles
def hoja(largo, ancho):
    g = Image.new("L", (largo + 8, ancho + 8), 0); d = ImageDraw.Draw(g)
    pts = []
    for i in range(41):
        t = i / 40; pts.append((4 + t * largo, 4 + ancho / 2 - math.sin(math.pi * t) ** 0.8 * ancho / 2))
    for i in range(41):
        t = 1 - i / 40; pts.append((4 + t * largo, 4 + ancho / 2 + math.sin(math.pi * t) ** 0.8 * ancho / 2))
    d.polygon(pts, fill=255); return g
m = nueva()
ccy = HY + cab_oro.height * 0.56; RL = 900
for s in (-1, 1):
    for k in range(7):
        th = math.radians(210 - k * 9.5)          # ángulo sobre el arco (lado izq.)
        px, py = CX + RL * math.cos(th), ccy - RL * math.sin(th) * 0.92
        tang = math.degrees(th) - 90               # dirección hacia arriba del arco
        for lado, off in ((1, 38), (-1, -38)):
            hj = hoja(210 - k * 6, 74)
            rot = tang + lado * 38
            gi = hj.rotate(rot, resample=Image.BICUBIC, expand=True)
            qx = px + math.cos(math.radians(rot)) * 95 ; qy = py - math.sin(math.radians(rot)) * 95
            if s == 1:
                gi = gi.transpose(Image.FLIP_LEFT_RIGHT); qx = 2 * CX - qx
            m.paste(255, (int(qx - gi.width / 2), int(qy - gi.height / 2)), gi)
m = ImageChops.multiply(m, ImageChops.invert(engordar(sil, 62)))
oro = poner(oro, m)

# ---------- Listón AGGIES
BY0, BY1 = CAB_BASE - 150, CAB_BASE + 300
bx0, bx1 = CX - 960, CX + 960
def liston():
    m = nueva(); d = ImageDraw.Draw(m)
    # colas
    for s in (-1, 1):
        xa = CX + s * 800; xb = CX + s * 1170
        d.polygon([(xa, BY0 + 75), (xb, BY0 + 75), (xb - s * 95, (BY0 + BY1) / 2 + 75), (xb, BY1 + 75), (xa, BY1 + 75)], fill=255)
    d.rectangle([bx0, BY0, bx1, BY1], fill=255)
    return m
cuerpo = nueva(); ImageDraw.Draw(cuerpo).rectangle([bx0, BY0, bx1, BY1], fill=255)
lm = liston()
borrar(engordar(lm, 58))
bla = poner(bla, ImageChops.subtract(engordar(lm, 38), engordar(lm, 18)))
colas = ImageChops.subtract(lm, engordar(cuerpo, 16))
oro = poner(oro, ImageChops.lighter(cuerpo, colas))
fa = fuente("AlfaSlabOne-Regular.ttf", 400)
t = texto("AGGIES", fa, CX, 0, 14); tb = t.getbbox()
t = ImageChops.offset(t, 0, int((BY0 + BY1) / 2 - (tb[1] + tb[3]) / 2))
oro = ImageChops.multiply(oro, ImageChops.invert(engordar(t, 16)))   # hueco azul
bla = poner(bla, ImageChops.subtract(engordar(t, 16), t))            # filo blanco
# el relleno de las letras queda sin tinta = azul de la playera

# ---------- Academic Team
fs = fuente("Yellowtail-Regular.ttf", 250)
t = texto("Academic Team", fs, CX, BY1 + 95, 4)
bla = poner(bla, t); tb = t.getbbox()
m = nueva(); d = ImageDraw.Draw(m)
for s in (-1, 1):
    x0 = CX + s * ((tb[2] - tb[0]) / 2 + 150)
    d.rounded_rectangle([x0 - 110, tb[1] + 150, x0 + 110, tb[1] + 172], 11, fill=255)
oro = poner(oro, m)

# ---------- 2026
PY0 = tb[3] + 70; PY1 = PY0 + 250
m = nueva(); d = ImageDraw.Draw(m)
d.rounded_rectangle([CX - 400, PY0, CX + 400, PY1], 110, fill=255)
f2 = fuente("Graduate-Regular.ttf", 190)
t = texto("2026", f2, CX, 0, 10); t2 = t.getbbox()
t = ImageChops.offset(t, 0, int((PY0 + PY1) / 2 - (t2[1] + t2[3]) / 2))
oro = poner(oro, ImageChops.subtract(m, engordar(t, 5)))
bla = poner(bla, ImageChops.subtract(engordar(m, 34), engordar(m, 16)))
m = nueva(); d = ImageDraw.Draw(m); ymid = (PY0 + PY1) // 2
for s in (-1, 1):
    estrella(d, CX + s * 560, ymid, 62)
    d.rounded_rectangle(sorted([CX + s * 660, CX + s * 900]) [0:1] + [ymid - 10] + sorted([CX + s * 660, CX + s * 900])[1:2] + [ymid + 10], 10, fill=255)
oro = poner(oro, m)
m = nueva(); d = ImageDraw.Draw(m)
for s in (-1, 1):
    d.rounded_rectangle([min(CX + s * 440, CX + s * 480), ymid - 10, max(CX + s * 440, CX + s * 480), ymid + 10], 10, fill=255)
bla = poner(bla, m)

# ---------- Salidas
bla = ImageChops.multiply(bla, ImageChops.invert(oro.point(lambda v: 255 if v > 127 else 0))) if False else bla
def componer(fondo=None):
    base = Image.new("RGBA", (W, H), (fondo + (255,)) if fondo else (0, 0, 0, 0))
    for capa, col in ((bla, BLANCO), (oro, ORO)):
        base = Image.alpha_composite(base, Image.merge("RGBA", [Image.new("L", (W, H), c) for c in col] + [capa]))
    return base
box = ImageChops.lighter(oro, bla).getbbox()
box = (max(box[0] - 60, 0), max(box[1] - 60, 0), min(box[2] + 60, W), min(box[3] + 60, H))
t = componer().crop(box); t.save("playera_UIL_transparente.png", dpi=(300, 300))
t.transpose(Image.FLIP_LEFT_RIGHT).save("playera_UIL_transparente_ESPEJO.png", dpi=(300, 300))
p = componer(AZUL).crop(box); p.convert("RGB").save("playera_UIL_fondo_azul.png", dpi=(300, 300))
p.convert("RGB").resize((p.width // 3, p.height // 3), Image.LANCZOS).save("vista_previa.jpg", quality=90)
print(box, t.size, "pulgadas:", round(t.width / 300, 1), "x", round(t.height / 300, 1))
