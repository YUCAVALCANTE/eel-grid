"""Eel.grid: chapa de metal pintada. Cada peça é uma placa recortada à mão, com espessura, tinta fosca, borda gasta e sombra
na placa de baixo e na parede. Luz de galeria: no alto, à esquerda. Unidades = pixels do desenho final; esc = supersampling."""
import numpy as np, cv2, cairosvg
cv2.setNumThreads(1)
from scipy.ndimage import distance_transform_edt as edt
TINTA = {"igapo": "#1f3336", "igapo2": "#2f4a4d", "laranja": "#e0622a", "laranja2": "#f08a3c", "amarelo": "#f2b522", "branco": "#f3eee0", "aco": "#8d979a", "aco2": "#b9c0c1",
         "marrom": "#4b382c", "marrom2": "#6a4d39", "verde": "#5f8f3d", "azul": "#2f6fa3", "cinza": "#b4b3ab", "preto": "#23282a", "creme": "#e8d6ab", "ferrugem": "#8c3b22"}
def cor(c): c = TINTA.get(c, c); return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
class Obra:
    def __init__(s, w, h, esc=2, semente=3, ox=0, oy=0):
        s.w, s.h, s.e, s.ox, s.oy = w, h, esc, ox, oy; s.W, s.H = int(w*esc), int(h*esc); s.n = 0; s.vao = 1  # vao = distância até a parede (sombra)
        s.rgb = np.zeros((s.H, s.W, 3), np.float32); s.a = np.zeros((s.H, s.W), np.float32); s.parede = np.zeros((s.H, s.W), np.float32); s.sem = semente
        r = np.random.default_rng(semente); s.fino = cv2.GaussianBlur(r.standard_normal((s.H, s.W)).astype(np.float32), (0, 0), 1.1*esc); s.fino /= s.fino.std()
        s.largo = s._ruido(70, 5); s.lasca = s._ruido(9, 8)
    def _ruido(s, esc, sem):
        r = np.random.default_rng(sem + s.sem*31); c = esc*s.e; out = 0
        for k, a in ((1, 1), (2, .5), (4, .3)):
            q = c/k; g = r.standard_normal((int(s.H/q)+4, int(s.W/q)+4)).astype(np.float32)
            out = out + a*cv2.resize(g, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC)[:s.H, :s.W]
        return out/out.std()
    def mask(s, frag):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="{s.ox} {s.oy} {s.w} {s.h}"><g fill="#fff" stroke="none" stroke-linecap="round" stroke-linejoin="round">{frag}</g></svg>'
        b = cairosvg.svg2png(svg.encode(), output_width=s.W, output_height=s.H)
        return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED)[:, :, 3].astype(np.float32)/255
    def _desl(s, m, dx, dy, bl):
        q = cv2.warpAffine(m, np.float32([[1, 0, dx*s.e], [0, 1, dy*s.e]]), m.shape[::-1]); return cv2.GaussianBlur(q, (0, 0), max(.3, bl*s.e))
    def _caixa(s, m, z):
        """só a vizinhança da peça entra na conta (o resto da tela não muda)"""
        l = np.where(m.max(1) > .004)[0]; c = np.where(m.max(0) > .004)[0]
        if not len(l): return None
        p = int((40+4*z)*s.e); return np.s_[max(l[0]-p, 0):l[-1]+p, max(c[0]-p, 0):c[-1]+p]
    def _sobre(s, S, c, m):
        k = m[..., None]; s.rgb[S] = s.rgb[S]*(1-k) + c*k; s.a[S] = s.a[S]*(1-m) + m
    def _sombra(s, S, m, z, forca=.5):
        q = s._desl(m, z*.5, z*.8, z*.42)*forca; s.rgb[S] *= (1-q*(s.a[S] > .02))[..., None]
        s.parede[S] = np.maximum(s.parede[S], s._desl(m, (9+z*.8)*s.vao, (15+z*1.2)*s.vao, (5+z*.45)*(.35+.65*s.vao))*.30)
    def placa(s, frag, c, z=5, esp=1.6, gasto=1.0, curva=None, brilho=.10, sombra=.5, tinta2=None):
        """tinta2 = (fragmento, cor): pintura por cima da mesma placa (sem espessura)"""
        m = s.mask(frag) if isinstance(frag, str) else frag; S = s._caixa(m, z)
        if S is None: return m
        M, m = m, m[S]; s._sombra(S, m, z, sombra); hh, ww = m.shape
        base = cor(c); lado = s._desl(m, esp*.7, esp, .25); s._sobre(S, base*.42, np.clip(lado, 0, 1))
        px = np.broadcast_to(base, (hh, ww, 3)).copy()
        for f2, c2 in (tinta2 or []):
            m2 = s.mask(f2)[S][..., None]*.97; px = px*(1-m2) + cor(c2)*m2
        ys, xs = np.where(m > .5)
        if not len(ys): return M
        y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32)
        u, v = (X-x0)/(x1-x0), (Y-y0)/(y1-y0); luz = 1 + brilho*(1-(u+v))
        if curva is not None:  # chapa abaulada: faixa de luz no sentido do ângulo
            a = np.deg2rad(curva); t = (u-.5)*np.cos(a)+(v-.5)*np.sin(a); luz += .20*np.exp(-((t+.16)/.15)**2) - .24*np.clip(t, 0, 1)
        d = edt(m > .5)/s.e; g = cv2.GaussianBlur(m, (0, 0), 1.3*s.e); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
        nn = np.sqrt(gx*gx+gy*gy)+1e-6; borda = (gx*.55+gy*.83)/nn*np.exp(-(d/1.7)**2); luz = luz + .34*np.clip(borda, 0, 1) - .26*np.clip(-borda, 0, 1)
        luz = luz + .016*s.fino[S] + .022*s.largo[S]; px = px*luz[..., None]
        if gasto:  # lasca de tinta na borda: aparece o aço
            q = np.clip((s.lasca[S] - 1.75 + .20*d/gasto)*-6, 0, 1); q = 1-q; q *= (d < 4.5*gasto); ac = cor("aco2")*(.86+.03*s.fino[S][..., None]); q = cv2.GaussianBlur(q.astype(np.float32), (0, 0), .35*s.e)[..., None]*.85; px = px*(1-q)+ac*q
        s._sobre(S, np.clip(px, 0, 1), m); return M
    def haste(s, d, larg=3.2, c="preto", z=5, sombra=.4):
        """vergalhão redondo: claro no meio-alto, escuro embaixo"""
        m = s.mask(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{larg}"/>'); S = s._caixa(m, z)
        if S is None: return
        m = m[S]; s._sombra(S, m, z, sombra)
        g = cv2.GaussianBlur(m, (0, 0), larg*.33*s.e); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)*s.e; gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)*s.e
        l = np.clip(1 + (gy*.8+gx*.5)*larg*.30, .5, 2.6); s._sobre(S, np.clip(cor(c)*l[..., None], 0, 1), m)
    def rebite(s, x, y, r=3.2, c="aco2"):
        s.placa(f'<circle cx="{x}" cy="{y}" r="{r}"/>', c, z=1.6, esp=.8, gasto=0, curva=50, brilho=.25)
    def argola(s, x, y, r=5, c="preto"): s.haste(f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0", 2, c, 2)
    def imagem(s, parede=True):
        a = s.a; k = s.parede*(1 if parede else 0); b = 20*s.e; ry = np.clip(np.minimum(np.arange(s.H), s.H-1-np.arange(s.H))/b, 0, 1); rx = np.clip(np.minimum(np.arange(s.W), s.W-1-np.arange(s.W))/b, 0, 1); k = k*(ry*ry*(3-2*ry))[:, None]*(rx*rx*(3-2*rx))[None]; al = a + (1-a)*k; rgb = s.rgb*(a/np.maximum(al, 1e-4))[..., None] + cor("#1a2526")*(((1-a)*k)/np.maximum(al, 1e-4))[..., None]
        im = np.dstack([np.clip(rgb, 0, 1), al]); im[..., :3] *= im[..., 3:]; im = cv2.resize(im, (s.w, s.h), interpolation=cv2.INTER_AREA); im[..., :3] /= np.maximum(im[..., 3:], 1e-4)
        return (np.clip(im, 0, 1)*255).astype(np.uint8)
    def salvar(s, cam, parede=True, q=86, larg=None):
        from PIL import Image; i = Image.fromarray(s.imagem(parede), "RGBA")
        if larg: i = i.resize((larg, round(s.h*larg/s.w)), Image.LANCZOS)
        i.save(cam, quality=q, method=6) if str(cam).endswith("webp") else i.save(cam); return i
