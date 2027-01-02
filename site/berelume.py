"""Reconstrói a edição Prisma a partir da apresentação preservada na central."""
from pathlib import Path
import re
from shutil import copyfile

import numpy as np
import trimesh

from identidade import pair, render, svg


def themes(folder):
    roles = {'fundo':'Fundo','superficie':'Superfície','texto':'Texto','acao':'Ação',
             'destaque':'Destaque','lume':'Lume','separador':'Separador','sobre-acao':'Sobre ação'}
    css = (folder/'web/paleta.css').read_text(encoding='utf8')
    for x,mode,tone,selector in [(44,'Claro','cor',':root'),(318,'Escuro','inversa','[data-tema="escuro"]')]:
        block = css.split(selector)[1].split('}')[0]
        values = dict(re.findall(r'--berelume-([a-z-]+):\s*(#[0-9a-fA-F]{6});',block))
        yield x,mode,tone,{label:values[key] for key,label in roles.items()}


def volume(folder):
    """Projeta as faces visíveis do GLB original, mantendo os chanfros e as duas tintas."""
    scene = trimesh.load_scene(folder/'berelume.glb')
    camera = trimesh.transformations.euler_matrix(-.62, .18, -.22)
    light = np.array([-.35, .46, .82])
    faces = []
    for mesh in scene.geometry.values():
        color = mesh.visual.material.main_color[:3] / 255
        mesh.apply_transform(camera)
        for tri, normal in zip(mesh.triangles, mesh.face_normals):
            if normal[2] <= 0:
                continue
            intensity = .32 + .85 * max(0, normal @ light)
            rgb = np.clip(1.055 * (color * intensity)**(1/2.4) - .055, 0, 1)
            tint = '#' + np.rint(255 * rgb).astype('uint8').tobytes().hex()
            points = ' '.join(f'{312+466*x:.2f},{274-466*y:.2f}' for x,y,z in tri)
            faces.append((tri[:,2].mean(), f'<polygon fill="{tint}" stroke="{tint}" points="{points}"/>'))
    art = '<g stroke-width=".65" stroke-linejoin="round">' + ''.join(p for _,p in sorted(faces)) + '</g>'
    view = svg(640,512,art,'Berelume · Prisma')
    (folder/'vista.svg').write_text(view,encoding='utf8')
    pair(folder/'vista',render(view,1024))


def prisma(folder):
    source = Path('historico/berelume/01/c-prisma')
    for sub in ('svg','web','3d'):
        (folder/sub).mkdir(parents=True,exist_ok=True)
    for src, dst in [('icone.svg','web/app.svg'),('favicon.svg','web/favicon.svg'),
                     ('paleta.css','web/paleta.css'),('simbolo.glb','3d/berelume.glb')]:
        copyfile(source/src, folder/dst)
    volume(folder/'3d')

    for kind, name in [('simbolo','simbolo'),('horizontal','assinatura'),('vertical','vertical')]:
        for tone, original in [('cor','claro'),('inversa','escuro'),('preta','monocromatico')]:
            copyfile(source/f'{name}-{original}.svg',folder/f'svg/{kind}-{tone}.svg')
        black = (folder/f'svg/{kind}-preta.svg').read_text(encoding='utf8')
        color = (folder/f'svg/{kind}-cor.svg').read_text(encoding='utf8')
        gray = color.replace('#702E58','#444444').replace('#DB7641','#888888').replace('#382038','#252525')
        for tone, data in [('branca',black.replace('#000000','#FFFFFF')),('cinza',gray)]:
            (folder/f'svg/{kind}-{tone}.svg').write_text(data,encoding='utf8',newline='\n')

    for tone, bg in [('cor','#FBF6F5'),('inversa','#000000'),('preta','#FFFFFF'),
                     ('branca','#000000'),('cinza','#FFFFFF')]:
        mark = (folder/f'svg/simbolo-{tone}.svg').read_text(encoding='utf8')
        paths = mark.split('</title>')[1].split('</svg>')[0]
        art = f'<rect width="140" height="140" fill="{bg}"/><g transform="translate(20 20)">{paths}</g>'
        (folder/f'svg/avatar-{tone}.svg').write_text(svg(140,140,art,'Berelume'),encoding='utf8',newline='\n')
