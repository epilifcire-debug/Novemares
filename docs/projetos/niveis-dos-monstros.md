# Nível dos monstros
Status: pronto na v0.14.0 (nível Direto: tabela e cor de texto, com simulação)

Pedido do Eric: nível recomendado por monstro, com cor no nome e bônus de XP pelo risco. Começar pelos esqueletos (nível 8); chefes e dragão ficam para depois.

`INIMIGOS[x].nv` é o nível. Conta: nível do monstro menos a média do grupo (`perigo` em `engine.js`).

| Diferença | Cor | Força (vida e ataque) | XP |
|---|---|---|---|
| 5 ou mais acima | vermelho | +25% por nível | +10% por nível |
| 2 a 4 acima | amarelo | +10% por nível | +5% por nível (metade) |
| de 1 acima a 2 abaixo | branco | normal | normal |
| 3 ou mais abaixo | verde | normal | metade, menos 10 pontos por nível a mais, mínimo 20% |

Níveis: slime 1, goblin 2, lagarto 3, caramujo e caranguejo 4, javali 5, esqueletos 8. Chefes sem `nv` ficam brancos e sem ajuste.

Animação: folha 2x2 por monstro comum (parado, golpe, dano, morte), recortada em `arte-gemini/monstros.py`. Quem tem 1 ou 2 quadros só recua e some.
