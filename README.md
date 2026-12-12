# Espectro

**¿Tu FLAC es de verdad, o un MP3 disfrazado?**

Analizador de espectro de audio que corre por completo en el navegador: ningún archivo se sube a un servidor.

**Pruébalo:** https://espectro.tecnosofia.xyz

*In short: a client-side spectrogram web app that flags fake lossless audio (transcoded MP3s and upsampled CDs). No dependencies, no build step.*

![Un FLAC falso: el espectro se corta en 16 kHz](docs/captura.png)

## Qué hace

- Espectrograma con ejes de tiempo, frecuencia y escala en dB
- Veredicto automático: completo, dudoso o probablemente comprimido
- Detecta calidad CD inflada a alta resolución
- Revisa varios archivos a la vez
- Recorta un fragmento (arrastrando sobre el dibujo), con fundidos, y lo descarga en WAV de 24 bits
- Guarda el espectrograma como imagen

## Cómo decide

Un MP3 elimina las frecuencias altas. Se calcula una FFT de 4096 puntos en 1000 momentos de la canción, se ignoran los silencios y, para cada frecuencia, se toma el percentil 60. Así se mide lo que se sostiene en el tiempo y no los chasquidos que un MP3 muy fuerte mete en los agudos.

| La señal llega hasta | Resultado |
|---|---|
| menos de 19.5 kHz | 🔴 probablemente comprimido |
| 19.5 a 21 kHz | 🟡 dudoso |
| menos de 26.5 kHz en un archivo de 88.2 kHz o más | 🟡 posible CD inflado |
| más | 🟢 sin corte típico |

## Resultados de calibración

7 grabaciones FLAC de [archive.org](https://archive.org), fragmentos de 30 s, con versiones falsas hechas con FFmpeg:

| Muestra | Resultado |
|---|---|
| 7 originales | 6 🟢, 1 🟡 (ya venía sin contenido arriba de 20 kHz) |
| MP3 128 y 192 kbps | 14 de 14 🔴 |
| MP3 320 kbps | 6 🟡, 1 🔴 |
| CD subido a 96 kHz | 7 de 7 🟡 |

**Límites:** el umbral se ajustó con esas mismas muestras, así que no es una medida de precisión independiente. No se ha probado con AAC ni con audio de streaming. Música antigua o muy suave puede dar falsos positivos. El resultado es un indicio, no una prueba.

## Usarlo

Abre `index.html` en Chrome o Firefox. No hay que instalar nada.

Para publicarlo con contador anónimo de uso:

```sh
docker build -t espectro .
mkdir -p data && openssl rand -hex 8 > data/clave.txt
docker run -d -p 8080:80 --user "$(id -u)" -v "$PWD/data:/data" espectro
```

Las estadísticas quedan en `/estadisticas` (usuario `gael`, contraseña en `data/clave.txt`). El contador solo se activa en el dominio escrito en `index.html` (`location.hostname`); cámbialo por el tuyo.

## Pruebas

```sh
node tests/analisis.test.mjs
python3 tests/test_server.py
```

## Tecnología

HTML, CSS y JavaScript sin dependencias (Web Audio API y Canvas) · Python estándar y SQLite · Docker · Cloudflare Tunnel

## Licencia

[MIT](LICENSE)
