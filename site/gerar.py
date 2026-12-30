"""Monta as páginas e os kits usando apenas a biblioteca padrão do Python."""
from pathlib import Path
from shutil import copyfile, rmtree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from html import escape
import json
import re
from hashlib import sha256

root = Path(__file__).resolve().parents[1]
src = root / 'site'
out = root / '_site'
config = json.loads((src/'catalogo.json').read_text(encoding='utf-8'))
brands = config['marcas']
host = config['dominio']
owner = config['marca_do_site']
repo = 'https://github.com/jcem-pro/marcas'
tones = {'cor':'Colorida','inversa':'Inversa','preta':'Preta','branca':'Branca','cinza':'Cinza'}
formats = {'svg':'SVG','png':'PNG','webp':'WebP'}


def versions(b):
    """Ordenação numérica das edições oficiais. Não existe diretório latest na fonte."""
    ids = list(b['versoes'])
    if not ids or any(not re.fullmatch(r'v[1-9][0-9]*', v) for v in ids):
        raise ValueError(ids)
    return sorted(ids, key=lambda v: int(v[1:]),reverse=True)


def edition(b, v=None):
    v = v or versions(b)[0]
    return {**b, **b['versoes'][v], 'versao':v[1:]}


def public_name(rel):
    """Um único nome por arquivo dentro de cada edição, sem pastas de formato."""
    name = rel.name.lower()
    if rel.parts[0]=='animacao' and rel.stem in ('horizontal','simbolo'):
        name = rel.stem+'-animado'+rel.suffix
    if not re.fullmatch(r'[a-z0-9-]+[.][a-z0-9]+',name):
        raise ValueError(rel)
    return name


def copy(origin, target):
    if not origin.is_file() or origin.resolve()!=origin or not origin.is_relative_to(root):
        raise ValueError(origin)
    target.parent.mkdir(exist_ok=True,parents=True)
    copyfile(origin,target)


def bundle(target, files):
    with ZipFile(target,'w',ZIP_DEFLATED) as z:
        for path, entry in files:
            item = ZipInfo(entry)
            item.compress_type = ZIP_DEFLATED
            item.external_attr = 0o100644 << 16
            z.writestr(item, path.read_bytes())


def downloads(stem, label):
    links = ''
    for ext,display in formats.items():
        links += f'<a download aria-label="{escape(label)} em {display}" href="{stem}.{ext}">{display}</a>'
    return f'<span class="formats">{links}</span>'


def page(dest, title, intro, content, key=''):
    folder = out/dest
    folder.mkdir(parents=True, exist_ok=True)
    base = '../'*len(Path(dest).parts) or './'
    site = base+owner+'/latest'
    slug = dest+'/' if dest else ''
    nav = f'<a href="{base}#marcas">Marcas</a>'
    if key:
        nav += f'<a href="{base}{key}/latest/#arquivos">Arquivos</a>'
    nav += f'<a href="{base}{key or owner}/historico/">Histórico</a>'
    html = f"""<!doctype html>
<html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Marcas JCEM</title><meta name="description" content="{escape(intro)}">
<link rel="canonical" href="https://{host}/{slug}">
<meta property="og:image" content="https://{host}/{owner}/latest/avatar-inversa.png">
<link rel="icon" type="image/svg+xml" href="{site}/favicon.svg">
<link rel="icon" sizes="32x32" href="{site}/favicon-32.png">
<link rel="apple-touch-icon" href="{site}/app-180.png">
<meta name="color-scheme" content="dark light">
<script src="{base}tema.js"></script>
<link rel="stylesheet" href="{site}/{owner}.css"><link rel="stylesheet" href="{base}site.css">
</head><body id="topo">
<a class="skip" href="#conteudo">Ir ao conteúdo</a>
<header><div class="wrap bar"><a class="brand" href="{base}" aria-label="Marcas JCEM, início">
<span class="sign"><img class="day" src="{site}/simbolo-cor.svg" alt=""><img class="night" src="{site}/simbolo-inversa.svg" alt=""></span>
<span>Marcas <b>JCEM</b></span></a>
<nav aria-label="Principal">{nav}</nav>
<label class="theme"><span class="sr">Tema de cores</span>
<select id="tema" aria-label="Tema de cores"><option value="auto">Sistema</option><option value="dark">Escuro</option><option value="light">Claro</option></select></label>
</div></header>
<main class="wrap" id="conteudo">{content}</main>
<footer><div class="wrap"><a href="https://www.jeancarloem.com/">JeanCarloEM ↗</a><a href="{repo}">GitHub ↗</a><a href="{base}">Central de marcas</a><a href="#topo">Voltar ao topo ↑</a></div></footer>
</body></html>"""
    (folder/'index.html').write_text(html,encoding='utf-8')


def player(stem, label, poster=None):
    poster = poster or stem+'-poster'
    return f"""<div class="player"><picture>
    <source type="image/webp" srcset="{poster}.webp" data-play="{stem}.webp">
    <img src="{poster}.png" data-play="{stem}.gif" alt="{label}">
    </picture><button type="button" hidden>Reproduzir animação</button></div>"""


def history(key, b):
    folder = out/key/'historico'
    folder.mkdir()
    heritage = root/'historico'/b['historico']
    if 'estudos' not in b:
        body = f"""<section class="opening"><a href="../latest/">← Manual de {b['nome']}</a>
        <h1>{b['nome']}<span>.</span></h1><p>Histórico da identidade visual</p></section>"""
        for i, v in enumerate(versions(b)):
            data = edition(b,v)
            source = heritage/(v+'.json')
            origin = json.loads(source.read_text(encoding='utf8'))
            copy(source,folder/source.name)
            status = 'Anterior' if i else 'Em uso'
            body += f"""<section class="split"><div><small>{status} · {v}</small>
            <h2>{data['titulo']}</h2><p>{data['conceito']}</p><p>{data['origem']}</p>
            <p>Projeto {origin['repositorio']} · revisão <code>{origin['commit'][:10]}</code></p>
            <div class="links"><a class="primary" href="../{v}/">Manual {v} →</a>
            <a href="../{v}/kit.zip">Kit ZIP ↓</a><a href="{v}.json">Fontes e hashes</a></div></div>
            <div class="sample"><img src="../{v}/horizontal-cor.svg" alt="{b['nome']} · {v}"></div></section>"""
        page(key+'/historico','Histórico de '+b['nome'],b['origem'],body,key)
        return
    for path in sorted(heritage.rglob('*')):
        if path.is_file() and path.suffix in ('.svg','.png','.webp','.gif','.html'):
            copy(path,folder/path.relative_to(heritage))
    files = [line.split('  ',1)[1] for line in (heritage/'00/SHA256SUMS').read_text().splitlines()]
    bundle(folder/'originais.zip',[(heritage/'00'/f, f) for f in files+['SHA256SUMS']])
    name = b['nome']
    body = f"""<section class="opening"><a href="../latest/">← Manual de {name}</a>
    <h1>Histórico<span>.</span></h1><p>Da primeira assinatura à escolha do {b['titulo']}. Os estudos documentam o processo de criação. Use a versão oficial nas aplicações atuais.</p></section>
    <section class="split"><div><small>Origem</small><h2>O desenho original</h2><p>{b['origem']}</p>
    <p>Amarelo <code>#FFF100</code> e azul <code>#0095E3</code> são as cores do GIF. O acervo inclui PSDs, imagens, ícones e manifesto.</p>
    <div class="links"><a download href="originais.zip">Originais · ZIP ↓</a><a href="00/logo-animado.gif">GIF</a><a href="00/logo-animado.webp">WebP</a></div></div>
    {player("00/logo-animado","Assinatura original de "+name)}</section>"""
    for num, heading, studies in [('01','Primeiras propostas',b['estudos'][:3]),('02','Variações de B e C',b['estudos'][3:])]:
        body += f'<section><small>Estudo {num}</small><h2>{heading}</h2><div class="grid">'
        for code,title,desc,path in studies:
            badge = '<strong class="badge">Oficial</strong>' if code==b['aprovada'] else ''
            body += f"""<article><div class="sample study"><img loading="lazy" src="{path}.svg" alt="{code} · {title}"></div>
            <h3>{code} · {title} {badge}</h3><p>{desc}</p>{downloads(path,title)}</article>"""
        body += '</div><div class="links">'
        if num=='01':
            body += """<a href="01/comparativo.png">Prancha inicial</a><a href="01/B-letras.svg">Encaixe de B</a>
            <a href="01/B-animacao.webp">Movimento de B</a><a href="01/C-bloco-letras.svg">Encaixe de C</a>
            <a href="01/C-bloco-JCEM.gif">GIF de C</a>"""
        else:
            body += """<a href="02/Comparar.html">Comparar as seis variações</a><a href="02/Comparativo.png">Teste a 16 px</a><a href="02/Encaixes.png">Ver as quatro letras</a>"""
        body+='</div></section>'
    body+=f"""<section><small>Decisão · edição {b['versao']}</small><h2>{b['decisao']} · {b['titulo']}</h2><p>{b['conceito']}</p>
    <div class="links"><a class="primary" href="../latest/">Usar a versão oficial →</a><a href="{repo}/tree/main/historico/{b['historico']}">Acervo no GitHub ↗</a></div></section>"""
    page(key+'/historico','Histórico de '+name,b['origem'],body,key)


def figure(kind,label,tone):
    stem = kind+'-'+tone
    dark = ' dark' if kind!='avatar' and tone in ('branca','inversa') else ''
    caption = tones[tone] if kind=='avatar' else label
    alt = label+' · '+tones[tone]
    return f"""<figure><div class="sample {kind}{dark}"><img loading="lazy" src="{stem}.svg" alt="{alt}"></div>
    <figcaption>{caption}{downloads(stem,alt)}</figcaption></figure>"""


def guide(key, b):
    name = b['nome']
    filename_base = key.replace('.','-')
    version = 'v'+b['versao']
    folder = out/key/version
    official = root/'oficial'/key/version
    files = []
    items = []
    for_version = f'https://{host}/{key}/{version}/'
    def record(filename):
        item = folder/filename
        items.append(dict(nome=filename, url=for_version+filename,
                          sha256=sha256(item.read_bytes()).hexdigest()))
    for path in sorted(official.rglob('*')):
        if path.is_file():
            rel = path.relative_to(official)
            filename = public_name(rel)
            target = folder/filename
            if target.exists() or filename in {'kit.zip','index.html','manifesto.json'}:
                raise ValueError(f'Nome canônico duplicado: {filename}')
            copy(path,target)
            record(filename)
            files.append((path,name+'/'+rel.as_posix()))
    kit = 'kit.zip'
    bundle(folder/kit,files)
    record('kit.zip')
    license_link = '<a href="ofl.txt">Licença da fonte</a>' if (folder/'ofl.txt').exists() else ''
    index = dict(marca=key, versao=version, arquivos=items)
    (folder/'manifesto.json').write_text(json.dumps(index,indent=2)+'\n',encoding='utf8')
    choices = ''.join(f'<a href="../{v}/">{v}</a>' for v in versions(b))
    palette = ''.join(f'<li><i style="background:{color}"></i>{label}<code>{color}</code></li>' for label,color in b['paleta'].items())
    rules = ''.join(f'<div><h3>{title}</h3><p>{b[field]}</p></div>' for title,field in [
        ('Área livre','margem'),('Redução','reducao'),(b['fonte'],'tipografia')])
    samples = ''.join(f'<div class="row"><h3>{label}</h3><div class="grid">'+
        ''.join(figure(k,desc,tone) for k,desc in [('simbolo','Símbolo'),('horizontal','Horizontal'),('vertical','Vertical')])
        +'</div></div>' for tone,label in tones.items())
    avatars = ''.join(figure('avatar','Avatar',tone) for tone in tones)
    motion = ''
    if b.get('letras'):
        letters = ''.join(f'<article><img loading="lazy" src="letra-{l.lower()}.svg" alt="Letra {l} em azul"><h3>{l}</h3><p>{desc}</p></article>' for l,desc in b['letras'].items())
        actions = ''.join(f'<a download href="{kind}-animado.{ext}">{label} · {ext.upper()}</a>' for kind,label in [('simbolo','Símbolo'),('horizontal','Assinatura')] for ext in ('webp','gif'))
        motion = f"""<section id="movimento"><small>Construção</small><h2>As quatro iniciais</h2>
        <div class="letters">{letters}</div><div class="links">{actions}</div>
        <p>A animação revela uma inicial de cada vez. Para uma apresentação estática, use o pôster do kit.</p></section>"""
    demo = player('horizontal-animado',name+' com destaque de cada inicial','horizontal-poster') if motion else f'<div class="sample"><img src="horizontal-cor.svg" alt="{name}"></div>'
    icons = ''.join(f'<li><b>{label} · {size} px</b> <span class="formats"><a download href="{kind}-{size}.png">PNG</a><a download href="{kind}-{size}.webp">WebP</a></span></li>'
                    for kind,label,sizes in [('favicon','Favicon',[16,24,32,48,64]),('app','Aplicativo',[180,192,512,1024])] for size in sizes)
    body = f"""<section class="split lead"><div><small>{b['tipo']}　/　{b['titulo']} · v{b['versao']}</small>
    <h1>{name}</h1><p>{b['conceito']}</p>
    <div class="links"><a class="primary" download href="{kit}">Baixar kit ZIP ↓</a><a href="manual.pdf">Manual PDF ↗</a><a href="../historico/">Ver histórico →</a></div></div>{demo}</section>
    <div class="links local"><a href="#uso">Aplicação</a><a href="#arquivos">Assinaturas</a><a href="#avatares">Avatares</a><a href="#web">Ícones e 3D</a></div>
    {motion}<section id="uso"><small>Diretrizes</small><h2>Aplicação da marca</h2><div class="grid">{rules}</div>
    <h3>Paleta</h3><ul class="palette">{palette}</ul><p>{b['uso']}</p></section>
    <section id="arquivos"><small>Arquivos oficiais</small><h2>Logotipo e logomarca</h2>
    <p>O logotipo é o símbolo isolado. A logomarca combina o símbolo e o nome nas assinaturas horizontal e vertical.</p>{samples}</section>
    <section id="avatares"><h2>Avatares</h2><p>Arquivos de 1024 × 1024 px com margem para corte circular.</p>
    <div class="avatars">{avatars}</div></section>
    <section id="web" class="split"><div><h2>Ícones e relevo</h2><div class="links">
    <a href="favicon.ico">ICO</a><a href="favicon.svg">Favicon SVG</a><a href="app.svg">App SVG</a>
    <a download href="{filename_base}.css">CSS</a>{license_link}</div>
    <ul class="icons">{icons}</ul></div><div><img class="relief" src="vista.webp" alt="Vista do relevo" loading="lazy">
    <div class="links"><a download href="{filename_base}.glb">Modelo 3D · GLB ↓</a>{downloads('vista','Relevo')}</div></div></section>"""
    body += f'''<section><h2>Versões da identidade</h2>
    <p>Para fixar esta edição, use o caminho <code>/{key}/{version}/simbolo-cor.svg</code>. Para acompanhar as atualizações, use <code>/{key}/latest/simbolo-cor.svg</code>.</p>
    <div class="links">{choices}<a href="../latest/">Mais recente · latest</a><a href="manifesto.json">Endereços e hashes</a></div></section>'''
    page(key+'/'+version,name+' · '+version,b['conceito'],body,key)


def aliases(key, brand):
    # Os aliases usam rotas relativas nos dois níveis.
    current = versions(brand)[0]
    base = out/key
    for file in (base/current).rglob('*'):
        if file.is_file():
            link = base/'latest'/file.relative_to(base/current)
            link.parent.mkdir(parents=True,exist_ok=True)
            link.hardlink_to(file)
    (base/'index.html').write_text(
        f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>{brand["nome"]}</title>'
        f'<link rel="canonical" href="https://{host}/{key}/{current}/">'
        '<meta http-equiv="refresh" content="0;url=latest/"><a href="latest/">Abrir manual</a></html>',
        encoding='utf8')

def home():
    cards = ''
    index = ''
    for key,brand in brands.items():
        b = edition(brand)
        name = b['nome']
        index += f'<a href="#{key}">{name}</a>'
        cards += f"""<article id="{key}" class="listing"><a href="{key}/latest/" class="art">
        <img class="day" src="{key}/latest/horizontal-cor.svg" alt="{name}">
        <img class="night" src="{key}/latest/horizontal-inversa.svg" alt="{name}"></a>
        <div class="info"><small>{b['tipo']}　/　v{b['versao']}</small><h3>{name}</h3>
        <p>{b['conceito']}</p><div class="links"><a href="{key}/latest/" class="primary">Manual e arquivos →</a>
        <a href="{key}/historico/">Histórico</a><a href="{key}/latest/kit.zip" download>Kit ZIP ↓</a></div></div></article>"""
    intro = "Manuais, arquivos oficiais e histórico das identidades visuais de JeanCarloEM e seus produtos."
    body = f"""<section class="hero"><div><small>JeanCarloEM　 /　 Identidade visual</small>
    <h1>Central de<br>marcas<span>.</span></h1><p>{intro}</p>
    <div class="links"><a href="#marcas" class="primary">Explorar marcas ↓</a><a href="{owner}/historico/">Ver estudos →</a></div></div>
    <div class="draft" aria-hidden="true"><div class="orbit"></div><img class="day" src="{owner}/latest/simbolo-cor.svg" alt=""><img class="night" src="{owner}/latest/simbolo-inversa.svg" alt=""></div></section>
    <section id="marcas"><small>Catálogo · {len(brands)} identidades</small><h2>Marcas oficiais</h2>
    <div class="links index">{index}</div><div class="catalog">{cards}</div></section>"""
    page('',"Central de marcas",intro,body)


if __name__=='__main__':
    if out.is_symlink() or out.resolve()!=out or getattr(out, 'is_junction', lambda: False)():
        raise ValueError(out)
    if out.exists():
        rmtree(out)
    out.mkdir()
    for slug,brand in brands.items():
        if not all(re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*',s) for s in (slug,brand['historico'])):
            raise ValueError(slug)
        for v in versions(brand):
            guide(slug,edition(brand,v))
        aliases(slug,brand)
        history(slug,edition(brand))
    home()
    for name in ('site.css','tema.js'):
        copy(src/name,out/name)
    (out/'CNAME').write_text(host+'\n',encoding='ascii')
    print('Catálogo gerado em',out)
