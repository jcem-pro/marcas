"""Testes de renderização e quadros. Requer as dependências de exportação."""
from pathlib import Path
from PIL import Image, ImageChops, ImageSequence
from identidade import dest, hist, render


def same(a,b):
    assert a.size==b.size
    for color in ('white','black'):
        def compose(im):
            canvas=Image.new("RGBA",im.size,color)
            return Image.alpha_composite(canvas,im.convert("RGBA")).convert("RGB")
        assert not ImageChops.difference(compose(a),compose(b)).getbbox()


def check_alpha(image, path):
    rgba=image.convert("RGBA")
    alpha=rgba.getchannel("A")
    kind,_,variant=path.stem.partition('-')
    tone=variant.split('-')[0]
    if kind=='avatar':
        assert alpha.getextrema()==(255,255), path
        if tone in ('inversa','branca','preta'):
            bg=255 if tone=='preta' else 0
            for x in (0,rgba.width-1):
                for y in (0,rgba.height-1):
                    assert rgba.getpixel((x,y))==(bg,bg,bg,255), path
        return
    assert alpha.getextrema()==(0,255), (path,alpha.getextrema())
    if kind in ('simbolo','horizontal','vertical') and tone in ('preta','branca'):
        # Uma única tinta nos pixels visíveis, inclusive nas bordas suavizadas.
        ink=255 if tone=='branca' else 0
        colors=rgba.convert('RGB')
        colors.paste((ink,ink,ink),mask=alpha.point(lambda a: 0 if a else 255))
        assert colors.getextrema()==((ink,ink),)*3, path


from roxo import folder as purple, violet
for folder in [purple,*sorted(Path('oficial').glob('*/v*'))]:
    count=0
    for f in folder.rglob('*'):
        if f.suffix=='.svg':
            check_alpha(render(f.read_text(encoding='utf8'),320),f)
        elif f.suffix in ('.png','.webp','.gif'):
            with Image.open(f) as image:
                for frame in ImageSequence.Iterator(image):
                    check_alpha(frame,f)
                if f.suffix=='.png':
                    peer = folder/"webp"/(f.stem+".webp") if f.parent.name=="png" else f.with_suffix(".webp")
                    with Image.open(peer) as other:
                        assert image.size==other.size, f
                        # WebP pode descartar o RGB invisível dos pixels com alfa zero.
                        a,b=image.convert('RGBA'),other.convert('RGBA')
                        diff=ImageChops.difference(a,b)
                        assert not diff.getchannel('A').getbbox(), f
                        if diff.getbbox(alpha_only=False):
                            same(a,b)
        elif f.suffix=='.ico':
            with Image.open(f) as ico:
                assert ico.ico.sizes()=={(s,s) for s in (16,24,32,48,64)},f
                for size in ico.ico.sizes():
                    check_alpha(ico.ico.getimage(size),f)
        else:
            continue
        count+=1
    print(folder,count,'imagens verificadas',flush=True)
same(render((hist/"01/C-bloco.svg").read_text(encoding='utf8')),
     render((dest/"svg/simbolo-cor.svg").read_text(encoding='utf8')))

for tone in ("cor", "inversa"):
    expected = render((hist/f"03/compacta-{tone}.svg").read_text(encoding="utf8"),1260)
    same(expected,render((dest/f"svg/horizontal-{tone}.svg").read_text(encoding="utf8"),1260))
    alt = render((purple/f"svg/horizontal-{tone}.svg").read_text(encoding="utf8"),1260)
    # O losango bicolor pertence apenas ao símbolo. A tipografia tem as mesmas curvas.
    box = (512,0,1260,512)
    assert expected.crop(box).getchannel("A").tobytes()==alt.crop(box).getchannel("A").tobytes()
    for folder in (dest,purple):
        master = (folder/f"svg/horizontal-{tone}.svg").read_text(encoding="utf8")
        for path in (folder/"resolucoes").glob(f"horizontal-{tone}-*.png"):
            with Image.open(path) as preview:
                same(render(master,preview.width),preview)
        if tone=="inversa":
            same(render(master,1260),Image.open(folder/"animacao/horizontal-poster.png"))

def check_motion(folder, name, accent):
    anim = folder/"animacao"
    for fmt in ("gif","webp"):
        im=Image.open(anim/(name+"."+fmt))
        assert im.n_frames==5 and im.info['loop']==0
        for i,l in enumerate("-jcem"):
            im.seek(i)
            frame=im.convert("RGBA")
            assert im.info["duration"]==[2200,950,950,950,950][i]
            if name=="simbolo":
                src="simbolo-poster" if not i else "letra-"+l
                ref=Image.open(anim/(src+".png")).convert("RGBA")
                if fmt=="webp":
                    same(frame,ref)
                else:
                    assert frame.getchannel("A").tobytes()==ref.getchannel("A").point(lambda a: 255 if a>=128 else 0).tobytes()
            else:
                if not i:
                    if fmt=="webp":
                        same(frame,Image.open(anim/"horizontal-poster.png"))
                    wordmark = frame.crop(box)
                else:
                    same(frame.crop(box),wordmark)
                    assert frame.crop((0,0,512,512)).tobytes().count(bytes.fromhex(accent[1:]+"ff"))>500
        print(name,fmt,im.n_frames,"quadros")

for name in ("simbolo","horizontal"):
    check_motion(dest,name,"#0095E3")
    check_motion(purple,name,violet)
