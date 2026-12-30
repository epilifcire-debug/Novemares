# Visual 3D (fim da pixel arte)
Status: decidido pelo Eric em 30/12/2026; lutas sem pixel na v0.22.0; monstros no Blender e menu novo na v0.23.0; falta o mapa

## Decisão
O Sete Sinos é um jogo **com visual em 3D**. Não se faz mais arte nova em pixel. Este documento vale mais que os antigos quando falarem em pixel.

**Como:** modelo 3D (Blender primeiro; Tripo para o que não sair bem nele) fotografado em alta e usado como imagem, com câmera fixa. É leve no celular e aproveita mapa, lutas, menus e progresso salvo. *Proposta, a confirmar com o Eric.* Alternativa: mundo 3D ao vivo, com câmera livre, que refaz mapa e lutas e pesa mais.

**Monstros:** feitos no Blender, a pedido do Eric (30/12/2026): os oito comuns e o Rei Javali, com 4 poses. Couraça-mãe, armadura, dragão e Mordrake continuam no desenho detalhado do Gemini, porque o modelo feito por código perderia detalhe; para virarem 3D, o caminho é o Tripo a partir do desenho, com o sim do Eric por causa dos créditos.

## Situação da arte
| Parte | Hoje no jogo | Falta |
|---|---|---|
| Magias de água, cura e escudo quebrado | Effekseer, sem pixel | ajustar depois do teste no celular |
| Jato d'água | círculo acima da cabeça de quem lança e feixe até o alvo (`jato` em `magias.js`), por código | — |
| Fogo, raio, vento, luz e terra | código, em 640x480, com bordas lisas | — |
| Heróis na luta | fotos do modelo 3D em alta (3 pontos por ponto do jogo) | movimento com ossos |
| Cenários de luta | 960x720, `art/r.c` e `art/post.py` | a praia perdeu o navio encalhado: o gerador antigo dela não foi guardado |
| Chefes e Mordrake | desenho do Gemini em alta | — |
| Monstros comuns e Rei Javali | modelados no Blender, 4 poses | pronto |
| Ilha, vilas, castelo e gente no mapa | **pixel** | modelar no Blender |
| Letra dos títulos e ícones | Grenze Gotisch e ícones em curva | pronto |

A última versão toda em pixel é a v0.20.0, commit `4ab98f7`.

## Effekseer (v0.21.0)
- `site/efeitos.js` desenha em um canvas WebGL escondido, sobre uma cópia da cena, e devolve ao canvas do jogo. A cópia evita o quadro preto que a luz somada deixa em camada transparente.
- Tabela `FX`: arquivo, tamanho, duração e velocidade. `EFK_INI` no `index.html`: quando cada efeito começa, para a coluna subir junto com o dano.
- **Água:** a onda por código continua vindo de quem lançou; o golpe é a coluna. **Cura:** faíscas douradas junto das fitas de luz. **Escudo quebrado:** estouro no monstro.
- Volta sozinho para a magia por código sem WebGL, se um arquivo não carregar, ou se três efeitos seguidos ficarem abaixo de 18 quadros por segundo (até fechar o jogo). Na v0.21.0 a trava era de um efeito só, abaixo de 24, e desligava também com movimento reduzido.
- Abrir o jogo com `?diag` no fim do endereço mostra se o efeito está valendo no aparelho e a quantos quadros.
- Peso: cerca de 0,7 MB compactado, carregado depois que o jogo abre e guardado para jogar sem internet.
- Os binários em `site/fx/` terminam em `.wasm` porque há hospedagem que recusa `.efkefc`, `.efkmat` e `.efkmodel`.
- Efeitos: exemplos do EffekseerForWebGL (MIT, `site/fx/LICENCA-effekseer.txt`), com três imagens reduzidas para 256 px.

## Testes
`node teste.js` confere a lista de arquivos do modo sem internet. `testes-tela/shot_effekseer.py` fotografa os efeitos, luta de verdade e confere as voltas para a magia por código. **Falta:** quadros por segundo e calor em celular de verdade.
