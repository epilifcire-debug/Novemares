# Sete Sinos

RPG original de fantasia medieval **com visual em 3D**, exploração em mapa e batalha por turnos. Capítulo 1 jogável.

> Desde 30/12/2026 o jogo é 3D: a pixel arte saiu do projeto. Lutas, ilha, vilas e moradores já estão sem pixel. Plano e situação: `docs/projetos/visual-3d.md`.

- `site/`: o jogo (HTML, CSS e JavaScript, sem etapa de build). Abra com `python3 -m http.server 8123 --directory site`.
- `site/engine.js`: status, níveis, itens, regras de combate, classes, golpes e monstros. `site/mapa.js`: ilha, moradores e história.
- `arte-gemini/`: artes originais dos heróis e os scripts que recortam para o jogo (`corta.py`, `monstros.py` e `chefes.py` para os chefes; `3d/mapa.py` faz o Murilo do mapa e `3d/povo.py`, os moradores).
- `arte-gemini/blender/`: `monstros3d.py` modela no Blender os oito monstros comuns, 4 poses cada (o Rei Javali e a Couraça-mãe dali foram testes, fora do jogo); `folhas3d.py` monta as folhas e imprime as medidas de `ART` e `ROSTO`; `sino.py` faz o sino do menu e os ícones; `placas3d.py` faz as placas das casas. Precisa de `pip install bpy`; tudo leva uns 5 minutos.
- `art/`: a ilha (`ilha.py` faz as regras, `ilha3d.py` fotografa no Blender, `fatias.py` corta) e os cenários de luta.
- `docs/projetos/`: planos e revisões.
- `node teste.js`: equilíbrio, mapa, salvo e encontros. `testes-tela/`: partidas automáticas no tamanho de celular.

- `site/abertura.mp4`: versão leve do vídeo de `video/`, só na primeira vez ou em "Ver a abertura".
- `site/sw.js` e `manifest.webmanifest`: instalação no celular, jogo sem internet e aviso de versão nova. Ao mudar a versão, troque no `index.html` e no `sw.js`; `node teste.js` confere.

O jogo não usa servidor nem variáveis de ambiente: o progresso fica no navegador do jogador.

Base dos primeiros bonecos em pixel art: nb3-pixel-character-craft (arte CC0).

by: efcsys, https://www.efcsys.com

## Capa e abertura (v0.27.0)
Tudo sai da pasta `video/`: `prepara.py` recorta as artes em alta, `grava.py` grava a abertura e `capa.py` faz `capa.webp` e `logo.webp`. Os cenários `f-*.webp` vêm de `art/r.c` (`./r b 0 9`, `b 1 9`, `b 3 9`) e o sino e os ícones do app de `arte-gemini/blender/sino.py`.

## Menu e ajustes (v0.23.0)
Capa com a cena do reino, pausa (botão, Esc ou voltar do Android), Como se joga e Ajustes: música, efeitos, reduzir movimento e texto maior, salvos no aparelho em `sete-sinos-ajustes`. A janela aberta para o tempo da luta. Sair no meio da luta volta ao ponto da ilha onde ela começou. Teste: `testes-tela/shot_menu.py`.

Letras Cinzel e Barlow Semi Condensed (licença SIL OFL 1.1), guardadas em `site/fontes/` para abrir sem internet.

## Magias (v0.22.0)
- `site/efeitos.js` e `site/fx/`: água, cura e escudo quebrado no Effekseer, com volta automática para a magia por código. Conferir: `python3 testes-tela/shot_effekseer.py`. Diagnóstico no aparelho: abrir com `?diag`.
- **Jato d'água:** `jato` em `magias.js`, círculo acima da cabeça e feixe até o alvo.
- `site/magias.js`: fogo, raio, vento, água, luz, terra e cura em três tempos (círculo no chão, energia juntando, golpe e rescaldo). `IMP` é a hora do impacto e `DUR` a duração, em segundos.
- `site/sons.js`: explosão, trovão, rajada, correnteza, sino, rocha e cura sintetizadas por código, sem arquivo de áudio.
- Conferir quadro a quadro: `python3 testes-tela/shot_magias.py`.

## Publicação
O GitHub Pages publica a branch `main` (raiz) a cada envio. O `index.html` da raiz leva para `site/`, onde está o jogo; `404.html` da raiz é cópia de `site/404.html`. Endereço: https://epilifcire-debug.github.io/Novemares/
