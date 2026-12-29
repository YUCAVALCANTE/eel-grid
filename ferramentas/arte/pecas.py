"""Peças da interface e montagem de tudo em img/. Uso: python3 ferramentas/arte/pecas.py [parte ...]"""
import sys, os
from pathlib import Path
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from chapa import Obra, cor
from bichos import BICHO, pt, poli, circ
import mundos as M
RAIZ = Path(__file__).resolve().parents[2]; IMG = RAIZ/"img"; (IMG/"selos").mkdir(parents=True, exist_ok=True)
R = M.R; F = TTFont(RAIZ/"fontes/jost-latin-700-normal.woff2"); GS, CM = F.getGlyphSet(), F.getBestCmap()
def letra(ch, x, y, k):
    g = GS[CM[ord(ch)]]; p = SVGPathPen(GS); g.draw(TransformPen(p, (k, 0, 0, -k, x, y))); return f'<path d="{p.getCommands()}"/>', g.width*k
def nove(nome, c, w=200, h=120, raio=12, furos=True, z=5, gasto=1.1, tinta2=None):
    """placa de nove fatias (borda 40): furos com rebite nas pontas"""
    o = Obra(w, h, 2, semente=sum(map(ord, nome))); o.vao = .3; o.placa(R(12, 9, w-28, h-30, raio), c, z=z, esp=2.6, gasto=gasto, curva=None, brilho=.05, tinta2=tinta2)
    if furos: [o.rebite(x, h/2-6, 3.6) for x in (24, w-28)]
    o.parede = o.parede*.95; o.salvar(IMG/f"{nome}.webp", q=92)
def interface():
    nove("btn-laranja", "#d2541d"); nove("btn-branco", "branco"); nove("btn-amarelo", "amarelo")
    nove("opc", "branco", furos=False); nove("opc-sel", "amarelo", furos=False); nove("opc-certa", "#bcd59a", furos=False); nove("opc-errada", "#f0b096", furos=False)
    nove("placa", "igapo", raio=6)
    # parede de reboco: relevo miúdo, quase branco, emenda sem costura
    n = 512; r = np.random.default_rng(5); a = np.zeros((n, n), np.float32)
    for sg, k in ((1.2, .5), (4, 1), (18, 1.6), (60, 2)): g = cv2.GaussianBlur(np.tile(r.standard_normal((n, n)).astype(np.float32), (3, 3)), (0, 0), sg)[n:2*n, n:2*n]; a += g/g.std()*k*(sg**.35)
    p = np.tile(a, (3, 3)); gx = cv2.Sobel(p, cv2.CV_32F, 1, 0)[n:2*n, n:2*n]; gy = cv2.Sobel(p, cv2.CV_32F, 0, 1)[n:2*n, n:2*n]; l = (gx+gy); l /= l.std()
    q = np.clip(cor("#e6e1d3")[None, None]*(1-.011*l+.006*(a/a.std()))[..., None], 0, 1); Image.fromarray((q*255).astype(np.uint8)).save(IMG/"parede.webp", quality=80)
def logo():
    from fontTools.pens.boundsPen import BoundsPen
    o = Obra(900, 360, 2); o.haste("M40 58Q450 0 860 58", 7, "preto", 9); T = "Eel.grid"; cs = ["laranja", "igapo", "amarelo", "preto", "igapo", "laranja", "amarelo", "igapo2"]
    K = .200; esp = 9; tot = sum(letra(c, 0, 0, K)[1] for c in T)+esp*7; x = 450-tot/2; ys = [258, 268, 262, 266, 256, 268, 262, 266]
    for ch, c, y in zip(T, cs, ys):
        b = BoundsPen(GS); GS[CM[ord(ch)]].draw(b); d, w = letra(ch, x, y, K); vx = x + (b.bounds[2]*K-13 if ch == "d" else b.bounds[0]*K+13 if ch in "Er" else (b.bounds[0]+b.bounds[2])/2*K); topo = y-b.bounds[3]*K
        yb = 58 - 29*(1-((vx-450)/410)**2); o.haste(f"M{vx:.0f} {yb:.0f}L{vx:.0f} {topo+7:.0f}", 2.6, "preto", 5, .2); o.placa(d, c, z=8, esp=3, curva=60, brilho=.12); o.rebite(vx, topo+(9 if ch != "." else 12), 3); x += w+esp
    o.salvar(IMG/"logo.webp", q=90)
def mundo(i):
    o = Obra(370, 336, 2, semente=i+3, ox=-20); M.MUNDOS[i](o); o.salvar(IMG/f"mundo-{i+1:02d}.webp", q=86)
NF = 10; EW, EH = 780, 392
def quadro(a):
    h, k = a; hh = "pisca" if h == "normal" and k == 6 else h; o = Obra(EW, EH, 2, ox=-6); BICHO["eel"][0](o, 2*np.pi*k/NF, hh); return Image.fromarray(o.imagem(), "RGBA").resize((600, round(600*EH/EW)), Image.LANCZOS)
def bicho(n):
    if n == "eel": return
    f, w, h = BICHO[n]; o = Obra(w, h, 2); f(o); o.salvar(IMG/f"{n}.webp", q=88)
ROSTO = {"eel": (122, 84, 84, "#8fb0ae"), "cica": (158, 92, 86, "#e9c46a"), "tuim": (152, 74, 76, "#ef9a6b"), "jacana": (292, 94, 72, "#a9c0a0")}
def retrato(a):
    n, h = a; x, y, r, c = ROSTO[n]; q = r+16; o = Obra(2*q, 2*q, 3, ox=x-q, oy=y-q); o.vao = .3; o.placa(circ(x, y, r), c, z=6, esp=2.4, curva=50); disco = o.mask(circ(x, y, r)); base = (o.rgb.copy(), o.a.copy(), o.parede.copy())
    f = BICHO[n][0]; f(o, 0, h) if n == "eel" else f(o, h); k = disco[..., None]; o.rgb = o.rgb*k+base[0]*(1-k); o.a = o.a*disco+base[1]*(1-disco); o.parede = base[2]; o.haste(f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0", 4, "preto", 1)
    o.salvar(IMG/f"retrato-{n}{'' if h == 'normal' else '-'+h}.webp", q=90, larg=200)
SELO = {"primeira": lambda o: M.lamp(o, 80, 74, 24), "ato-1": lambda o: M.casa(o, 80, 78, 66), "ato-2": lambda o: M.sol(o, 80, 80, 23, 12), "ato-3": lambda o: (o.haste("M80 34L80 122M56 52L104 52M62 68L98 68", 5, "aco", 6), o.haste("M56 52Q40 74 30 72M104 52Q120 74 130 72", 2.4, "laranja", 5)), "ato-4": lambda o: (M.casa(o, 58, 90, 44), M.casa(o, 102, 90, 44, telha="amarelo", luz="laranja"), o.placa(circ(80, 48, 11), "laranja", z=5, curva=50)),
 "transferir": lambda o: (o.haste("M40 104Q80 40 116 66", 6, "laranja", 7), o.placa(poli([(108, 48), (130, 78), (98, 82)]), "laranja", z=7)), "calibrado": lambda o: (o.placa(circ(80, 80, 36), "branco", z=6), o.placa(circ(80, 80, 24), "laranja", z=3), o.placa(circ(80, 80, 11), "amarelo", z=3, curva=50)),
 "revisao": lambda o: (o.placa(circ(80, 80, 36), "branco", z=6, curva=50), o.haste("M80 80L80 56M80 80L98 90", 5, "preto", 3), o.rebite(80, 80, 4)), "sequencia": lambda o: [o.placa(circ(48+i*32, 80, 13), c, z=6, curva=50) for i, c in enumerate(("amarelo", "laranja2", "laranja"))], "projeto": lambda o: (o.haste("M36 70Q80 48 124 70", 5, "preto", 8), o.placa(poli([(80, 52), (96, 112), (64, 112)]), "laranja", z=6, curva=60), o.placa(circ(42, 88, 13), "amarelo", z=5, curva=50), o.placa(circ(118, 88, 13), "igapo2", z=5, curva=50)),
 "oficina": lambda o: (o.placa(M.engr(80, 80, 28, 38, 9), "aco", z=6, curva=50), o.placa(circ(80, 80, 13), "amarelo", z=3, curva=50)), "regras": lambda o: (o.haste("M80 46L80 114M62 116L98 116", 5, "preto", 7), o.haste("M46 62Q80 48 114 62", 4.4, "preto", 8), o.haste("M46 62L36 86M46 62L56 86M114 62L104 86M114 62L124 86", 1.6, "preto", 5), o.placa(poli([(32, 86), (60, 86), (54, 97), (38, 97)]), "laranja", z=6), o.placa(poli([(100, 86), (128, 86), (122, 97), (106, 97)]), "amarelo", z=6)), "seguro": lambda o: o.placa(pt([(80, 40), (50, 52), (52, 88), (80, 120), (108, 88), (110, 52)]), "laranja", z=7, curva=60)}
FUNDO = {"regras": "branco", "primeira": "igapo", "ato-1": "#7fa39c", "ato-2": "igapo2", "ato-3": "amarelo", "ato-4": "igapo", "transferir": "branco", "calibrado": "igapo", "revisao": "laranja", "sequencia": "igapo2", "projeto": "branco", "oficina": "laranja", "seguro": "branco"}
def selo(n):
    o = Obra(160, 172, 2, semente=len(n)); o.vao = .3; o.haste("M80 0L80 14", 2, "preto", 3); o.placa(circ(80, 80, 64), FUNDO[n], z=7, esp=3, curva=50); SELO[n](o); o.salvar(IMG/f"selos/{n}.webp", q=88)
def eel():
    with Pool(4) as p:
        for h in ("normal", "feliz"):
            q = p.map(quadro, [(h, k) for k in range(NF)]); t = Image.new("RGBA", (600, q[0].height*NF)); [t.paste(i, (0, k*i.height)) for k, i in enumerate(q)]; t.save(IMG/f"eel-{h}-tira.webp", quality=80, method=6); q[0].save(IMG/("eel.webp" if h == "normal" else "eel-feliz.webp"), quality=88, method=6)
        quadro(("preocupa", 0)).save(IMG/"eel-preocupa.webp", quality=88, method=6); print("eel", q[0].size)
def poses(so=None):
    """Eel em outras curvas: salto (fim de missão), firme (acerto), caido (erro) e solto (404, com um fio na boca)"""
    from bichos import eel as E
    for n, w, h, y0, hm, p in (("salto", 740, 480, 330, "feliz", "salto"), ("firme", 780, 400, 190, "feliz", "firme"), ("caido", 740, 470, 120, "preocupa", "caido"), ("solto", 900, 520, 190, "preocupa", None)):
        if so and n != so: continue
        o = Obra(w, h, 2, ox=0)
        if n == "solto":
            o.haste("M44 14V196", 5, "aco2", 5); o.rebite(44, 14, 8); o.haste("M44 196A34 34 0 1 1 43.900 196", 8, "laranja", 6)
        E(o, 145 if n == "solto" else 0, hm, pose=p, y0=y0); o.salvar(IMG/f"eel-{n}.webp", q=88, larg=700)
def comunidades():
    def esc(o): M.casa(o, 160, 96, 150, telha="laranja"); M.casa(o, 250, 126, 74, telha="amarelo", luz="laranja"); o.placa(circ(160, 72, 13), "branco", z=3, curva=50); o.haste("M160 72L160 63M160 72L167 75", 2, "preto", 1)
    def vila(o): M.casa(o, 92, 116, 84, telha="amarelo", luz="laranja"); M.casa(o, 176, 98, 104); M.casa(o, 262, 122, 74, telha="igapo2")
    def sitio(o):
        M.casa(o, 108, 92, 104); o.placa(pt([(196, 172), (214, 150), (252, 148), (274, 166), (298, 150), (296, 192), (274, 176), (250, 194), (214, 192)]), "laranja", z=6, curva=60); o.placa(circ(212, 168, 3), "preto", z=1, gasto=0)
        for x, y in ((236, 78), (262, 104)): o.placa(pt([(x, y-26), (x+15, y), (x, y+26), (x-15, y)]), "#5f8f3d", z=5, curva=60)
    def cond(o):
        for x, y, c in ((70, 74, "branco"), (140, 40, "amarelo"), (212, 62, "branco")):
            o.placa(R(x, y, 60, 178-y, 2), c, z=6, curva=0); o.placa(R(x-5, y-9, 70, 12, 2), "laranja", z=7)
            for i in range(2):
                for j in range(int((170-y)//30)): o.placa(R(x+10+i*24, y+14+j*28, 15, 15, 1.5), "igapo2" if (i+j) % 3 else "laranja", z=1, gasto=.3)
    for n, f in (("vila", vila), ("escola", esc), ("sitio", sitio), ("condominio", cond)):
        o = Obra(340, 204, 2, semente=len(n)); f(o); o.salvar(IMG/f"com-{n}.webp", q=88)
def miudos():
    """ilhós das chapas penduradas e o desgaste que vai por cima dos discos desenhados pela bancada"""
    o = Obra(40, 40, 4); o.placa(circ(20, 20, 11), "aco", z=3, curva=50, gasto=.3); o.placa(circ(20, 20, 5.4), "preto", z=.5, gasto=0, curva=50); o.salvar(IMG/"ilhos.webp", q=92, larg=80)
    o = Obra(140, 140, 3, semente=11); o.placa(circ(70, 70, 62), "#808080", z=6, curva=50, gasto=1.5, brilho=.14); a = o.imagem(False).astype(np.float32)/255; l = a[..., :3].mean(-1); m = a[..., 3]; b = .50
    f = np.where(l > b, 1., 0.); al = np.clip(np.abs(l-b)*1.5, 0, .75)*m; Image.fromarray((np.dstack([f, f, f, al])*255).astype(np.uint8)).resize((200, 200), Image.LANCZOS).save(IMG/"disco.webp", quality=88)
if __name__ == "__main__":
    P = sys.argv[1:] or ["interface", "logo", "mundos", "bichos", "retratos", "selos", "eel", "poses", "comunidades", "miudos"]
    if "interface" in P: interface()
    if "logo" in P: logo()
    with Pool(4) as p:
        if "mundos" in P: p.map(mundo, range(12))
        if "bichos" in P: p.map(bicho, BICHO)
        if "retratos" in P: p.map(retrato, [("eel", "normal"), ("eel", "feliz"), ("eel", "preocupa"), ("cica", "normal"), ("tuim", "normal"), ("jacana", "normal")])
        if "selos" in P: p.map(selo, SELO)
    if "eel" in P: eel()
    if "poses" in P: poses()
    if "comunidades" in P: comunidades()
    if "miudos" in P: miudos()
