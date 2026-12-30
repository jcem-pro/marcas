"""Testes de renderização e quadros. Requer as dependências de exportação."""
from PIL import Image, ImageChops
from identidade import dest, hist, render


def same(a,b):
    assert a.size==b.size
    for color in ('white','black'):
        def compose(im):
            canvas=Image.new("RGBA",im.size,color)
            return Image.alpha_composite(canvas,im.convert("RGBA")).convert("RGB")
        assert not ImageChops.difference(compose(a),compose(b)).getbbox()


for f in dest.rglob("*.png"):
    peer = dest/"webp"/(f.stem+".webp") if f.parent.name=="png" else f.with_suffix(".webp")
    same(Image.open(f),Image.open(peer))
same(render((hist/"01/C-bloco.svg").read_text(encoding='utf8')),
     render((dest/"svg/simbolo-cor.svg").read_text(encoding='utf8')))
for name in ("simbolo","horizontal"):
    anim = dest/"animacao"
    for fmt in ("gif","webp"):
        im=Image.open(anim/(name+"."+fmt))
        assert im.n_frames==5 and im.info['loop']==0
        for i,l in enumerate("-jcem"):
            im.seek(i)
            frame=im.convert("RGB")
            assert im.info["duration"]==[2200,950,950,950,950][i]
            if name=="simbolo":
                src="simbolo-poster" if not i else "letra-"+l
                ref=Image.open(anim/(src+".png")).convert("RGB")
                if fmt=="webp":
                    same(frame,ref)
                else:
                    assert ImageChops.difference(frame,ref).resize((1,1)).getpixel((0,0)) < (5,5,5)
            elif i:
                assert frame.crop((0,0,320,320)).tobytes().count(b'\x00\x95\xe3')>500
        print(name,fmt,im.n_frames,"quadros")
