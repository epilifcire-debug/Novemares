# Abertura do Sete Sinos (36 s, 1920x1080)
1. `python3 prepara.py`: recorta em alta as artes de `arte-gemini/` (heróis, poses 3D e Mordrake) e cria vento e rostos sérios.
2. `python3 trilha.py`: gera a música e os efeitos (`trilha.wav`).
3. `python3 grava.py folha 1,8.7,34 960`: quadros para conferir. `python3 grava.py video`: grava `mudo.mp4`.
4. `ffmpeg -y -i mudo.mp4 -i trilha.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart abertura-sete-sinos.mp4`

Fonte: Cinzel (licença OFL). As cenas ficam na lista `C` de `abertura.html`: `[segundo em que começa, desenho]`.

Capa do jogo e logo: `python3 capa.py` (depois do passo 1). Versão do jogo: `ffmpeg -i abertura-sete-sinos.mp4 -vf scale=1280:-2 -c:v libx264 -preset slow -crf 27 -maxrate 1800k -bufsize 3600k -c:a aac -b:a 96k -movflags +faststart ../site/abertura.mp4`.
