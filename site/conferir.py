"""Conferência offline do site montado, dos kits, do acervo e da política de formatos."""
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
from gerar import brands, host, out, root, tones, versions, public_name, edition
from arquivos import canonical, dimensions, favicons, prior_signature_url, sizes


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
        svg=ET.fromstring(data)
        if file.stem.removeprefix('roxo-').startswith('avatar-'):
            background=svg.find('{*}rect')
            require(background is not None,file)
            if file.stem.endswith(('-invertido','-inversa','-branca')):
                require(background.get('fill')=='#000000',file)
            elif file.stem in ('avatar-bitonal','avatar-preta'):
                require(background.get('fill')=='#FFFFFF',file)


def check_signature(path, official):
    """A proporção vem da composição original, inclusive se ela for quase quadrada."""
    if not path.stem.startswith(('horizontal','vertical')):
        return
    if path.parent.name=='animacao':
        master=path.parent/(path.stem.split('-')[0]+'-poster.svg')
    else:
        stem=path.stem
        if path.parent.name=='resolucoes':
            stem=stem.rsplit('-',1)[0]
        master=official/'svg'/(stem+'.svg')
    svg=ET.parse(master).getroot()
    w,h=map(float,svg.get('viewBox').split()[2:])
    require(w>0 and h>0,master)
    require(abs(float(svg.get('width'))*h/float(svg.get('height'))-w)<.01,master)
    if path.suffix!='.svg':
        width,height=dimensions(path)
        require(abs(width*h/w-height)<1.01,(path,w,h,width,height))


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


def check_proposals(history, version, source, brand):
    trace = (history/'index.html').read_text(encoding='utf8')
    archive = root/'historico'/brand['historico']
    records = source['fontes']
    with ZipFile(history/f'acervo-{version}.zip') as z:
        require(len(z.namelist())==len(records)+1,version)
        require(json.loads(z.read(version+'.json'))==source,version)
        for entry in records:
            path = archive/entry['local']
            require(sha256(z.read(entry['local'])).hexdigest()==entry['sha256'],path)
            if path.suffix in ('.svg','.png'):
                check_image(path.with_suffix('.webp'))
    selected = [p for p in source['propostas'] if p['pasta']==source['aprovada']]
    require(len(selected)==1 and selected[0]['nome'].endswith(brand['versoes'][version]['titulo']),version)
    for study in source['propostas']:
        preview = '01/'+study['pasta']+'/assinatura-claro.webp'
        require(study['nome'] in trace and preview in trace,study)
        require((history/preview).read_bytes()==(archive/preview).read_bytes(),preview)


require((out/'CNAME').read_text().strip()==host, 'CNAME')
for page in out.rglob('*.html'):
    Links().feed(page.read_text(encoding='utf8'))
def verify(key,b,version):
    folder = out/key/version
    name = b['nome']
    official = root/'oficial'/key/version
    public = folder
    page_content = (folder/'index.html').read_text(encoding='utf8')
    for path in folder.rglob('*'):
        if path.is_file() and path.suffix in ('.png','.svg','.webp','.gif'):
            check_image(path)
            if path.suffix in ('.png','.svg','.gif'):
                peer = path.with_suffix('.webp')
                if path.suffix=='.svg' and path.name.removeprefix('roxo-').startswith(('logomarca-','logotipo-','avatar-','icone.','favicon.')):
                    # Os nomes vetoriais omitem as dimensões. As famílias são conferidas abaixo.
                    continue
                require(peer.is_file(),peer)
    manifest = json.loads((folder/'manifesto.json').read_text(encoding='utf8'))
    require(manifest['versao']==version and manifest['marca']==key,version)
    names={f.name for f in public.iterdir()} - {"manifesto.json","index.html"}
    prefix = None
    if 'alternativa' in b:
        code = b['alternativa']['id']
        prefix = code+'-'
        alt_page = code+'.html'
        names.remove(alt_page)
        require(f'href="{alt_page}"' in page_content,alt_page)
        page_content += (folder/alt_page).read_text(encoding='utf8')
        require(manifest['paletas']=={'original':b['paleta'],code:b['alternativa']['paleta']},key)
    canonical_names=set()
    for item in manifest['arquivos']:
        n = item['nome']
        names.remove(n)
        if key == 'jeancarloem' and version == 'v1':
            previous = prior_signature_url(n)
            if previous and previous != n:
                names.remove(previous)
                require((public/previous).samefile(public/n),previous)
        canonical_names.add(n)
        require(page_content.count(f'<div class="file"><a download href="{n}"')==1,n)
        require(item['url']==f'https://{host}/{key}/{version}/{n}',n)
        require(item['sha256']==sha256((public/n).read_bytes()).hexdigest(),n)
    require('href="manifesto.json"' in page_content,version)
    for family,values in [('favicon',favicons),('icone',sizes)]:
        for size in values:
            for ext in ('png','webp'):
                n=f'{family}-{size}x{size}.{ext}'
                require(n in canonical_names and dimensions(folder/n)==(size,size),n)
    regular = canonical_names
    if prefix:
        regular = {n for n in canonical_names if not n.startswith(prefix)}
        require(canonical_names-regular=={prefix+n for n in regular},prefix)
        colors = root/'paletas'/key/version/code
        with ZipFile(public/(prefix+'kit.zip')) as alt, ZipFile(public/'kit.zip') as base:
            require(alt.namelist()==base.namelist() and alt.testzip() is None,code)
            for entry in alt.namelist():
                rel = (official/entry.split('/',1)[1]).relative_to(official)
                n = canonical(public_name(rel),official/rel)
                src = colors/rel
                target = public/(prefix+n)
                if src.is_file():
                    check_signature(src,colors)
                    require(src.read_bytes()==target.read_bytes(),src)
                    if src.suffix in ('.png','.gif','.webp'):
                        require(dimensions(src)==dimensions(official/rel),src)
                    if n.endswith('-animado.webp'):
                        require(frame_times(src.read_bytes())==[2200,950,950,950,950],src)
                else:
                    require(target.samefile(public/n),target)
                require(alt.read(entry)==target.read_bytes(),entry)
    with ZipFile(public/'kit.zip') as z:
        require(z.testzip() is None,name)
        originals = [p for p in official.rglob('*') if p.is_file()]
        require(len(z.namelist())==len(regular)-1,name)
        widths={}
        for p in originals:
            rel = p.relative_to(official)
            check_signature(p,official)
            old = public_name(rel)
            n = canonical(old,p)
            require(n in canonical_names,n)
            if old!=n and rel.parts[0]!='resolucoes':
                names.remove(old)
                require((public/old).read_bytes()==p.read_bytes(),old)
                if old in ('app.png','app.webp','favicon.png','favicon.webp'):
                    continue
                require((public/old).samefile(public/n),old)
            require(p.read_bytes()==(public/n).read_bytes()==z.read(name+'/'+rel.as_posix()), rel)
            if rel.parts[0] in ('png','webp','resolucoes'):
                kind,tone=rel.stem.split('-')[:2]
                widths.setdefault((kind,tone,p.suffix),set()).add(dimensions(p)[0])
        require(not names,names)
        for kind in ('simbolo','horizontal','vertical','avatar'):
            for tone in tones:
                for ext in ('svg','png','webp'):
                    path=f'{ext}/{kind}-{tone}.{ext}'
                    require(name+'/'+path in z.namelist(),path)
                    if ext!='svg':
                        require(set(sizes)<=widths[kind,tone,'.'+ext],path)
        stem = key.replace('.','-')
        for needed in ('manual.pdf',f'3d/{stem}.glb','web/favicon.ico',f'web/{stem}.css'):
            require(name+'/'+needed in z.namelist(),needed)
        if any(p.suffix=='.woff2' for p in originals):
            require(name+'/web/OFL.txt' in z.namelist(),name)
        if b.get('letras'):
            for kind in ('horizontal','simbolo'):
                for ext,magic in [('webp',b'ANIM'),('gif',b'GIF89a')]:
                    data=z.read(f'{name}/animacao/{kind}.{ext}')
                    require(magic in data[:64],(kind,ext))
                    if key=='jeancarloem' and ext=='webp':
                        require(frame_times(data)==[2200,950,950,950,950],kind)
    print(key,version,len(canonical_names),'arquivos canônicos conferidos',flush=True)


require(versions({'versoes':['v9','v10','v2']})[0]=='v10','Ordem de versões')
for key,brand in brands.items():
    ids = versions(brand)
    require(set(ids)=={p.name for p in (root/'oficial'/key).iterdir()},key)
    for v in ids:
        verify(key,edition(brand,v),v)
    fixed, latest = out/key/ids[0],out/key/'latest'
    for file in fixed.rglob('*'):
        if file.is_file():
            require(file.samefile(latest/file.relative_to(fixed)),file)
    b = edition(brand)
    history=out/key/'historico'
    if 'estudos' not in b:
        for v in ids:
            source = json.loads((history/(v+'.json')).read_text(encoding='utf8'))
            require(len(source['commit'])==40 and source['fontes'],key)
            for entry in source['fontes']:
                require(len(bytes.fromhex(entry['sha256']))==32,entry)
            if 'propostas' in source:
                check_proposals(history,v,source,brand)
        print(key,'latest =',ids[0],len(ids),'edições conferidas')
        continue
    for file in history.rglob('*'):
        if file.suffix in ('.svg','.png','.gif'):
            require(file.with_suffix('.webp').is_file(),file)
    with ZipFile(history/'originais.zip') as z:
        for line in z.read('SHA256SUMS').decode().splitlines():
            digest,filename=line.split('  ',1)
            require(sha256(z.read(filename)).hexdigest()==digest,filename)
    trace=(history/'index.html').read_text(encoding='utf8')
    for code,title,desc,path in b['estudos']:
        require(code+' · '+title in trace and path+'.svg' in trace,code)
    print(key,'latest =',ids[0],len(b['estudos']),'estudos conferidos')
