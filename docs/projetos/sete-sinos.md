# Sete Sinos (troca de tema de "Nove Marés")
Status: protótipo pronto, aguardando avaliação do Eric

## Problema e objetivo
O protótipo de RPG por turnos em `site/` tem tema de piratas. Vira fantasia medieval original. O motor de turnos não muda; entra a evolução de classe.
Deu certo se: o capítulo 1 é jogável do início ao fim no celular, nada do tema antigo aparece e o equilíbrio medido por `teste.js` continua bom.

## Fora do escopo
Andar pelo mapa, poses de ataque dos heróis, PWA e login. Nada de nomes, personagens, criaturas, músicas ou telas de Final Fantasy: só o gênero (turnos, grupo, magia, invocação).

## Como funciona
**Mundo:** no reino de Valdória, sete sinos mantêm a Cinza longe. Cada capítulo é um sino, em ordem. Capítulo 1: o sino de Pedralva se calou.
**Heróis (mesmos números e arte de hoje):** Lívia, maga da água (era Marina); Ravi, duelista; Murilo, cavaleiro e protagonista (era Bento).
**Evolução (pedido do Eric):** ninguém troca de classe; cada um sobe de grau na própria. Cavaleiro → Paladino, Maga → Arquimaga, Duelista → Mestre-espadachim. A batalha 1 dá 1 marca do sino e a batalha 2 dá 2; o jogador escolhe quem evolui primeiro, e todos podem chegar evoluídos ao chefe. Evoluir dá vida, atributo, um golpe novo e cores novas. Marca não gasta fica guardada.
**Ecos:** memórias de quem já tocou os sinos. Isaura (raio em todos), Urbano (fogo forte), Celeste (levanta caído), Baltazar (impacto, quebra 3).
**Inimigos:** Javali de Espinhos (era siri), Armadura Oca (era água-viva), chefe Dragão do Campanário (era farol), com o sino roubado preso no pescoço.
**Invocação:** Grande Coruja (era baleia), dano do tipo Luz, sem ninguém fraco a ela.
**Chefe:** Garra, Rajada de asas (todos), Garra, "O peito está em brasa" (aviso) e Sopro de Cinza (todos). Quebrar o escudo cancela o sopro.
**Telas:** título, história, ecos, batalha, vitória, derrota, fim e erro de carregamento. Mesma ordem de hoje, com a escolha de evolução na tela dos ecos.

## Dados e permissões
Só progresso no navegador (localStorage): fase, ecos, quem evoluiu e marcas. Chave nova `sete-sinos-1`; o salvo antigo é ignorado.

## Onde mexer
- `art/r.c` e `art/post.py`: novas criaturas (javali, armadura, dragao, coruja) e cenário (castelo no lago ao entardecer e à noite). Mesmos tamanhos e 8 quadros.
- `site/engine.js`: nomes, ids e textos. Números do chefe reajustados pela simulação, por causa da evolução.
- `site/index.html`: paleta (vinho, pergaminho, dourado), história, ids, posição do sopro e do brilho no peito do dragão.
- `teste.js`, `shot.py`: ids novos.

## Decisões
- Reaproveitar motor e heróis; descartado recomeçar do zero, porque o combate já está testado.
- Atualizar o mesmo link do preview; descartado criar outro, para não deixar duas versões.

## Riscos e como voltar atrás
Criatura nova ilegível em tamanho pequeno: conferir em 375px. Cópia do tema de piratas guardada em `site-piratas/`.

## Testes de aceite
1. `node teste.js` passa: quem usa fraquezas vence quase sempre; quem só ataca perde do chefe.
2. `shot.py` joga o capítulo inteiro em 375px sem erro de página, e abre em 1280px.
3. Busca por mar, maré, navio, baleia, farol, siri, grogue e piratas em `site/` não acha nada visível ao jogador.

## Revisão dos peixinhos
Uma revisão (nível Leve), feita antes da evolução de classe entrar no plano.
- Textos e nomes não definidos → corrigido: estão em `HIST`, `SKILLS`, `ECOS` e `INIMIGOS`.
- Sopro ligado ao nome do golpe → corrigido: campo `sopro` no evento.
- Manter ids antigos → recusado: trocados todos juntos por substituição automática e conferidos pelo teste.
- Teste não falhava → corrigido: `teste.js` tem limites com `assert`; `shot.py` falha com erro de página.
- Cópia parcial da versão antiga → corrigido em parte: site e testes em `arquivo-piratas/`; o gerador da arte antiga não foi guardado, só os PNGs.
- Mistura de versões por cache → corrigido: `?v=` nos arquivos.
- Fonte travando a tela e carregamento sem fim → corrigido: fonte sem bloqueio e limite de 25 s.
- Licença dos heróis → conferida: CC0 (nb3-pixel-character-craft).
