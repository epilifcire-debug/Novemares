# Modelos 3D (Tripo) como boneco de pose
Status: em uso nas lutas e no mapa

> **Mudou em 30/12/2026:** o visual do jogo agora é 3D (`visual-3d.md`). A conversão para pixel descrita aqui é histórico.

**Objetivo:** gerar o personagem em 3D, animar e fotografar os quadros em 2D no estilo do jogo. O 3D não entra na tela do jogo. Inimigos continuam desenho 2D, sem cara de 3D.

**Acesso:** conector Tripo + domínios liberados `tripo-data.s3.us-west-2.amazonaws.com` (enviar) e `*.tripo3d.com` (baixar).

**Situação em 26/12:** `*.tripo3d.com` já está liberado, mas a proteção (Cloudflare) da Tripo recusa o download feito pelo ambiente do Claude: o Eric baixa pelo link e anexa no chat. O envio de imagens já funciona.

**Murilo**
- v1, feito por texto (HD v3.5, 60 mil faces, textura 2K): modelo `01a2b06b-a345-7cbe-84b3-44057ff14eed`, exportação GLB `01a2b06d-94a8-7bd2-ae31-bb74b67bba39`. O link vence; pedir outro pela exportação. Ninguém conferiu ainda se ficou parecido.
- v2, feito pelas quatro vistas da arte (mesmas opções): modelo `01a2b077-768a-7d62-a7c2-dcd7a210859c`, exportação GLB `01a2b078-109b-7316-b6c1-10b82d0b8ba3`. Conferido: rosto, armadura e capa muito parecidos, e a conversão para o pixel do jogo funciona (`arte-gemini/3d/estilo.py`). **Defeito: três pernas**, porque nas vistas de lado ele está andando e na de frente não. O escudo também ficou preso nas costas. Não fazer esqueleto nele; refazer com quatro vistas paradas, sem escudo.
- v3, das vistas paradas do Gemini (`arte-gemini/murilo-vistas.jpg`; a capa das costas foi pintada por `vistas.py`): modelo `01a2b081-634a-75c4-a506-8ba044698ae8`. Conferido e aprovado na anatomia (`arte-gemini/3d/murilo-v3.glb`). Com esqueleto: modelo `01a2b084-2a26-7321-9001-c12f982268b9`; movimentos na ordem parado, correr, golpe, dano (tarefas `01a2b085-2af7…`, `2df1…`, `27fa…`, `30e2…`). Arquivo: `arte-gemini/3d/murilo-animado.glb`. Só a corrida da Tripo é usada; o golpe dela é de duas mãos e o dano é sentado no chão. As outras poses, a espada e o escudo são feitos em `anima.html`; `quadros.py` gera `sprites/*.png` e a amostra `murilo-movimentos.gif`.
- Vistas da arte original em `arte-gemini/3d/` (feitas por `arte-gemini/vistas.py`).

**Estátuas:** o Eric mandou um GLB (31 MB, fora do repositório) com seis Murilos separados, um por pose da folha de batalha, sem esqueleto. Em pixel: `arte-gemini/3d/sprites/estatuas.png` (prepara, corta, parado, magia, defende, dano). Têm mais expressão e força que o animado, mas não se mexem. **Decidido pelo Eric: são estas que entram nas lutas** (v0.16.0). As fotos do 3D estão em `arte-gemini/3d/poses/` e `arte-gemini/corta.py` monta `site/art/murilo.png` e `murilo2.png`. O animado fica guardado para movimento de verdade, como a corrida.

**Próximos passos:** fazer a Lívia e o Ravi do mesmo jeito, a partir da folha de batalha de cada um.

**Lívia e Ravi:** faltam as quatro vistas com as mãos vazias (comando do Gemini já enviado ao Eric).

## Mapa (v0.17.0)
- Murilo do mapa sai do modelo animado (`arte-gemini/3d/mapa.py`): pernas alternando nas quatro direções, andando e correndo.
- Rainha Aurélia: modelada por código em `arte-gemini/3d/rainha.html`, quadros por `povo.py`.
- Guarda, sentinela e lenhador: `arte-gemini/3d/povo.html` (antes usavam o mesmo desenho antigo do Murilo).
- Corrida: feita por ossos (`corrida` em `anima.html`), no lugar do movimento pronto do Tripo.
- Moradores (v0.24.0): todos em `3d/povo.html` (tabela `MORA`); `3d/povo.py` monta `gente.webp` e `rostos.webp`. Cada um vai e volta num trajeto reto de cerca de 56 px, com 5 s de pausa no meio (`vagar` em `site/mapa.js`). Com movimento reduzido no aparelho, ficam parados.

## Lívia e Ravi (v0.18.0)
O Eric mandou os GLB com as seis poses de cada um (cerca de 50 MB, fora do repositório). `arte-gemini/3d/estatuas.py <nome> <arquivo>` fotografa e separa em `poses/<nome>/`; `corta.py` monta as folhas de luta. Rastro de golpe por herói em `RASTRO` (`site/index.html`).
