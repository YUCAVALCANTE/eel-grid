# Ícones do navegador e imagem de compartilhamento, montados com as peças já desenhadas.
from pathlib import Path
from PIL import Image, ImageFilter
D = Path(__file__).resolve().parents[2] / "img"
ab = lambda n: Image.open(D / n).convert("RGBA")
def larg(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
par = ab("parede.webp"); W, H = 1200, 630
o = Image.new("RGBA", (W, H)); [o.paste(par, (x, y)) for x in range(0, W, par.width) for y in range(0, H, par.height)]
def cola(im, x, y): o.alpha_composite(im, (x, y))
luz = Image.new("RGBA", (W, H)); luz.paste((224, 98, 42, 70), (690, 60, 1130, 500)); luz.paste((242, 181, 34, 80), (820, 200, 1160, 560)); o.alpha_composite(luz.filter(ImageFilter.GaussianBlur(70)))
cola(larg(ab("mundo-05.webp"), 470), 690, 0); cola(larg(ab("logo.webp"), 600), 40, 20); cola(larg(ab("eel-feliz.webp"), 700), 60, 265)
o.convert("RGB").save(D / "og.jpg", quality=88, optimize=True)
r = ab("retrato-eel.webp")
for nome, t in (("icone-512.png", 512), ("icone-192.png", 192), ("apple-touch-icon.png", 180), ("favicon-32.png", 32)):
    base = Image.new("RGBA", (512, 512), (239, 234, 220, 255)); base.alpha_composite(r.resize((500, 500), Image.LANCZOS), (6, 6))
    base.convert("RGB").resize((t, t), Image.LANCZOS).save(D / nome, optimize=True)
