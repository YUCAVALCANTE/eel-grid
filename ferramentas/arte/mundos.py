"""Os doze móbiles do mapa: um por mundo, cada um é um mecanismo que conta o assunto. Pendem de (160, 0). Caixa 320 x 300."""
from chapa import Obra
from bichos import pt, poli, circ
R = lambda x, y, w, h, r=4: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
def fio(o, x, y0, y1): o.haste(f"M{x} {y0}L{x} {y1}", 1.5, "preto", 4, .25)
def viga(o, d, *xs):
    o.haste(d, 4.4, "preto", 8)
    for x, y in xs: o.argola(x, y+3, 4)
def casa(o, x, y, w, parede="branco", telha="laranja", luz="amarelo", z=6):
    h = w*.62; o.placa(R(x-w*.40, y, w*.80, h, 2), parede, z=z, curva=0)
    o.placa(poli([(x-w*.55, y+4), (x, y-w*.42), (x+w*.55, y+4), (x+w*.5, y+w*.12), (x-w*.5, y+w*.12)]), telha, z=z-1, curva=80)
    if luz: o.placa(R(x-w*.12, y+h*.40, w*.24, h*.34, 1.5), luz, z=1.2, gasto=.3)
def painel(o, x, y, w, h, inc=-14):
    k = inc*w/90; P = [(x, y), (x+w, y+k), (x+w+h*.25, y+h+k), (x+h*.25, y+h)]
    o.placa(poli(P), "aco2", z=6); q = 4; o.placa(poli([(x+q+1, y+q), (x+w-q+1, y+k+q), (x+w+h*.25-q-1, y+h+k-q), (x+h*.25+q-1, y+h-q)]), "igapo2", z=1, curva=30, gasto=.3)
    for t in (.25, .5, .75): o.haste(f"M{x+w*t+1:.1f} {y+k*t+q:.1f}L{x+w*t+h*.25-1:.1f} {y+h+k*t-q:.1f}", 1.3, "aco2", .6, .1)
    o.haste(f"M{x+h*.125+q:.1f} {y+h/2:.1f}L{x+w+h*.125-q:.1f} {y+h/2+k:.1f}", 1.3, "aco2", .6, .1)
def gota(x, y, r): return pt([(x, y-r*1.5), (x+r*.75, y-r*.1), (x+r*.7, y+r*.7), (x, y+r), (x-r*.7, y+r*.7), (x-r*.75, y-r*.1)])
def lamp(o, x, y, r=22, c="amarelo"):
    o.placa(pt([(x-r*.42, y-r*.8), (x-r, y+r*.35), (x-r*.7, y+r*1.15), (x, y+r*1.45), (x+r*.7, y+r*1.15), (x+r, y+r*.35), (x+r*.42, y-r*.8)]), c, z=5, curva=40); o.placa(R(x-r*.45, y-r*1.45, r*.9, r*.75, 2), "aco", z=3, curva=0)
    o.haste(f"M{x-r*.35} {y+r*.7}L{x-r*.15} {y+r*.1}L{x} {y+r*.6}L{x+r*.15} {y+r*.1}L{x+r*.35} {y+r*.7}", 2, "laranja", .8, .2)
def engr(x, y, r0, r1, n):
    from math import cos, sin, pi; P = []
    for i in range(n):
        for f, r in ((-.28, r0), (-.17, r1), (.17, r1), (.28, r0)): a = 2*pi*(i+f)/n; P.append((x+r*cos(a), y+r*sin(a)))
    return poli(P)
def sol(o, x, y, r, n=12, z=6):
    from math import cos, sin, pi
    for i in range(n):
        a = 2*pi*i/n; c, q = cos(a), sin(a); f = lambda u, v: (x+u*c-v*q, y+u*q+v*c)
        o.placa(poli([f(r*1.12, -r*.14), f(r*1.75, -r*.03), f(r*1.62, r*.22), f(r*1.10, r*.16)]), "laranja" if i % 2 else "laranja2", z=4, gasto=.7)
    o.haste(f"M{x-r*1.18} {y}a{r*1.18} {r*1.18} 0 1 0 {r*2.36} 0a{r*1.18} {r*1.18} 0 1 0 {-r*2.36} 0", 2.6, "preto", 2); o.placa(circ(x, y, r), "amarelo", z=z, curva=50); o.rebite(x, y, 3.6)

def m01(o):
    viga(o, "M44 128Q150 40 276 74", (44, 128), (160, 71), (276, 74)); fio(o, 160, 0, 72); fio(o, 44, 132, 162); fio(o, 276, 78, 102)
    o.haste("M44 162L44 176", 9, "aco", 5); o.placa(pt([(8, 214), (18, 186), (44, 174), (72, 186), (82, 214), (44, 222)]), "branco", z=7, curva=70); o.placa(R(4, 210, 82, 12, 5), "aco", z=4, curva=90)
    for i, (x, y) in enumerate([(16, 242), (34, 252), (52, 246), (70, 254), (24, 274), (46, 280), (64, 276)]): o.placa(gota(x, y, 6), "igapo2" if i % 2 else "aco2", z=5, gasto=.3)
    viga(o, "M218 132Q276 96 312 124", (218, 132), (312, 124)); fio(o, 218, 136, 158); fio(o, 276, 100, 112); fio(o, 306, 126, 168)
    lamp(o, 218, 188, 17); o.placa(R(284, 166, 32, 66, 4), "laranja", z=6, curva=0); o.haste("M286 188L314 188", 1.8, "preto", .6, .1); o.haste("M291 174L291 183M291 196L291 210", 2.4, "aco2", 1.5)
def m02(o):
    fio(o, 160, 0, 44); viga(o, "M92 46L228 46"); fio(o, 104, 46, 62); fio(o, 216, 46, 62)
    o.placa(poli([(90, 60), (230, 60), (230, 214)]+[(230-i*14, 214+(10 if i % 2 else 0)) for i in range(1, 10)]+[(90, 214)]), "branco", z=8, curva=0)
    o.placa(R(90, 60, 140, 26, 2), "igapo", z=1.5); o.placa(circ(106, 73, 6), "amarelo", z=1, gasto=0)
    for y, w, c in ((98, 104, "laranja"), (120, 82, "igapo2"), (142, 60, "amarelo"), (164, 38, "aco"), (186, 22, "ferrugem")): o.placa(R(102, y, w, 13, 2), c, z=3, gasto=.5); o.haste(f"M{112+w} {y+7}L218 {y+7}", 2, "aco", .5, .1)
    for x, r, c in ((112, 17, "laranja"), (152, 13, "igapo2"), (186, 10, "amarelo"), (212, 7, "aco")): fio(o, x, 218, 262-r); o.placa(circ(x, 262, r), c, z=5, curva=50)
def m03(o):
    fio(o, 160, 0, 34); o.argola(160, 36, 5)
    o.placa(pt([(160, 40), (116, 60), (74, 62), (72, 128), (90, 196), (160, 258), (230, 196), (248, 128), (246, 62), (204, 60)]), "igapo", z=9, curva=60, esp=2.2)
    o.placa(pt([(160, 60), (122, 76), (92, 78), (92, 130), (106, 186), (160, 234), (214, 186), (228, 130), (228, 78), (198, 76)]), "laranja", z=4, curva=60)
    o.placa(R(124, 88, 72, 112, 6), "branco", z=6, curva=0, esp=2); o.placa(R(142, 112, 36, 60, 4), "preto", z=1, gasto=0); o.placa(poli([(146, 116), (174, 116), (171, 146), (149, 146)]), "amarelo", z=7, curva=90)
    for x in (134, 186):
        for y in (98, 190): o.rebite(x, y, 3.4)
    fio(o, 90, 200, 262); fio(o, 230, 200, 252); o.placa(circ(90, 270, 12), "amarelo", z=5, curva=50); o.placa(circ(230, 262, 15), "aco", z=5, curva=50)
def m04(o):
    fio(o, 160, 0, 30); o.haste("M60 118L160 32L260 118", 6, "preto", 9); o.haste("M78 104L78 236L242 236L242 104", 5, "preto", 8)
    o.placa(R(142, 88, 36, 48, 4), "branco", z=7, curva=0)
    for i, c in enumerate(("laranja", "amarelo", "igapo2")): o.placa(R(148+i*9, 98, 7, 26, 1.5), c, z=2, gasto=.3)
    for d, c in (("M151 136L151 168L104 168L104 186", "laranja"), ("M160 136L160 182", "amarelo"), ("M169 136L169 168L216 168L216 186", "igapo2")): o.haste(d, 3.4, c, 5)
    o.placa(pt([(82, 204), (92, 188), (104, 184), (116, 188), (126, 204)]), "laranja", z=6, curva=70)
    for x in (92, 104, 116): o.placa(gota(x, 219, 4.4), "aco2", z=3, gasto=0)
    lamp(o, 160, 200, 13); o.placa(R(192, 188, 48, 24, 4), "branco", z=6, curva=90)
    for y in (217, 224): o.haste(f"M200 {y}q6 -5 12 0t12 0t10 0", 2, "igapo2", 2, .2)
    fio(o, 100, 238, 262); fio(o, 220, 238, 256); o.placa(circ(100, 274, 13), "laranja", z=5, curva=50); o.placa(circ(220, 270, 15), "igapo2", z=5, curva=50)
def m05(o):
    fio(o, 160, 0, 76); viga(o, "M70 92Q170 40 268 150", (268, 150)); fio(o, 96, 70, 92); sol(o, 96, 146, 40, 14); fio(o, 268, 156, 182)
    painel(o, 176, 200, 104, 58, -20); fio(o, 226, 243, 284); o.placa(circ(226, 294, 11), "laranja", z=5, curva=50); fio(o, 96, 188, 226); o.placa(circ(96, 238, 13), "igapo2", z=5, curva=50)
def m06(o):
    fio(o, 160, 0, 62); viga(o, "M50 96Q160 30 270 96", (50, 96), (270, 96)); fio(o, 62, 92, 132); fio(o, 258, 92, 132)
    casa(o, 62, 158, 88); painel(o, 58, 126, 38, 20, 16); casa(o, 258, 158, 88, telha="igapo2"); painel(o, 254, 126, 38, 20, 16)
    o.haste("M112 178Q160 150 204 176", 5, "laranja", 7); o.placa(poli([(200, 162), (216, 184), (190, 186)]), "laranja", z=6)
    o.haste("M208 220Q160 246 116 222", 5, "amarelo", 7); o.placa(poli([(120, 236), (104, 214), (130, 212)]), "amarelo", z=6)
    fio(o, 160, 62, 104); o.placa(circ(160, 118, 16), "branco", z=6, curva=50); o.haste("M160 118L160 108M160 118L168 121", 2.4, "preto", 1.5)
def m07(o):
    fio(o, 160, 0, 30); o.haste("M84 34L236 34", 6, "preto", 9); o.haste("M94 34L94 276M226 34L226 276", 5, "aco", 7); o.haste("M72 278L248 278", 7, "preto", 9)
    o.placa(circ(160, 58, 19), "branco", z=6, curva=50); o.rebite(160, 58, 4); o.haste("M141 58L141 104M179 58L179 104", 2, "preto", 5)
    for i, c in enumerate(("amarelo", "laranja2", "laranja", "ferrugem")): o.placa(R(104, 104+i*33, 112, 28, 6), c, z=8, curva=90, esp=2.4); o.rebite(116, 118+i*33, 3); o.rebite(204, 118+i*33, 3)
    for i in range(5): o.haste(f"M94 {112+i*32}L82 {112+i*32}", 2.4, "aco2", 2, .2)
    o.placa(poli([(62, 128), (82, 138), (62, 148)]), "igapo", z=5); fio(o, 62, 148, 180); o.placa(circ(62, 188, 9), "aco", z=5, curva=50)
def m08(o):
    fio(o, 160, 0, 84); o.placa(poli([(160, 74), (184, 118), (136, 118)]), "laranja", z=9, curva=60); o.haste("M24 122Q160 86 296 122", 6.5, "preto", 10); o.rebite(160, 98, 5)
    fio(o, 34, 120, 138); fio(o, 104, 104, 176); fio(o, 214, 104, 138); fio(o, 286, 120, 176); sol(o, 44, 172, 22, 10)
    o.placa(gota(104, 210, 25), "igapo2", z=7, curva=50); casa(o, 214, 160, 60); casa(o, 280, 200, 60, telha="amarelo", luz="laranja")
    fio(o, 214, 197, 226); o.placa(circ(214, 238, 12), "aco", z=5, curva=50); fio(o, 44, 196, 244); o.placa(circ(44, 254, 10), "laranja", z=5, curva=50)
def m09(o):
    fio(o, 160, 0, 26); viga(o, "M22 74Q160 -18 298 74"); fio(o, 24, 72, 264); fio(o, 296, 72, 264); H = [26, 34, 30, 44, 62, 96, 138, 112, 58, 32]
    for i, h in enumerate(H): x = 34+i*28; o.placa(R(x-11, 262-h, 22, h, 3), "laranja" if i == 6 else ("laranja2" if i in (5, 7) else "igapo2" if i % 2 else "igapo"), z=7, curva=0)
    o.haste("M16 265L304 265", 6, "preto", 8); fio(o, 98, 42, 74); o.placa(circ(98, 106, 34), "branco", z=8, curva=50, esp=2)
    from math import cos, sin, pi
    for k in range(12): a = k*pi/6; o.placa(circ(98+27*cos(a), 106+27*sin(a), 2), "preto", z=.4, gasto=0, esp=0, sombra=0)
    o.haste("M98 106L98 86", 3, "preto", 2); o.haste("M98 106L88 122", 3.6, "laranja", 2); o.rebite(98, 106, 3)
def m10(o):
    fio(o, 160, 0, 44); viga(o, "M40 66Q160 24 280 66", (40, 66), (280, 66)); fio(o, 92, 52, 72); fio(o, 40, 70, 272); fio(o, 280, 70, 272)
    o.placa(pt([(40, 128), (46, 104), (70, 98), (86, 78), (112, 82), (124, 100), (146, 108), (148, 130), (126, 140), (62, 140)]), "branco", z=8, curva=80)
    for i, x in enumerate((64, 92, 120)): fio(o, x, 138, 152+i*8); o.placa(gota(x, 166+i*8, 7), "igapo2", z=4, gasto=.3)
    fio(o, 236, 52, 66); sol(o, 236, 104, 21, 10)
    for i, h in enumerate((34, 52, 42, 66)): o.placa(R(48+i*30, 270-h, 21, h, 3), "igapo2", z=6, curva=0)
    for i, h in enumerate((58, 74, 50)): o.haste(f"M{170+i*32} 270L{170+i*32} {270-h}L{192+i*32} {270-h}L{192+i*32} 270", 2.6, "laranja", 5)
    o.haste("M34 273L290 273", 5, "preto", 7); o.haste("M58 226L88 208L118 218L150 194L182 202L214 186L246 208", 2.6, "amarelo", 9)
    for x, y in ((58, 226), (88, 208), (118, 218), (150, 194), (182, 202), (214, 186), (246, 208)): o.rebite(x, y, 4, "amarelo")
def m11(o):
    fio(o, 160, 0, 40); viga(o, "M56 60Q160 22 264 60", (56, 60), (264, 60)); fio(o, 56, 66, 206); fio(o, 264, 66, 206)
    o.placa('<path d="M14 232A146 34 0 1 1 306 232A146 34 0 1 1 14 232Z"/>', "igapo", z=10, curva=0, esp=3); o.placa('<path d="M34 230A126 25 0 1 1 286 230A126 25 0 1 1 34 230Z"/>', "igapo2", z=2, gasto=.3)
    o.placa(pt([(70, 230), (84, 208), (128, 198), (176, 198), (206, 210), (214, 230), (176, 244), (104, 244)]), "verde", z=6, curva=80); casa(o, 134, 168, 84)
    o.haste("M196 222L196 116", 6, "aco", 6); o.haste("M180 128L212 128", 4, "aco", 5); o.haste("M212 128Q226 150 228 176M228 176l-6 6M228 176l7 5", 2.4, "laranja", 5)
    o.haste("M284 122Q262 132 254 150M254 150l-7 -2M254 150l1 7", 2.4, "laranja", 5); painel(o, 82, 128, 42, 22, 16); lamp(o, 166, 214, 6)
def m12(o):
    fio(o, 160, 0, 26); sol(o, 160, 56, 21, 12); o.haste("M160 92L160 112", 3, "preto", 5); viga(o, "M26 150Q160 74 294 150", (26, 150), (294, 150))
    fio(o, 40, 146, 166); fio(o, 112, 122, 176); fio(o, 204, 120, 176); fio(o, 280, 146, 166)
    casa(o, 44, 186, 62); o.placa(R(86, 178, 58, 58, 3), "igapo2", z=7, curva=0); o.placa(R(80, 170, 70, 14, 3), "amarelo", z=8, curva=90)
    for x in (94, 112, 130): o.placa(R(x-6, 194, 12, 16, 1.5), "branco", z=1, gasto=.2)
    o.placa(R(172, 172, 60, 64, 3), "verde", z=7, curva=0); o.placa(poli([(196, 184), (208, 184), (208, 196), (220, 196), (220, 208), (208, 208), (208, 220), (196, 220), (196, 208), (184, 208), (184, 196), (196, 196)]), "branco", z=2, gasto=.4)
    casa(o, 276, 186, 62, telha="igapo", luz="laranja"); o.haste("M20 258Q160 286 300 258", 5, "preto", 9)
    for x, y, c in ((44, 262, "laranja"), (112, 270, "amarelo"), (204, 270, "igapo2"), (276, 262, "aco")): fio(o, x, 230, y); o.placa(circ(x, y+6, 9), c, z=5, curva=50)
MUNDOS = [m01, m02, m03, m04, m05, m06, m07, m08, m09, m10, m11, m12]
