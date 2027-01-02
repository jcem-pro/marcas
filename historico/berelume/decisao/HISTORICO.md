<!-- JeanCarloEM · https://github.com/JeanCarloEM/egwSearch · MPL-2.0 https://www.mozilla.org/MPL/2.0/ · RCF §1 · FT-046 e FT-047 -->
# Berelume · Histórico de propostas

O [RCF §1](../../../RCF.md#1-identidade-finalidade-e-corpus-prioritário) identifica a marca vigente. Este registro conserva as alternativas de cada rodada, inclusive as que ficaram fora da escolha. As decisões são datadas para permitir uma nova seleção sem apagar as anteriores.

## 2 de janeiro de 2027 · Nome

O projeto usava **egwSearch**. A escolha de **Berelume** foi incorporada ao RCF em `518ec1b9`. As propostas aparecem na ordem de apresentação. Os lemas fizeram parte dos estudos.

| Rodada | Nome | Conceito | Lema proposto |
| --- | --- | --- | --- |
| 1 | Fontisvia | Caminho até a fonte | Da pergunta à fonte. |
| 2 | Lexifonte | Palavra e origem | Da palavra à sua origem. |
| 2 | Fontéxis | Linguagem e pesquisa | Conhecimento fundamentado em fontes. |
| 2 | Vestifólio | Vestígio documental e fólio | Cada evidência conduz à sua origem. |
| 3 | **Berelume** | Bereia e lume, o esclarecimento pelo exame das fontes | Examine as fontes. Ilumine o entendimento. |
| 3 | Nexoscrito | Relações entre os escritos | Conectando textos, revelando sentidos. |
| 3 | Librâncora | Estabilidade das referências | O conhecimento ancorado nas fontes. |
| 3 | CitaRaiz | Rastreabilidade das citações | Toda afirmação tem uma origem. |

## 2 de janeiro de 2027 · Identidade visual, versão 1

**Decisão registrada na FT-047 — C · Prisma**, incluindo símbolo, assinaturas, ícones, aplicação em volume e paleta para ambos os temas. [Decisão original](../../../.ia.rules/state/requests/FT-046/adendo-01.md) · [Guia de identidade](IDENTIDADE.md) · [Comparação](comparacao.jpg) · [Aplicações nos dois temas](temas.jpg)

| Proposta | Símbolo e assinatura | Cores | Volume |
| --- | --- | --- | --- |
| A · Vigília | [Chama e livro](a-vigilia/simbolo-claro.svg) · [Noto Serif](a-vigilia/assinatura-claro.svg) | [Verde e âmbar](a-vigilia/paleta.css) | [GLB](a-vigilia/simbolo.glb) |
| B · Margem | [Inicial e marcador](b-margem/simbolo-claro.svg) · [Noto Sans](b-margem/assinatura-claro.svg) | [Cobalto e coral](b-margem/paleta.css) | [GLB](b-margem/simbolo.glb) |
| C · Prisma | [Folhas e estrela](c-prisma/simbolo-claro.svg) · [Noto Serif em versais](c-prisma/assinatura-claro.svg) | [Ameixa e cobre](c-prisma/paleta.css) | [GLB](c-prisma/simbolo.glb) |

## Recuperação independente da escolha

A revisão `cbc3eb1765330bce665b46123278414bb50d4649` conserva a apresentação anterior à decisão. A árvore Git `15a4047d3214d3617028340f9c3f338af03dfebc` contém 51 arquivos, 16 por alternativa, duas pranchas e o guia original.

Para extrair o conjunto daquela rodada sem alterar a árvore de trabalho, execute na raiz do repositório com um nome de saída livre.

```sh
git -c core.autocrlf=false archive --format=zip --prefix=berelume/ --output=berelume-v1.zip cbc3eb1765330bce665b46123278414bb50d4649:constructor/prototipos/berelume
```

Para recuperar apenas uma alternativa, acrescente `/a-vigilia`, `/b-margem` ou `/c-prisma` ao caminho após os dois-pontos. A extração não troca a identidade vigente. Em uma reversão, registre a nova decisão com data e revisão de origem, atualize o RCF e o guia e mantenha as rodadas anteriores.
