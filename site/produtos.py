"""Exporta as derivações dos mestres de produto já registrados em oficial/."""
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
import shapely
import trimesh
from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont

from gerar import brands, edition, tones
from identidade import pair, render, svg, web


def raster(folder, key):
    for source in (folder/'svg').glob('*.svg'):
        size = 2048 if source.name.startswith('horizontal') else 1024
        art = render(source.read_text(encoding='utf8'), size)
        for fmt in ('png', 'webp'):
            (folder/fmt).mkdir(exist_ok=True)
            art.save(folder/fmt/source.with_suffix('.'+fmt).name, lossless=True)
    export_icons(folder,key)


def export_icons(folder,key):
    icons = folder/'web'
    for icon, sizes in [('favicon', [16,24,32,48,64]), ('app', [180,192,512,1024])]:
        data = (icons/(icon+'.svg')).read_text(encoding='utf8')
        pair(icons/icon,render(data, sizes[-1]))
        for size in sizes:
            path = icons/f'{icon}-{size}'
            if key=='indices' and size==16:
                # Desenho ajustado à grade, com as mesmas barras e acento do original.
                small = svg(16,16,'<path fill="#EFF5F4" d="M1 10L5 8V15H1Z M6 5H10V15H6Z M11 9L15 7V15H11Z"/>'
                            '<path fill="#7BE3BC" d="M6 4L9 1H12L9 4Z"/>','Índices')
                pair(path,render(small))
                continue
            if key=='ndfasimulator' and size>16:
                data = (folder/'svg/simbolo-cor.svg').read_text(encoding='utf8')
            pair(path, render(data,size))
    sizes = [16,24,32,48,64]
    frames = [Image.open(icons/f'favicon-{n}.png').convert('RGBA') for n in sizes]
    frames[-1].save(icons/'favicon.ico',sizes=[(n,n) for n in sizes],append_images=frames[:-1])


def relief(folder, key, brand):
    """Extrusão da silhueta de uma tinta com vazados, em escala de 100 mm."""
    size = 1536
    art = render((folder/'svg/simbolo-preta.svg').read_text(encoding='utf8'),size)
    mask = np.asarray(art)[:,:,3] >= 128
    rows, cols = np.where(np.diff(np.pad(mask, ((0,0),(1,1))),axis=1))
    strips = shapely.box(cols[::2],rows[::2],cols[1::2],rows[1::2]+1)
    shape = shapely.union_all(strips).simplify(1.5)
    color = next(iter(brand['paleta'].values()))
    rgb = bytes.fromhex(color[1:])
    shadow = '#'+bytes(round(c*.55) for c in rgb).hex()
    meshes, sides, faces = [], [], []

    def project(x,y,z):
        a,b = x/size-.5,y/size-.5
        return f'{320+399*a-81*b:.2f},{275+69*a+339*b-32*z:.2f}'

    for part in shapely.get_parts(shape):
        if part.area < 10:
            continue
        mesh = trimesh.creation.extrude_polygon(part, size*.08, engine='earcut')
        mesh.apply_translation([-size/2,-size/2,0])
        mesh.apply_transform(np.diag([1,-1,1,1]))
        mesh.apply_scale(.1/size)
        assert mesh.is_watertight and mesh.volume>0, key
        mesh.visual.vertex_colors = [*rgb,255]
        meshes.append(mesh)
        paths = []
        for loop in [part.exterior,*part.interiors]:
            coords = list(loop.coords)
            for a,b in zip(coords,coords[1:]):
                points = ' '.join(project(*p,z) for p,z in [(a,0),(b,0),(b,1),(a,1)])
                sides.append(f'<polygon points="{points}"/>')
            paths.append("M"+"L".join(project(*p,1) for p in coords)+"Z")
        faces.append(f'<path fill-rule="evenodd" fill="{color}" d="{"".join(paths)}"/>')
    target = folder/'3d'
    target.mkdir(exist_ok=True)
    trimesh.util.concatenate(meshes).export(target/(key.replace('.','-')+'.glb'))
    layers = f'<g fill="{shadow}" stroke="{shadow}" stroke-width=".7">{"".join(sides)}</g>'
    view = svg(640,512,layers+''.join(faces),brand['nome'])
    (target/'vista.svg').write_text(view, encoding='utf8')
    pair(target/'vista', render(view,1024))


def register_fonts():
    for weight in (500,800):
        font = Font(web/'plus-jakarta-sans.woff2')
        instantiateVariableFont(font, {'wght':weight}, inplace=True)
        font.flavor = None
        data = BytesIO()
        font.save(data)
        data.seek(0)
        pdfmetrics.registerFont(TTFont(str(weight),data))


def manual(folder, key, b):
    pdf = Canvas(str(folder/'manual.pdf'),pagesize=(620,820),invariant=1)
    pdf.setTitle(b['nome']+' · Identidade visual')
    pdf.setAuthor('JeanCarloEM')
    ink = '#101A2D'

    def block(x,y,w,h,c):
        pdf.setFillColor(HexColor(c))
        pdf.rect(x,820-y-h,w,h,fill=1,stroke=0)

    def label(y,s,size=13,weight=500,x=44,w=532,c=ink):
        pdf.setFillColor(HexColor(c))
        pdf.setFont(str(weight),size)
        line = ''
        for word in s.split():
            more = (line+' '+word).strip()
            if pdf.stringWidth(more,str(weight),size)>w:
                pdf.drawString(x,820-y,line)
                y += size*1.5
                line = word
            else:
                line = more
        pdf.drawString(x,820-y,line)
        return y

    def image(stem,x,y,w,h):
        pdf.drawImage(str(folder/'png'/(stem+'.png')),x,820-y-h,w,h,
                      mask='auto',preserveAspectRatio=True,anchor='c')

    pages = 3 if (key,b['versao'])==('berelume','1') else 2
    for page in range(1,pages+1):
        label(46,b['nome']+'    /    Identidade visual    ·    v'+b['versao'],12,800)
        label(46,f'0{page} / 0{pages}',11,x=530)
        block(44,64,532,1,'#CDD3DB')
        if page==1:
            image('horizontal-cor',76,108,468,146)
            block(0,286,620,226,b['paleta'].get('Fundo escuro',ink))
            image('horizontal-inversa',76,321,468,156)
            label(569,b['titulo'],28,800)
            label(604,b['conceito'])
            for i,(name,color) in enumerate(b['paleta'].items()):
                x = 44+107*i
                block(x,682,100,38,color)
                label(740,name,10,800,x=x)
                label(756,color,10,x=x)
        elif page==2:
            image('vertical-cor',44,94,218,150)
            for i,tone in enumerate(tones):
                image('avatar-'+tone,296+57*i,146,51,51)
            y = 300
            for title,field in [('Área livre','margem'),('Redução','reducao'),
                                (b['fonte'],'tipografia'),('Uso da cor','uso'),('Texto alternativo','acessibilidade')]:
                if field not in b:
                    continue
                label(y,title,18,800)
                y = label(y+28,b[field])+42
            assert y<815, key
        else:
            label(119,'Cores da interface',28,800)
            label(154,'Use a folha paleta.css do kit. Aplique data-tema="escuro" para trocar o tema. O favicon SVG segue a preferência do navegador.')
            from berelume import themes
            for x,mode,theme,colors in themes(folder):
                block(x,214,258,123,colors['Fundo'])
                image('horizontal-'+theme,x+25,244,208,63)
                label(377,mode,18,800,x=x)
                for i,(role,value) in enumerate(colors.items()):
                    y = 402+32*i
                    block(x-0.5,y-0.5,24,22,'#CDD3DB')
                    block(x,y,23,21,value)
                    label(y+15,role,12,x=x+33)
                    label(y+15,value,12,800,x=x+166)
            label(706,'Links e botões',18,800)
            label(735,'Use a cor de ação nos links. Nos botões, combine o fundo de ação com o texto sobre ação. Para realçar palavras, use a cor de destaque.')
        label(795,f'marcas.jcem.pro/{key}/v{b["versao"]}/',10)
        pdf.showPage()
    pdf.save()


if __name__=='__main__':
    register_fonts()
    for key, brand in brands.items():
        if 'estudos' in brand:
            continue
        for v in brand['versoes']:
            if sys.argv[1:] and f'{key}/{v}' not in sys.argv[1:]:
                continue
            folder = Path('oficial')/key/v
            b = edition(brand,v)
            print(key,v,flush=True)
            if (key,v)==('berelume','v1'):
                from berelume import prisma
                prisma(folder)
            else:
                relief(folder,key,b)
            raster(folder,key)
            if not b.get('pdf_original'):
                manual(folder,key,b)
            css = '/* '+brand['nome']+' */\n:root {\n'
            for i,color in enumerate(b['paleta'].values(),1):
                css += f'  --{key.replace(".", "-")}-cor-{i}: {color};\n'
            (folder/'web'/(key.replace('.','-')+'.css')).write_text(css+'}\n',encoding='utf8',newline='\n')
