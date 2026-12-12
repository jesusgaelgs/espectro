# Espectro

**Análisis de calidad de audio en el navegador.** Ningún archivo se sube a un servidor.

**Pruébalo:** https://espectro.tecnosofia.xyz

*In short: a client-side audio quality analyzer: spectrogram, spectral cutoff detection, dynamic range, BS.1770 loudness, true peak, clipping and stereo checks. No dependencies, no build step.*

![Espectrograma con los agudos cortados en 16.6 kHz](docs/captura.png)

## Qué hace

- Espectrograma con ejes, escala en dB, lectura bajo el cursor y zoom a los agudos
- Indica hasta dónde llegan los agudos y marca el corte, sin dar por hecho el formato de origen
- Rango dinámico (DR), volumen integrado (LUFS), pico real (dBTP) y saturación
- Detecta falso estéreo, fase invertida y archivos de 24 bits que solo usan 16
- Forma de onda, con la saturación en rojo
- Revisa varios archivos a la vez
- Recorta un fragmento, con fundidos, y lo descarga en WAV de 24 bits
- Guarda el análisis como imagen

## Mediciones

| Medida | Método | Comprobación |
|---|---|---|
| Volumen | ITU-R BS.1770: filtro K, bloques de 400 ms y puertas | Frente a `ffmpeg ebur128` en 17 archivos: diferencia máxima 0.05 LUFS |
| Pico real | Sobremuestreo x4 con sinc enventanada | Mismos archivos: diferencia máxima 0.08 dB |
| Rango dinámico | Como el medidor TT: bloques de 3 s, 20 % más fuerte | Sin medidor de referencia para compararlo |
| Saturación | 3 o más muestras seguidas en el máximo | Pruebas con señal sintética |

## Cómo detecta el corte

Un MP3 elimina las frecuencias altas. Se calcula una FFT de 4096 puntos en 1000 momentos de la canción, se ignoran los silencios y, para cada frecuencia, se toma el percentil 60 entre todos los canales. Así se mide lo que se sostiene en el tiempo y no los chasquidos que un MP3 muy fuerte mete en los agudos. Luego se buscan dos cosas:

1. **Hasta dónde hay señal** (por encima de -115 dB).
2. **Un acantilado:** una caída de 16 dB o más tras la cual ya no se recupera en 2 kHz. Sirve aunque alguien tape el corte con ruido.

| Dónde se corta | Resultado |
|---|---|
| antes de 19.5 kHz | 🔴 agudos muy recortados |
| 19.5 a 21 kHz | 🟡 agudos algo recortados |
| acantilado de 21 a 22.5 kHz en un archivo de 48 kHz o más | 🟡 espectro de calidad CD |
| antes de 26.5 kHz en un archivo de 88.2 kHz o más | 🟡 sin contenido de alta resolución |
| más | 🟢 espectro completo |

## Resultados de las pruebas

Fragmentos de 30 s de grabaciones FLAC de [archive.org](https://archive.org), con falsos hechos con FFmpeg. Idénticos en Chromium y Firefox.

| Muestra | Resultado |
|---|---|
| Auténticas (15) | 14 🟢, 1 🔴 (ya venía sin contenido arriba de 17.5 kHz) |
| MP3 128 y 192 kbps (30) | 30 🔴 |
| MP3 320 kbps (15) | 10 🟡, 5 🔴 |
| CD subido a 96 kHz (8) | 8 🟡 |
| CD subido a 48 kHz con SoXR (8) | 8 🟡 |
| CD subido a 48 kHz con el conversor básico de FFmpeg (8) | **0 detectados** |
| MP3 128 con ruido añadido para tapar el corte (15) | **6 detectados** |

**Límites:** los umbrales se eligieron mirando estas mismas muestras, así que no son una medida de precisión independiente. No se ha probado con AAC ni con audio de streaming, y los códecs que conservan todo el espectro no dejan corte que detectar. El resultado es un indicio, no una prueba.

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
