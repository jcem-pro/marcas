"""Conferência offline do site montado, dos kits, do acervo e da política de formatos."""
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from gerar import brands, host, out, root, tones


def require(condition, context):
    if not condition:
        raise ValueError(context)


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for k,url in attrs:
            if k not in ('src','href','srcset','data-play') or not url:
                continue
            link = urlsplit(url)
            if link.scheme in ['https','data']:
                continue
            path = (page.parent/link.path).resolve() if link.path else page
            if path.is_dir():
                path = path/'index.html'
            require(path.is_relative_to(out) and path.is_file() and path.stat().st_size, (page,url))
            if link.fragment:
                require(f'id="{link.fragment}"' in path.read_text(encoding='utf8'), (page,url))


def check_image(file):
    data = file.read_bytes()
    if file.suffix=='.webp':
        require(data[:4]==b'RIFF' and data[8:12]==b'WEBP' and
                len(data)==int.from_bytes(data[4:8],'little')+8,file)
    if file.suffix=='.png':
        require(data.startswith(b'\x89PNG\r\n\x1a\n'), file)
    if file.suffix=='.svg':
        ET.fromstring(data)


def frame_times(data):
    """Lê durações dos blocos ANMF sem confundir a carga comprimida com cabeçalhos."""
    pos = 12
    times = []
    while pos+8<=len(data):
        size = int.from_bytes(data[pos+4:pos+8],'little')
        if data[pos:pos+4]==b'ANMF':
            times.append(int.from_bytes(data[pos+20:pos+23],'little'))
        pos += 8+size+(size%2)
    require(pos==len(data),'Bloco WebP truncado')
    return times


require((out/'CNAME').read_text().strip()==host, 'CNAME')
for page in out.rglob('*.html'):
    Links().feed(page.read_text(encoding='utf8'))
for key,b in brands.items():
    folder = out/key
    name = b['nome']
    official = root/'oficial'/key
    history = folder/'historico'
    page_content = (folder/'index.html').read_text(encoding='utf8')
    for path in folder.rglob('*'):
        if path.is_file() and path.suffix in ('.png','.svg','.webp','.gif'):
            check_image(path)
            if path.suffix in ('.png','.svg','.gif'):
                peer = folder/'webp'/(path.stem+'.webp') if path.parent in [folder/'png',folder/'svg'] else path.with_suffix('.webp')
                require(peer.is_file(),peer)
    with ZipFile(folder/(name+'-Oficial.zip')) as z:
        require(z.testzip() is None,name)
        originals = [p for p in official.rglob('*') if p.is_file()]
        require(len(z.namelist())==len(originals),name)
        for p in originals:
            rel = p.relative_to(official)
            require(p.read_bytes()==(folder/rel).read_bytes()==z.read(name+'/'+rel.as_posix()), rel)
        for kind in ('simbolo','horizontal','vertical','avatar'):
            for tone in tones:
                for ext in ('svg','png','webp'):
                    path=f'{ext}/{kind}-{tone}.{ext}'
                    require(f'href="{path}"' in page_content and name+'/'+path in z.namelist(),path)
        for needed in ('manual.pdf',f'3d/{key}.glb','web/favicon.ico','web/OFL.txt',f'web/{key}.css'):
            require(name+'/'+needed in z.namelist(),needed)
        if b.get('letras'):
            for kind in ('horizontal','simbolo'):
                for ext,magic in [('webp',b'ANIM'),('gif',b'GIF89a')]:
                    data=z.read(f'{name}/animacao/{kind}.{ext}')
                    require(magic in data[:64],(kind,ext))
                    if key=='jeancarloem' and ext=='webp':
                        require(frame_times(data)==[2200,950,950,950,950],kind)
    with ZipFile(history/'originais.zip') as z:
        for line in z.read('SHA256SUMS').decode().splitlines():
            digest,filename=line.split('  ',1)
            require(sha256(z.read(filename)).hexdigest()==digest,filename)
    trace=(history/'index.html').read_text(encoding='utf8')
    for code,title,desc,path in b['estudos']:
        require(code+' · '+title in trace and path+'.svg' in trace,code)
    print(key,len(originals),'arquivos oficiais e',len(b['estudos']),'estudos conferidos')
