# Modelos 3D (Tripo) como boneco de pose
Status: em teste, só o Murilo

**Objetivo:** gerar o personagem em 3D, animar e fotografar os quadros em 2D no estilo do jogo. O 3D não entra na tela do jogo. Inimigos continuam desenho 2D, sem cara de 3D.

**Acesso:** conector Tripo + domínios liberados `tripo-data.s3.us-west-2.amazonaws.com` (enviar) e `*.tripo3d.com` (baixar).

**Situação em 26/12:** `*.tripo3d.com` já está liberado, mas a proteção (Cloudflare) da Tripo recusa o download feito pelo ambiente do Claude: o Eric baixa pelo link e anexa no chat. Falta liberar o domínio da Amazon para enviar imagens.

**Murilo**
- v1, feito por texto (HD v3.5, 60 mil faces, textura 2K): modelo `01a2b06b-a345-7cbe-84b3-44057ff14eed`, exportação GLB `01a2b06d-94a8-7bd2-ae31-bb74b67bba39`. O link vence; pedir outro pela exportação. Ninguém conferiu ainda se ficou parecido.
- Vistas da arte original em `arte-gemini/3d/` (feitas por `arte-gemini/vistas.py`), para gerar por várias vistas se o v1 não servir.

**Próximos passos:** ver o v1; Eric aprova; testar uma pose no estilo do jogo; só então esqueleto (~20 créditos) e movimentos (~10 cada: slash, hurt, run, idle).

**Lívia e Ravi:** faltam as quatro vistas com as mãos vazias (comando do Gemini já enviado ao Eric).
