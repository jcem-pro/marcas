"""Monta as páginas e os kits usando apenas a biblioteca padrão do Python."""
from pathlib import Path
from shutil import copyfile, rmtree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from html import escape
import json
import re
from hashlib import sha256
from arquivos import canonical, prior_signature_url, variants
from downloads import Downloads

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


def page(dest, title, intro, content, key='', filename='index.html'):
    folder = out/dest
    folder.mkdir(parents=True, exist_ok=True)
    base = '../'*len(Path(dest).parts) or './'
    site = base+owner+'/latest'
    slug = dest+'/' if dest else ''
    if filename!='index.html':
        slug += filename
    nav = f'<a href="{base}#marcas">Marcas</a>'
    if key:
        manual = f'{base}{key}/latest/' if filename=='index.html' else ''
        nav += f'<a href="{manual}#arquivos">Arquivos</a>'
    nav += f'<a href="{base}{key or owner}/historico/">Histórico</a>'
    html = f"""<!doctype html>
<html lang="pt-BR"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Marcas JCEM</title><meta name="description" content="{escape(intro)}">
<link rel="canonical" href="https://{host}/{slug}">
<meta property="og:image" content="https://{host}/{owner}/latest/avatar-quadrado-1024x1024-original-invertido.png">
<link rel="icon" type="image/svg+xml" href="{site}/favicon.svg">
<link rel="icon" sizes="32x32" href="{site}/favicon-32x32.png">
<link rel="apple-touch-icon" href="{site}/icone-180x180.png">
<meta name="color-scheme" content="dark light">
<script src="{base}tema.js"></script>
<link rel="stylesheet" href="{site}/{owner}.css"><link rel="stylesheet" href="{base}site.css">
</head><body id="topo">
<a class="skip" href="#conteudo">Ir ao conteúdo</a>
<header><div class="wrap bar"><a class="brand" href="{base}" aria-label="Marcas JCEM, início">
<span class="sign"><img class="day" src="{site}/logomarca-original.svg" alt=""><img class="night" src="{site}/logomarca-original-invertido.svg" alt=""></span>
<span>Marcas <b>JCEM</b></span></a>
<nav aria-label="Principal">{nav}</nav>
<div class="preferences">
<button type="button" id="quadriculado" role="switch" aria-checked="false" hidden>
<span class="track" aria-hidden="true"></span>Quadriculado</button>
<button type="button" id="tema" role="switch" aria-label="Tema escuro" aria-checked="false" hidden>
<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></svg>
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 14.1A9 9 0 0 1 9.9 3.2a9 9 0 1 0 10.9 10.9Z"/></svg>
</button>
</div></div></header>
<main class="wrap" id="conteudo">{content}</main>
<footer><div class="wrap"><a href="https://www.jeancarloem.com/">JeanCarloEM ↗</a><a href="{repo}">GitHub ↗</a><a href="{base}">Central de marcas</a><a href="#topo">Voltar ao topo ↑</a></div></footer>
</body></html>"""
    (folder/filename).write_text(html,encoding='utf-8')


def player(stem, label, poster=None):
    if isinstance(stem,str):
        poster = poster or stem+'-poster'
        webp,gif = stem+'.webp',stem+'.gif'
    else:
        webp,gif = stem
    return f"""<div class="player preview dark"><picture>
    <source type="image/webp" srcset="{poster}.webp" data-play="{webp}">
    <img src="{poster}.png" data-play="{gif}" alt="{label}">
    </picture><button type="button" hidden>Reproduzir animação</button></div>"""


def proposals(heritage, folder, source, origin):
    """O ZIP histórico usa apenas os originais inventariados e seu registro de origem."""
    version = source.stem
    files = [(source,source.name)]
    for entry in origin['fontes']:
        path = heritage/entry['local']
        if not path.resolve().is_relative_to(heritage) or path.is_symlink():
            raise ValueError(path)
        files.append((path,entry['local']))
    bundle(folder/f'acervo-{version}.zip',files)
    cards = ''
    for study in origin['propostas']:
        name = study['pasta']
        status = 'Aprovada' if name==origin['aprovada'] else 'Alternativa'
        preview = f'01/{name}/assinatura-claro.webp'
        copy(heritage/preview,folder/preview)
        cards += f"""<article><div class="sample preview"><img src="{preview}" alt="{study['nome']}"></div>
        <h3>{study['nome']}</h3><small>{status}</small><p>{study['descricao']}</p></article>"""
    for board in ('comparacao.jpg','temas.jpg'):
        copy(heritage/'01'/board,folder/'01'/board)
    rounds = {}
    decision = (heritage/'decisao/HISTORICO.md').read_text(encoding='utf8')
    for row in decision.splitlines():
        if re.match(r'^\| \d+ \|',row):
            number,name,idea,motto = (escape(s.strip()) for s in row.strip('|').split('|'))
            rounds.setdefault(number,[]).append(
                f'<p><strong>{name.strip("*")}</strong> · {idea}<br><em>{motto}</em></p>')
    names = ''.join(f'<div><h3>Rodada {n}</h3>{"".join(items)}</div>' for n,items in rounds.items())
    return f"""<section><small>Estudos · {version}</small><h2>Propostas de identidade</h2>
    <div class="grid">{cards}</div>
    <div class="links"><a href="01/comparacao.jpg">Comparar as propostas</a>
    <a href="01/temas.jpg">Ver os dois temas</a></div>
    <h3>Da apresentação à escolha</h3>
    <p>A pasta <code>01</code> preserva a apresentação anterior à escolha, na revisão
    <code>{origin['apresentacao'][:10]}</code>. A pasta <code>decisao</code> traz o guia aprovado e o histórico
    das propostas de nome, com os lemas sugeridos em cada rodada.</p>
    <div class="links"><a class="primary" download href="acervo-{version}.zip">Baixar acervo histórico · ZIP ↓</a>
    <a href="{version}.json">Revisões e hashes</a></div></section>
    <section><small>Escolha do nome</small><h2>De egwSearch a Berelume</h2>
    <p>Berelume foi escolhido na terceira rodada. Os lemas abaixo fazem parte dos estudos.</p>
    <div class="grid">{names}</div></section>"""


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
            <div class="sample preview"><img src="../{v}/logotipo-horizontal-original.svg" alt="{b['nome']} · {v}"></div></section>"""
            if 'propostas' in origin:
                body += proposals(heritage,folder,source,origin)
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
            body += f"""<article><div class="sample study preview"><img loading="lazy" src="{path}.svg" alt="{code} · {title}"></div>
            <h3>{code} · {title} {badge}</h3><p>{desc}</p>{downloads(path,title)}</article>"""
        body += '</div><div class="links">'
        if num=='01':
            body += """<a href="01/comparativo.png">Prancha inicial</a><a href="01/B-letras.svg">Encaixe de B</a>
            <a href="01/B-animacao.webp">Movimento de B</a><a href="01/C-bloco-letras.svg">Encaixe de C</a>
            <a href="01/C-bloco-JCEM.gif">GIF de C</a>"""
        else:
            body += """<a href="02/Comparar.html">Comparar as seis variações</a><a href="02/Comparativo.png">Teste a 16 px</a><a href="02/Encaixes.png">Ver as quatro letras</a>"""
        body+='</div></section>'
    body+="""<section class="split"><div><small>Estudo 03</small><h2>Assinatura compacta</h2>
    <p>O símbolo Bloco permanece. JEAN e CARLO voltam a ocupar duas linhas, com EM na lateral. A assinatura ocupa metade da largura anterior com o símbolo do mesmo tamanho.</p>
    <div class="links"><a href="03/Comparativo.png">Comparar as assinaturas</a><a href="03/compacta-inversa.svg">Estudo em SVG</a></div></div>
    <div class="sample dark preview"><img loading="lazy" src="03/compacta-inversa.svg" alt="JeanCarloEM com EM em amarelo na vertical"></div></section>"""
    body+=f"""<section><small>Decisão · edição {b['versao']}</small><h2>{b['decisao']} · {b['titulo']}</h2><p>{b['conceito']}</p>
    <div class="links"><a class="primary" href="../latest/">Usar a versão oficial →</a><a href="{repo}/tree/main/historico/{b['historico']}">Acervo no GitHub ↗</a></div></section>"""
    page(key+'/historico','Histórico de '+name,b['origem'],body,key)


def figure(kind,label,tone,links):
    stem = kind+'-'+tone
    preview = '' if kind=='avatar' else ' preview'
    if preview and tone in ('branca','inversa'):
        preview += ' dark'
    caption = tones[tone] if kind=='avatar' else label
    alt = label+' · '+tones[tone]
    return f"""<figure><div class="sample {kind}{preview}"><img loading="lazy" src="{links.urls[stem+'.svg']}" alt="{alt}"></div>
    <figcaption>{caption}</figcaption>{links.sizes(stem)}</figure>"""


def guide(key, b):
    name = b['nome']
    version = 'v'+b['versao']
    folder = out/key/version
    official = root/'oficial'/key/version
    files = []
    items = []
    urls = {}
    for_version = f'https://{host}/{key}/{version}/'
    def record(filename):
        item = folder/filename
        if key == 'jeancarloem' and version == 'v1':
            previous = prior_signature_url(filename)
            if previous and previous != filename:
                (folder/previous).hardlink_to(item)
        items.append(dict(nome=filename, url=for_version+filename,
                          sha256=sha256(item.read_bytes()).hexdigest()))
    for path in sorted(official.rglob('*')):
        if path.is_file():
            rel = path.relative_to(official)
            old = public_name(rel)
            filename = canonical(old,path)
            if old in urls:
                raise ValueError(old)
            urls[old] = filename
            if old in ('app.png','app.webp','favicon.png','favicon.webp'):
                # Os endereços sem medida antecedem os tamanhos ajustados para a grade.
                continue
            target = folder/filename
            if target.exists() or filename in {'kit.zip','index.html','manifesto.json'}:
                raise ValueError(f'Nome canônico duplicado: {filename}')
            copy(path,target)
            if filename!=old and rel.parts[0]!='resolucoes':
                (folder/old).hardlink_to(target)
            record(filename)
            files.append((path,name+'/'+rel.as_posix()))
    for old in ('app.png','app.webp','favicon.png','favicon.webp'):
        original = official/'web'/old
        target = folder/urls[old]
        if original.read_bytes()==target.read_bytes():
            (folder/old).hardlink_to(target)
        else:
            copy(original,folder/old)
    kit = 'kit.zip'
    bundle(folder/kit,files)
    record('kit.zip')
    urls.update({'kit.zip':'kit.zip','manifesto.json':'manifesto.json'})
    index = dict(marca=key, versao=version, arquivos=items)
    manual(key,b,urls)
    if 'alternativa' in b:
        alt = b['alternativa']
        code = alt['id']
        if not re.fullmatch('[a-z]+',code):
            raise ValueError(code)
        prefix = code+'-'
        colors = root/'paletas'/key/version/code
        alt_urls = {old:prefix+n for old,n in urls.items()}
        alt_urls['manifesto.json'] = 'manifesto.json'
        kit_files = []
        for source,entry in files:
            rel = source.relative_to(official)
            old = public_name(rel)
            filename = alt_urls[old]
            asset = colors/rel
            if (folder/filename).exists():
                raise ValueError(filename)
            if re.search(r'-(preta|branca|cinza)(-|[.])',old) or old in ('ofl.txt','plus-jakarta-sans.woff2'):
                # Os tons neutros, a fonte e sua licença não mudam com a paleta.
                asset = source
                (folder/filename).hardlink_to(folder/urls[old])
            else:
                copy(asset,folder/filename)
            record(filename)
            kit_files.append((asset,entry))
        bundle(folder/alt_urls[kit],kit_files)
        record(alt_urls[kit])
        index['paletas'] = {'original':b['paleta'],code:alt['paleta']}
        manual(key,{**b,**alt},alt_urls,prefix)
    (folder/'manifesto.json').write_text(json.dumps(index,indent=2)+'\n',encoding='utf8')


def palette_choices(b, prefix):
    if 'alternativa' not in b:
        return ''
    alt = b['alternativa']
    options = [('./','Azul e amarelo','#0095E3'),(alt['id']+'.html','Roxo e amarelo',alt['paleta']['Violeta'])]
    html = '<div class="palettes" role="group" aria-label="Paletas oficiais da mesma edição">'
    for i,(href,label,color) in enumerate(options):
        active = ' aria-current="page"' if bool(i)==bool(prefix) else ''
        html += f'<a href="{href}"{active}><i style="--swatch:{color}"></i>{label}</a>'
    return html+'</div>'


def manual(key,b,urls,prefix=''):
    version = 'v'+b['versao']
    name = b['nome']
    filename_base = key.replace('.','-')
    filename = b['id']+'.html' if prefix else 'index.html'
    for_version = f'https://{host}/{key}/{version}/'
    links = Downloads(urls)
    choices = ''.join(f'<a href="../{v}/{filename if prefix and v==version else ""}">{v}</a>' for v in versions(b))
    focus = 'violeta' if prefix else 'azul'
    palette = ''.join(f'<li><i style="background:{color}"></i>{label}<code>{color}</code></li>' for label,color in b['paleta'].items())
    rules = ''.join(f'<div><h3>{title}</h3><p>{b[field]}</p></div>' for title,field in [
        ('Área livre','margem'),('Redução','reducao'),(b['fonte'],'tipografia')])
    samples = ''.join(f'<div class="row"><h3>{label} · {variants[tone]}</h3><div class="grid">'+
        ''.join(figure(k,desc,tone,links) for k,desc in [('simbolo','Logomarca'),('horizontal','Logotipo horizontal'),('vertical','Logotipo vertical')])
        +'</div></div>' for tone,label in tones.items())
    avatars = ''.join(figure('avatar','Avatar',tone,links) for tone in tones)
    motion = ''
    if b.get('letras'):
        letters = ''.join(f'<article><img class="preview dark" loading="lazy" src="{prefix}letra-{l.lower()}.svg" alt="Letra {l} em {focus}"><h3>{l}</h3><p>{desc}</p></article>' for l,desc in b['letras'].items())
        actions = links.motion('simbolo','Logomarca animada')+links.motion('horizontal','Logotipo animado')
        motion = f"""<section id="movimento"><small>Construção</small><h2>As quatro iniciais</h2>
        <div class="letters">{letters}</div><div class="pair">{actions}</div>
        <p>A animação revela uma inicial de cada vez. Para uma apresentação estática, use o pôster do kit.</p></section>"""
    demo = player((urls['horizontal-animado.webp'],urls['horizontal-animado.gif']),name+' com destaque de cada inicial',prefix+'horizontal-poster') if motion else f'<div class="sample preview"><img src="logotipo-horizontal-original.svg" alt="{name}"></div>'
    favicon_bg = '' if key in ('livra.me','ndfasimulator','caminus','berelume') else ' dark'
    relief_bg = ' dark' if key=='jeancarloem' else ''
    icons = links.line(urls['favicon.ico'],'Favicon ICO')+links.sizes('favicon')
    app = links.sizes('app')
    model = links.line(urls[filename_base+'.glb'],'Modelo 3D · GLB')
    intro = links.line(urls['kit.zip'],'Baixar kit ZIP')+links.line(urls['manual.pdf'],'Manual PDF')
    manifest = links.line('manifesto.json','Endereços e hashes · JSON')
    interface = ''
    if 'paleta.css' in urls:
        interface = f"""<h3>Cores da interface</h3>
        <p>Use a cor de ação nos links e combine o fundo de ação com o texto sobre ação nos botões.
        Para realçar palavras, use a cor de destaque. Aplique <code>data-tema="escuro"</code> para trocar o tema.</p>
        {links.line(urls['paleta.css'],'Paleta clara e escura · CSS')}
        <h3>Texto alternativo</h3><p>{b['acessibilidade']}</p>"""
    body = f"""<section class="split lead"><div><small>{b['tipo']}　/　{b['titulo']} · v{b['versao']}</small>
    <h1>{name}</h1>{palette_choices(b,prefix)}<p>{b['conceito']}</p>
    <div class="intro-files">{intro}</div><a href="../historico/">Ver histórico →</a></div>{demo}</section>
    <div class="links local"><a href="#uso">Aplicação</a><a href="#arquivos">Assinaturas</a><a href="#avatares">Avatares</a><a href="#web">Ícones e 3D</a></div>
    <div class="proof"><label hidden>Fundo das prévias
    <select id="fundo"><option value="auto">Automático</option><option value="light">Claro</option>
    <option value="dark">Escuro</option><option value="color">Azul</option></select></label>
    <p>O quadriculado do cabeçalho destaca a transparência em todas as marcas. Os avatares mantêm o fundo sólido.</p></div>
    {motion}<section id="uso"><small>Diretrizes</small><h2>Aplicação da marca</h2><div class="grid">{rules}</div>
    <h3>Paleta</h3><ul class="palette">{palette}</ul><p>{b['uso']}</p>{interface}</section>
    <section id="arquivos"><small>Arquivos oficiais</small><h2>Logotipo e logomarca</h2>
    <p>A logomarca é o símbolo isolado. O logotipo combina símbolo e nome. Abra PNG ou WebP para escolher a resolução. Clique no formato ou tamanho para baixar.</p>
    <p>A paleta bitonal admite preto e branco. O desenho usa só preto na versão bitonal e só branco na bitonal invertida. Os espaços livres continuam transparentes.</p>
    <p>Copie a URL de <strong>{version}</strong> para fixar esta edição ou de <strong>latest</strong> para acompanhar a mais recente.</p>{samples}</section>
    <section id="avatares"><h2>Avatares</h2><p>O fundo sólido faz parte do arquivo. Os avatares invertidos têm fundo preto. Para usar o símbolo sem fundo, escolha a <a href="#arquivos">logomarca</a>.</p>
    <div class="avatars">{avatars}</div></section>
    <section id="web"><h2>Ícones e relevo</h2><div class="grid">
    <div><div class="sample preview favicon{favicon_bg}"><img src="{prefix}favicon-16x16.png" width="16" alt="16 px"><img src="{prefix}favicon-32x32.png" width="32" alt="32 px"><img src="{prefix}favicon-64x64.png" width="64" alt="64 px"></div>
    <h3>Favicon</h3>{icons}</div>
    <div><div class="sample preview simbolo dark"><img src="{prefix}icone.svg" alt="Ícone de {name}"></div><h3>Ícone de aplicativo</h3>{app}</div>
    <div><div class="sample preview relief{relief_bg}"><img src="{prefix}vista.webp" alt="Vista do relevo" loading="lazy"></div><h3>Relevo</h3>{model}</div></div>
    <h3>Integração em HTML</h3><p>Insira no <code>&lt;head&gt;</code> da página. Para seguir as atualizações, substitua <code>/{version}/</code> por <code>/latest/</code>.</p>
    <pre tabindex="0"><code>{links.examples(for_version+prefix)}</code></pre>
    <details><summary>Arquivos complementares</summary>{links.other()}</details></section>"""
    body += f'''<section><h2>Versões da identidade</h2>
    <p>A URL fixa do símbolo é <code>/{key}/{version}/{prefix}logomarca-original.svg</code>. A atual é <code>/{key}/latest/{prefix}logomarca-original.svg</code>.</p>
    <div class="links">{choices}<a href="../latest/{filename if prefix else ''}">Mais recente · latest</a></div>{manifest}</section>
    <div id="copy-status" role="status" aria-live="polite"></div>'''
    title = name+' · '+version+(' · '+b['titulo'] if prefix else '')
    page(key+'/'+version,title,b['conceito'],body,key,filename)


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
        extra = f'<a href="{key}/latest/{b["alternativa"]["id"]}.html">Roxo e amarelo →</a>' if 'alternativa' in b else ''
        cards += f"""<article id="{key}" class="listing"><a href="{key}/latest/" class="art">
        <img class="day" src="{key}/latest/logotipo-horizontal-original.svg" alt="{name}">
        <img class="night" src="{key}/latest/logotipo-horizontal-original-invertido.svg" alt="{name}"></a>
        <div class="info"><small>{b['tipo']}　/　v{b['versao']}</small><h3>{name}</h3>
        <p>{b['conceito']}</p><div class="links"><a href="{key}/latest/" class="primary">Manual e arquivos →</a>{extra}
        <a href="{key}/historico/">Histórico</a><a href="{key}/latest/kit.zip" download>Kit ZIP ↓</a></div></div></article>"""
    intro = "Manuais, arquivos oficiais e histórico das identidades visuais de JeanCarloEM e seus produtos."
    body = f"""<section class="hero"><div><small>JeanCarloEM　 /　 Identidade visual</small>
    <h1>Central de<br>marcas<span>.</span></h1><p>{intro}</p>
    <div class="links"><a href="#marcas" class="primary">Explorar marcas ↓</a><a href="{owner}/historico/">Ver estudos →</a></div></div>
    <div class="draft" aria-hidden="true"><div class="orbit"></div><img class="day" src="{owner}/latest/logomarca-original.svg" alt=""><img class="night" src="{owner}/latest/logomarca-original-invertido.svg" alt=""></div></section>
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
