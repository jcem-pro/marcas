"""Linhas de arquivo e grupos de tamanhos do manual HTML."""
from html import escape
import re


class Downloads:
    def __init__(self,urls):
        self.urls = urls
        self.shown = set()

    def line(self,filename,label):
        self.shown.add(filename)
        return (f'<div class="file"><a download href="{filename}" title="{filename}">'
                f'{escape(label)} ↓</a></div>')

    def sizes(self,stem):
        html = self.line(self.urls[stem+'.svg'],'SVG')
        for ext,label in [('png','PNG'),('webp','WebP')]:
            files = []
            for old,filename in self.urls.items():
                if re.fullmatch(re.escape(stem)+r'(?:-\d+)?\.'+ext,old):
                    w,h = map(int,re.search(r'-(\d+)x(\d+)[.-]',filename).groups())
                    files.append((w,h,filename))
            rows = ''.join(self.line(n,f'{w} × {h} px') for w,h,n in sorted(set(files)))
            html += (f'<details><summary>{label} · {len(set(files))} tamanhos</summary>'
                     f'{rows}</details>')
        return html

    def motion(self,kind,label):
        rows = ''
        for ext in ('webp','gif'):
            filename = self.urls[f'{kind}-animado.{ext}']
            w,h = re.search(r'-(\d+)x(\d+)-',filename).groups()
            rows += self.line(filename,f'{ext.upper()} · {w} × {h} px')
        return f'<div><h3>{label}</h3>{rows}</div>'

    def other(self):
        labels = {'kit.zip':'Kit ZIP','manual.pdf':'Manual PDF','manifesto.json':'Manifesto JSON',
                  'ofl.txt':'Licença da fonte','roxo-ofl.txt':'Licença da fonte'}
        return ''.join(self.line(f,labels.get(f,f)) for f in
                       sorted(set(self.urls.values())-self.shown))

    def examples(self,base):
        return escape(f'''<link rel="icon" href="{base}favicon.ico">
<link rel="icon" type="image/svg+xml" href="{base}favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="{base}favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="{base}icone-180x180.png">
<meta property="og:image" content="{base}avatar-quadrado-1024x1024-original.png">
<meta property="og:image:width" content="1024">
<meta property="og:image:height" content="1024">''')
