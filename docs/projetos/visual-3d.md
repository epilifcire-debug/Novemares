# Visual 3D (fim da pixel arte)
Status: decidido pelo Eric em 30/12/2026; magias prontas na v0.21.0, arte em troca

## Decisão
O Sete Sinos é um jogo **com visual em 3D**. Não se faz mais arte nova em pixel. Este documento vale mais que os antigos quando falarem em pixel.

**Como:** modelo 3D (Blender primeiro; Tripo para o que não sair bem nele) fotografado em alta e usado como imagem, com câmera fixa. É leve no celular e aproveita mapa, lutas, menus e progresso salvo. *Proposta, a confirmar com o Eric.* Alternativa: mundo 3D ao vivo, com câmera livre, que refaz mapa e lutas e pesa mais.

**Monstros:** continuam desenho 2D do Gemini, em alta e sem virar pixel. É a mistura mais arriscada: testar um herói 3D ao lado de um monstro antes de trocar tudo.

## Situação da arte
| Parte | Hoje no jogo | Falta |
|---|---|---|
| Magias de água, cura e escudo quebrado | Effekseer, sem pixel | ajustar depois do teste no celular |
| Fogo, raio, vento, luz e terra | código, em 320x240 | refazer sem pixel |
| Murilo | modelo 3D com ossos pronto; na tela ainda vira pixel | fotografar em alta |
| Lívia e Ravi | estátuas 3D por pose; na tela ainda viram pixel | fotografar em alta; ossos para andar |
| Ilha, vilas e castelo | pixel | modelar no Blender |
| Cenários de luta | pixel | modelar no Blender |
| Monstros e Mordrake | desenho reduzido para pixel | recortar de novo em alta |
| Letra dos títulos (Pixelify Sans) e ícones | pixel | escolher outra |

A última versão toda em pixel é a v0.20.0, commit `4ab98f7`.

## Effekseer (v0.21.0)
- `site/efeitos.js` desenha em um canvas WebGL escondido, sobre uma cópia da cena, e devolve ao canvas do jogo. A cópia evita o quadro preto que a luz somada deixa em camada transparente.
- Tabela `FX`: arquivo, tamanho, duração e velocidade. `EFK_INI` no `index.html`: quando cada efeito começa, para a coluna subir junto com o dano.
- **Água:** a onda por código continua vindo de quem lançou; o golpe é a coluna. **Cura:** faíscas douradas junto das fitas de luz. **Escudo quebrado:** estouro no monstro.
- Volta sozinho para a magia por código sem WebGL, se um arquivo não carregar, com movimento reduzido, ou se um efeito ficar abaixo de 24 quadros por segundo (até fechar o jogo).
- Peso: cerca de 0,7 MB compactado, carregado depois que o jogo abre e guardado para jogar sem internet.
- Os binários em `site/fx/` terminam em `.wasm` porque há hospedagem que recusa `.efkefc`, `.efkmat` e `.efkmodel`.
- Efeitos: exemplos do EffekseerForWebGL (MIT, `site/fx/LICENCA-effekseer.txt`), com três imagens reduzidas para 256 px.

## Testes
`node teste.js` confere a lista de arquivos do modo sem internet. `testes-tela/shot_effekseer.py` fotografa os efeitos, luta de verdade e confere as voltas para a magia por código. **Falta:** quadros por segundo e calor em celular de verdade.
