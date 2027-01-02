"""Contrato dos endereços públicos. As dimensões vêm dos cabeçalhos da imagem."""
import re
from pathlib import Path
from struct import unpack_from

variants = {'cor':'original', 'inversa':'original-invertido', 'preta':'bitonal',
            'branca':'bitonal-invertido','cinza':'cinza','cinza-inversa':'cinza-invertido'}
sizes = (64,96,128,180,192,256,384,512,1024)
favicons = (16,24,32,48,64)


def prior_signature_url(filename):
    """Dimensões publicadas antes da adoção da assinatura compacta de JeanCarloEM v1."""
    match = re.fullmatch(r'((?:roxo-)?logotipo-horizontal-)(\d+)x\d+(-.+\.(?:png|webp|gif))', filename)
    if not match:
        return None
    prefix, width, suffix = match.groups()
    heights = {64:14, 96:20, 128:27, 180:37, 192:40, 256:53, 384:79,
               512:105, 1024:209, 1260:320, 2520:512}
    if int(width) in heights:
        return f'{prefix}{width}x{heights[int(width)]}{suffix}'


def dimensions(path):
    with path.open('rb') as f:
        d = f.read(32)
    if d.startswith(b'\x89PNG\r\n\x1a\n'):
        return unpack_from('>II',d,16)
    if d[:6] in (b'GIF87a',b'GIF89a'):
        return unpack_from('<HH',d,6)
    if d[:4]==b'RIFF' and d[8:12]==b'WEBP':
        if d[12:16]==b'VP8X':
            return tuple(1+int.from_bytes(d[i:i+3],'little') for i in (24,27))
        if d[12:16]==b'VP8L':
            x = unpack_from('<I',d,21)[0]
            return 1+(x&16383),1+((x>>14)&16383)
        if d[12:16]==b'VP8 ':
            return tuple(x&16383 for x in unpack_from('<HH',d,26))
    raise ValueError(path)


def piece(kind,tone,ext,size=None,motion=False):
    if kind in ('horizontal','vertical'):
        prefix = 'logotipo-'+kind
    else:
        prefix = 'logomarca' if kind=='simbolo' else 'avatar'
        if size:
            if size[0]!=size[1]:
                raise ValueError(size)
            prefix += '-quadrado'
    if size:
        prefix += '-%dx%d'%size
    return prefix+'-'+variants[tone]+('-animado' if motion else '')+'.'+ext


def canonical(old, path):
    stem,ext = old.rsplit('.',1)
    if stem=='app' or stem.startswith('app-') or stem=='favicon' or stem.startswith('favicon-'):
        prefix = 'icone' if stem.startswith('app') else 'favicon'
        if ext in ('png','webp'):
            w,h = dimensions(path)
            if w!=h:
                raise ValueError(path)
            return f'{prefix}-{w}x{h}.{ext}'
        return prefix+'.'+ext
    match = re.fullmatch(r'(horizontal|vertical|simbolo|avatar)-(cor|inversa|branca|preta|cinza|cinza-inversa|animado)(?:-\d+)?',stem)
    if not match:
        return old
    kind,tone = match.groups()
    motion = tone=='animado'
    # A animação transparente usa a assinatura inversa sobre a prévia escura.
    return piece(kind,'inversa' if motion else tone,ext,
                 None if ext=='svg' else dimensions(path),motion)


if __name__=='__main__':
    from PIL import Image
    from resvg_py import svg_to_bytes
    from io import BytesIO
    from sys import argv

    for folder in sorted(Path('oficial').glob('*/v[0-9]*')):
        if argv[1:] and folder.relative_to('oficial').as_posix() not in argv[1:]:
            continue
        print(folder,flush=True)
        target = folder/'resolucoes'
        target.mkdir(exist_ok=True)
        for svg in [*sorted((folder/'svg').glob('*.svg')),folder/'web/app.svg']:
            app = svg.stem=='app'
            master = svg.with_suffix('.png') if app else folder/'png'/svg.with_suffix('.png').name
            data = svg.read_text(encoding='utf8')
            for width in sizes:
                if width==dimensions(master)[0] or (app and (svg.parent/f'app-{width}.png').exists()):
                    continue
                path = target/f'{svg.stem}-{width}'
                image = Image.open(BytesIO(svg_to_bytes(svg_string=data,width=width))).convert('RGBA')
                assert image.width==width
                image.save(path.with_suffix('.png'))
                image.save(path.with_suffix('.webp'),lossless=True,method=3)
