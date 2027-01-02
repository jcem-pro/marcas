"""Segunda paleta de JeanCarloEM v1. Só as peças que mudam têm uma nova fonte."""
from PIL import Image
from arquivos import sizes, favicons
from gerar import brands, root
from identidade import (animation, bg, dest, horizontal, mark, pair, relief, render,
                        svg, word, yellow)


edition = brands['jeancarloem']['versoes']['v1']['alternativa']
folder = root/'paletas'/dest.relative_to('oficial')/edition['id']
colors = edition['paleta']
violet = colors['Violeta']
assert colors['Amarelo']==yellow
# O recuo de meia unidade mantém o contorno do losango legível sobre branco.
light = f'<path fill="{yellow}" d="M18 5.5h2.5V8H18z"/>'
dark = f'<path fill="{violet}" d="M17.5 5H21v3.5h-3.5z"/>'


def save(path, data):
    path.write_text(data, encoding='utf8', newline='\n')


def export():
    web = folder/'web'
    for sub in ('web','svg','png','webp','resolucoes'):
        (folder/sub).mkdir(exist_ok=True, parents=True)
    for tone, color, detail, background in [('cor',violet,light,'#FFFFFF'),
                                             ('inversa',yellow,dark,'#000000')]:
        def symbol(x,y,size):
            return mark(color,x,y,size,detail=detail)
        for kind, master, data in [
            ('simbolo',1024,svg(512,512,symbol(0,0,512))),
            ('horizontal',2520,horizontal(color, colors['Ameixa'] if tone=='cor' else violet,
                                          color, detail=detail)),
            ('vertical',1600,svg(800,650,symbol(174,12,452)+word(20,516,760,color))),
            ('avatar',1024,svg(1024,1024,bg(1024,1024,background)+symbol(160,160,704)))
        ]:
            stem = kind+'-'+tone
            save(folder/'svg'/(stem+'.svg'),data)
            image = render(data,master)
            image.save(folder/'png'/(stem+'.png'))
            image.save(folder/'webp'/(stem+'.webp'),lossless=True)
            for n in sizes:
                if n!=master:
                    pair(folder/'resolucoes'/f'{stem}-{n}',render(data,n))

    for kind, data, widths in [
        ('app',svg(1024,1024,mark(yellow,144,144,736,detail=dark)),sizes),
        ('favicon',svg(512,512,mark(yellow,40,40,432,detail=dark)),favicons)
    ]:
        save(web/(kind+'.svg'),data)
        for n in widths:
            path = f'{kind}-{n}'
            sub = 'web' if (dest/'web'/(path+'.png')).is_file() else 'resolucoes'
            image = render(data,n*3).resize((n,n),Image.Resampling.LANCZOS)
            pair(folder/sub/path,image)
    icons = [Image.open(web/f'favicon-{n}.png') for n in favicons]
    icons[-1].save(web/'favicon.ico',sizes=[(n,n) for n in favicons],append_images=icons[:-1])
    base = (dest/'web/jeancarloem.css').read_text(encoding='utf8').split(':root')[0]
    tokens = ';'.join(f'--jcem-{name.lower()}:{val}' for name,val in colors.items())
    save(web/'jeancarloem.css',base+':root{'+tokens+'}\n')
    animation(folder,violet,dark)
    relief(folder,violet,violet)


if __name__=='__main__':
    export()
