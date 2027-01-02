"""Exportação de JeanCarloEM. Execução manual na raiz, independente do build público."""
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.svgLib.path import parse_path
from PIL import Image
from resvg_py import svg_to_bytes

dest = Path("oficial/jeancarloem/v1")
hist = Path("historico/jcem")
web = dest / "web"
original = ET.parse(hist / "01/C-bloco.svg").getroot()[1]
rotation = original.attrib["transform"]
contours = [p.attrib["d"] for p in original]
letters = ET.parse(hist / "01/C-bloco-letras.svg").getroot()
# A prancha intercala a orientação oficial e a vista de leitura de cada inicial.
highlights = [g[0][1].attrib["d"] for g in letters.findall("{*}g")
              if g[0][1].get("fill") == "#0095E3"]
layers = dict(zip("JCEM", highlights, strict=True))
assert len(set(layers.values())) == 4
night, yellow, blue, ink = "#080E13", "#FFF100", "#0095E3", "#0B192D"
tones = {
    "cor": (ink, ink, "#FFFFFF"), "inversa": (yellow, "#FFFFFF", "#000000"),
    "preta": ("#000000", "#000000", "#FFFFFF"), "branca": ("#FFFFFF", "#FFFFFF", "#000000"),
    "cinza": ("#525960", "#525960", "#EEEEEE")
}


def svg(w, h, art, title="JeanCarloEM"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img"><title>{title}</title>{art}</svg>')


def bg(w, h, color):
    return f'<rect width="{w}" height="{h}" fill="{color}"/>'


def mark(color, x=0, y=0, size=512, highlight="", accent=blue, detail=""):
    overlay = f'<path fill="{accent}" d="{layers[highlight]}"/>' if highlight else detail
    parts = ''.join(f'<path fill="{color}" d="{d}"/>' for d in contours)
    return (f'<g transform="translate({x} {y}) scale({size/512})"><g transform="{rotation}">'
            f'{parts}{overlay}</g></g>')


def nameplate():
    """Fixa o peso e converte a grafia aprovada em contornos independentes de fontes."""
    f = TTFont(web / "plus-jakarta-sans.woff2")
    instantiateVariableFont(f, {"wght": 780}, inplace=True)
    glyphs = f.getGlyphSet()
    advance, paths = 0, []
    for c in "JeanCarloEM":
        glyph = glyphs[f.getBestCmap()[ord(c)]]
        pen = SVGPathPen(glyphs, ntos=lambda x: f"{x:.2f}".rstrip("0").rstrip("."))
        glyph.draw(pen)
        paths.append(f'<path transform="translate({advance} 0)" d="{pen.getCommands()}"/>')
        advance += glyph.width - round(f["head"].unitsPerEm * .032)
    return "".join(paths), advance, f["OS/2"].sCapHeight


glyphs, width, cap = nameplate()


def horizontal(symbol, name, em, highlight="", accent=blue, detail=""):
    """Usa as curvas aprovadas no estudo 03 sem recompor as três partes do nome."""
    master = ET.parse(hist / "03/compacta-inversa.svg").getroot()
    jean, carlo, initials = master.findall("{*}g")[1:]
    jean.set("fill", name)
    carlo.set("fill", name)
    initials.set("fill", em)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    body = mark(symbol, size=256, highlight=highlight, accent=accent, detail=detail)
    master[1] = ET.fromstring(body)
    return ET.tostring(master, encoding="unicode").replace("\n", "")


def word(x, y, size, color):
    return (f'<g fill="{color}" transform="translate({x} {y+cap*size/width}) '
            f'scale({size/width} {-size/width})">{glyphs}</g>')


def render(data, w=None):
    options = {"width": w} if w else {}
    return Image.open(BytesIO(svg_to_bytes(svg_string=data, **options))).convert("RGBA")


def pair(path, im):
    im.save(path.with_suffix(".png"), optimize=True)
    im.save(path.with_suffix(".webp"), lossless=True, method=6)


def triple(name, data, raster=None, folder=None):
    def target(ext):
        base = folder or dest / ext
        base.mkdir(parents=True, exist_ok=True)
        return base / f"{name}.{ext}"
    target("svg").write_text(data, encoding="utf8")
    im = render(data, raster)
    im.save(target("png"), optimize=True)
    im.save(target("webp"), lossless=True, method=6)


def export():
    for tone, (symbol, text, surface) in tones.items():
        master = (hist/"01/C-bloco.svg").read_text(encoding="utf8")
        triple("simbolo-"+tone, master.replace(ink,symbol), 1024)
        name = blue if tone == "inversa" else text
        em = blue if tone == "cor" else symbol
        triple("horizontal-"+tone, horizontal(symbol, name, em), 2520)
        triple("vertical-"+tone, svg(800, 650, mark(symbol, 174, 12, 452)
               + word(20, 516, 760, text)), 1600)
        triple("avatar-"+tone, svg(1024, 1024, bg(1024, 1024, surface)
               + mark(symbol, 160, 160, 704)), folder=None)
    icon = svg(512, 512, mark(yellow, 40, 40, 432))
    app = svg(1024, 1024, mark(yellow, 144, 144, 736))
    triple("app", app, folder=web)
    triple("favicon", icon, 64, web)
    for n in [16,24,32,48,64,180,192,512,1024]:
        kind = "favicon" if n < 100 else "app"
        im = render(icon if n < 100 else app, n*3).resize((n,n), Image.Resampling.LANCZOS)
        pair(web/f"{kind}-{n}", im)
    sizes = [16,24,32,48,64]
    icons = [Image.open(web/f'favicon-{n}.png') for n in sizes]
    icons[-1].save(web/"favicon.ico",sizes=[(n,n) for n in sizes],append_images=icons[:-1])
    (web/"jeancarloem.css").write_text(
        '@font-face{font-family:"Plus Jakarta Sans";src:url("./plus-jakarta-sans.woff2") format("woff2");'
        'font-weight:200 800;font-display:swap}\n'
        f':root{{--jcem-tinta:{ink};--jcem-noite:{night};--jcem-amarelo:{yellow};--jcem-azul:{blue}}}\n',
        encoding="utf8")


def animation(target=dest, accent=blue, detail=""):
    folder = target / "animacao"
    folder.mkdir(exist_ok=True)
    for name in ("simbolo", "horizontal"):
        frames = []
        raster = 1260 if name == "horizontal" else 512
        for l in ["", *"JCEM"]:
            if name == "horizontal":
                data = horizontal(yellow, accent, yellow, l, accent, detail)
            else:
                data = svg(512, 512, mark(yellow,48.0,48.0,416,l,accent,detail))
            frames.append(render(data, raster))
            if not l:
                triple(name+"-poster", data, raster, folder)
            elif name == "simbolo":
                triple("letra-"+l.lower(), data, folder=folder)
        opts = dict(save_all=True, append_images=frames[1:], duration=[2200]+[950]*4, loop=0)
        frames[0].save(folder/f"{name}.webp", lossless=True, method=6, **opts)
        # O GIF permite apenas transparência binária. Reserve o índice zero
        # e descarte cada quadro para não acumular bordas entre as letras.
        indexed = []
        for frame in frames:
            im = Image.new("P", frame.size)
            im.putpalette(bytes.fromhex(f"000000 FFF100 {accent[1:]} FFFFFF"))
            r,g,b,a = frame.split()
            im.paste(1, (0,0,*im.size))
            im.paste(2, (0,0,*im.size), r.point(lambda x: 255 if x<128 else 0))
            im.paste(0, (0,0,*im.size), a.point(lambda x: 255 if x<128 else 0))
            indexed.append(im)
        indexed[0].save(folder/f"{name}.gif", optimize=False, transparency=0,
                        disposal=2, **{**opts,"append_images":indexed[1:]})


def relief(target=dest, diamond=yellow, side="#A47B00"):
    """Extrusão das três ilhas do desenho em metros e vista oblíqua vetorial."""
    import numpy as np
    import trimesh
    from shapely import Polygon, union_all
    from shapely.affinity import rotate
    pieces = []
    for d in contours:
        pen = RecordingPen()
        parse_path(d, pen)
        for op, points in pen.value:
            if op == "moveTo":
                ring = list(points)
            elif op == "lineTo":
                ring.extend(points)
            elif op == "closePath":
                pieces.append(Polygon(ring))
    shape = rotate(union_all(pieces), -45, origin=(0,0))
    meshes, sides, faces = [], [], []
    x0,y0,x1,y1 = shape.bounds
    def project(x,y,z):
        x,y = x-(x0+x1)/2, y-(y0+y1)/2
        return f"{320+13*x-5*y:.3f},{268+3*x+10*y-10*z:.3f}"
    def polygon(points, color):
        return f'<polygon fill="{color}" points="{" ".join(points)}"/>'
    for part in shape.geoms:
        m = trimesh.creation.extrude_polygon(part, 2, engine="earcut")
        m.apply_translation([-(x0+x1)/2,-(y0+y1)/2,0])
        m.apply_transform(np.diag([1,-1,1,1]))
        m.apply_scale(.1/(x1-x0))
        assert m.is_watertight
        color = diamond if abs(part.area-3.5**2)<1e-6 else yellow
        m.visual.vertex_colors=np.tile([*bytes.fromhex(color[1:]),255], (len(m.vertices),1))
        meshes.append(m)
        rings = []
        for loop in [part.exterior, *part.interiors]:
            coords = list(loop.coords)
            for a,b in zip(coords,coords[1:]):
                sides.append(polygon([project(*p,z) for p,z in [(a,0),(b,0),(b,2),(a,2)]], side))
            rings.append("M"+"L".join(project(*p,2) for p in coords)+"Z")
        faces.append(f'<path fill-rule="evenodd" fill="{color}" d="{"".join(rings)}"/>')
    folder = target / "3d"
    folder.mkdir(exist_ok=True)
    components = trimesh.util.concatenate(meshes)
    components.export(folder/"jeancarloem.glb")
    triple("vista", svg(640,512,"".join(sides+faces)), folder=folder)


def archive():
    # A animação vetorial do estudo B tem um ciclo único de quatro segundos.
    motion = hist / "01/B-animacao.svg"
    sequence = []
    for step in ["", *"JCEM", ""]:
        scene = ET.parse(motion).getroot()
        scene.remove(scene.find("{*}style"))
        for p in scene.iterfind(".//{*}path"):
            if step and step in p.attrib["class"].split("-")[1]:
                p.set("fill",blue)
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        sequence.append(render(ET.tostring(scene, encoding="unicode")))
    sequence[0].save(motion.with_suffix(".webp"),save_all=True,append_images=sequence[1:],
                     lossless=True,duration=[400,800,800,800,800,400],loop=1)
    for file in hist.rglob("*.svg"):
        if file.stem=="B-animacao":
            continue
        if not file.with_suffix(".png").exists():
            render(file.read_text(encoding="utf8")).save(file.with_suffix(".png"))
    for file in hist.rglob("*.png"):
        Image.open(file).save(file.with_suffix(".webp"),lossless=True)
    for file in hist.rglob("*.gif"):
        with Image.open(file) as im:
            frames, delays = [], []
            for i in range(im.n_frames):
                im.seek(i)
                frames.append(im.convert("RGBA"))
                delays.append(im.info["duration"])
            frames[0].save(file.with_suffix(".webp"),lossless=True,save_all=True,
                           append_images=frames[1:],duration=delays,loop=0)
            pair(file.parent/(file.stem+"-poster"), frames[0])


if __name__ == "__main__":
    export()
    animation()
    relief()
    archive()
