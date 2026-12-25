# Níveis, status e equipamentos
Status: pronto na v0.12.0 (nível Leve)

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
Por herói: `sv.nv[h]` e `sv.xp[h]`. Todos recebem o XP da luta; quem terminou caído recebe metade. Nível N pede `30 + 25*N`. Por nível: Vida, Força e Magia +7% (sorteado + bônus do grau), PM +2, Defesa e Resistência +0,5, Velocidade +1 a cada 4 níveis, Sorte +0,5. Subir de nível enche a vida e o PM daquele herói. A vitória mostra a barra de cada um e o que cada atributo ganhou.

## Equipamento
Espaços: arma, escudo (só Murilo), armadura, acessório 1, acessório 2. Lívia e Ravi usam as duas mãos na arma. Tipos: Murilo espada + escudo + metal; Ravi duplas + couro; Lívia cetro + tecido. Acessórios servem em todos, e os dois espaços aceitam qualquer tipo, inclusive dois anéis diferentes. Cada item é único: se já estiver com alguém, os dois trocam.
Tabela `ITENS` em `engine.js` (nome, tipo, bônus, onde cai e nível mínimo): 3 graus de cada arma, escudo e armadura e 9 acessórios. Prêmio dos chefes em `FIXAS[...].premio`. Jogo novo começa com o grau 1 equipado.
`sv.bolsa` é uma lista sem repetição com tudo o que o grupo possui, inclusive o equipado; `sv.eq[h]` tem arma, escudo, armadura, ac1 e ac2.
De onde vêm: monstro comum tem 30% de chance por luta de largar 1 item da zona; cada chefe de vila larga 2 fixos; a rainha dá um acessório.

## Telas
"Grupo" ganha abas: um botão por herói, com nível, barra de XP, status (com o bônus do equipamento em verde), evolução, espaços de equipamento e ecos. Tocar em um espaço abre a lista do que cabe ali, com a diferença de cada atributo (+/-). Tudo a 375 px, botões de 44 px ou mais.

## Onde mexer
`site/engine.js`: `HEROIS`, `heroi`, `ganharXp`, `ferir`, `ITENS`, `sortear`, `equipar`, `premio`. `site/mapa.js`: `novoJogo`, `lerSalvo`, fala da rainha. `site/index.html`: `titulo`, `ecosTela`, `acabou`. `teste.js`: simulação com fichas sorteadas (mínima, máxima e aleatórias) e troca de equipamento.

## Jogo salvo
Continua em `sete-sinos-2`, `v:2`. Salvo antigo tem `nivel` e `xp` únicos: viram os de cada herói. Sem `st`: sorteia uma vez e guarda. Sem `eq`: recebe o equipamento de grau 1 e, para cada chefe já vencido, os itens dele. Campo inválido é corrigido sem apagar o progresso.

## Testes de aceite
Dragão entre 70% e 100% para quem joga bem com ficha sorteada, e pelo menos 50% com a ficha mínima; só atacando, até 35%. Nenhum item duplicado por troca. Salvo antigo abre com nível, ecos e chefes mantidos. Treino contra o Mordrake continua funcionando.

## Revisão dos peixinhos
- Tabela de itens sem conteúdo → corrigida: está em `ITENS`, com lugar, nível mínimo e prêmio de cada chefe.
- Treino e `sv` incompleto quebrariam → corrigido: `heroi` usa o meio da faixa quando falta ficha; treino tem `GRUPO_TREINO`.
- Ficha sumia ao recarregar antes da rainha → corrigido: `sv.comecou`; o rascunho só vira jogo salvo em "Começar".
- Migração incompleta → corrigida: grava logo após ler, dá o Pingente Real a quem já falou com a rainha, teste lê duas vezes e compara.
- Bolsa e equipamento inconsistentes → corrigido: a bolsa manda, na ordem dos heróis.
- Item repetido inútil → corrigido: só cai o que o grupo não tem.
- Teste do dragão não media nada → corrigido: mede turnos, vida restante e derrotas com ficha mínima, máxima e sem trocar item; chefes ficaram mais fortes.
- Metade do XP para caído, evolução com nível, eco de Baltazar em pontos, usos de `sv.nivel` → corrigidos.
- Vitória longa no celular → corrigido: item primeiro, uma linha por herói e botão sempre visível.
