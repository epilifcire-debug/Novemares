# Sete Sinos

RPG original de fantasia medieval **com visual em 3D**, exploração em mapa e batalha por turnos. Capítulo 1 jogável.

> Desde 30/12/2026 o jogo é 3D: a pixel arte saiu do projeto. Lutas, ilha, vilas e moradores já estão sem pixel; faltam alguns ícones e a letra dos títulos. Plano e situação: `docs/projetos/visual-3d.md`.

- `site/`: o jogo (HTML, CSS e JavaScript, sem etapa de build). Abra com `python3 -m http.server 8123 --directory site`.
- `site/engine.js`: status, níveis, itens, regras de combate, classes, golpes e monstros. `site/mapa.js`: ilha, moradores e história.
- `arte-gemini/`: artes originais dos heróis e os scripts que recortam para o jogo (`corta.py`, `monstros.py`; `3d/mapa.py` faz o Murilo do mapa e `3d/povo.py`, os moradores).
- `art/`: a ilha (`ilha.py` faz as regras, `ilha3d.py` fotografa no Blender, `fatias.py` corta) e os cenários de luta. `art2d/`: placas das casas.
- `docs/projetos/`: planos e revisões.
- `node teste.js`: equilíbrio, mapa, salvo e encontros. `testes-tela/`: partidas automáticas no tamanho de celular.

- `site/abertura.mp4`: versão leve do vídeo de `video/`, só na primeira vez ou em "Ver a abertura".
- `site/sw.js` e `manifest.webmanifest`: instalação no celular, jogo sem internet e aviso de versão nova. Ao mudar a versão, troque no `index.html` e no `sw.js`; `node teste.js` confere.

O jogo não usa servidor nem variáveis de ambiente: o progresso fica no navegador do jogador.

Base dos primeiros bonecos em pixel art: nb3-pixel-character-craft (arte CC0).

by: efcsys, https://www.efcsys.com

## Magias (v0.22.0)
- `site/efeitos.js` e `site/fx/`: água, cura e escudo quebrado no Effekseer, com volta automática para a magia por código. Conferir: `python3 testes-tela/shot_effekseer.py`. Diagnóstico no aparelho: abrir com `?diag`.
- **Jato d'água:** `jato` em `magias.js`, círculo acima da cabeça e feixe até o alvo.
- `site/magias.js`: fogo, raio, vento, água, luz, terra e cura em três tempos (círculo no chão, energia juntando, golpe e rescaldo). `IMP` é a hora do impacto e `DUR` a duração, em segundos.
- `site/sons.js`: explosão, trovão, rajada, correnteza, sino, rocha e cura sintetizadas por código, sem arquivo de áudio.
- Conferir quadro a quadro: `python3 testes-tela/shot_magias.py`.

## Publicação
O GitHub Pages publica a branch `main` (raiz) a cada envio. O `index.html` da raiz leva para `site/`, onde está o jogo; `404.html` da raiz é cópia de `site/404.html`. Endereço: https://epilifcire-debug.github.io/Novemares/
