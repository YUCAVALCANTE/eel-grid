"""Os quatro bichos em chapa recortada e rebitada. Eel (Electrophorus voltai), Dona Ciça (Pteronura brasiliensis),
Tuim (Forpus xanthopterygius) e Mestra Jaçanã (Jacana jacana)."""
import numpy as np
from chapa import Obra
def suave(pts, fechado=True):
    """Catmull-Rom -> bezier: recorte de tesoura, sem quina"""
    P = [np.array(p, float) for p in pts]; n = len(P); d = f"M{P[0][0]:.1f} {P[0][1]:.1f}"; K = n if fechado else n-1
    for i in range(K):
        g = (lambda j: P[j % n]) if fechado else (lambda j: P[min(max(j, 0), n-1)]); a, b, c, e = g(i-1), g(i), g(i+1), g(i+2); q, r = b+(c-a)/6, c-(e-b)/6
        d += f"C{q[0]:.1f} {q[1]:.1f} {r[0]:.1f} {r[1]:.1f} {c[0]:.1f} {c[1]:.1f}"
    return d + ("Z" if fechado else "")
pt = lambda pts, **k: f'<path d="{suave(pts)}"/>'
poli = lambda pts: '<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + 'Z"/>'
circ = lambda x, y, r: f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'

# outras poses do corpo: direção (graus) ao longo do corpo, da cabeça à cauda
POSE = {"salto": lambda t: -66+150*t+10*np.sin(2*np.pi*t), "firme": lambda t: 8-46*np.sin(2*np.pi*(.92*t+.06))*np.clip(t*4, 0, 1), "caido": lambda t: 58*np.sin(2*np.pi*(1.55*t+.03))*np.clip(t*4, 0, 1)+12}
IA, IB = 22, 179   # onde os fios do móbile prendem o dorso (de 0 a 239, da cabeça à cauda)
def eel(o, fase=0.0, humor="normal", olho=True, z=9, pose=None, y0=92):
    """Corpo em 13 chapas articuladas sobre uma linha que ondula; a cabeça fica à esquerda. Caixa: 0..760 x 0..430"""
    N = 240; t = np.linspace(0, 1, N); am = 6 + 30*t
    # linha do corpo: S largo, como quem faz a curva no rio
    # a direção do corpo muda devagar (curva de rio); integrar a direção dá um S sem quina
    s2 = 2*np.pi*1.25*t; base = 10 + 52*np.sin(2*np.pi*(1.08*t+.02))*np.clip(t*3.2, 0, 1) + (4+13*t)*np.sin(s2)
    # o corpo respira pouco entre os dois fios; quem nada de verdade é a cauda, que fica livre depois do segundo
    livre = np.clip((t-t[IB])/.12, 0, 1); onda = (2.6 + 13*livre*livre*(3-2*livre))*(np.sin(s2 - fase) - np.sin(s2)); passo = 745/N
    def linha(th): X = 118 + np.cumsum(np.cos(np.radians(th)))*passo; Y = np.cumsum(np.sin(np.radians(th)))*passo; return X, Y + y0 - Y[12]
    X, Y = linha(POSE[pose](t) if pose else base + onda)
    if not pose and fase:   # os dois pontos presos nos fios (IA e IB) ficam parados em todos os quadros
        X0, Y0 = linha(base); z0, z1 = X+1j*Y, X0+1j*Y0; m = (z1[IB]-z1[IA])/(z0[IB]-z0[IA]); q = (z0-z0[IA])*m + z1[IA]; X, Y = q.real, q.imag
    dx, dy = np.gradient(X), np.gradient(Y); L = np.hypot(dx, dy); nx, ny = dy/L, -dx/L          # normal aponta para o dorso
    w = 38*(1-.22*t)*np.sqrt(np.clip(1-((t-.50)/.505).clip(0)**2.2, 0, 1)) + 1.5; vent = w*1.0
    P = lambda i, k: (X[i]+nx[i]*k, Y[i]+ny[i]*k)
    # nadadeira anal: comprida, corre a barriga toda até a ponta, em gomos
    ini = int(.17*N); m = 15; cortes = np.linspace(ini, N-1, m+1).astype(int)
    for q in range(m-1, -1, -1):
        a, b = cortes[q], min(cortes[q+1]+4, N-1); ii = np.linspace(a, b, 8).astype(int)
        larg = lambda i: vent[i] + 21*np.sqrt(np.clip((1.01-t[i])*6, 0, 1))*np.clip((t[i]-.15)*7, 0, 1)*(1-.45*t[i]) + 4*np.sin(t[i]*34-fase*2)
        o.placa(poli([P(i, -vent[i]*.6) for i in ii] + [P(i, -larg(i)) for i in ii[::-1]]), "marrom2" if q % 2 else "#7a5a43", z=3, gasto=.5, esp=1, brilho=.05)
    # corpo: do rabo para a cabeça, cada chapa cobre a seguinte
    g = 16; cor_ = np.linspace(int(.045*N), N-1, g+1).astype(int)
    for q in range(g-1, -1, -1):
        a, b = cor_[q], cor_[q+1]; ii = np.linspace(a, min(b+2, N-1), 10).astype(int); bj = min(b+9, N-1)
        topo = [P(i, w[i]) for i in ii]; base = [P(i, -vent[i]) for i in ii[::-1]]; meio = [(X[bj]+nx[b]*w[b]*k, Y[bj]+ny[b]*w[b]*k) for k in (.72, .3, -.3, -.72)] if q < g-1 else []
        laran = []
        if t[a] < .5:
            f = 1-np.clip((t[ii]-.10)/.42, 0, 1); lim = -.18-.62*(1-f)
            laran = [(poli([P(i, vent[i]*l) for i, l in zip(ii, lim)] + [P(bj, vent[bj]*lim[-1]), P(bj, -vent[bj]*1.2)] + [P(i, -vent[i]*1.2) for i in ii[::-1]]), "laranja")]
        o.placa(poli(topo+meio+base), "marrom", z=5, curva=90, tinta2=laran, brilho=.06, esp=1.8, sombra=.62)
        if q: o.rebite(*P(a+3, w[a]*.45), 2.7)
        for k in (.05,): # linha lateral: poros que sentem o campo
            for i in np.linspace(a+6, b-2, 3).astype(int): o.placa(circ(*P(i, w[i]*k), 1.5), "creme", z=.5, esp=.3, gasto=0, sombra=.2)
    # cabeça: larga, achatada, boca comprida; gira de leve com o corpo
    ang = np.degrees(np.arctan2(Y[14]-Y[0], X[14]-X[0]))*.55; cx, cy = X[8], Y[8]; ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    H = lambda pts: [(cx+(x*ca-y*sa)*.86, cy+(x*sa+y*ca)*.86) for x, y in pts]
    boca = {"normal": 0, "feliz": 5, "preocupa": -5, "pisca": 0}[humor]
    mand = [(46, 26), (30, 45), (-10, 50), (-52, 42), (-84, 25), (-93, 12), (-60, 14), (-10, 20+boca*.4), (30, 14)]
    if humor in ("feliz", "preocupa"): o.placa(pt(H([(20, 10), (24, 34), (-30, 34), (-84, 16), (-70, 6)])), "ferrugem", z=2, gasto=0)
    o.placa(pt(H(mand)), "laranja", z=4, curva=90, brilho=.08)
    cab = [(56, -44), (18, -51), (-24, -47), (-64, -33), (-92, -12), (-100, 3), (-93, 13), (-64, 15+boca*.5), (-30, 22-boca*.9), (0, 21-boca*1.7), (16, 28), (42, 44), (62, 30), (68, 0)]
    o.placa(pt(H(cab)), "marrom", z=7, curva=78, brilho=.12, esp=2, sombra=.6, tinta2=[(pt(H([(16, 24), (38, 48), (75, 40), (72, 12), (46, 8)])), "laranja")])
    nad = [(50, 8), (70, 2), (90, 12), (94, 28), (78, 36), (58, 28)]; o.placa(pt(H(nad)), "marrom2", z=5, gasto=.6, curva=30); o.rebite(*H([(57, 16)])[0], 2.8)
    for x, y in [(-70, -14), (-56, -26), (-40, -35), (-18, -38), (6, -40), (-80, 0), (-50, 3), (-26, 7), (-4, 5), (20, -12), (8, -24)]: o.placa(circ(*H([(x, y)])[0], 1.7), "creme", z=.5, esp=.3, gasto=0, sombra=.2)
    n = H([(-90, -6)])[0]; o.placa(circ(*n, 3), "preto", z=.4, esp=0, gasto=0, sombra=0)
    ex, ey = H([(-46, -14)])[0]
    o.placa(circ(ex, ey, 10.5), "creme", z=2, gasto=0, curva=50, esp=1)
    if humor in ("pisca", "feliz"):
        k = 6 if humor == "feliz" else -4; o.haste(f"M{ex-7} {ey+k*.35:.1f}Q{ex} {ey-k*1.2:.1f} {ex+7} {ey+k*.35:.1f}", 3, "preto", 1)
    else:
        o.placa(circ(ex-1.5, ey+.5+(1.5 if humor == "preocupa" else 0), 6.4), "preto", z=1, gasto=0, curva=50, esp=.4); o.placa(circ(ex-4, ey-2.5, 2), "branco", z=.3, gasto=0, esp=0, sombra=0)
    if not pose:
        for i in (IA, IB): o.rebite(*P(i, w[i]*.74), 4.6)
    if humor == "preocupa": a, b = H([(-59, -25), (-36, -33)]); o.haste(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}", 3.4, "preto", 1.5)
    return (X, Y)

def cica(o, humor="normal"):
    """Ariranha em pé, de lado e com o rosto virado para nós: corpo comprido, cauda achatada, garganta creme manchada. 0..300 x 0..470"""
    # cauda chata e comprida, apoiada no chão
    o.placa(pt([(128, 372), (90, 402), (44, 428), (14, 428), (4, 440), (24, 456), (74, 456), (130, 440), (166, 412)]), "marrom2", z=4, curva=80)
    for x, y in [(118, 408), (84, 426), (50, 438)]: o.rebite(x, y, 2.4)
    # pata de trás do outro lado, corpo em três chapas
    o.placa(pt([(200, 404), (232, 410), (262, 432), (268, 448), (238, 454), (196, 450), (184, 428)]), "#3f2e24", z=4)
    o.placa(pt([(122, 196), (106, 262), (98, 334), (104, 398), (130, 436), (182, 440), (212, 412), (222, 350), (216, 276), (200, 200)]), "marrom2", z=7, curva=0)
    o.placa(pt([(118, 330), (108, 372), (112, 420), (138, 448), (186, 454), (226, 452), (232, 440), (206, 424), (194, 392), (178, 346), (148, 324)]), "marrom", z=6, curva=20)
    for x in (196, 208, 219): o.haste(f"M{x} 443L{x+5} 452", 2, "preto", 1)
    # pescoço grosso, da largura da cabeça, e o peito com a mancha
    o.placa(pt([(112, 128), (108, 180), (110, 226), (132, 250), (172, 254), (204, 238), (212, 196), (206, 128)]), "marrom2", z=7, curva=0,
            tinta2=[(pt([(150, 136), (140, 166), (150, 190), (142, 214), (162, 236), (176, 214), (190, 222), (194, 190), (184, 172), (196, 140)]), "creme"), (circ(166, 184, 5)+circ(178, 204, 4), "marrom2")])
    # braços curtos com a mão de cinco dedos unidos por membrana
    o.placa(pt([(122, 216), (112, 244), (122, 276), (152, 294), (176, 300), (182, 286), (160, 270), (148, 246), (146, 220)]), "marrom", z=8, curva=20); o.rebite(132, 228, 3.2)
    o.placa(poli([(170, 280), (184, 272), (190, 280), (198, 280), (200, 289), (206, 294), (200, 300), (198, 308), (188, 306), (178, 310), (168, 300)]), "marrom2", z=4, gasto=.6)
    # cabeça larga e achatada, orelhas miúdas e baixas, focinho curto e largo
    for x in (100, 214): o.placa(circ(x, 84, 12), "marrom", z=4, curva=50); o.placa(circ(x, 85, 5.5), "ferrugem", z=1, gasto=0)
    o.placa(pt([(108, 70), (122, 44), (158, 32), (194, 44), (208, 70), (210, 100), (196, 124), (158, 136), (120, 124), (106, 100)]), "marrom2", z=9, curva=70, esp=2)
    o.placa(pt([(158, 84), (134, 88), (118, 104), (124, 122), (142, 132), (158, 128), (174, 132), (192, 122), (198, 104), (182, 88)]), "marrom", z=5, curva=80)
    o.placa(pt([(158, 100), (144, 96), (140, 86), (148, 79), (158, 82), (168, 79), (176, 86), (172, 96)]), "preto", z=4, gasto=.4, curva=50)
    k = {"normal": 3, "feliz": 8, "preocupa": -4}[humor]
    o.haste(f"M158 100L158 112M134 {112-k/2}Q146 {113+k} 158 112Q170 {113+k} 182 {112-k/2}", 2.6, "preto", 1)
    for q, a in ((-1, 0), (1, 0)):
        for i, yy in enumerate((102, 109, 116)): o.haste(f"M{158+q*30} {yy}Q{158+q*52} {yy-4+i*4} {158+q*72} {yy-8+i*10}", 1.5, "aco2", 4, .25)
        e = 158+q*29; o.placa(circ(e, 72, 7.6), "preto", z=1.4, gasto=0, curva=50); o.placa(circ(e-2.4, 69.4, 2.2), "branco", z=.3, gasto=0, esp=0, sombra=0)
        if humor == "preocupa": o.haste(f"M{e-9} {59+q*3}L{e+9} {59-q*3}", 3, "preto", 1)

def tuim(o, humor="normal"):
    """Tuim: periquito de 12 cm, verde, cauda curta em cunha, bico claro, azul na asa. Num poleiro de arame. 0..260 x 0..300"""
    o.haste("M20 246Q130 256 240 244", 6, "aco", 5)
    for i, (dx, c) in enumerate(((0, "#3f6b2c"), (9, "verde"), (17, "#3f6b2c"))): o.placa(poli([(78+dx, 190), (98+dx, 196), (64+dx*1.4, 284-dx*.6), (54+dx*1.4, 280-dx*.6)]), c, z=3, gasto=.7)
    o.placa(pt([(128, 78), (98, 108), (76, 154), (76, 196), (96, 228), (130, 236), (164, 220), (184, 182), (186, 134), (168, 92)]), "#7fae4a", z=6, curva=30)
    for x in (112, 144):  # pé zigodáctilo: dois dedos na frente
        for d in (-7, 1): o.placa(pt([(x+d, 228), (x+d+8, 230), (x+d+9, 250), (x+d+4, 262), (x+d-1, 250)]), "aco", z=3, gasto=.3, curva=0)
    # asa: três fileiras de penas em chapa, da ponta para o ombro
    for i in range(5): o.placa(pt([(98+i*3, 164+i*2), (112+i*4, 166), (102+i*5, 204+i*1.5), (80+i*7, 236-i*7), (74+i*7, 226-i*7), (84+i*5, 192)]), "azul" if i > 1 else "#3f6b2c", z=3, gasto=.6, curva=20)
    for i in range(4): o.placa(pt([(94+i*10, 138), (108+i*10, 138), (108+i*9, 170), (96+i*9, 186-i*3), (86+i*9, 170)]), "verde", z=3, gasto=.6, curva=20)
    o.placa(pt([(112, 98), (92, 122), (88, 148), (104, 160), (128, 156), (144, 138), (142, 112), (128, 98)]), "verde", z=4, curva=40); o.rebite(122, 116, 3)
    # cabeça redonda, bico curvo claro
    o.placa(pt([(130, 28), (104, 44), (96, 74), (108, 104), (138, 116), (170, 108), (186, 82), (180, 48), (158, 30)]), "verde", z=7, curva=50, esp=2, tinta2=[(pt([(150, 34), (184, 50), (192, 84), (172, 108), (146, 96), (142, 60)]), "#93bd52")])
    ab = 7 if humor == "feliz" else 0
    o.placa(pt([(176, 82), (192, 86), (194, 98+ab), (182, 100+ab), (172, 92)]), "#d9b9a2", z=3, gasto=0)
    o.placa(pt([(172, 58), (190, 56), (206, 68), (208, 84), (202, 97), (196, 84), (180, 82), (170, 72)]), "#edd3bd", z=5, gasto=.4, curva=50); o.placa(circ(182, 65, 1.8), "preto", z=.3, esp=0, gasto=0, sombra=0)
    o.placa(circ(152, 66, 10), "creme", z=1.6, gasto=0)
    if humor == "feliz": o.haste("M146 69Q152 60 158 69", 3, "preto", 1)
    else: o.placa(circ(153, 66, 6.2), "preto", z=1, gasto=0, curva=50); o.placa(circ(151, 63.5, 1.9), "branco", z=.3, gasto=0, esp=0, sombra=0)
    if humor == "preocupa": o.haste("M142 50L160 54", 3, "preto", 1)

def jacana(o, humor="normal"):
    """Jaçanã: corpo preto, dorso castanho, bico amarelo com carúncula vermelha, dedos compridíssimos sobre vitórias-régias. 0..380 x 0..420"""
    for x, y, r in ((116, 384, 82), (268, 388, 88)):
        o.placa(f'<path d="M{x-r} {y}A{r} {r*.24} 0 1 1 {x+r} {y}A{r} {r*.24} 0 1 1 {x-r} {y}Z"/>', "verde", z=4, curva=0); o.placa(f'<path d="M{x-r+7} {y-2}A{r-7} {r*.24-5} 0 1 1 {x+r-7} {y-2}A{r-7} {r*.24-5} 0 1 1 {x-r+7} {y-2}Z"/>', "#7fae4a", z=1.5, curva=0, gasto=.5)
    A = "#5f7d86"
    # pernas longas e os dedos finos, abertos: três para a frente, um para trás, com unha reta
    for (qx, qy), (jx, jy), (px, py) in (((176, 246), (152, 312), (128, 376)), ((212, 246), (238, 308), (254, 378))):
        o.haste(f"M{qx} {qy}L{jx} {jy}L{px} {py}", 6, A, 5); o.rebite(jx, jy, 4)
        for ex, ey in ((72, -6), (66, 7), (40, 15), (-52, 4)): o.haste(f"M{px} {py}Q{px+ex*.5} {py+ey-7} {px+ex} {py+ey}", 4, A, 2.5); o.haste(f"M{px+ex} {py+ey}L{px+ex*1.32} {py+ey*1.15+1}", 2, "aco2", 2)
        o.rebite(px, py, 4)
    o.placa(poli([(72, 196), (104, 186), (112, 216), (76, 218), (60, 208)]), "ferrugem", z=3)
    o.placa(pt([(98, 184), (120, 162), (170, 152), (222, 150), (252, 166), (256, 200), (236, 234), (192, 252), (140, 242), (106, 216)]), "preto", z=6, curva=80)
    # asa fechada castanha, com a ponta amarelo-esverdeada das primárias aparecendo
    for i in range(3): o.placa(pt([(108+i*8, 204+i*6), (84+i*10, 214+i*6), (76+i*12, 224+i*6), (108+i*12, 226+i*6), (140+i*8, 218+i*6)]), "#c9c04a", z=3, gasto=.6)
    for i in range(3): o.placa(pt([(222-i*22, 162+i*2), (232-i*26, 190), (204-i*30, 222-i*2), (160-i*24, 222-i*2), (130-i*8, 200), (168-i*22, 172)]), "ferrugem", z=4, curva=70, gasto=.7)
    # pescoço em S, cabeça pequena
    o.placa(pt([(212, 172), (232, 144), (246, 108), (262, 92), (284, 104), (282, 134), (266, 170), (240, 196)]), "preto", z=6, curva=0)
    o.placa(pt([(246, 84), (262, 66), (286, 64), (302, 78), (302, 98), (284, 112), (260, 110)]), "preto", z=7, curva=50, esp=2)
    ab = 5 if humor == "feliz" else 0
    o.placa(pt([(298, 92), (320, 95+ab), (344, 104+ab), (318, 105+ab), (298, 102)]), "#d99a1b", z=3, gasto=.4)
    o.placa(pt([(296, 80), (318, 82), (350, 100), (320, 98), (296, 96)]), "amarelo", z=4, gasto=.4, curva=80)
    o.placa(pt([(286, 66), (298, 60), (306, 70), (306, 84), (298, 98), (300, 112), (290, 108), (288, 90)]), "#b8322a", z=4, gasto=.5, curva=50)
    o.placa(circ(274, 82, 6.6), "creme", z=1.4, gasto=0)
    if humor == "feliz": o.haste("M269 84Q274 77 279 84", 2.4, "preto", 1)
    else: o.placa(circ(275, 82, 4), "preto", z=.6, gasto=0, esp=0)
    if humor == "preocupa": o.haste("M266 70L282 75", 2.6, "aco2", 1)
BICHO = {"eel": (eel, 760, 380), "cica": (cica, 320, 480), "tuim": (tuim, 270, 310), "jacana": (jacana, 390, 430)}
