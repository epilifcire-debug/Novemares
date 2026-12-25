# Lojas e pousadas
Status: pronto na v0.13.0 (nível Leve)

## Pedido do Eric
Começar com itens básicos e ganhar os melhores matando chefes e comprando. Na cidade principal e nas vilas: pousada (dormir e salvar o jogo), ferreiro (armas e armaduras; símbolo: duas placas de madeira, uma com armadura e outra com espada) e vendedor de acessórios (símbolo na casa: um anel). Depois pediu também uma casa de instrutor de magia e bares, onde se pegam as missões de matar monstros.

## Fora do escopo
Vender itens, interior das casas em desenho, estoque limitado, preço da pousada (continua de graça).

## Dinheiro
`sv.ouro`, inteiro de 0 a 99999. Monstro comum deixa de largar item e passa a dar moedas (`INIMIGOS[x].ouro`): slime 8, goblin 12, lagarto 14, javali 16, caramujo 15, caranguejo 18, esqueleto 22, arqueiro 21. Chefe de vila 120, dragão 400. Os itens fixos dos chefes continuam. A rainha dá 100 moedas junto com o Pingente Real. Salvo antigo que já falou com a rainha começa com 100. Derrota não tira dinheiro.

## Itens
Os iniciais ficam mais fracos (arma +2, escudo e armadura +1). Os identificadores `...1`, `...2`, `...3` não mudam, para não quebrar o salvo. Entra um grau novo, `...f` (ferro), vendido em Pedralva por 50 a 70 moedas: arma +5, escudo Defesa 3, armadura Defesa 3 ou Resistência 3. Os `onde`/`min` de queda saem; cada item ganha `preco` e `loja` (vila que vende) ou nada, se só vier de chefe.
- Pedralva: grau ferro; Anel de Cobre. Depois do dragão, também o grau 3 que não é prêmio dele (escudo, metal, couro, tecido), 380 a 450.
- Concha: Cetro de Coral; Brinco de Concha, Brinco de Pérola.
- Samambaia: Lâminas Gêmeas; Pingente de Presa, Anel do Trevo.
- Cascalho: Espada de Aço, Escudo de Ferro; e um acessório novo, Anel de Pedra (Defesa 2, Resistência 3).
Grau 2 custa 150 a 170, acessório 80 a 130. Item continua único: depois de comprado aparece como "Já é de vocês". Compra grava na hora. Compra não equipa sozinha; a loja oferece "Equipar agora" para o herói que usa (armas e armaduras).

## Casas e placas
| Vila (casas em `art/ilha.py`) | Pousada | Ferreiro | Joias | Bar | Magia |
|---|---|---|---|---|---|
| Pedralva | 36.6,43 | 37.6,35.2 | 22.6,36 | 29.6,45 | 23,42.6 |
| Concha | 52,45.2 | 59.5,44.6 | 59.6,51 | 53.4,51 | |
| Samambaia | 9.2,24.5 | 16.6,24 | 17.6,30.6 | 9.4,30.4 | |
| Cascalho | 56,23 | 48,27.3 | 55.6,28.2 | 50.8,31.4 (casa nova) | |

Só Cascalho precisa de uma casa a mais: entra em `art/ilha.py` depois das árvores, tirando as que estiverem em cima, para o resto da ilha não mudar. `CASAS` em `mapa.js`: vila, tipo (pousada, ferreiro, joias), centro e escala da casa (os mesmos de `art/ilha.py`); a porta sai da conta (x-0,55s; z+1,3s). As placas são desenhadas em tempo de jogo sobre a fachada (`site/art/placas.png`, densidade 3): cama e lua; duas placas de madeira, espada e armadura; anel; caneca; estrela com varinha. O minimapa não muda.
Perto da porta, o botão "Falar" vira "Entrar na pousada", "Entrar no ferreiro", "Ver acessórios", "Entrar no bar" ou "Aprender magia". Falar com o estalajadeiro abre a mesma pousada.

## Telas
Loja: moedas no topo, lista com ícone, nome, herói que usa, bônus, diferença para o item atual, preço e botão de comprar (desligado e com "Faltam N moedas" se não der). Pousada: "Dormir" (cura e repõe poções) e "Salvar o jogo". Moedas também em Grupo e na vitória.

## Magias, técnicas e menu de luta
Pedido do Eric: menu limpo, com magias dentro de "Magias", ataque normal, itens, e técnicas aprendidas com nível e com a evolução da classe.
- Menu: Atacar, Magias, Técnicas, Itens, Defender, Fugir e a barra da Grande Coruja. PM e descrição só aparecem dentro de cada lista.
- Técnicas (`tec` em `SKILLS`): por nível em `HEROIS[h].tec` e por grau em `HEROIS[h].evo`. Murilo: Muralha, Quebra-guarda (2), Lâmina de luz (3), Pisão de aço (5), Golpe sagrado (Paladino). Lívia: Meditação (2), Quebra-maré (3), Véu d'água (Sacerdotisa). Ravi: Corte cruzado (2), Ferroada (3), Dança das lâminas (5), Lâmina-trovão (Mestre das Armas).
- Instrutor: só magias, em `CURSOS`, no nível 2 (90 moedas) e 4 (180 a 220). Murilo: Bênção, Clarão. Lívia: Chuva gelada, Prece das marés. Ravi: Trovoada, Vendaval. Ficam em `sv.magias[heroi]`.
- "Grupo" lista técnicas e magias, com as que ainda faltam e quando chegam.

## Missões do bar
`MISSOES` em `engine.js`: id, vila, monstro, quantos, moedas, XP. Mural de cada bar: Pedralva slime 4 (50), goblin 3 (60), lagarto 3 (70); Concha caranguejo 3 (90), caramujo 3 (80); Samambaia javali 3 (90), goblin 4 (80); Cascalho esqueleto 3 (110), arqueiro 3 (110). XP = metade das moedas.
`sv.missoes = {id: quantos já matou}`: existe só enquanto está aceita, até 3 ao mesmo tempo. Cada vitória conta os monstros daquele tipo, sem passar do total. A recompensa é paga no mesmo bar que deu a missão; aí ela volta ao mural e pode ser refeita. Dá para desistir. A vitória mostra "Missão: Slime 2 de 4".

## Salvar
O salvamento automático continua, para ninguém perder progresso ao fechar o celular. "Salvar" e "Dormir" marcam `sv.pousada`: ao perder uma luta, o grupo acorda na porta dessa pousada, e não sempre em Pedralva.

## Onde mexer
`engine.js`: `ITENS`, `INIMIGOS`, `EQ_INICIAL`, `premio`, novos `comprar`, `aprender`, `MISSOES`, `contarMissoes`, `entregar`. `mapa.js`: `novoJogo`, `lerSalvo`, `PESSOAS` (cama), `conversar`, novo `CASAS`, `perto`. `art/ilha.py`: casa nova. `index.html`: botão de falar, desenho das placas, `acabou`, telas. `teste.js`: compra na simulação, portas alcançáveis, salvo antigo.

## Testes de aceite
Toda porta é alcançável a pé e nenhuma fica mais perto de um morador do que o raio de fala sem dar para escolher. Comprar desconta certo, não repete, não deixa negativo. Com as moedas do caminho dá para comprar de 3 a 5 itens antes do dragão. Dragão: vence quem joga bem; só atacando, até 35%.

## Revisão dos peixinhos
- Acordar em ponto bloqueado → corrigido: a porta desce até caber o corpo; `teste.js` exige as 17 portas livres e alcançáveis.
- Placas não cabiam na parede → corrigido: ficam na beira do telhado, por cima do cenário; pinheiros saíram da frente do bar de Samambaia.
- Morador e porta disputando o botão → corrigido: raio 34 e vence o mais perto; testado que todos têm um ponto em que são o escolhido.
- Menu de luta comprido → corrigido pelo menu novo (cabe em 360x640).
- Salvo antigo → corrigido: ganha as moedas do que já fez; campos novos validados; lido duas vezes no teste.
- Compra ou recompensa repetida → corrigido: a conferência e a mudança são na mesma chamada.
- Preços e nomes → em `ITENS`, `CURSOS` e `MISSOES`. Golpes de nível 4 não exigem o de nível 2.
- "Comprar não muda o resultado" → mantido: com os iniciais mais fracos, comprar encurta a luta do dragão; quem joga perfeito já vencia antes. Ajustar depois de o Eric jogar.
- Linha de ferro também nos ferreiros das vilas, para nenhum ter só um item.
