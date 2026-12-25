# Abertura do Sete Sinos (36 s, 1920x1080)
1. `python3 prepara.py`: recorta as artes de `arte-gemini/`, alisa o pixel e cria vento e rostos sérios.
2. `python3 trilha.py`: gera a música e os efeitos (`trilha.wav`).
3. `python3 grava.py folha 1,8.7,34 960`: quadros para conferir. `python3 grava.py video`: grava `mudo.mp4`.
4. `ffmpeg -y -i mudo.mp4 -i trilha.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart abertura-sete-sinos.mp4`

Fonte: Cinzel (licença OFL). As cenas ficam na lista `C` de `abertura.html`: `[segundo em que começa, desenho]`.
