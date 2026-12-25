# Sete Sinos

RPG original de fantasia medieval em pixel art, com exploração em mapa e batalha por turnos. Capítulo 1 jogável.

- `site/`: o jogo (HTML, CSS e JavaScript, sem etapa de build). Abra com `python3 -m http.server 8123 --directory site`.
- `site/engine.js`: status, níveis, itens, regras de combate, classes, golpes e monstros. `site/mapa.js`: ilha, moradores e história.
- `arte-gemini/`: artes originais dos heróis e os scripts que recortam para o jogo (`corta.py`, `anda.py`, `monstros.py`).
- `art/` e `art2d/`: geradores da ilha, dos cenários, das placas das casas e dos monstros comuns provisórios.
- `docs/projetos/`: planos e revisões.
- `node teste.js`: equilíbrio, mapa, salvo e encontros. `testes-tela/`: partidas automáticas no tamanho de celular.

O jogo não usa servidor nem variáveis de ambiente: o progresso fica no navegador do jogador.

Base dos primeiros bonecos em pixel art: nb3-pixel-character-craft (arte CC0).

by: efcsys, https://www.efcsys.com
