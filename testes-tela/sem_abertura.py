# Importado pelos testes que não são da abertura: marca o vídeo como já visto antes de abrir o jogo.
from playwright.async_api import Page
_goto = Page.goto
async def goto(self, *a, **k):
    await self.add_init_script("localStorage['sete-sinos-abertura']='1'")
    return await _goto(self, *a, **k)
Page.goto = goto
