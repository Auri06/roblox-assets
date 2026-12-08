#!/usr/bin/env python3
"""
Escanea las carpetas del repositorio y genera:
  - manifest.json  -> lo lee la skill en tiempo de ejecucion (descarga cada recurso por su ruta)
  - catalog.txt    -> bloque corto de texto con los ids para pegar en la skill de Gemini

Uso:
  python tools/build_manifest.py                              # genera manifest.json y catalog.txt
  python tools/build_manifest.py --base https://cdn.jsdelivr.net/gh/USUARIO/REPO@v1/
  python tools/build_manifest.py --base ... --skill ruta/a/roblox-story-shorts.md
        (reemplaza SOLO el bloque entre <!-- CATALOG:START --> y <!-- CATALOG:END --> de la skill)

Reglas que valida: ids en minusculas con guiones, ropa de 585x559, caras cuadradas, GLB validos,
ningun archivo de mas de 20 MB (limite de jsDelivr), avisa si pasa de 5 MB.
Solo usa la libreria estandar (Pillow es opcional: si esta instalado, revisa el tamano de los PNG).
"""
import argparse, json, re, struct, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_BYTES, WARN_BYTES = 20 * 1024 * 1024, 5 * 1024 * 1024
ATTACH = {"hair": "head", "hats": "head", "glasses": "head", "face": "head", "masks": "head", "held": "hand_r", "back": "torso", "body": "torso"}
errors, warnings = [], []

try:
    from PIL import Image
except ImportError:
    Image = None


def png_size(path):
    if Image:
        with Image.open(path) as im:
            return im.size
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


def check_file(path, rel):
    size = path.stat().st_size
    if size > MAX_BYTES:
        errors.append(f"{rel}: pesa {size/1048576:.1f} MB (jsDelivr no sirve archivos de mas de 20 MB)")
    elif size > WARN_BYTES:
        warnings.append(f"{rel}: pesa {size/1048576:.1f} MB (recomendado menos de 5 MB para que cargue rapido)")


def load_info(folder):
    p = folder / "_info.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{p.relative_to(ROOT)}: JSON invalido ({e})")
    return {}


def scan(folder, exts, kind, extra=None, validate=None):
    out, base = [], ROOT / folder
    if not base.exists():
        return out
    info = load_info(base)
    for path in sorted(base.glob("*")):
        if path.suffix.lower() not in exts or path.name.startswith(("_", ".")):
            continue
        rel = path.relative_to(ROOT).as_posix()
        aid = path.stem
        if not ID_RE.match(aid):
            errors.append(f"{rel}: el nombre debe ir en minusculas, sin espacios ni tildes (ej. mi-camisa-roja)")
            continue
        check_file(path, rel)
        if validate:
            msg = validate(path)
            if msg:
                errors.append(f"{rel}: {msg}")
                continue
        meta = dict(info.get(aid, {}))
        if not meta.get("desc"):
            warnings.append(f"{rel}: sin descripcion en {folder}/_info.json (se usara el nombre)")
        entry = {"id": aid, "path": rel, "desc": meta.pop("desc", aid.replace("-", " ")), **(extra or {})}
        entry.update(meta)
        out.append(entry)
    return out


def v_clothes(path):
    s = png_size(path)
    return None if s in (None, (585, 559)) else f"la ropa debe medir 585x559 px (mide {s[0]}x{s[1]})"


def v_face(path):
    s = png_size(path)
    return None if s is None or (s[0] == s[1] and s[0] >= 128) else f"la cara debe ser cuadrada, minimo 128x128 (mide {s[0]}x{s[1]})"


def v_glb(path):
    with open(path, "rb") as f:
        return None if f.read(4) == b"glTF" else "no es un GLB valido (exporta como glTF Binary .glb)"


def build():
    m = {"version": 1, "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
         "conventions": {"unit": "1 unit = 1 stud", "head": "cubo de 1.2 centrado en el origen, cara hacia +Z",
                         "hand_items": "se extienden hacia -Y desde la mano", "clothes": "plantilla clasica 585x559"}}
    m["faces"] = scan("faces", {".png"}, "face", validate=v_face)
    m["shirts"] = scan("clothes/shirts", {".png"}, "shirt", validate=v_clothes)
    m["pants"] = scan("clothes/pants", {".png"}, "pants", validate=v_clothes)
    acc = []
    for sub in sorted(p.name for p in (ROOT / "accessories").glob("*") if p.is_dir()):
        defaults = {"type": sub, "attach": ATTACH.get(sub, "head"), "offset": [0, 0, 0], "rotation": [0, 0, 0], "scale": 1}
        acc += scan(f"accessories/{sub}", {".glb"}, "accessory", extra=defaults, validate=v_glb)
    m["accessories"] = acc
    m["props"] = scan("props", {".glb"}, "prop", validate=v_glb)
    cast = []
    for p in sorted((ROOT / "cast").glob("*.json")):
        try:
            c = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"cast/{p.name}: JSON invalido ({e})")
            continue
        c.setdefault("id", p.stem)
        cast.append(c)
    m["cast"] = cast
    ids = {k: {a["id"] for a in m[k]} for k in ("faces", "shirts", "pants", "accessories")}
    for c in cast:
        for key, pool in (("shirt", "shirts"), ("pants", "pants"), ("face", "faces")):
            if c.get(key) and c[key] not in ids[pool]:
                errors.append(f"cast/{c['id']}.json: {key} '{c[key]}' no existe en el repositorio")
        for a in c.get("accessories", []):
            if a not in ids["accessories"]:
                errors.append(f"cast/{c['id']}.json: accesorio '{a}' no existe en el repositorio")
    seen = {}
    for k in ("faces", "shirts", "pants", "accessories", "props"):
        for a in m[k]:
            if (k, a["id"]) in seen:
                errors.append(f"id repetido en {k}: {a['id']}")
            seen[(k, a["id"])] = 1
    return m


def catalog(m, base):
    line = lambda items: ", ".join(f"{a['id']} ({a['desc']})" for a in items) or "(none yet)"
    acc = {}
    for a in m["accessories"]:
        acc.setdefault(f"{a['type']}->{a['attach']}", []).append(a)
    rows = [f'const ASSET_BASE = "{base}";', "FACES: " + line(m["faces"]), "SHIRTS: " + line(m["shirts"]), "PANTS: " + line(m["pants"])]
    rows += [f"ACCESSORIES [{k}]: " + line(v) for k, v in acc.items()]
    rows += ["PROPS: " + line(m["props"]), "CAST: " + (", ".join(f"{c['id']} ({c.get('description', '')})" for c in m["cast"]) or "(none yet)")]
    return "\n".join(rows) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="https://cdn.jsdelivr.net/gh/TU_USUARIO/roblox-assets@v1/", help="URL base publica del repositorio (termina en /)")
    ap.add_argument("--skill", help="archivo de la skill donde reemplazar el bloque de catalogo")
    a = ap.parse_args()
    base = a.base if a.base.endswith("/") else a.base + "/"
    m = build()
    (ROOT / "manifest.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    cat = catalog(m, base)
    (ROOT / "catalog.txt").write_text(cat, encoding="utf-8")
    if a.skill:
        p = Path(a.skill)
        text = p.read_text(encoding="utf-8")
        pat = re.compile(r"(<!-- CATALOG:START -->\n).*?(<!-- CATALOG:END -->)", re.S)
        if not pat.search(text):
            errors.append("la skill no tiene los marcadores <!-- CATALOG:START --> y <!-- CATALOG:END -->")
        else:
            p.write_text(pat.sub(lambda mo: mo.group(1) + cat + mo.group(2), text), encoding="utf-8")
            print(f"Catalogo actualizado en {p}")
    n = {k: len(m[k]) for k in ("faces", "shirts", "pants", "accessories", "props", "cast")}
    print("Recursos:", ", ".join(f"{k}={v}" for k, v in n.items()))
    for w in warnings:
        print("AVISO:", w)
    for e in errors:
        print("ERROR:", e)
    print("Listo: manifest.json y catalog.txt" if not errors else f"Corrige {len(errors)} error(es) y vuelve a ejecutar.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
