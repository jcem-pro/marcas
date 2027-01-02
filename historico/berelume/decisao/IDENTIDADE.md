<!-- JeanCarloEM · https://github.com/JeanCarloEM/egwSearch · MPL-2.0 https://www.mozilla.org/MPL/2.0/ · RCF §1 · FT-047 -->
# Berelume · Estudos de identidade visual

Versão 1 · 2 de janeiro de 2027 · Projeto Berelume

**Identidade aprovada em 2 de janeiro de 2027 — C · Prisma.** Quatro folhas emolduram a estrela central. A assinatura usa Noto Serif em versais espaçadas. A paleta combina ameixa e cobre, com tons de rosé no tema escuro.

[Símbolo](c-prisma/simbolo-claro.svg) · [Assinatura horizontal](c-prisma/assinatura-claro.svg) · [Assinatura vertical](c-prisma/vertical-escuro.svg) · [Favicon](c-prisma/favicon.svg) · [Modelo 3D](c-prisma/simbolo.glb) · [Paleta](c-prisma/paleta.css) · [Histórico e recuperação](HISTORICO.md)

O nome reúne **Bereia** e **lume**. Os bereanos conferiam nas Escrituras o que ouviam, conforme [Atos 17:11](https://www.bible.com/pt/bible/1930/ACT.17.11). A luz representa o esclarecimento que vem de consultar a fonte em contexto. O [RCF §1](../../../RCF.md#1-identidade-finalidade-e-corpus-prioritário) registra as escolhas de nome e identidade. A comparação original permanece disponível abaixo.

![Três propostas de símbolo, assinatura horizontal e aplicação em volume](comparacao.jpg)

| Proposta | Desenho e uso | Tipografia da assinatura | Vetor e volume |
| --- | --- | --- | --- |
| A · Vigília | O espaço no centro da chama acompanha a dobra do livro. Verde profundo e âmbar aproximam a luz do ato de ler. É a opção mais direta para expressar a origem do nome. | Noto Serif regular, com espaçamento ajustado | [SVG](a-vigilia/assinatura-claro.svg) · [GLB](a-vigilia/simbolo.glb) |
| B · Margem | O marcador coral interrompe a haste do B e indica o ponto de retorno à leitura. A letra tem mais peso em tamanhos pequenos. | Noto Sans negrito, com espaçamento ajustado | [SVG](b-margem/assinatura-claro.svg) · [GLB](b-margem/simbolo.glb) |
| C · Prisma | Quatro folhas vistas de cima emolduram a luz central. A composição circular favorece selos e ícones. O vínculo com a leitura é mais abstrato. | Noto Serif regular em versais espaçadas | [SVG](c-prisma/assinatura-claro.svg) · [GLB](c-prisma/simbolo.glb) |

## Aplicação

Cada pasta contém uma proposta completa. Os arquivos SVG usam curvas fechadas, sem fontes externas nem imagens incorporadas.

- **Símbolo** — use `simbolo-*.svg` em tamanhos a partir de 32 px. Prefira a versão monocromática para carimbos, gravação ou impressão em uma tinta. Preserve as aberturas e uma margem livre de pelo menos um quinto da largura do desenho.
- **Assinatura** — `assinatura-*.svg` para a horizontal e `vertical-*.svg` para a composição centralizada. Os sufixos `claro` e `escuro` indicam o fundo de destino. Use o nome acessível “Berelume” uma única vez por assinatura e omita a descrição do símbolo quando repetir texto adjacente.
- **Redução** — `favicon.svg` adapta as cores à barra do navegador. `favicon.ico` reúne 16, 32 e 48 px. Em 16 px, Vigília simplifica a chama e as páginas. As três versões de favicon reforçam a cor quente sobre fundo claro. Para atalhos quadrados, use `icone.svg` ou `icone-512.png`.
- **Volume** — abra `simbolo.glb` em um visualizador glTF 2.0. A extrusão tem chanfros e dois materiais. O arquivo `volume.jpg` mostra um enquadramento de estúdio. Luz, reflexos e fundo variam de acordo com o visualizador.

## Cores para a interface

![Exemplos de consulta e cores por função nos temas claro e escuro](temas.jpg)

Os exemplos mostram a mesma consulta para isolar o efeito das cores. São estudos estáticos. A interface mantém Noto Sans, a barra superior e o rodapé escuros e o corpo claro por padrão. O tema escuro do site depende da escolha do leitor. A adaptação do favicon ao navegador é independente dessa preferência.

Cada proposta inclui uma folha de cores própria. Consulte [Vigília](a-vigilia/paleta.css), [Margem](b-margem/paleta.css) ou [Prisma](c-prisma/paleta.css). Use uma por vez. A cor de ação identifica links e botões. Combine o fundo de ação com o texto sobre ação. Reserve o tom lume para a marca e detalhes decorativos. Use destaque para texto colorido. Separadores são auxiliares e não indicam estado sozinhos.

| Menor contraste de texto verificado | Claro | Escuro |
| --- | ---: | ---: |
| Vigília | 5,59∶1 | 8,46∶1 |
| Margem | 6,13∶1 | 8,22∶1 |
| Prisma | 6,23∶1 | 8,20∶1 |

Os mínimos consideram texto, ação e destaque sobre fundo e superfície, além do texto do botão sobre ação. A medição cobre as cores sólidas das amostras. Gradientes, estados interativos e sobreposições requerem nova conferência na interface final.
