# Visual 3D (fim da pixel arte)
Status: decidido pelo Eric em 30/12/2026; lutas sem pixel na v0.22.0; monstros no Blender e menu novo na v0.23.0; ilha, vilas e moradores na v0.24.0

## Decisão
O Sete Sinos é um jogo **com visual em 3D**. Não se faz mais arte nova em pixel. Este documento vale mais que os antigos quando falarem em pixel.

**Como:** modelo 3D (Blender primeiro; Tripo para o que não sair bem nele) fotografado em alta e usado como imagem, com câmera fixa. É leve no celular e aproveita mapa, lutas, menus e progresso salvo. *Proposta, a confirmar com o Eric.* Alternativa: mundo 3D ao vivo, com câmera livre, que refaz mapa e lutas e pesa mais.

**Monstros:** os oito comuns são modelados no Blender, com 4 poses. Os cinco chefes usam a arte do Gemini, porque o Eric comparou e o Blender perdeu detalhe (30/12/2026). Folha de 4 poses do Gemini → jogo: `arte-gemini/chefes.py`. Os cinco têm 4 poses desde a v0.26.0; as vistas de frente, lado e costas ficam em `arte-gemini/chefes/` para uso futuro.

## Situação da arte
| Parte | Hoje no jogo | Falta |
|---|---|---|
| Magias de água, cura e escudo quebrado | Effekseer, sem pixel | ajustar depois do teste no celular |
| Jato d'água | círculo acima da cabeça de quem lança e feixe até o alvo (`jato` em `magias.js`), por código | — |
| Fogo, raio, vento, luz e terra | código, em 640x480, com bordas lisas | — |
| Heróis na luta | fotos do modelo 3D em alta (3 pontos por ponto do jogo) | movimento com ossos |
| Cenários de luta | 960x720, `art/r.c` e `art/post.py` | a praia perdeu o navio encalhado: o gerador antigo dela não foi guardado |
| Chefes e Mordrake | desenho do Gemini em alta | — |
| Monstros comuns | modelados no Blender, 4 poses | pronto |
| Chefes | Gemini, 4 poses cada | pronto |
| Ilha, vilas e castelo | foto do Blender a 3 pontos por ponto do jogo | — |
| Murilo e os 15 moradores no mapa | modelos 3D em alta (`3d/mapa.py`, `3d/povo.py`) | Lívia e Ravi não aparecem no mapa |
| Capa, abertura, ícone do app, letra e ícones | ilustração e vídeo em alta, sino 3D, Cinzel (v0.27.0) | pronto |

A última versão toda em pixel é a v0.20.0, commit `4ab98f7`.

## Ilha (v0.24.0)
Técnicas dos vídeos que o Eric mandou em 30/12/2026, gravadas na foto: ruído procedural, relevo, rugosidade, luz de fim de tarde, luzes práticas, sombra suave, oclusão, luz atravessando as folhas, 175 mil tufos de grama e correção de cor.
```
cd art && python3 ilha.py                                   # regras e site/ilha.js
~/bl/bin/python ilha3d.py /tmp/base32.png 32 base           # linha de base, 1 min
~/bl/bin/python ilha3d.py /tmp/ilha48.png 48 40             # foto, cerca de 33 min com 2 processadores
python3 fatias.py /tmp/ilha48.png /tmp/base32.png           # 16 blocos, miniatura e dados
```
- Teste rápido de um pedaço: `ilha3d.py /tmp/t.png 48 24 19 26 42 48` (x0 z0 x1 z1 em quadros).
- **Colisão, caminhos e posições não mudaram:** saem dos mesmos dados.
- `blocos` desenha só o que a câmera vê. `luzes` faz lampião, janela e tocha tremularem. `desVida` tem 36 lugares fixos para fumaça, folha, vaga-lume e borboleta. Com movimento reduzido, ficam parados.
- **Mapa-múndi** (`mundi`), no canto de cima à direita: seta com a posição e a direção do Murilo, moldura do que está na tela, monstros em vermelho. Teste: `testes-tela/shot_mundi.py`. Os botões de som e pausa vão para a esquerda enquanto se anda.
- Medida: `testes-tela/shot_ilha.py`. Quadro do mapa entre 2,0 e 2,6 ms (antes 2,1 ms, no computador de teste); artes de 3,1 para 4,5 MB, já com os monstros novos. Falta medir em celular de verdade.
- O gerador antigo em pixel (`ilha.c`, `gente.py`) saiu; está na v0.22.0, commit `6d9b4dc`.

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
