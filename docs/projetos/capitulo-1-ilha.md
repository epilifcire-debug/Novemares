# Capítulo 1: a ilha de Valdória
Status: protótipo pronto (v0.4.0), aguardando avaliação do Eric

## Problema e objetivo
Hoje o jogo é uma sequência de batalhas com menus. O capítulo 1 passa a ser jogado andando por uma ilha.
Deu certo se: dá para sair de Pedralva, visitar as 3 vilas, vencer os 3 monstros, evoluir o grupo e vencer o dragão, tudo no celular, sem travar em nenhum ponto.

## Fora do escopo
Interior de casas, loja com moedas, login, PWA e GitHub (falta o repositório). 3º e 4º graus das classes só aparecem como caminho futuro.

## Como funciona
**Mapa** (76 x 64 quadros de 16 px, uma imagem só): Pedralva com castelo no centro; Vila Concha na praia (sudeste); Vila Samambaia na floresta (oeste); Vila Cascalho no pé da montanha (nordeste); gruta do dragão na montanha. Estradas ligam tudo. Mar, casas, árvores e montanha bloqueiam.
**Andar:** direcional de toque no painel, setas ou WASD. Botão "Falar" perto de alguém. Miniatura do mapa no canto. Objetivo escrito no painel.
**Batalhas:** sorteadas ao andar no campo, na praia, na floresta e na serra; nunca na estrada nem nas vilas. Três monstros fixos, visíveis no mapa, um por vila. Ao encostar: tela em mosaico, "Carregando", batalha com o cenário da região.
**História:** a rainha Aurélia pede ajuda → cada ancião aponta um monstro → vencer dá 1 marca do sino; voltar ao ancião dá 1 eco → com as 3 marcas o guarda libera a gruta → dragão → Mordrake aparece e o capítulo termina. As vilas podem ser feitas em qualquer ordem.
**Classes (definidas pelo Eric):** Murilo: Cavaleiro, Paladino, Herói da Luz. Lívia (água, cura com água): Aprendiz, Sacerdotisa da Água, Sábia da Água. Ravi (vento e trovão): Duelista, Mestre das Armas, Andarilho do Vento. Neste capítulo cada um chega ao 2º grau.
**Golpes iniciais:** todos têm golpe normal. Lívia: Jato d'água, Água da vida (cura), Chama (fogo). Murilo: Muralha. Ravi: Faísca (trovão) e Corte de vento. O 2º grau dá um golpe novo: luz (Murilo), água (Lívia), trovão forte (Ravi).
**Animação:** Murilo corre, arma o golpe e corta com a espada; Ravi avança e corta duas vezes; Lívia conjura com círculo no chão. Inimigos: treme, brilha sem cor, golpe no herói (já existe).
**Nível:** vencer dá experiência; cada nível aumenta os atributos. Vida e PM continuam entre batalhas; a estalagem de cada vila cura tudo de graça e repõe as poções. Derrota: volta para Pedralva curado, sem perder progresso.
**Inimigos:** novos desenhos 2D, cerca de 2x os heróis (chefe 3x): Javali de Espinhos (floresta e campo), Caranguejo-couraça (praia), Armadura Oca (serra), Dragão do Campanário.

## Dados
localStorage `sete-sinos-2`: posição, nível, experiência, evolução, marcas, ecos achados e equipados, feitos, vida, PM, poções. Salvo inválido = jogo novo. O salvo antigo é ignorado.

## Onde mexer
- `art/ilha.py` + `art/ilha.c`: gera `ilha.png` (mapa) e `ilha-dados.png` (R,G = linha da base do objeto, para passar atrás dele; B = zona).
- `art2d/`: monstros. `art/r.c`: cenários de batalha.
- `site/engine.js`: classes, golpes, nível, encontros. `site/mapa.js` (novo): andar, colisão, pessoas. `site/index.html`: telas.
- `teste.js`: equilíbrio e caminho livre até todos os pontos. `shot.py`: joga o capítulo.

## Riscos
Ficar preso no cenário: teste de caminho a partir do início até cada pessoa, monstro e gruta. Imagem pesada: até 1,5 MB no total. Versão anterior guardada em `arquivo-v0.3/`.

## Revisão dos peixinhos
- Guarda olhava as marcas, que se gastam → corrigido: confere os três monstros vencidos.
- Colisão no PNG → corrigido: `site/ilha.js` (grade de 8 px), usado pelo jogo e pelo teste. O PNG só serve para passar atrás dos objetos.
- Posição salva em lugar inválido → corrigido: volta para Pedralva; teste de caminho usa a mesma função do jogo.
- Murilo sem fraqueza para acertar → corrigido: espada no javali, luz na armadura e no dragão.
- Números do equilíbrio → corrigido: tabelas em `engine.js` (`INIMIGOS`, `ZONAS`, `xpPara`); `teste.js` simula as 6 ordens de vilas.
- Vida, PM e poções entre lutas, herói caído e limite máximo → corrigido em `heroi`, `guardar` e `ganharXp`.
- Salvo com campo ruim → corrigido: `lerSalvo` conserta campo a campo.
- Direcional e celular deitado → corrigido e testado em 844x390.
- Internet ruim → corrigido: nova tentativa por imagem, barra de progresso e prazo só se nada chegar.
- Brilho de lago em todo cenário → corrigido: por cenário.
- Cortar a miniatura do mapa → recusado: ajuda a se orientar e custou pouco.
