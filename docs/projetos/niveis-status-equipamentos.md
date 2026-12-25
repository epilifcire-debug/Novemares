# Níveis, status e equipamentos
Status: rascunho (nível Leve)

## Pedido do Eric
XP e nível "igual a RPG"; status iniciais sorteados com base na classe, para ele avaliar se estão altos ou baixos; armas por personagem (espada e escudo, cetro mágico de duas mãos, espadas duplas); armaduras de metal, couro e tecido; acessórios (brincos, pingentes, anéis), dois por personagem.

## Fora do escopo
Dinheiro e loja, vender itens, desenho do equipamento no corpo do herói, capítulo 2.

## Status
Oito por herói: Vida, PM, Força, Magia, Defesa (golpe físico: lâmina, impacto, mordida, flecha), Resistência (magia: água, fogo, raio, vento, luz, terra), Velocidade, Sorte (chance de crítico em %, dano x1,5, só dos heróis).
Defesa e Resistência são pontos: cada ponto corta 1% do dano, com teto de 60%. Inimigos continuam com `def` única.

| Classe | Vida | PM | Força | Magia | Defesa | Resist. | Veloc. | Sorte |
|---|---|---|---|---|---|---|---|---|
| Murilo, Cavaleiro | 310–410 | 24–36 | 25–33 | 12–18 | 13–19 | 6–12 | 8–10 | 3–8 |
| Lívia, Aprendiz | 215–285 | 44–58 | 12–18 | 26–34 | 5–10 | 11–17 | 10–12 | 4–10 |
| Ravi, Duelista | 240–320 | 31–43 | 24–32 | 21–28 | 7–13 | 5–11 | 13–15 | 8–16 |

Sorteio uniforme em `sortear(rnd)`, no jogo novo, guardado em `sv.st[heroi]`. A tela "Ficha do grupo" aparece antes de começar, com o valor, a faixa da classe e "Sortear de novo" (livre, até começar).

## XP e nível
Por herói: `sv.nv[h]` e `sv.xp[h]`. Todos recebem o XP da luta; quem terminou caído recebe metade. Nível N pede `30 + 25*N`. Por nível: Vida, Força e Magia +7% do sorteado, PM +2, Defesa e Resistência +0,5, Velocidade +1 a cada 4 níveis, Sorte +0,5. Subir de nível enche a vida e o PM daquele herói. A vitória mostra a barra de cada um e o que cada atributo ganhou.

## Equipamento
Espaços: arma, escudo (só Murilo), armadura, acessório 1, acessório 2. Lívia e Ravi usam as duas mãos na arma. Tipos: Murilo espada + escudo + metal; Ravi duplas + couro; Lívia cetro + tecido. Acessórios servem em todos, e os dois espaços aceitam qualquer tipo, inclusive dois anéis; cada unidade só pode estar em um lugar.
Tabela `ITENS` em `engine.js`: 3 graus de cada arma, escudo e armadura e 8 acessórios. Jogo novo começa com o grau 1 equipado.
`sv.bolsa = {item: quantidade}` guarda tudo o que o grupo possui, inclusive o equipado; `sv.eq[h] = {arma, escudo, armadura, ac1, ac2}`.
De onde vêm: monstro comum tem 30% de chance por luta de largar 1 item da zona; cada chefe de vila larga 2 fixos; a rainha dá um acessório.

## Telas
"Grupo" ganha abas: um botão por herói, com nível, barra de XP, status (com o bônus do equipamento em verde), evolução, espaços de equipamento e ecos. Tocar em um espaço abre a lista do que cabe ali, com a diferença de cada atributo (+/-) e "Tirar" nos acessórios. Tudo a 375 px, botões de 44 px ou mais.

## Onde mexer
`site/engine.js`: `HEROIS`, `heroi`, `ganharXp`, `ferir`, `ITENS`, `sortear`, `equipar`, `premio`. `site/mapa.js`: `novoJogo`, `lerSalvo`, fala da rainha. `site/index.html`: `titulo`, `ecosTela`, `acabou`. `teste.js`: simulação com fichas sorteadas (mínima, máxima e aleatórias) e troca de equipamento.

## Jogo salvo
Continua em `sete-sinos-2`, `v:2`. Salvo antigo tem `nivel` e `xp` únicos: viram os de cada herói. Sem `st`: sorteia uma vez e guarda. Sem `eq`: recebe o equipamento de grau 1 e, para cada chefe já vencido, os itens dele. Campo inválido é corrigido sem apagar o progresso.

## Testes de aceite
Dragão entre 70% e 100% para quem joga bem com ficha sorteada, e pelo menos 50% com a ficha mínima; só atacando, até 35%. Nenhum item duplicado por troca. Salvo antigo abre com nível, ecos e chefes mantidos. Treino contra o Mordrake continua funcionando.
