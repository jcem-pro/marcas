"""Manual de JeanCarloEM para impressão e consulta offline."""
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from identidade import dest, web, ink, blue, night, yellow

from sys import argv

alternate = '--roxo' in argv
primary = dest
if alternate:
    from roxo import folder as dest, colors, violet
    ink = violet
    night = colors['Ameixa']
    palette = colors.items()
else:
    palette = [('Tinta',ink),('Noite',night),('Amarelo',yellow),('Azul',blue),('Branco','#FFFFFF')]
focus = 'violeta' if alternate else 'azul'
url = 'marcas.jcem.pro/jeancarloem/v1/' + ('roxo.html' if alternate else '')

for weight, style in [(500,"Texto"),(800,"Titulo")]:
    font = Font(web / 'plus-jakarta-sans.woff2')
    instantiateVariableFont(font, {"wght":weight}, inplace=True)
    font.flavor = None
    data = BytesIO()
    font.save(data)
    data.seek(0)
    pdfmetrics.registerFont(TTFont(style,data))

pdf = Canvas(str(dest/"manual.pdf"),pagesize=(720,810),invariant=1)
pdf.setTitle("JeanCarloEM — Manual de identidade visual" + (" · Roxo e amarelo" if alternate else ""))
pdf.setAuthor("JeanCarloEM")
white="#FFFFFF"
paper="#F3F5F7"
def rect(x,y,w,h,c):
    pdf.setFillColor(HexColor(c))
    pdf.rect(x,810-y-h,w,h,stroke=0,fill=1)

def text(x,y,s,n=14,c=ink,bold=False,limit=None):
    face="Titulo" if bold else "Texto"
    pdf.setFillColor(HexColor(c))
    pdf.setFont(face,n)
    line=""
    for word in s.split():
        more=(line+" "+word).strip()
        if pdf.stringWidth(more,face,n)>(limit or 670-x):
            pdf.drawString(x,810-y,line)
            y+=n*1.52
            line=word
        else:
            line=more
    pdf.drawString(x,810-y,line)

def image(path,x,y,w,h):
    file = dest/(path+".png")
    if not file.exists():
        file = primary/(path+".png")
    pdf.drawImage(str(file),x,810-y-h,w,h,mask="auto",
                  preserveAspectRatio=True,anchor="c")

def start(i,title,dark=False):
    col=white if dark else ink
    rect(0,0,720,810,night if dark else white)
    text(49,57,"JeanCarloEM   /   Identidade visual",12,col,True)
    text(605,57,f"0{i} / 05",12,col)
    rect(50,81,620,1,"#354251" if dark else "#D0DAE5")
    text(48,146,title,36,yellow if dark else ink,True)
    text(50,775,url,11,col)
    pdf.linkURL("https://"+url,(50,25,270,55),relative=0)
    text(501,775,"Bloco    /    Edição 1.0",11,col,True)

start(1,"Manual de marca",True)
image("png/horizontal-inversa",65,235,590,240)
text(50,594,"Bloco  /  Roxo e amarelo" if alternate else "C original  /  Bloco",23,white,True)
text(50,638,"O símbolo reúne J, C, E e M em uma diagonal de 45°. Na assinatura principal, JEAN e CARLO ocupam duas linhas. O EM lateral destaca as iniciais e sugere a leitura “JeanCarlo em…”.",16,white)
pdf.showPage()
start(2,"Quatro letras, um desenho")
text(50,190,f"A sequência em {focus} mostra como as iniciais compartilham as barras. A letra C dá nome a uma das iniciais e também identifica a terceira proposta do primeiro estudo.",15)
for i,(letter,desc) in enumerate(zip("JCEM",[
    "O gancho abre o desenho no alto, à esquerda.",
    "O C envolve o gancho. O losango também pertence ao E.",
    "A haste externa liga as três barras do E.",
    "O M deitado usa a base do C. A haste central termina antes da lateral."])):
    x=50+157*i
    rect(x,267,147,147,night)
    image("animacao/letra-"+letter.lower(),x,267,147,147)
    text(x,447,letter,20,ink,True)
    text(x,478,desc,12,limit=142)
text(50,616,"Do original ao Bloco",19,ink,True)
text(50,650,"O desenho anterior usava linhas paralelas finas e o nome em duas linhas. O Bloco conserva o losango, a diagonal e a revelação das iniciais. Barras mais espessas ajudam a manter a silhueta em reduções.",14)
pdf.showPage()
start(3,"Assinaturas e respiro")
image("png/horizontal-cor",50,177,370,150)
image("png/vertical-cor",500,179,170,138)
for y,title,desc in [
    (389,"Margem livre","Use a altura do símbolo como H. Mantenha H/4 livre ao redor do conjunto, sem textos, bordas ou outras marcas."),
    (500,"Redução","Para preservar a leitura das duas linhas, prefira a horizontal a partir de 48 px de altura e a vertical a partir de 96 px. Em espaços menores, use o símbolo. Para abas, use o favicon de 16 px."),
    (633,"Tipografia","Na assinatura principal, JEAN e CARLO se alinham à direita junto ao EM vertical. Use as curvas oficiais de Plus Jakarta Sans em peso 780. Em texto corrido, escreva JeanCarloEM.")]:
    text(50,y,title,19,ink,True)
    text(50,y+32,desc)
pdf.showPage()
start(4,"Paleta e contraste")
for i,(name,color) in enumerate(palette):
    x=50+i*125
    rect(x,193,117,93,"#D8DFE4")
    rect(x+1,194,115,91,color)
    text(x,313,name,14,ink,True)
    text(x,335,color,12)
for i,tone in enumerate(["cor","inversa","preta","branca","cinza"]):
    image("png/avatar-"+tone,50+i*125,391,117,117)
text(50,556,"Fundos e versões",19,ink,True)
text(50,590,"Na horizontal sobre fundo claro, JEAN e CARLO ficam em ameixa, com símbolo e EM em violeta. O losango amarelo tem contorno violeta. No escuro, o nome e o losango ficam violetas, com símbolo e EM em amarelo." if alternate else "Na horizontal sobre fundo claro, use símbolo, JEAN e CARLO em tinta e EM em azul. No escuro, use JEAN e CARLO em azul, com símbolo e EM em amarelo. Só os avatares têm fundo sólido.")
text(50,681,"As duas paletas pertencem à v1. Escolha uma por aplicação. As versões em preto, branco e cinza são comuns às duas." if alternate else "A paleta bitonal permite usar só preto ou só branco. A versão cinza admite retícula. Preserve a margem dos avatares para o corte circular.")
pdf.showPage()
start(5,"Movimento e arquivos",True)
image("animacao/horizontal-poster",50,173,620,174)
for y,title,desc in [
    (387,"Animação",f"A pausa inicial dura 2,2 s. Cada inicial aparece em {focus} por 0,95 s na ordem J, C, E e M. Use WebP animado e GIF como alternativa. Ofereça pausa e uma imagem estática para quem prefere menos movimento."),
    (538,"Arquivos digitais","Use SVG para ampliação e edição. PNG e WebP sem perdas têm a mesma dimensão. O kit inclui ícones, avatares, fonte, licença e cores em CSS."),
    (656,"Relevo","O GLB tem 100 mm de largura. Fixe as três peças sobre uma base comum e preserve as distâncias, inclusive a abertura da haste central do M.")]:
    text(50,y,title,19,yellow,True)
    text(50,y+32,desc,14,white)
pdf.showPage()
pdf.save()
