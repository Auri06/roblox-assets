#!/usr/bin/env python3
"""
Genera los recursos de EJEMPLO del repositorio (todos originales, CC0):
caras (PNG), ropa (camisas y pantalones 585x559), accesorios y props (GLB) y personajes (cast).

Uso:  python tools/make_examples.py
Requiere: Pillow y numpy.  Puedes borrar este archivo cuando ya tengas tus propios recursos.
"""
import json, math, random, struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_PATHS = ["/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"]


def font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


# ------------------------------------------------------------------ plantilla clasica 585x559
TW, TH = 585, 559
TORSO = dict(up=(231, 8, 128, 64), front=(231, 74, 128, 128), right=(165, 74, 64, 128),
             left=(361, 74, 64, 128), back=(427, 74, 128, 128), down=(231, 204, 128, 64))
R_LIMB = dict(inner=(19, 355, 64, 128), back=(85, 355, 64, 128), outer=(151, 355, 64, 128),
              front=(217, 355, 64, 128), up=(217, 289, 64, 64), down=(217, 485, 64, 64))
L_LIMB = dict(front=(308, 355, 64, 128), outer=(374, 355, 64, 128), back=(440, 355, 64, 128),
              inner=(506, 355, 64, 128), up=(308, 289, 64, 64), down=(308, 485, 64, 64))


def build_clothing(design):
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    for face, (x, y, w, h) in TORSO.items():
        img.paste(design("torso", face, w, h), (x, y))
    for lib in (R_LIMB, L_LIMB):
        for face, (x, y, w, h) in lib.items():
            img.paste(design("limb", face, w, h), (x, y))
    return img


def blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def flames(w, h, base_h, seed):
    im = blank(w, h)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    n = max(3, w // 14)
    step = w / n
    heights = [0.55 + 0.45 * rnd.random() for _ in range(n)]
    for col, k in (((214, 40, 30), 1.0), ((255, 140, 20), 0.72), ((255, 214, 60), 0.45)):
        pts = [(0, h), (0, h - base_h * 0.25 * k)]
        for i in range(n):
            pts += [(i * step + step * 0.5, h - base_h * heights[i] * k), ((i + 1) * step, h - base_h * 0.25 * k)]
        pts += [(w, h)]
        d.polygon(pts, fill=col + (255,))
    return im


def centered_text(im, text, size, fill, y=None, outline=None):
    d = ImageDraw.Draw(im)
    f = font(size)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (im.width - tw) // 2 - bbox[0]
    yy = (im.height - th) // 2 - bbox[1] if y is None else y
    if outline:
        d.text((x, yy), text, font=f, fill=fill, stroke_width=3, stroke_fill=outline)
    else:
        d.text((x, yy), text, font=f, fill=fill)


# ---- camisas
def d_flame(kind, face, w, h):
    im, base = blank(w, h), (26, 27, 34, 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=base)
    if face in ("up", "down"):
        return im
    if kind == "torso":
        im.alpha_composite(flames(w, h, int(h * 0.30), 7))
        if face == "front":
            d.rectangle([w // 2 - 26, 22, w // 2 + 26, 30], fill=(214, 40, 30, 255))
    else:
        d.rectangle([0, h - 14, w, h], fill=(214, 40, 30, 255))
        d.rectangle([0, h - 22, w, h - 18], fill=(255, 214, 60, 255))
    return im


def d_jersey(kind, face, w, h):
    im, base = blank(w, h), (224, 64, 154, 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=base)
    if face in ("up", "down"):
        return im
    if kind == "torso":
        d.rectangle([0, h - 12, w, h], fill=(255, 255, 255, 255))
        if face in ("front", "back"):
            centered_text(im, "7", 78, (255, 255, 255, 255), outline=(60, 20, 60, 255))
    else:
        d.rectangle([0, int(h * 0.55), w, int(h * 0.55) + 10], fill=(255, 255, 255, 255))
        d.rectangle([0, h - 14, w, h], fill=(60, 20, 60, 255))
    return im


def d_racing(kind, face, w, h):
    im, base = blank(w, h), (28, 92, 208, 255)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h], fill=base)
    if face in ("up", "down"):
        return im
    if kind == "torso":
        d.rectangle([0, int(h * 0.80), w, int(h * 0.80) + 8], fill=(255, 140, 20, 255))
        if face == "front":
            patch = Image.new("RGBA", (92, 34), (255, 255, 255, 255))
            centered_text(patch, "RACING", 19, (28, 92, 208, 255))
            im.alpha_composite(patch, (18, 24))
    else:
        d.rectangle([0, 0, w, int(h * 0.42)], fill=(255, 140, 20, 255))
        d.rectangle([0, h - 14, w, h], fill=(255, 255, 255, 255))
    return im


def d_tee(kind, face, w, h):
    im, base = blank(w, h), (244, 244, 244, 255)
    d = ImageDraw.Draw(im)
    if kind == "torso":
        d.rectangle([0, 0, w, h], fill=base)
        if face == "front":
            d.polygon([(w // 2 - 20, 0), (w // 2 + 20, 0), (w // 2, 22)], fill=(60, 60, 70, 255))
    else:  # manga corta: la parte baja del brazo queda transparente (se ve la piel)
        if face == "up":
            d.rectangle([0, 0, w, h], fill=base)
        elif face != "down":
            d.rectangle([0, 0, w, int(h * 0.38)], fill=base)
            d.rectangle([0, int(h * 0.38) - 5, w, int(h * 0.38)], fill=(200, 200, 205, 255))
    return im


# ---- pantalones
def _pants(base, belt, shoe, accent=None, pockets=False, sole=(255, 255, 255, 255)):
    def design(kind, face, w, h):
        im = blank(w, h)
        d = ImageDraw.Draw(im)
        if kind == "torso":
            if face == "up":
                return im
            top = int(h * 0.62) if face != "down" else 0
            d.rectangle([0, top, w, h], fill=base)
            if face != "down":
                d.rectangle([0, top, w, top + 9], fill=belt)
                if face == "front":
                    d.rectangle([w // 2 - 7, top - 1, w // 2 + 7, top + 10], fill=(230, 190, 60, 255))
            return im
        d.rectangle([0, 0, w, h], fill=base)
        if face == "down":
            d.rectangle([0, 0, w, h], fill=shoe)
            return im
        if face == "up":
            return im
        if accent and face in ("outer",):
            d.rectangle([w // 2 - 4, 0, w // 2 + 4, h - 18], fill=accent)
        if pockets and face in ("front", "outer"):
            d.rectangle([8, int(h * 0.30), w - 8, int(h * 0.55)], outline=(0, 0, 0, 110), width=3)
        d.line([(w // 2, 0), (w // 2, h - 18)], fill=(255, 255, 255, 45), width=2)
        d.rectangle([0, h - 18, w, h], fill=shoe)
        d.rectangle([0, h - 5, w, h], fill=sole)
        return im
    return design


# ---- plantilla etiquetada (guia para pintar y para probar la orientacion)
def labeled_template():
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    groups = {"torso": ((120, 170, 255), TORSO, {"up": "UP", "front": "FRONT", "right": "R", "left": "L", "back": "BACK", "down": "DOWN"}),
              "rarm": ((120, 220, 150), R_LIMB, {"inner": "IN", "back": "B", "outer": "OUT", "front": "F", "up": "U", "down": "D"}),
              "larm": ((255, 190, 110), L_LIMB, {"inner": "IN", "back": "B", "outer": "OUT", "front": "F", "up": "U", "down": "D"})}
    for name, (col, rects, labels) in groups.items():
        for face, (x, y, w, h) in rects.items():
            shade = 0.75 if face in ("up", "down") else 1.0
            c = tuple(int(v * shade) for v in col)
            d.rectangle([x, y, x + w - 1, y + h - 1], fill=c + (255,), outline=(20, 20, 30, 255), width=2)
            tile = blank(w, h)
            centered_text(tile, labels[face], 20 if w < 100 else 28, (20, 20, 30, 255))
            img.alpha_composite(tile, (x, y))
            d.polygon([(x + w // 2, y + 4), (x + w // 2 - 6, y + 14), (x + w // 2 + 6, y + 14)], fill=(20, 20, 30, 255))  # flecha = arriba
    for k, t in enumerate(["Plantilla 585x559 (guia)", "La flecha de cada cuadro", "apunta hacia ARRIBA", "IN / OUT = lado interior / exterior"]):
        d.text((8, 8 + k * 14), t, font=font(11), fill=(255, 255, 255, 255))
    return img


# ------------------------------------------------------------------ caras 256x256
def make_face(kind):
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    K, W_, RED, BLUE = (18, 18, 24, 255), (255, 255, 255, 255), (210, 50, 60, 255), (90, 170, 255, 255)
    L, R = 340, 684
    oval = lambda cx, cy, rx, ry, fill=K: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill)
    arc = lambda box, a0, a1, w=30, col=K: d.arc(box, a0, a1, fill=col, width=w)
    line = lambda pts, w=30, col=K: d.line(pts, fill=col, width=w, joint="curve")

    def heart(cx, cy, s):
        d.ellipse([cx - s, cy - s * 0.9, cx, cy + s * 0.1], fill=RED)
        d.ellipse([cx, cy - s * 0.9, cx + s, cy + s * 0.1], fill=RED)
        d.polygon([(cx - s * 0.98, cy - s * 0.2), (cx + s * 0.98, cy - s * 0.2), (cx, cy + s * 1.05)], fill=RED)

    if kind == "neutral":
        oval(L, 430, 38, 58); oval(R, 430, 38, 58); line([(420, 700), (604, 700)], 24)
    elif kind == "happy":
        oval(L, 420, 38, 58); oval(R, 420, 38, 58); arc([320, 520, 704, 800], 20, 160, 34)
    elif kind == "laugh":
        arc([250, 340, 430, 500], 200, 340, 32); arc([594, 340, 774, 500], 200, 340, 32)
        d.pieslice([300, 520, 724, 860], 0, 180, fill=K)
        d.pieslice([330, 640, 694, 860], 0, 180, fill=RED)
        d.rectangle([330, 536, 694, 586], fill=W_)
    elif kind == "shocked":
        for cx in (L, R):
            oval(cx, 430, 74, 84, K); oval(cx, 430, 62, 72, W_); oval(cx, 440, 22, 26, K)
        line([(250, 270), (420, 240)], 26); line([(604, 240), (774, 270)], 26)
        oval(512, 730, 52, 84)
    elif kind == "scared":
        for cx, dx in ((L, 18), (R, 18)):
            oval(cx, 430, 74, 84, K); oval(cx, 430, 62, 72, W_); oval(cx + dx, 440, 18, 22, K)
        pts = [(380 + i * 52, 740 + (26 if i % 2 else -26)) for i in range(0, 6)]
        line(pts, 28)
        d.polygon([(800, 330), (770, 420), (830, 420)], fill=BLUE); oval(800, 424, 32, 32, BLUE)
    elif kind == "angry":
        line([(240, 300), (440, 380)], 36); line([(784, 300), (584, 380)], 36)
        oval(L, 450, 34, 44); oval(R, 450, 34, 44)
        d.rounded_rectangle([340, 640, 684, 780], 26, fill=W_, outline=K, width=18)
        for x in (426, 512, 598):
            line([(x, 650), (x, 770)], 12)
    elif kind == "smug":
        for cx in (L, R):
            d.pieslice([cx - 52, 380, cx + 52, 500], 0, 180, fill=K)
            line([(cx - 60, 440), (cx + 60, 440)], 22)
        arc([380, 560, 760, 800], 25, 105, 32)
        line([(720, 640), (770, 596)], 30)
    elif kind == "sleepy":
        arc([260, 400, 420, 500], 20, 160, 28); arc([604, 400, 764, 500], 20, 160, 28)
        oval(512, 720, 40, 30)
        d.text((770, 180), "Z", font=font(130), fill=(40, 70, 160, 255)); d.text((850, 100), "z", font=font(90), fill=(40, 70, 160, 255))
    elif kind == "crying":
        arc([260, 400, 420, 500], 20, 160, 28); arc([604, 400, 764, 500], 20, 160, 28)
        arc([340, 640, 684, 880], 200, 340, 34)
        for cx in (L, R):
            d.rounded_rectangle([cx - 24, 500, cx + 24, 720], 24, fill=BLUE)
    elif kind == "heart-eyes":
        heart(L, 440, 78); heart(R, 440, 78); arc([320, 540, 704, 820], 20, 160, 34)
    return im.resize((256, 256), Image.LANCZOS)


# ------------------------------------------------------------------ GLB (mini escritor)
def srgb2lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(srgb2lin(int(h[i:i + 2], 16)) for i in (0, 2, 4))


class Mesh:
    def __init__(self):
        self.p, self.n, self.c, self.i = [], [], [], []

    def add(self, pts, nrm, idx, color):
        base = len(self.p)
        self.p += [tuple(map(float, x)) for x in pts]
        self.n += [tuple(map(float, x)) for x in nrm]
        self.c += [hexrgb(color)] * len(pts)
        self.i += [base + k for k in idx]

    def _rot(self, rot):
        rx, ry, rz = [math.radians(a) for a in rot]
        cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        return Rz @ Ry @ Rx

    def box(self, c, s, color, rot=(0, 0, 0)):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        faces = [((1, 0, 0), [(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)]),
                 ((-1, 0, 0), [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)]),
                 ((0, 1, 0), [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)]),
                 ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)]),
                 ((0, 0, 1), [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]),
                 ((0, 0, -1), [(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)])]
        R = self._rot(rot)
        for nrm, quad in faces:
            pts = [R @ np.array(q) + np.array(c) for q in quad]
            self.add(pts, [R @ np.array(nrm)] * 4, [0, 1, 2, 0, 2, 3], color)

    def lathe(self, c, profile, color, rot=(0, 0, 0), seg=12, scale=(1, 1, 1)):
        """Solido de revolucion alrededor de Y. profile = [(radio, y), ...] de abajo hacia arriba (caras hacia afuera)."""
        R = self._rot(rot)
        S = np.array(scale, dtype=float)
        place = lambda v: R @ (np.array(v) * S) + np.array(c)
        norm = lambda n: (lambda w: w / (np.linalg.norm(w) or 1.0))(R @ (np.array(n) / S))
        for a in range(len(profile) - 1):
            (r0, y0), (r1, y1) = profile[a], profile[a + 1]
            dr, dy = r1 - r0, y1 - y0
            ln = math.hypot(dr, dy) or 1.0
            nr, ny = dy / ln, -dr / ln
            for k in range(seg):
                t0, t1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
                pts = [place((r0 * math.cos(t0), y0, r0 * math.sin(t0))), place((r0 * math.cos(t1), y0, r0 * math.sin(t1))),
                       place((r1 * math.cos(t1), y1, r1 * math.sin(t1))), place((r1 * math.cos(t0), y1, r1 * math.sin(t0)))]
                nrm = [norm((nr * math.cos(t), ny, nr * math.sin(t))) for t in (t0, t1, t1, t0)]
                self.add(pts, nrm, [1, 0, 3, 1, 3, 2], color)
        for idx, up in ((0, False), (len(profile) - 1, True)):
            r, y = profile[idx]
            if r < 1e-6:
                continue
            ring = [place((r * math.cos(2 * math.pi * k / seg), y, r * math.sin(2 * math.pi * k / seg))) for k in range(seg)]
            pts = [place((0, y, 0))] + ring
            tris = []
            for k in range(seg):
                k2 = (k + 1) % seg
                tris += ([0, 1 + k2, 1 + k] if up else [0, 1 + k, 1 + k2])
            self.add(pts, [norm((0, 1 if up else -1, 0))] * len(pts), tris, color)

    def cyl(self, c, r, h, color, rot=(0, 0, 0), seg=12, r2=None):
        r2 = r if r2 is None else r2
        self.lathe(c, [(r, -h / 2), (r2, h / 2)], color, rot, seg)

    def dome(self, c, r, color, scale=(1, 1, 1), rot=(0, 0, 0), seg=14, rings=5):
        prof = [(r * math.cos(math.pi / 2 * k / rings), r * math.sin(math.pi / 2 * k / rings)) for k in range(rings + 1)]
        prof[-1] = (0.0, prof[-1][1])
        self.lathe(c, prof, color, rot, seg, scale)

    def ball(self, c, r, color, seg=12, rings=6):
        prof = [(r * math.sin(math.pi * k / rings), -r * math.cos(math.pi * k / rings)) for k in range(rings + 1)]
        prof[0] = (0.0, prof[0][1]); prof[-1] = (0.0, prof[-1][1])
        self.lathe(c, prof, color, (0, 0, 0), seg)

    def save(self, path):
        P = np.array(self.p, dtype="<f4"); N = np.array(self.n, dtype="<f4"); C = np.array(self.c, dtype="<f4")
        I = np.array(self.i, dtype="<u4" if len(self.p) > 65535 else "<u2")
        blobs = [I.tobytes(), P.tobytes(), N.tobytes(), C.tobytes()]
        pad = lambda b: b + b"\x00" * ((4 - len(b) % 4) % 4)
        views, off = [], 0
        for b, tgt in zip(blobs, (34963, 34962, 34962, 34962)):
            views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": tgt})
            off += len(pad(b))
        j = {"asset": {"version": "2.0", "generator": "make_examples.py (CC0)"},
             "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
             "meshes": [{"primitives": [{"attributes": {"POSITION": 1, "NORMAL": 2, "COLOR_0": 3}, "indices": 0, "material": 0}]}],
             "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0.0, "roughnessFactor": 0.6}}],
             "accessors": [{"bufferView": 0, "componentType": 5125 if I.dtype == np.uint32 else 5123, "count": len(I), "type": "SCALAR"},
                           {"bufferView": 1, "componentType": 5126, "count": len(P), "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()},
                           {"bufferView": 2, "componentType": 5126, "count": len(N), "type": "VEC3"},
                           {"bufferView": 3, "componentType": 5126, "count": len(C), "type": "VEC3"}],
             "bufferViews": views, "buffers": [{"byteLength": off}]}
        jb = json.dumps(j, separators=(",", ":")).encode()
        jb += b" " * ((4 - len(jb) % 4) % 4)
        binb = b"".join(pad(b) for b in blobs)
        total = 12 + 8 + len(jb) + 8 + len(binb)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(jb), b"JSON") + jb + struct.pack("<I4s", len(binb), b"BIN\x00") + binb)


# Convencion: 1 unidad = 1 stud. Cabeza = cubo de 1.2 centrado en el origen, la cara mira a +Z.
def acc_hair_spiky():
    m, rnd = Mesh(), random.Random(3)
    m.box((0, 0.56, -0.02), (1.28, 0.18, 1.28), "#8f949c")
    m.box((0, 0.12, -0.62), (1.28, 0.92, 0.12), "#8f949c")
    for sx in (-1, 1):
        m.box((sx * 0.63, 0.30, -0.05), (0.1, 0.5, 1.0), "#8f949c")
    for ix in range(-2, 3):
        for iz in range(-2, 2):
            x, z = ix * 0.26 + rnd.uniform(-0.04, 0.04), iz * 0.28 - 0.1 + rnd.uniform(-0.04, 0.04)
            m.lathe((x, 0.62, z), [(0.15, 0), (0.0, 0.36 + rnd.uniform(0, 0.16))], "#b5bac2" if (ix + iz) % 2 else "#9ea3ab",
                    rot=(rnd.uniform(-14, 14), 0, rnd.uniform(-14, 14)), seg=6)
    return m


def acc_hair_messy():
    m, rnd = Mesh(), random.Random(9)
    m.box((0, 0.56, -0.02), (1.28, 0.2, 1.28), "#5a3a22")
    m.box((0, 0.1, -0.62), (1.28, 0.95, 0.12), "#5a3a22")
    for sx in (-1, 1):
        m.box((sx * 0.63, 0.25, 0.0), (0.1, 0.6, 1.05), "#5a3a22")
    for _ in range(14):
        m.box((rnd.uniform(-0.55, 0.55), 0.68 + rnd.uniform(0, 0.12), rnd.uniform(-0.55, 0.45)),
              (rnd.uniform(0.22, 0.4), rnd.uniform(0.18, 0.3), rnd.uniform(0.22, 0.4)), "#6e4a2c" if rnd.random() > .4 else "#4b2f1a",
              rot=(rnd.uniform(-25, 25), rnd.uniform(0, 90), rnd.uniform(-25, 25)))
    m.box((0, 0.58, 0.58), (1.0, 0.16, 0.14), "#5a3a22")  # flequillo
    return m


def acc_hair_bun():
    m = Mesh()
    m.box((0, 0.56, -0.02), (1.28, 0.2, 1.28), "#6b3f24")
    m.box((0, 0.0, -0.62), (1.28, 1.1, 0.12), "#6b3f24")
    for sx in (-1, 1):
        m.box((sx * 0.63, 0.15, 0.0), (0.1, 0.8, 1.05), "#6b3f24")
    m.box((0, 0.58, 0.58), (1.0, 0.18, 0.14), "#6b3f24")
    m.ball((0, 0.98, -0.28), 0.3, "#7d4a2b")
    m.box((0, 0.74, -0.28), (0.5, 0.08, 0.5), "#e0409a")  # liga rosa
    return m


def acc_cap_red():
    m = Mesh()
    m.dome((0, 0.5, 0), 0.68, "#d8342c", scale=(1, 0.8, 1))
    m.box((0, 0.53, 0.82), (1.0, 0.07, 0.5), "#a82320")
    m.ball((0, 1.04, 0), 0.07, "#a82320", seg=8, rings=4)
    m.box((0, 0.44, 0.0), (1.28, 0.1, 1.28), "#a82320")
    return m


def acc_beanie():
    m = Mesh()
    m.dome((0, 0.46, 0), 0.7, "#f2c230", scale=(1, 0.85, 1))
    m.cyl((0, 0.52, 0), 0.72, 0.2, "#d9a516")
    m.ball((0, 1.1, 0), 0.16, "#fff4c4", seg=8, rings=5)
    return m


def acc_glasses_round():
    m = Mesh()
    for sx in (-1, 1):
        m.cyl((sx * 0.29, 0.1, 0.63), 0.21, 0.06, "#14141a", rot=(90, 0, 0), seg=16)
        m.box((sx * 0.62, 0.1, 0.3), (0.05, 0.05, 0.66), "#14141a")
    m.box((0, 0.14, 0.64), (0.14, 0.05, 0.05), "#14141a")
    return m


def acc_beard_white():
    m = Mesh()
    m.box((0, -0.34, 0.585), (0.92, 0.36, 0.1), "#f0f0f0")
    m.box((0, -0.62, 0.6), (0.52, 0.34, 0.1), "#e4e4e4")
    m.box((0, -0.88, 0.6), (0.2, 0.2, 0.09), "#f0f0f0")
    m.box((0, -0.1, 0.64), (0.56, 0.1, 0.08), "#f7f7f7")
    for sx in (-1, 1):
        m.box((sx * 0.59, -0.3, 0.3), (0.08, 0.4, 0.6), "#e8e8e8")
    return m


def acc_mask_bandana():
    m = Mesh()
    m.box((0, -0.3, 0.6), (1.26, 0.56, 0.1), "#1a1a22")
    for sx in (-1, 1):
        m.box((sx * 0.62, -0.28, 0.25), (0.08, 0.5, 0.7), "#1a1a22")
    m.box((0, -0.28, -0.62), (1.26, 0.5, 0.1), "#1a1a22")
    return m


def acc_blaster():
    """Objeto en la mano (attach hand_r): se extiende hacia -Y como prolongacion del brazo."""
    m = Mesh()
    m.box((0, -0.35, 0), (0.28, 0.62, 0.34), "#3b3f4a")
    m.box((0, -0.85, 0.02), (0.16, 0.5, 0.16), "#8e5be8")
    m.box((0, -0.2, -0.3), (0.2, 0.34, 0.2), "#2b2e36")
    m.box((0, -0.12, 0.2), (0.1, 0.16, 0.08), "#ffd23f")
    return m


def prop_crate():
    m = Mesh()
    m.box((0, 0.5, 0), (1, 1, 1), "#e0652a")
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box((sx * 0.46, 0.5, sz * 0.46), (0.12, 1.02, 0.12), "#b94a17")
    for y in (0.04, 0.96):
        m.box((0, y, 0), (1.02, 0.1, 1.02), "#b94a17")
    return m


def prop_pine():
    m = Mesh()
    m.cyl((0, 0.5, 0), 0.22, 1.0, "#7a4b24", seg=8)
    for i, (r, y, h) in enumerate(((1.5, 0.9, 1.5), (1.15, 1.8, 1.4), (0.8, 2.6, 1.3))):
        m.lathe((0, y, 0), [(r, 0), (0, h)], ("#2f9e44", "#38b24d", "#43c65a")[i], seg=8)
    return m


def prop_house():
    m = Mesh()
    m.box((0, 1.5, 0), (4, 3, 4), "#3fb6c9")
    m.box((0, 3.15, 0), (4.5, 0.3, 4.5), "#d8342c")
    m.box((0, 3.6, 0), (3.4, 0.6, 3.4), "#e0453b")
    m.box((0, 4.0, 0), (2.2, 0.4, 2.2), "#e85a4f")
    m.box((0, 1.0, 2.01), (1, 2, 0.1), "#7a4b24")
    for sx in (-1, 1):
        m.box((sx * 1.3, 1.9, 2.01), (0.9, 0.9, 0.1), "#bfe8ff")
        m.box((sx * 1.3, 1.9, 2.03), (1.0, 1.0, 0.04), "#ffffff")
    return m


# ------------------------------------------------------------------ catalogo de ejemplos
FACES = {"neutral": "calm, neutral dots and a straight mouth", "happy": "smiling, happy", "laugh": "big laugh, closed eyes, open mouth with tongue",
         "shocked": "shocked, wide eyes, round open mouth", "scared": "scared, wide eyes, wobbly mouth, sweat drop", "angry": "angry, slanted brows, gritted teeth",
         "smug": "smug, half-lidded eyes, smirk", "sleepy": "sleepy, closed eyes, small mouth, floating Z", "crying": "crying, closed eyes, frown, tears",
         "heart-eyes": "in love, red heart eyes, big smile"}
SHIRTS = {"shirt-flame-black": ("black long-sleeve shirt with a flame hem and red cuffs", d_flame),
          "shirt-jersey-pink": ("pink sports jersey with a white number 7 and white stripes", d_jersey),
          "shirt-racing-blue": ("blue racing jacket with orange sleeves and a white RACING patch", d_racing),
          "shirt-white-tee": ("plain white short-sleeve T-shirt (bare forearms)", d_tee)}
PANTS = {"pants-jeans-blue": ("blue jeans with belt and black shoes", _pants((59, 102, 179, 255), (40, 30, 24, 255), (20, 20, 24, 255), sole=(235, 235, 235, 255))),
         "pants-black-cargo": ("black cargo pants with a yellow side stripe, pockets and white sneakers", _pants((30, 30, 34, 255), (60, 60, 64, 255), (245, 245, 245, 255), accent=(255, 214, 60, 255), pockets=True, sole=(160, 160, 170, 255))),
         "pants-khaki": ("khaki pants with dark belt and brown shoes", _pants((200, 170, 106, 255), (70, 48, 30, 255), (92, 58, 34, 255), pockets=True, sole=(60, 38, 22, 255)))}
ACC = {("hair", "hair-spiky-gray"): (acc_hair_spiky, "gray spiky messy hair (elderly or punk look)"),
       ("hair", "hair-messy-brown"): (acc_hair_messy, "messy short brown hair"),
       ("hair", "hair-bun-brown"): (acc_hair_bun, "brown hair with a bun and a pink hair tie"),
       ("hats", "hat-cap-red"): (acc_cap_red, "red baseball cap with brim"),
       ("hats", "hat-beanie-yellow"): (acc_beanie, "yellow knit beanie with white pom-pom"),
       ("glasses", "glasses-round-black"): (acc_glasses_round, "round black sunglasses"),
       ("face", "beard-white-long"): (acc_beard_white, "long white beard with mustache"),
       ("masks", "mask-bandana-black"): (acc_mask_bandana, "black bandana covering the lower face"),
       ("held", "blaster-toy"): (acc_blaster, "toy blaster with a purple barrel (hand item)")}
PROPS = {"crate-orange": (prop_crate, "orange wooden crate 1x1x1"), "pine-tree": (prop_pine, "low-poly pine tree about 4 studs tall"),
         "house-blue": (prop_house, "simple colorful toy house 4x3x4 with red roof, door and windows")}

CAST = {"veteran": {"description": "grumpy veteran: gray spiky hair, round sunglasses, long white beard, black flame-hem shirt",
                    "skin": "#e9b98f", "shirt": "shirt-flame-black", "pants": "pants-black-cargo", "face": "smug",
                    "accessories": ["hair-spiky-gray", "glasses-round-black", "beard-white-long"]},
        "rookie": {"description": "cheerful rookie: red cap, pink jersey, jeans",
                   "skin": "#f1c27d", "shirt": "shirt-jersey-pink", "pants": "pants-jeans-blue", "face": "happy",
                   "accessories": ["hat-cap-red"]},
        "racer": {"description": "racer: messy brown hair, blue racing jacket, khaki pants, holding a blaster",
                  "skin": "#d9a066", "shirt": "shirt-racing-blue", "pants": "pants-khaki", "face": "shocked",
                  "accessories": ["hair-messy-brown", "blaster-toy"]}}


def write_info(folder, entries):
    p = ROOT / folder / "_info.json"
    old = json.loads(p.read_text()) if p.exists() else {}
    for k, v in entries.items():
        old.setdefault(k, v)
    p.write_text(json.dumps(old, indent=1, ensure_ascii=False) + "\n")


def main():
    for fid, desc in FACES.items():
        make_face(fid).save(ROOT / "faces" / f"{fid}.png")
    write_info("faces", {k: {"desc": v} for k, v in FACES.items()})
    for sid, (desc, fn) in SHIRTS.items():
        build_clothing(fn).save(ROOT / "clothes/shirts" / f"{sid}.png")
    write_info("clothes/shirts", {k: {"desc": v[0]} for k, v in SHIRTS.items()})
    for pid, (desc, fn) in PANTS.items():
        build_clothing(fn).save(ROOT / "clothes/pants" / f"{pid}.png")
    write_info("clothes/pants", {k: {"desc": v[0]} for k, v in PANTS.items()})
    labeled_template().save(ROOT / "clothes/_templates/template-labeled.png")
    groups = {}
    for (sub, aid), (fn, desc) in ACC.items():  # los accesorios ahora salen de tools/accessory-maker.html: no se pisan si ya existen
        out = ROOT / "accessories" / sub / f"{aid}.glb"
        if not out.exists():
            fn().save(out)
        groups.setdefault(sub, {})[aid] = {"desc": desc}
    for sub, entries in groups.items():
        write_info(f"accessories/{sub}", entries)
    for pid, (fn, desc) in PROPS.items():
        fn().save(ROOT / "props" / f"{pid}.glb")
    write_info("props", {k: {"desc": v[1]} for k, v in PROPS.items()})
    for cid, c in CAST.items():
        (ROOT / "cast" / f"{cid}.json").write_text(json.dumps({"id": cid, **c}, indent=1, ensure_ascii=False) + "\n")
    print("Ejemplos generados en", ROOT)


if __name__ == "__main__":
    main()
