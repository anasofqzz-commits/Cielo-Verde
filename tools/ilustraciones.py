"""Genera las ilustraciones SVG de los productos de Cielo Verde.

Uso: python3 tools/ilustraciones.py   ->  img/productos/<producto>.svg
Cada ilustración: producto solo, fondo blanco, 400x400 px (viewBox 200x200).
"""
import math
import os
import random

SALIDA = os.path.join(os.path.dirname(__file__), "..", "img", "productos")


# ---------------------------------------------------------------- colores
def _rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lt(c, t):
    return mix(c, "#ffffff", t)


def dk(c, t):
    return mix(c, "#000000", t)


def f(v):
    return f"{v:.1f}"


# ---------------------------------------------------------------- lienzo
class Lienzo:
    def __init__(self, semilla):
        self.r = random.Random(semilla)
        self.defs = []
        self.sombras = []
        self.n = 0

    def _id(self):
        self.n += 1
        return f"g{self.n}"

    def rg(self, stops, cx=0.38, cy=0.32, r=0.72):
        i = self._id()
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>')
        return f"url(#{i})"

    def lg(self, stops, x1=0, y1=0, x2=0, y2=1):
        i = self._id()
        s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
        self.defs.append(f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>')
        return f"url(#{i})"

    def sombra(self, cx, cy, rx, ry=None, op=0.22):
        ry = ry or rx * 0.18
        self.sombras.append(
            f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="#000" opacity="{op}" filter="url(#bs)"/>')

    def u(self, a, b):
        return self.r.uniform(a, b)

    def svg(self, cuerpo):
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="400" height="400">'
            '<defs>'
            '<filter id="b1" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6"/></filter>'
            '<filter id="b3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>'
            '<filter id="bs" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4.5"/></filter>'
            '<filter id="tx" x="0" y="0" width="100%" height="100%">'
            '<feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="5" result="n"/>'
            '<feColorMatrix in="n" type="saturate" values="0" result="g"/>'
            '<feComposite in="SourceGraphic" in2="g" operator="arithmetic" k2="1" k3=".16" k4="-.08" result="c"/>'
            '<feComposite in="c" in2="SourceGraphic" operator="in"/></filter>'
            + "".join(self.defs) +
            '</defs><rect width="200" height="200" fill="#fff"/>'
            + "".join(self.sombras) +
            f'<g filter="url(#tx)">{cuerpo}</g></svg>')


# ---------------------------------------------------------------- formas base
def curva_cerrada(pts):
    """Curva suave (Catmull-Rom) que pasa por todos los puntos."""
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + "Z"


def blob_pts(L, cx, cy, rx, ry, aspereza=0.1, n=12, rot=0):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + L.u(-aspereza, aspereza)
        x, y = math.cos(a) * rx * k, math.sin(a) * ry * k
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def volumen(L, col, luz=0.4, osc=0.45, cx=0.38, cy=0.3):
    return L.rg([(0, lt(col, luz)), (0.55, col), (1, dk(col, osc))], cx=cx, cy=cy)


def brillo(cx, cy, rx, ry, op=0.55, rot=-30):
    return (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="#fff" opacity="{op}" '
            f'filter="url(#b1)" transform="rotate({rot} {f(cx)} {f(cy)})"/>')


def bola(L, cx, cy, rx, col, ry=None, rot=0, glossy=0.55, luz=0.4, osc=0.45):
    ry = ry or rx
    g = volumen(L, col, luz, osc)
    s = f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="{g}" transform="rotate({rot} {f(cx)} {f(cy)})"/>'
    if glossy:
        s += brillo(cx - rx * 0.35, cy - ry * 0.42, rx * 0.25, ry * 0.13, glossy)
    return s


def blob(L, cx, cy, rx, ry, col, aspereza=0.1, n=12, rot=0, luz=0.35, osc=0.45, glossy=0):
    d = curva_cerrada(blob_pts(L, cx, cy, rx, ry, aspereza, n, rot))
    s = f'<path d="{d}" fill="{volumen(L, col, luz, osc)}"/>'
    if glossy:
        s += brillo(cx - rx * 0.3, cy - ry * 0.4, rx * 0.3, ry * 0.12, glossy)
    return s


def hoja(L, x, y, largo, ancho, ang, col, base=None, rizado=0.0, frec=6, lobulo=0.0, nervio=True,
         venas=4, col_nervio=None, punta=0.8, peciolo=0, ancho_nervio=None, curva=0.0):
    """Hoja con nervio central, venas, rizado y lóbulos opcionales. Base en (x,y), apunta hacia 'ang' (0 = arriba)."""
    base = base or lt(col, 0.25)
    col_nervio = col_nervio or lt(col, 0.45)
    N = 36
    fase = L.u(0, 6)
    lado = {1: [], -1: []}
    for s in (1, -1):
        for i in range(N + 1):
            t = i / N
            w = ancho * (math.sin(math.pi * (t ** 0.85)) ** punta)
            if rizado:
                w += rizado * ancho * math.sin(t * frec * math.pi * 2 + fase + s) * (0.3 + t)
            if lobulo:
                w *= 1 - lobulo * abs(math.sin(t * frec * math.pi))
            w = max(w, 0)
            bx = curva * largo * math.sin(math.pi * t) * 0.5
            lado[s].append((bx + s * w, -peciolo - largo * t))
    pts = [(0, -peciolo)] + lado[1][1:-1] + [(0, -peciolo - largo)] + lado[-1][1:-1][::-1]
    d = curva_cerrada(pts)
    g = L.lg([(0, base), (1, col)], 0, 1, 0, 0)
    out = f'<g transform="translate({f(x)},{f(y)}) rotate({f(ang)})">'
    if peciolo:
        out += f'<path d="M0,0 L0,{-peciolo - 4}" stroke="{col_nervio}" stroke-width="{f(ancho_nervio or ancho * 0.12)}" stroke-linecap="round"/>'
    out += f'<path d="{d}" fill="{g}"/>'
    # sombra de un lado del nervio para dar volumen
    medio = [(0, -peciolo)] + lado[-1][1:-1] + [(0, -peciolo - largo)]
    out += f'<path d="{curva_cerrada(medio)}" fill="#000" opacity=".13"/>'
    if nervio:
        bx = curva * largo * 0.5
        out += (f'<path d="M0,{-peciolo} Q{f(bx)},{f(-peciolo - largo * 0.5)} 0,{f(-peciolo - largo * 0.92)}" '
                f'fill="none" stroke="{col_nervio}" stroke-width="{f(ancho_nervio or max(0.8, ancho * 0.07))}" '
                f'stroke-linecap="round" opacity=".9"/>')
        for k in range(venas):
            t = 0.15 + 0.7 * k / max(1, venas - 1) if venas > 1 else 0.4
            w = ancho * (math.sin(math.pi * (t ** 0.85)) ** punta) * 0.8
            yy = -peciolo - largo * t
            for s in (1, -1):
                out += (f'<path d="M{f(curva * largo * 0.5 * math.sin(math.pi * t))},{f(yy)} q{f(s * w * 0.5)},{f(-largo * 0.04)} '
                        f'{f(s * w)},{f(-largo * 0.13)}" fill="none" stroke="{col_nervio}" stroke-width=".7" opacity=".45"/>')
    return out + "</g>"


def tallo(x1, y1, x2, y2, col, w=2, curva=0):
    mx, my = (x1 + x2) / 2 + curva, (y1 + y2) / 2
    return (f'<path d="M{f(x1)},{f(y1)} Q{f(mx)},{f(my)} {f(x2)},{f(y2)}" fill="none" stroke="{col}" '
            f'stroke-width="{f(w)}" stroke-linecap="round"/>')


def caliz(L, x, y, r, col="#3f7d20", n=5, escala=0.5, rot=0):
    s = f'<g transform="translate({f(x)},{f(y)}) scale(1,{escala}) rotate({rot})">'
    for i in range(n):
        a = 360 * i / n + L.u(-12, 12)
        s += hoja(L, 0, 0, r * L.u(0.8, 1.1), r * 0.2, a, col, base=dk(col, 0.1), nervio=False, punta=0.9)
    s += "</g>"
    s += f'<path d="M{f(x)},{f(y)} q{f(L.u(-2, 2))},-5 {f(L.u(-1, 3))},-8" stroke="{dk(col, 0.15)}" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    return s


def amarre(x, y, w=14, col="#b48a55"):
    return (f'<rect x="{f(x - w / 2)}" y="{f(y - 3)}" width="{f(w)}" height="6" rx="2" fill="{col}"/>'
            f'<rect x="{f(x - w / 2)}" y="{f(y - 3)}" width="{f(w)}" height="2" rx="1" fill="{lt(col, .35)}"/>')


# ================================================================ PRODUCTOS
def tomate(L, cx, cy, r, col="#d9301c", ry=None, rot=0, con_caliz=True):
    ry = ry or r * 0.88
    s = bola(L, cx, cy, r, col, ry, rot, glossy=0.6, luz=0.45, osc=0.4)
    # pliegues suaves
    s += f'<path d="M{f(cx - r * .35)},{f(cy - ry * .8)} q{f(-r * .25)},{f(ry * .8)} {f(r * .05)},{f(ry * 1.6)}" stroke="{dk(col, .25)}" stroke-width="1.2" fill="none" opacity=".35"/>'
    if con_caliz:
        a = math.radians(rot)
        s += caliz(L, cx + math.sin(a) * ry * 0.82, cy - math.cos(a) * ry * 0.82, r * 0.42, rot=rot)
    return s


def p_tomate_de_mesa(L):
    L.sombra(100, 168, 80)
    return tomate(L, 70, 120, 40, "#c92a1a") + tomate(L, 120, 125, 46, "#dd3420")


def p_tomate_pera(L):
    L.sombra(100, 170, 80)
    s = ""
    for cx, cy, rot in [(72, 112, -18), (128, 112, 16), (100, 128, 0)]:
        s += tomate(L, cx, cy, 25, "#d42c1b", ry=40, rot=rot)
    return s


def p_tomate_cherry(L):
    L.sombra(100, 170, 85)
    pos = [(55, 140), (85, 146), (118, 146), (148, 140), (70, 118), (102, 122), (134, 118), (88, 98), (118, 98)]
    s = f'<path d="M86,70 C95,80 108,78 116,86 M100,76 L104,96 M95,78 L88,92" stroke="#4d7a2a" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(sorted(pos, key=lambda p: p[1])):
        s += tomate(L, x, y, 17, "#e2361e" if i % 2 else "#d12a18", ry=16, con_caliz=i < 2)
    return s


def alargado(L, cx, cy, largo, ancho, ang, col, rayas=0, col_raya=None, tallo_col="#7a8f3a", granos=0, punta=0.5):
    g = L.lg([(0, dk(col, 0.4)), (0.25, lt(col, 0.25)), (0.45, col), (1, dk(col, 0.5))])
    s = f'<g transform="translate({f(cx)},{f(cy)}) rotate({f(ang)})">'
    s += f'<rect x="{f(-largo / 2)}" y="{f(-ancho / 2)}" width="{f(largo)}" height="{f(ancho)}" rx="{f(ancho * punta)}" fill="{g}"/>'
    for k in range(rayas):
        yy = -ancho / 2 + ancho * (k + 0.5) / rayas
        s += (f'<path d="M{f(-largo * .45)},{f(yy)} q{f(largo * .25)},{f(L.u(-2, 2))} {f(largo * .5)},0 t{f(largo * .4)},0" '
              f'stroke="{col_raya or lt(col, .35)}" stroke-width="{f(ancho * .07)}" fill="none" opacity=".45"/>')
    for _ in range(granos):
        s += f'<circle cx="{f(L.u(-largo * .45, largo * .45))}" cy="{f(L.u(-ancho * .4, ancho * .3))}" r="{f(L.u(.6, 1.3))}" fill="{lt(col, .5)}" opacity=".6"/>'
    s += brillo(0, -ancho * 0.22, largo * 0.35, ancho * 0.08, 0.45, 0)
    s += f'<rect x="{f(largo / 2 - 4)}" y="{f(-ancho * .16)}" width="10" height="{f(ancho * .32)}" rx="2" fill="{tallo_col}"/>'
    return s + "</g>"


def p_zucchini(L):
    L.sombra(100, 160, 85)
    return (alargado(L, 95, 110, 140, 30, -12, "#5f8f3a", rayas=4, col_raya="#c7dca0")
            + alargado(L, 105, 135, 150, 32, -4, "#6d9c45", rayas=4, col_raya="#d2e4ae"))


def p_pepino(L):
    L.sombra(100, 160, 85)
    return (alargado(L, 95, 108, 135, 34, -14, "#2f5a1e", rayas=2, col_raya="#7ca35a", granos=25)
            + alargado(L, 105, 136, 145, 36, -3, "#386a24", rayas=2, col_raya="#86ad60", granos=25))


def p_mini_pepinillos(L):
    L.sombra(100, 165, 85)
    s = ""
    for i, (x, y, a) in enumerate([(70, 95, -70), (95, 92, -80), (122, 95, -100), (82, 125, -10), (118, 130, 8), (100, 150, -4)]):
        s += alargado(L, x, y, 70, 20, a, "#3f7228" if i % 2 else "#4a7f2e", rayas=2, col_raya="#a6c47e", granos=14)
    return s


def p_berenjena(L):
    L.sombra(100, 165, 85)
    s = ""
    for cx, cy, ang, esc in [(78, 112, -25, .9), (120, 118, 18, 1.0)]:
        g = volumen(L, "#3a1440", 0.35, 0.55)
        s += f'<g transform="translate({cx},{cy}) rotate({ang}) scale({esc})">'
        s += f'<path d="M0,-55 C18,-55 20,-25 26,0 C34,30 22,55 0,55 C-22,55 -34,30 -26,0 C-20,-25 -18,-55 0,-55Z" fill="{g}"/>'
        s += brillo(-12, 5, 6, 28, 0.5, 8)
        s += f'<g transform="translate(0,-48)">'
        for a in (-60, -25, 25, 60, 0):
            s += hoja(L, 0, 0, 22, 7, a + 180, "#4c6b2a", nervio=False)
        s += '<rect x="-4" y="-22" width="8" height="18" rx="3" fill="#5b7a34"/></g></g>'
    return s


def p_brocoli(L):
    L.sombra(100, 172, 70)
    s = ('<path d="M88,172 C90,150 86,132 70,118 M112,172 C110,150 114,132 130,118 M92,172 C94,140 98,120 100,104 '
         'M108,172 C106,140 102,120 100,104" stroke="#9cbf6a" stroke-width="10" fill="none" stroke-linecap="round"/>')
    s += '<path d="M86,172 L114,172 L108,130 L92,130Z" fill="#a8c878"/>'
    flor = []
    for _ in range(26):
        a = L.u(math.pi, 2 * math.pi)
        rr = L.u(0, 1) ** 0.6
        flor.append((100 + math.cos(a) * 62 * rr, 108 + math.sin(a) * 52 * rr, L.u(14, 22)))
    for x, y, r in sorted(flor, key=lambda p: p[1]):
        s += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{volumen(L, "#2f5d22", .35, .5)}"/>'
        for _ in range(12):
            a, d = L.u(0, 6.3), L.u(0, r * .85)
            s += f'<circle cx="{f(x + math.cos(a) * d)}" cy="{f(y + math.sin(a) * d)}" r="{f(L.u(1.2, 2.6))}" fill="{L.r.choice(["#4f8a35", "#22471a", "#5f9a40"])}" opacity=".8"/>'
    return s


def p_coliflor(L):
    L.sombra(100, 172, 85)
    s = ""
    for a in (-75, -45, 45, 75, -100, 100):
        s += hoja(L, 100, 160, 70, 26, a, "#4c7d3a", base="#cfe0b8", col_nervio="#e6efd8", venas=5)
    bumps = []
    for _ in range(40):
        a = L.u(math.pi * 0.95, 2.05 * math.pi)
        rr = L.u(0, 1) ** 0.5
        bumps.append((100 + math.cos(a) * 55 * rr, 122 + math.sin(a) * 45 * rr, L.u(11, 17)))
    s += f'<ellipse cx="100" cy="118" rx="60" ry="46" fill="{volumen(L, "#efe3c0", .4, .25)}"/>'
    for x, y, r in sorted(bumps, key=lambda p: p[1]):
        s += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{volumen(L, "#f2e7c8", .5, .22)}"/>'
    for a in (-30, 30):
        s += hoja(L, 100, 172, 40, 24, a * 2.2, "#5b8c45", base="#d8e8c4", col_nervio="#eef4e4")
    return s


def chile(L, cx, cy, esc, col, rot):
    g = volumen(L, col, 0.45, 0.45)
    s = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({esc})">'
    s += (f'<path d="M-30,-30 C-38,-10 -40,25 -28,42 C-22,50 -14,44 -8,48 C-2,54 6,54 10,48 C16,44 24,50 30,40 '
          f'C42,22 38,-12 30,-30 C20,-42 -20,-42 -30,-30Z" fill="{g}"/>')
    s += f'<path d="M-6,-30 C-10,0 -8,30 -6,46" stroke="{dk(col, .3)}" stroke-width="2" fill="none" opacity=".4"/>'
    s += f'<path d="M14,-30 C18,0 16,30 12,44" stroke="{dk(col, .3)}" stroke-width="2" fill="none" opacity=".35"/>'
    s += brillo(-20, -5, 4, 22, 0.6, 5) + brillo(22, -8, 3, 14, 0.35, -5)
    s += '<path d="M0,-34 C-6,-34 -10,-42 -2,-44 C6,-46 10,-38 0,-34Z" fill="#3e6b25"/>'
    s += '<path d="M0,-42 C2,-52 8,-58 14,-60" stroke="#4f7d2f" stroke-width="5" fill="none" stroke-linecap="round"/>'
    return s + "</g>"


def p_chile_dulce(L):
    L.sombra(100, 168, 80)
    return chile(L, 72, 108, 0.95, "#3f8a2a", -12) + chile(L, 122, 116, 1.05, "#c62417", 10)


def p_mini_vainicas(L):
    L.sombra(100, 160, 85)
    s = ""
    for i in range(13):
        x, y = L.u(30, 70), L.u(70, 150)
        a = L.u(-30, 20)
        col = L.r.choice(["#3f8a2a", "#4a962f", "#367a24"])
        dx, dy = 120 * math.cos(math.radians(a)), 120 * math.sin(math.radians(a))
        s += (f'<path d="M{f(x)},{f(y)} q{f(dx / 2)},{f(dy / 2 - 12)} {f(dx * .9)},{f(dy * .9)}" stroke="{dk(col, .25)}" stroke-width="8" fill="none" stroke-linecap="round"/>'
              f'<path d="M{f(x)},{f(y)} q{f(dx / 2)},{f(dy / 2 - 12)} {f(dx * .9)},{f(dy * .9)}" stroke="{col}" stroke-width="6" fill="none" stroke-linecap="round"/>'
              f'<path d="M{f(x + 2)},{f(y - 1.5)} q{f(dx / 2)},{f(dy / 2 - 13)} {f(dx * .85)},{f(dy * .85 - 1.5)}" stroke="{lt(col, .5)}" stroke-width="1.2" fill="none" opacity=".7"/>')
    return s


def elote(L, cx, cy, ang, esc=1):
    s = f'<g transform="translate({cx},{cy}) rotate({ang}) scale({esc})">'
    s += hoja(L, -2, 62, 120, 26, -14, "#8aa94a", base="#c9d78f", nervio=False, curva=-.1)
    s += f'<path d="M0,-58 C20,-58 24,-20 24,10 C24,40 16,58 0,62 C-16,58 -24,40 -24,10 C-24,-20 -20,-58 0,-58Z" fill="{volumen(L, "#e9b52a", .3, .35)}"/>'
    for row in range(19):
        y = -52 + row * 6
        w = 22 * math.sin(math.pi * (row + 1.5) / 21) ** 0.4
        for k in range(-3, 4):
            x = k * w / 3.6
            sh = 1 - abs(k) / 5
            s += f'<rect x="{f(x - 2.6)}" y="{f(y - 2.6)}" width="5.2" height="5.4" rx="2" fill="{mix("#c98a12", "#ffd75a", sh)}"/>'
            s += f'<circle cx="{f(x - .8)}" cy="{f(y - 1)}" r=".9" fill="#fff6c8" opacity="{f(.5 * sh)}"/>'
    s += hoja(L, 2, 62, 118, 22, 12, "#79983c", base="#b9cc7c", nervio=False, curva=.1)
    s += '<rect x="-6" y="58" width="12" height="18" rx="3" fill="#8b9a4a"/>'
    return s + "</g>"


def p_elote(L):
    L.sombra(100, 170, 85)
    return elote(L, 78, 100, -30, .85) + elote(L, 118, 106, 25, .9)


def p_ayote_sazon(L):
    L.sombra(100, 168, 85)
    col = "#3f5a2a"
    s = f'<ellipse cx="95" cy="115" rx="70" ry="50" fill="{volumen(L, col, .3, .5)}"/>'
    L.defs.append('<clipPath id="cpa"><ellipse cx="95" cy="115" rx="70" ry="50"/></clipPath>')
    s += '<g clip-path="url(#cpa)">'
    for k in range(-3, 4):
        s += f'<ellipse cx="{95 + k * 19}" cy="115" rx="{f(14 + (3 - abs(k)) * 2)}" ry="{f(50 - abs(k) * 4)}" fill="none" stroke="{dk(col, .4)}" stroke-width="2" opacity=".45"/>'
    for _ in range(60):
        s += f'<circle cx="{f(L.u(35, 155))}" cy="{f(L.u(75, 155))}" r="{f(L.u(1, 3))}" fill="#9fb37a" opacity="{f(L.u(.15, .4))}"/>'
    s += '</g>'
    s += '<path d="M90,70 q-2,-12 6,-22 l8,4 q-6,8 -4,18Z" fill="#7a6a3a"/>'
    # tajada
    s += f'<path d="M120,165 C130,130 160,125 180,140 C175,160 150,172 120,165Z" fill="{volumen(L, "#f0952a", .4, .3)}"/>'
    s += '<path d="M120,165 C130,130 160,125 180,140" stroke="#3f5a2a" stroke-width="4" fill="none"/>'
    for i in range(7):
        s += f'<ellipse cx="{f(135 + i * 5)}" cy="{f(156 - i * 1.5)}" rx="2.4" ry="1.3" fill="#f7e2b0"/>'
    return s


def p_apio(L):
    L.sombra(100, 172, 60)
    s = ""
    for i in range(9):
        x = 80 + i * 5
        a = (i - 4) * 4
        top = 70 - abs(i - 4) * 3
        col = mix("#b9d58a", "#7fae4a", L.u(0, 1))
        s += f'<path d="M{x},172 C{x - 2},140 {x + a * .5},110 {x + a},{top}" stroke="{dk(col, .15)}" stroke-width="11" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x},172 C{x - 2},140 {x + a * .5},110 {x + a},{top}" stroke="{col}" stroke-width="8" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x - 1},170 C{x - 3},140 {x + a * .5 - 1},110 {x + a - 1},{top + 2}" stroke="{lt(col, .5)}" stroke-width="1" fill="none" opacity=".8"/>'
        for k in range(3):
            s += hoja(L, x + a, top + 4, L.u(18, 26), L.u(8, 11), L.u(-60, 60), "#4f8a2e", lobulo=.35, frec=2, venas=2)
    return s


def p_rabanos(L):
    L.sombra(100, 168, 85)
    s = ""
    for a in range(-50, 60, 14):
        s += hoja(L, 100, 105, L.u(50, 70), L.u(12, 16), a, "#4f8a2e", rizado=.08, peciolo=18, col_nervio="#c9a8b0")
    s += amarre(100, 108)
    for x, y, r in [(70, 138, 20), (130, 138, 20), (100, 145, 22), (84, 120, 17), (117, 121, 17)]:
        s += f'<path d="M{x},{y + r * .8} q2,12 -1,22" stroke="#f1e6e0" stroke-width="2" fill="none"/>'
        s += f'<path d="M{x},{y - r} L{100},{110}" stroke="#a24a58" stroke-width="3" opacity=".8"/>'
        s += bola(L, x, y, r, "#c3183b", glossy=.55)
        s += f'<ellipse cx="{x}" cy="{f(y + r * .75)}" rx="{f(r * .4)}" ry="{f(r * .25)}" fill="#f3e6e3" opacity=".9"/>'
    return s


def p_remolacha(L):
    L.sombra(100, 168, 75)
    s = ""
    for a in (-40, -20, 0, 20, 40):
        s += hoja(L, 100, 110, L.u(55, 70), 20, a, "#2f6a25", rizado=.07, peciolo=22, col_nervio="#b0254a", ancho_nervio=2.5)
    for x, y, r in [(80, 130, 26), (122, 135, 28)]:
        s += f'<path d="M{x},{y + r} q-3,16 4,30" stroke="#6b1a35" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x},{y - r} L100,112" stroke="#9c2348" stroke-width="5"/>'
        s += bola(L, x, y, r, "#6b1235", glossy=.4)
    return s


def cebolla(L, cx, cy, r, col, piel):
    g = volumen(L, col, .4, .45)
    s = f'<path d="M{cx},{cy - r * 1.35} C{cx + r * .25},{cy - r} {cx + r},{cy - r * .8} {cx + r},{cy} C{cx + r},{cy + r * .8} {cx + r * .5},{cy + r} {cx},{cy + r} C{cx - r * .5},{cy + r} {cx - r},{cy + r * .8} {cx - r},{cy} C{cx - r},{cy - r * .8} {cx - r * .25},{cy - r} {cx},{cy - r * 1.35}Z" fill="{g}"/>'
    for k in (-.6, -.3, 0, .3, .6):
        s += f'<path d="M{cx},{cy - r * 1.3} Q{f(cx + k * r * 2)},{cy} {cx},{cy + r}" stroke="{piel}" stroke-width="1" fill="none" opacity=".45"/>'
    s += brillo(cx - r * .4, cy - r * .3, r * .18, r * .35, .45, 10)
    s += f'<path d="M{cx},{cy - r * 1.3} l{f(L.u(-3, 3))},-8" stroke="{piel}" stroke-width="3" stroke-linecap="round"/>'
    for k in range(6):
        s += f'<path d="M{cx},{cy + r} l{f(L.u(-6, 6))},{f(L.u(4, 8))}" stroke="#d8c9a8" stroke-width=".8"/>'
    return s


def p_cebolla_morada(L):
    L.sombra(100, 168, 80)
    return cebolla(L, 70, 122, 32, "#7d2150", "#4a0f2c") + cebolla(L, 128, 120, 34, "#8a2458", "#4a0f2c") + cebolla(L, 100, 138, 30, "#922a5e", "#4a0f2c")


def p_cebolla_blanca(L):
    L.sombra(100, 168, 80)
    return cebolla(L, 70, 122, 32, "#ece3cc", "#b8a67a") + cebolla(L, 128, 120, 34, "#f1e9d4", "#b8a67a") + cebolla(L, 100, 138, 30, "#e9dfc4", "#b8a67a")


def p_cebollin(L):
    L.sombra(100, 172, 70)
    s = ""
    for i in range(7):
        x = 82 + i * 6
        a = (i - 3) * 9 + L.u(-4, 4)
        tx, ty = x + a * 1.6, 28 + abs(i - 3) * 6
        s += f'<path d="M{x},150 C{x},110 {f((x + tx) / 2)},80 {f(tx)},{f(ty)}" stroke="#2f6a25" stroke-width="7" fill="none" stroke-linecap="round"/>'
        s += f'<path d="M{x - 1.5},150 C{x - 1.5},110 {f((x + tx) / 2 - 1.5)},80 {f(tx - 1)},{f(ty + 2)}" stroke="#6fa848" stroke-width="2" fill="none" opacity=".7"/>'
        s += f'<path d="M{x},168 L{x},132" stroke="{mix("#f3efe2", "#cfe0b0", .3)}" stroke-width="10" stroke-linecap="round"/>'
        s += f'<path d="M{x},132 L{x},115" stroke="#a6c87a" stroke-width="8" stroke-linecap="round"/>'
        for k in range(4):
            s += f'<path d="M{x},172 l{f(L.u(-5, 5))},{f(L.u(3, 7))}" stroke="#d6cbb0" stroke-width=".8"/>'
    return s


def p_palmito(L):
    L.sombra(100, 168, 85)
    s = ""
    for x, y, a in [(60, 140, -5), (100, 145, 3), (140, 140, -2), (80, 112, 2), (120, 112, -4)]:
        s += f'<g transform="translate({x},{y}) rotate({a})">'
        s += f'<rect x="-38" y="-14" width="76" height="28" rx="5" fill="{L.lg([(0, "#d9cfb0"), (.3, "#fbf6e6"), (1, "#c9bd98")])}"/>'
        for k in range(4):
            s += f'<path d="M{-30 + k * 18},-13 v26" stroke="#d5c9a5" stroke-width=".8" opacity=".6"/>'
        s += f'<ellipse cx="36" cy="0" rx="7" ry="14" fill="#f4eed9"/>'
        for rr in (11, 8, 5, 2.5):
            s += f'<ellipse cx="36" cy="0" rx="{f(rr * .5)}" ry="{rr}" fill="none" stroke="#d8cca8" stroke-width=".8"/>'
        s += "</g>"
    return s


# ---------- lechugas y hojas
def roseta(L, cx, cy, n, largo, ancho, col, base, abanico=85, **kw):
    s = ""
    capas = [(1.0, 0), (0.82, 1), (0.62, 2)]
    for esc, capa in capas:
        for i in range(n):
            a = -abanico + 2 * abanico * i / max(1, n - 1) + L.u(-6, 6)
            c = mix(col, base, capa * .18)
            s += hoja(L, cx, cy, largo * esc * L.u(.9, 1.05), ancho * esc, a * (1 - capa * .25), c, base=base, **kw)
    return s


def p_lechuga_romana(L):
    L.sombra(100, 172, 60)
    s = ""
    for i, a in enumerate([-28, 26, -18, 16, -8, 8, 0]):
        col = mix("#3d7a22", "#9bcf5a", i / 6)
        s += hoja(L, 100 + a * .3, 172, L.u(130, 145), 30 - i, a, col, base="#eef3d0", rizado=.06, frec=7, col_nervio="#f4f6e0", ancho_nervio=5, venas=6)
    return s


def p_lechuga_gourmet_roble_morado(L):
    L.sombra(100, 170, 80)
    return roseta(L, 100, 165, 7, 85, 26, "#6b1e30", "#9cc65a", lobulo=.45, frec=5, venas=3, col_nervio="#d9e6b0")


def p_lechuga_gourmet_roble_verde(L):
    L.sombra(100, 170, 80)
    return roseta(L, 100, 165, 7, 85, 26, "#4e9a28", "#d6ea9c", lobulo=.45, frec=5, venas=3, col_nervio="#eef6d4")


def p_lechuga_gourmet_americana(L):
    L.sombra(100, 170, 80)
    return roseta(L, 100, 165, 7, 82, 34, "#6fb532", "#e2f0b4", rizado=.16, frec=9, venas=4, col_nervio="#f2f8de")


def p_lechuga_gourmet_arrepollada(L):
    L.sombra(100, 168, 75)
    s = bola(L, 100, 112, 58, "#a9d36a", 52, glossy=.3, luz=.5, osc=.35)
    for k, (a, w) in enumerate([(-50, 32), (40, 34), (-10, 38), (75, 24), (-80, 24)]):
        s += hoja(L, 100 + a * .2, 168, 92, w, a * .55, "#9fcc5c", base="#e9f4c8", col_nervio="#f3f9df", rizado=.05, frec=4, venas=5, punta=.6)
    return s


def manojo(L, cx, cy, n, largo, ancho, col, abanico=40, pecio=40, col_pec=None, **kw):
    s = ""
    hojas = []
    for i in range(n):
        a = -abanico + 2 * abanico * i / max(1, n - 1) + L.u(-5, 5)
        hojas.append((abs(a), a))
    for _, a in sorted(hojas, reverse=True):
        s += hoja(L, cx, cy, largo * L.u(.85, 1.05), ancho * L.u(.9, 1.1), a, mix(col, dk(col, .2), L.u(0, 1)),
                  peciolo=pecio, col_nervio=col_pec, **kw)
    s += amarre(cx, cy - 6)
    return s


def p_espinaca(L):
    L.sombra(100, 172, 50)
    return manojo(L, 100, 172, 9, 75, 28, "#2f6a22", pecio=50, col_pec="#8fbf5a", punta=.55, venas=4)


def p_espinaca_americana(L):
    L.sombra(100, 172, 50)
    return manojo(L, 100, 172, 9, 70, 30, "#285c1d", pecio=48, col_pec="#9ac667", punta=.5, rizado=.08, frec=8, venas=5)


def p_kale(L):
    L.sombra(100, 172, 50)
    return manojo(L, 100, 172, 7, 120, 26, "#2f5a2c", abanico=30, pecio=20, col_pec="#a8c48a", rizado=.22, frec=11, venas=6)


def p_kale_morado(L):
    L.sombra(100, 172, 50)
    return manojo(L, 100, 172, 7, 120, 26, "#4b2a55", abanico=30, pecio=20, col_pec="#9a5aa0", rizado=.22, frec=11, venas=6)


def p_arugula(L):
    L.sombra(100, 172, 50)
    return manojo(L, 100, 172, 11, 95, 18, "#3f7f25", abanico=35, pecio=40, col_pec="#9cc070", lobulo=.55, frec=4, venas=3)


def p_acelga(L):
    L.sombra(100, 172, 50)
    s = ""
    for i, (a, c) in enumerate([(-30, "#d43a2a"), (25, "#f0c030"), (-10, "#f4f1e4"), (10, "#c8283a")]):
        s += hoja(L, 100, 172, 72, 27, a * .8, "#2f6a22", peciolo=45, col_nervio=c, ancho_nervio=6, rizado=.06, frec=6, venas=5)
    s += amarre(100, 160)
    return s


def p_bok_choy(L):
    L.sombra(100, 172, 75)
    s = ""
    for cx, rot in [(78, -14), (124, 14)]:
        s += f'<g transform="rotate({rot} {cx} 170)">'
        for a in (-16, 16, -8, 8, 0):
            s += hoja(L, cx, 170, 50, 19, a, "#2e6a24", peciolo=52, col_nervio="#eef3df", ancho_nervio=10, punta=.55, venas=3)
        s += "</g>"
    return s


def p_mostaza_china(L):
    L.sombra(100, 172, 60)
    s = ""
    for i, a in enumerate([-18, 18, -10, 10, -3, 3]):
        col = mix("#8fbf4a", "#e2edb0", i / 6)
        s += hoja(L, 100 + a * .5, 172, 140, 34, a * .6, col, base="#f6f5e2", col_nervio="#fbfaf0", ancho_nervio=9, rizado=.1, frec=9, venas=7, punta=.45)
    return s


# ---------- raíces
def p_mini_papas(L):
    L.sombra(100, 168, 85)
    s = ""
    for x, y, rx in sorted([(60, 140, 24), (100, 146, 26), (140, 140, 23), (78, 115, 22), (122, 117, 23), (100, 96, 20)], key=lambda p: p[1]):
        s += blob(L, x, y, rx, rx * .8, "#d2ad6e", aspereza=.12, n=9, rot=L.u(0, 90), luz=.35, osc=.4)
        for _ in range(4):
            s += f'<ellipse cx="{f(x + L.u(-rx * .6, rx * .6))}" cy="{f(y + L.u(-rx * .5, rx * .5))}" rx="1.6" ry="1" fill="#8a6a3a" opacity=".6"/>'
    return s


def p_mini_zanahoria(L):
    L.sombra(100, 165, 85)
    s = ""
    for i, (x, y, a) in enumerate([(70, 100, 60), (100, 92, 80), (130, 100, 110), (65, 132, 15), (100, 130, -5), (135, 134, 170), (95, 150, 5)]):
        g = L.lg([(0, "#c85a10"), (.35, "#ff9a3a"), (1, "#c85a10")])
        s += f'<g transform="translate({x},{y}) rotate({a})"><path d="M-32,-7 C-20,-9 20,-6 32,-2 C34,0 34,1 32,2 C20,6 -20,9 -32,7 C-36,6 -36,-6 -32,-7Z" fill="{g}"/>'
        for k in range(5):
            s += f'<path d="M{-24 + k * 11},-5 q1,5 0,10" stroke="#b5500e" stroke-width=".8" fill="none" opacity=".5"/>'
        s += brillo(-5, -3.5, 16, 1.2, .5, 0) + "</g>"
    return s


def p_camote_zanahoria(L):
    L.sombra(100, 165, 85)
    s = blob(L, 82, 112, 58, 26, "#a8502e", aspereza=.1, n=10, rot=-20, glossy=.2)
    s += blob(L, 112, 132, 56, 24, "#b55a33", aspereza=.1, n=10, rot=8, glossy=.2)
    for cx, cy in [(150, 150)]:
        s += f'<ellipse cx="{cx}" cy="{cy}" rx="24" ry="20" fill="#a8502e"/>'
        s += f'<ellipse cx="{cx}" cy="{cy - 1}" rx="21" ry="17" fill="{volumen(L, "#f39a2e", .45, .2)}"/>'
    return s


def rizoma(L, cx, cy, col, interior):
    s = ""
    dedos = [(cx - 30, cy, 34, 12, -10), (cx + 10, cy - 8, 30, 11, -40), (cx + 20, cy + 10, 32, 12, 20), (cx - 10, cy + 14, 26, 10, 60), (cx + 40, cy - 2, 22, 9, 10)]
    for x, y, rx, ry, rot in dedos:
        s += blob(L, x, y, rx, ry, col, aspereza=.08, n=10, rot=rot, luz=.3)
        for k in range(4):
            off = -rx * .6 + k * rx * .4
            ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            px, py = x + off * ca, y + off * sa
            s += f'<path d="M{f(px - sa * ry * .8)},{f(py + ca * ry * .8)} L{f(px + sa * ry * .8)},{f(py - ca * ry * .8)}" stroke="{dk(col, .3)}" stroke-width=".9" opacity=".5"/>'
    if interior:
        s += f'<ellipse cx="{cx + 60}" cy="{cy + 30}" rx="13" ry="11" fill="{dk(col, .1)}"/><ellipse cx="{cx + 60}" cy="{cy + 29}" rx="11" ry="9" fill="{volumen(L, interior, .4, .2)}"/>'
    return s


def p_curcuma(L):
    L.sombra(100, 160, 80)
    return rizoma(L, 85, 115, "#b8732e", "#f08a12")


def p_jengibre(L):
    L.sombra(100, 160, 80)
    return rizoma(L, 85, 115, "#d6b07a", "#f3e2a0")


def ajo(L, cx, cy, r):
    s = ""
    for k in range(-2, 3):
        w = r * (1 - abs(k) * .18)
        s += f'<path d="M{cx},{cy - r * 1.1} C{f(cx + k * r * .35 + w * .3)},{cy - r * .7} {f(cx + k * r * .5 + w * .35)},{cy + r * .5} {f(cx + k * r * .4)},{cy + r * .85} C{f(cx + k * r * .4 - w * .3)},{cy + r * .5} {f(cx + k * r * .5 - w * .4)},{cy - r * .4} {cx},{cy - r * 1.1}Z" fill="{volumen(L, mix("#f6f1e4", "#e8d6dc", L.u(0, .6)), .5, .2)}" stroke="#d9cdb8" stroke-width=".6"/>'
    s += f'<path d="M{cx},{cy - r * 1.1} l{f(L.u(-2, 2))},-10" stroke="#e6dcc6" stroke-width="3" stroke-linecap="round"/>'
    for k in range(7):
        s += f'<path d="M{cx},{cy + r * .85} l{f(L.u(-6, 6))},{f(L.u(3, 7))}" stroke="#cdbf9e" stroke-width=".8"/>'
    return s


def p_ajo_criollo(L):
    L.sombra(100, 168, 80)
    return ajo(L, 70, 128, 30) + ajo(L, 130, 128, 30) + ajo(L, 100, 140, 32)


# ---------- hierbas
def ramita(L, x1, y1, x2, y2, col_tallo, hoja_fn, pares=5, w=1.6, curva=0):
    s = tallo(x1, y1, x2, y2, col_tallo, w, curva)
    for k in range(pares):
        t = 0.25 + 0.75 * k / max(1, pares - 1)
        mx, my = (x1 + x2) / 2 + curva, (y1 + y2) / 2
        px = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * mx + t * t * x2
        py = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * my + t * t * y2
        ang = math.degrees(math.atan2(x2 - x1, -(y2 - y1)))
        esc = 1.1 - t * .45
        for sgn in (1, -1):
            s += hoja_fn(px, py, ang + sgn * L.u(35, 60), esc)
    s += hoja_fn(x2, y2, math.degrees(math.atan2(x2 - x1, -(y2 - y1))), .7)
    return s


def hierba(L, hoja_fn, n=5, alto=110, col_tallo="#5c8a3a", pares=5, abanico=28, w=1.6):
    L.sombra(100, 172, 45)
    s = ""
    for i in range(n):
        a = math.radians(-abanico + 2 * abanico * i / max(1, n - 1) + L.u(-5, 5))
        h = alto * L.u(.85, 1.05)
        s += ramita(L, 100, 170, 100 + math.sin(a) * h, 170 - math.cos(a) * h, col_tallo, hoja_fn, pares, w, L.u(-8, 8))
    return s + amarre(100, 158)


def p_albahaca(L):
    return hierba(L, lambda x, y, a, e: hoja(L, x, y, 30 * e, 12 * e, a, "#3f8f2a", base="#6fb648", punta=.6, venas=3, curva=.05), n=4, pares=4, alto=100)


def p_culantro(L):
    return hierba(L, lambda x, y, a, e: hoja(L, x, y, 15 * e, 9 * e, a, "#3f8a2a", lobulo=.35, frec=2.5, venas=1, punta=.5), n=7, pares=4, col_tallo="#6c9c45", w=1.2)


def p_perejil_italiano(L):
    return hierba(L, lambda x, y, a, e: hoja(L, x, y, 18 * e, 8 * e, a, "#2c6e22", lobulo=.4, frec=3, venas=1, punta=.6), n=7, pares=4, col_tallo="#5d8f3a", w=1.3)


def p_perejil_crespo(L):
    def bola_rizada(x, y, a, e):
        s = ""
        for _ in range(14):
            s += f'<circle cx="{f(x + L.u(-8, 8) * e)}" cy="{f(y + L.u(-8, 8) * e)}" r="{f(L.u(3.5, 6) * e)}" fill="{volumen(L, L.r.choice(["#2f7a24", "#3a8a2c", "#24661c"]), .35, .4)}"/>'
        return s
    return hierba(L, bola_rizada, n=7, pares=3, alto=105, w=1.4)


def p_romero(L):
    agujas = lambda x, y, a, e: hoja(L, x, y, 16 * e, 2.2 * e, a, "#3f5f3a", base="#7e9a78", nervio=False, punta=.6)
    return hierba(L, agujas, n=4, pares=12, alto=120, col_tallo="#7a6a4a", abanico=18, w=1.8)


def p_tomillo(L):
    hojita = lambda x, y, a, e: hoja(L, x, y, 6 * e, 2.4 * e, a, "#5d7a4a", base="#8aa178", nervio=False)
    return hierba(L, hojita, n=9, pares=10, alto=110, col_tallo="#8a6a4a", abanico=30, w=1)


def p_oregano(L):
    hojita = lambda x, y, a, e: hoja(L, x, y, 12 * e, 7 * e, a, "#5c8a3e", base="#8fb070", punta=.55, venas=1)
    return hierba(L, hojita, n=5, pares=6, alto=105, col_tallo="#6e8a4a", w=1.3)


def p_eneldo(L):
    L.sombra(100, 172, 45)
    s = ""
    for i in range(6):
        a = math.radians(-26 + 52 * i / 5 + L.u(-4, 4))
        tx, ty = 100 + math.sin(a) * 120, 170 - math.cos(a) * 120
        s += tallo(100, 170, tx, ty, "#5f8a4a", 1.6, L.u(-6, 6))
        for k in range(10):
            t = .3 + .7 * k / 9
            px, py = 100 + (tx - 100) * t, 170 + (ty - 170) * t
            for _ in range(5):
                aa = L.u(0, 6.3)
                ll = L.u(6, 14) * (1.2 - t * .5)
                s += f'<path d="M{f(px)},{f(py)} q{f(math.cos(aa) * ll * .5)},{f(math.sin(aa) * ll * .3 - 3)} {f(math.cos(aa) * ll)},{f(math.sin(aa) * ll - 4)}" stroke="{L.r.choice(["#4f7f3a", "#6a9a50", "#3d6b2c"])}" stroke-width=".9" fill="none"/>'
    return s + amarre(100, 158)


def p_ciboulette(L):
    L.sombra(100, 172, 45)
    s = ""
    for i in range(22):
        x = 92 + i * .75
        a = (i - 11) * 2.3 + L.u(-2, 2)
        tx = x + a * 2.2
        col = L.r.choice(["#2f6a24", "#3a7a2c", "#285e1f"])
        s += f'<path d="M{f(x)},170 Q{f(x + a * .5)},100 {f(tx)},{f(30 + abs(i - 11) * 2 + L.u(-4, 4))}" stroke="{col}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    return s + amarre(100, 150, 18)


# ---------- hongos
def p_hongo_ostra_grande(L):
    L.sombra(100, 168, 80)
    s = ""
    for i, (x, y, r, a) in enumerate([(70, 118, 42, -25), (128, 114, 44, 25), (100, 136, 46, 0), (85, 92, 32, -10), (118, 90, 30, 12)]):
        col = mix("#cfc6b4", "#a89f8e", L.u(0, 1))
        pts = []
        for k in range(15):
            t = math.pi + math.pi * k / 14
            rr = r * (1 + .07 * math.sin(k * 2.1))
            pts.append((math.cos(t) * rr, math.sin(t) * rr * .75))
        pts += [(r * .15, 6), (-r * .15, 6)]
        s += f'<g transform="translate({x},{y}) rotate({a})"><path d="{curva_cerrada(pts)}" fill="{L.rg([(0, "#efeadf"), (.6, col), (1, dk(col, .3))], .5, .9, .9)}"/>'
        for k in range(14):
            t = math.pi + math.pi * (k + .5) / 14
            s += f'<path d="M0,4 L{f(math.cos(t) * r * .92)},{f(math.sin(t) * r * .7)}" stroke="#8f8676" stroke-width=".6" opacity=".55"/>'
        s += "</g>"
    return s


def champi(L, cx, cy, r, col, pie="#efe8da", rot=0, plano=False):
    s = f'<g transform="translate({cx},{cy}) rotate({rot})">'
    s += f'<path d="M{-r * .32},0 C{-r * .3},{r * .5} {-r * .38},{r * .8} {-r * .3},{r * .9} L{r * .3},{r * .9} C{r * .38},{r * .8} {r * .3},{r * .5} {r * .32},0Z" fill="{L.lg([(0, dk(pie, .15)), (.4, lt(pie, .3)), (1, dk(pie, .2))], 0, 0, 1, 0)}"/>'
    alto = r * (.45 if plano else .8)
    s += f'<path d="M{-r},0 C{-r},{-alto * 1.2} {r},{-alto * 1.2} {r},0 C{r * .6},{r * .18} {-r * .6},{r * .18} {-r},0Z" fill="{volumen(L, col, .4, .4, .4, .2)}"/>'
    s += brillo(-r * .35, -alto * .55, r * .3, r * .1, .45, -15)
    return s + "</g>"


def p_hongo_crimini(L):
    L.sombra(100, 168, 80)
    return champi(L, 70, 120, 30, "#8a5a3a") + champi(L, 130, 118, 32, "#7a4e30") + champi(L, 100, 132, 34, "#94633f")


def p_champinon(L):
    L.sombra(100, 168, 80)
    return champi(L, 70, 120, 30, "#efeadf") + champi(L, 130, 118, 32, "#f1ece1") + champi(L, 100, 132, 34, "#ede7da")


def p_hongo_portobello(L):
    L.sombra(100, 168, 85)
    s = champi(L, 72, 115, 46, "#6e4a30", plano=True)
    # uno volteado mostrando laminillas
    s += '<g transform="translate(130,135) rotate(-15)">'
    s += f'<ellipse cx="0" cy="0" rx="44" ry="26" fill="#7a5638"/><ellipse cx="0" cy="-2" rx="40" ry="22" fill="{volumen(L, "#4a3324", .3, .3, .5, .5)}"/>'
    for k in range(40):
        t = 2 * math.pi * k / 40
        s += f'<path d="M0,-2 L{f(math.cos(t) * 39)},{f(math.sin(t) * 21 - 2)}" stroke="#2c1d14" stroke-width=".7" opacity=".7"/>'
    s += '<ellipse cx="0" cy="-2" rx="9" ry="6" fill="#d9cdb6"/></g>'
    return s


# ---------- frutas
def fresa(L, cx, cy, esc, rot):
    s = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({esc})">'
    s += f'<path d="M0,40 C-18,30 -30,6 -28,-14 C-26,-30 -12,-34 0,-30 C12,-34 26,-30 28,-14 C30,6 18,30 0,40Z" fill="{volumen(L, "#d81e2a", .45, .4)}"/>'
    for row in range(7):
        y = -24 + row * 9
        w = 24 * (1 - (row / 7) ** 1.4)
        n = max(2, int(w / 5))
        for k in range(n):
            x = -w + 2 * w * (k + .5 + (row % 2) * .3) / n
            if abs(x) < w:
                s += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="1" ry="1.6" fill="#f7d65a"/><ellipse cx="{f(x)}" cy="{f(y + 1.2)}" rx="1.3" ry=".9" fill="#a8121e" opacity=".4"/>'
    s += brillo(-12, -12, 5, 10, .5, 20)
    for a in (-80, -40, 0, 40, 80, 180):
        s += hoja(L, 0, -30, 16, 6, a + 180 if a == 180 else a, "#3f8a25", nervio=False, punta=.9)
    s += '<path d="M0,-30 l2,-12" stroke="#4f7d2f" stroke-width="2.5" stroke-linecap="round"/></g>'
    return s


def p_fresa(L):
    L.sombra(100, 168, 80)
    return fresa(L, 68, 118, .95, -20) + fresa(L, 132, 116, .95, 18) + fresa(L, 100, 128, 1.05, 0)


def p_arandanos(L):
    L.sombra(100, 168, 85)
    s = ""
    pos = [(L.u(45, 155), L.u(95, 150)) for _ in range(20)]
    for x, y in sorted(pos, key=lambda p: p[1]):
        r = L.u(12, 15)
        s += bola(L, x, y, r, "#2f3f73", glossy=.25, luz=.35, osc=.5)
        s += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#b8c4dc" opacity=".22"/>'
        cx, cy = x + L.u(-3, 3), y - r * .45
        s += f'<path d="M{f(cx - 3)},{f(cy)} l3,-2.5 l3,2.5 l-1.2,3 h-3.6Z" fill="#1c2340"/>'
    return s


def mora(L, cx, cy, esc, rot):
    s = f'<g transform="translate({cx},{cy}) rotate({rot}) scale({esc})">'
    pts = []
    for row in range(6):
        y = -22 + row * 9
        w = 16 * math.sin(math.pi * (row + .6) / 6.2)
        n = max(2, int(w / 4.5) + 1)
        for k in range(n):
            pts.append((-w + 2 * w * (k + .5) / n, y))
    for x, y in sorted(pts, key=lambda p: p[1]):
        s += bola(L, x, y, 5.2, "#2a0e22", glossy=.7, luz=.5, osc=.5)
    return s + "</g>"


def p_moras(L):
    L.sombra(100, 165, 75)
    s = ""
    for x, y, a in [(60, 128, -30), (140, 125, 25), (100, 140, 0), (78, 92, -10), (124, 92, 10)]:
        s += mora(L, x, y, .9, a)
    return s


def p_ciruelas(L):
    L.sombra(100, 168, 85)
    s = ""
    for x, y, r in sorted([(68, 128, 30), (132, 126, 30), (100, 140, 32), (100, 100, 28)], key=lambda p: p[1]):
        s += bola(L, x, y, r, "#7a1832", r * .95, glossy=.35, luz=.4, osc=.5)
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c8a8c8" opacity=".15"/>'
        s += f'<path d="M{x},{y - r * .9} Q{x + r * .25},{y} {x + r * .1},{y + r * .9}" stroke="#4a0c1e" stroke-width="1.2" fill="none" opacity=".4"/>'
        s += f'<path d="M{x},{y - r * .9} l1,-7" stroke="#6b5a3a" stroke-width="2" stroke-linecap="round"/>'
    return s


def p_uchuva(L):
    L.sombra(100, 165, 80)
    s = ""
    # cáscara abierta
    for a in (-60, -20, 20, 60):
        s += hoja(L, 70, 112, 48, 18, a + 180, "#d8c48a", base="#e9dcae", col_nervio="#b9a46a", venas=3, punta=.7)
    for x, y, r in [(70, 110, 16), (120, 130, 17), (148, 120, 15), (98, 140, 16)]:
        s += bola(L, x, y, r, "#f2a21c", glossy=.6, luz=.5, osc=.35)
    # una cerrada
    s += f'<path d="M140,70 C160,78 165,100 150,118 C140,104 128,96 124,84 C126,76 132,72 140,70Z" fill="{volumen(L, "#d9c58c", .35, .3)}"/>'
    s += '<path d="M140,70 C146,88 148,104 150,118 M140,70 C134,84 130,92 124,84" stroke="#b39e64" stroke-width="1" fill="none"/>'
    return s


def manzana(L, cx, cy, r, rot=0):
    s = f'<g transform="translate({cx},{cy}) rotate({rot})">'
    s += (f'<path d="M0,{-r * .7} C{r * .5},{-r * 1.05} {r * 1.05},{-r * .8} {r * 1.02},{-r * .05} C{r},{r * .6} {r * .55},{r} {r * .2},{r * .95} '
          f'C{r * .08},{r * .92} {-r * .08},{r * .92} {-r * .2},{r * .95} C{-r * .55},{r} {-r},{r * .6} {-r * 1.02},{-r * .05} '
          f'C{-r * 1.05},{-r * .8} {-r * .5},{-r * 1.05} 0,{-r * .7}Z" fill="{L.rg([(0, "#f4d06a"), (.35, "#e0452a"), (.75, "#b8202a"), (1, "#6a1018")], .35, .3, .8)}"/>')
    for k in range(9):
        x = L.u(-r * .8, r * .8)
        s += f'<path d="M{f(x)},{f(-r * .6)} q{f(L.u(-4, 4))},{f(r * .6)} {f(L.u(-3, 3))},{f(r * 1.3)}" stroke="#f0b040" stroke-width="1.2" fill="none" opacity=".25"/>'
    s += brillo(-r * .45, -r * .35, r * .18, r * .3, .55, 15)
    s += f'<path d="M0,{-r * .7} q2,{-r * .3} 6,{-r * .45}" stroke="#5a4028" stroke-width="3" fill="none" stroke-linecap="round"/>'
    s += hoja(L, 3, -r * .95, r * .5, r * .18, 55, "#4f8a2a", venas=2)
    return s + "</g>"


def p_manzana_tica(L):
    L.sombra(100, 168, 85)
    s = manzana(L, 72, 118, 36, -8) + manzana(L, 126, 124, 38, 6)
    return s


def p_mandarina(L):
    L.sombra(100, 168, 85)
    s = ""
    for x, y, r in [(72, 122, 36), (128, 126, 38)]:
        s += bola(L, x, y, r, "#f08418", r * .88, glossy=.4, luz=.45, osc=.4)
        for _ in range(55):
            a, d = L.u(0, 6.3), L.u(0, r * .9)
            s += f'<circle cx="{f(x + math.cos(a) * d)}" cy="{f(y + math.sin(a) * d * .88)}" r=".8" fill="#c45a08" opacity=".35"/>'
    s += f'<circle cx="128" cy="92" r="2.5" fill="#6b7a2a"/>'
    s += hoja(L, 128, 92, 34, 12, 40, "#2f6a22", venas=4)
    s += hoja(L, 128, 92, 28, 10, -20, "#3a7a28", venas=3)
    return s


def banano(L, x, y, ang, largo):
    s = f'<g transform="translate({x},{y}) rotate({ang})">'
    g = L.lg([(0, "#c99a10"), (.3, "#ffe066"), (.6, "#f7d23a"), (1, "#b9860c")], 0, 0, 1, 0)
    s += f'<path d="M0,0 C-14,-{largo * .3} -12,-{largo * .75} 4,-{largo} C10,-{largo * .75} 12,-{largo * .3} 6,0Z" fill="{g}"/>'
    s += f'<path d="M3,0 C-6,-{largo * .3} -4,-{largo * .75} 6,-{largo * .98}" stroke="#d1a520" stroke-width="1" fill="none" opacity=".6"/>'
    s += f'<path d="M4,-{largo} l1,-4" stroke="#4a3a1a" stroke-width="3" stroke-linecap="round"/>'
    return s + "</g>"


def p_bananita(L):
    L.sombra(100, 168, 75)
    s = ""
    for a in (-50, -28, -8, 12, 32, 52):
        s += banano(L, 100, 160, a, 85)
    s += '<path d="M92,170 L108,170 L104,152 L96,152Z" fill="#7a8a3a"/><rect x="94" y="164" width="12" height="8" rx="2" fill="#5a4a2a"/>'
    return s


def p_papaya(L):
    L.sombra(100, 168, 85)
    s = f'<g transform="translate(80,110) rotate(-25)"><ellipse rx="34" ry="62" fill="{L.rg([(0, "#ffd06a"), (.5, "#f39a2a"), (.85, "#a4b03a"), (1, "#5a7a2a")], .4, .35, .75)}"/>'
    s += brillo(-14, -20, 6, 22, .45, 0) + '</g>'
    s += '<g transform="translate(132,132) rotate(15)">'
    s += '<ellipse rx="36" ry="30" fill="#7aa03a"/><ellipse rx="33" ry="27" fill="#f6a55a"/>'
    s += f'<ellipse rx="31" ry="25" fill="{volumen(L, "#f58a4a", .3, .2, .5, .5)}"/><ellipse rx="15" ry="12" fill="#e06a3a"/>'
    for _ in range(45):
        a, d = L.u(0, 6.3), L.u(0, 1) ** .5
        s += bola(L, math.cos(a) * 12 * d, math.sin(a) * 9 * d, 2.4, "#1a1410", glossy=.6, luz=.3)
    s += "</g>"
    return s


def p_pina(L):
    L.sombra(100, 172, 50)
    s = ""
    for i in range(13):
        a = -55 + 110 * i / 12
        s += hoja(L, 100, 85, L.u(50, 70) * (1 - abs(a) / 150), 7, a, "#3f6f4a", base="#6f9a6a", nervio=False, punta=.9, curva=L.u(-.1, .1))
    s += '<clipPath id="cpp"><ellipse cx="100" cy="125" rx="40" ry="50"/></clipPath>'
    s += f'<ellipse cx="100" cy="125" rx="40" ry="50" fill="{volumen(L, "#d39a2a", .35, .5)}"/><g clip-path="url(#cpp)">'
    for row in range(-6, 7):
        for col in range(-5, 6):
            x = 100 + col * 12 + (row % 2) * 6
            y = 125 + row * 9
            d = math.hypot((x - 100) / 40, (y - 125) / 50)
            if d > 1.05:
                continue
            c = mix("#f2c040", "#7a5a1a", min(1, d * .8))
            s += f'<path d="M{x},{y - 6} L{x + 6},{y} L{x},{y + 6} L{x - 6},{y}Z" fill="{c}" stroke="#6a4a14" stroke-width=".8"/>'
            s += f'<circle cx="{x}" cy="{y}" r="1.1" fill="#4a3a14"/>'
    s += f'</g><ellipse cx="100" cy="125" rx="40" ry="50" fill="{L.rg([(0, "#fff"), (.4, "#fff"), (1, "#000")], .35, .3, .8)}" opacity=".25"/>'
    return s


def p_aguacate_nacional(L):
    L.sombra(100, 168, 85)
    s = '<g transform="translate(76,116) rotate(-15)">'
    s += f'<path d="M0,-50 C16,-50 18,-20 30,4 C42,30 26,52 0,52 C-26,52 -42,30 -30,4 C-18,-20 -16,-50 0,-50Z" fill="{volumen(L, "#2f4a1c", .35, .5)}"/>'
    for _ in range(50):
        s += f'<circle cx="{f(L.u(-28, 28))}" cy="{f(L.u(-30, 45))}" r="{f(L.u(.6, 1.4))}" fill="#5a7a3a" opacity=".5"/>'
    s += brillo(-14, -5, 5, 18, .35, 10) + '<rect x="-2" y="-58" width="4" height="9" rx="1.5" fill="#5a4a2a"/></g>'
    s += '<g transform="translate(132,128) rotate(20)">'
    s += '<path d="M0,-44 C14,-44 16,-18 26,3 C36,26 22,46 0,46 C-22,46 -36,26 -26,3 C-16,-18 -14,-44 0,-44Z" fill="#2f4a1c"/>'
    s += f'<path d="M0,-41 C12,-41 14,-16 23,4 C32,25 20,43 0,43 C-20,43 -32,25 -23,4 C-14,-16 -12,-41 0,-41Z" fill="{L.rg([(0, "#f2eb9a"), (.6, "#d9e07a"), (1, "#8fb63e")], .5, .62, .6)}"/>'
    s += bola(L, 0, 14, 15, "#7a4a24", 16, glossy=.5, luz=.35) + "</g>"
    return s


# ---------- granos
def monton(L, col, n, rx, ry, rad, glossy=.5, lenteja=False):
    L.sombra(100, 166, 85, 12)
    granos = []
    for _ in range(n):
        x = L.u(-1, 1)
        alto = (1 - x * x) ** .8
        y = L.u(0, alto) ** 1.3
        granos.append((100 + x * rx, 165 - y * ry))
    s = ""
    for x, y in sorted(granos, key=lambda p: p[1]):
        c = mix(col, dk(col, .25), L.u(0, 1))
        a = L.u(0, 180)
        if lenteja:
            s += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{rad}" ry="{f(rad * .55)}" fill="{volumen(L, c, .35, .35)}" transform="rotate({f(a)} {f(x)} {f(y)})"/>'
        else:
            s += bola(L, x, y, rad, c, rad * .62, a, glossy=glossy, luz=.4, osc=.45)
    return s


def p_frijol_negro(L):
    return monton(L, "#1f1d24", 380, 76, 66, 6.5, glossy=.6)


def p_frijol_rojo(L):
    return monton(L, "#7a1a22", 380, 76, 66, 6.5, glossy=.5)


def p_frijol_blanco(L):
    return monton(L, "#efe8d6", 380, 76, 66, 6.5, glossy=.4)


def p_lentejas(L):
    return monton(L, "#b39a5a", 900, 78, 62, 4.2, lenteja=True)


# ================================================================ salida
def slug(nombre):
    import unicodedata
    s = unicodedata.normalize("NFD", nombre.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return "-".join(s.replace("ñ", "n").split())


def main():
    os.makedirs(SALIDA, exist_ok=True)
    funciones = {k[2:].replace("_", "-"): v for k, v in globals().items() if k.startswith("p_")}
    for i, (nombre, fn) in enumerate(sorted(funciones.items())):
        L = Lienzo(i * 7 + 3)
        cuerpo = fn(L)
        with open(os.path.join(SALIDA, nombre + ".svg"), "w") as fh:
            fh.write(L.svg(cuerpo))
    print(len(funciones), "ilustraciones")


if __name__ == "__main__":
    main()
