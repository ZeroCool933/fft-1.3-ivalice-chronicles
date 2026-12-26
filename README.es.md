# FFT 1.3 para The Ivalice Chronicles

[Read in English](README.md)

Herramientas que llevan el balance de **Final Fantasy Tactics 1.3** (el mod de dificultad de PlayStation) a *FINAL FANTASY TACTICS - The Ivalice Chronicles* de PC,
en sus dos modos, Classic y Enhanced. No se cambia ningún archivo del juego.

**Este repositorio no contiene ni el juego ni el mod 1.3.** Trae solo el cargador y los programas que arman el mod en tu PC a partir de tus propias copias.
Es un proyecto de fans, sin relación con Square Enix ni con los autores del 1.3.

## Qué trae

- En los dos modos: trabajos, habilidades, objetos, estados, tesoros, caza, requisitos, batallas, 9 reglas de combate, nombres y ayudas (solo en inglés) y los 11 dibujos que cambia el 1.3.
- Solo en Enhanced, agregados propios: Dark Knight y Onion Knight como trabajos (Tab o el stick derecho en Change Job) y 19 jefes que se suman después de su parte de la historia, si hay lugar.
- No trae los diálogos ni los eventos del 1.3.

## Qué hace falta

- Windows, Python 3.10 o más nuevo, CMake y Visual Studio Build Tools (C++).
- Tu disco de PlayStation, USA, en un solo `.bin` de sectores de 2352 bytes.
- `FFT_1.3.0.8.ppf`, de los autores del 1.3 (Insane Difficulty).
- El juego de PC. `build.py` compara todo con las versiones probadas y se detiene si algo es distinto.

## Armarlo

```
pip install -r requirements.txt
python build.py --disc "Final Fantasy Tactics (USA).bin" --patch FFT_1.3.0.8.ppf --game "D:/Juegos/FFT Ivalice Chronicles"
```

Tarda uno o dos minutos y deja el mod en `dist/`. **No compartas lo que hay en `dist/`**: tiene textos y dibujos del juego y del 1.3, que son de sus autores.

## Instalar y sacar

1. Copiá antes tus partidas (`Documentos/My Games/FINAL FANTASY TACTICS - The Ivalice Chronicles`). Conviene una partida nueva.
2. Copiá lo que hay dentro de `dist/` a la carpeta del juego.
3. Abrí el juego. `fft13.log`, en esa carpeta, tiene que decir `FFT 1.3 ready`. Si el programa es de otra versión, no cambia nada y lo dice ahí.

Para sacarlo, borrá `version.dll`, `fft13.dat`, `fft13e.dat`, `fft13.log` y `data/enhanced/0012.pac`. No convive con otro mod que use `version.dll`. Solo para un jugador.

## Qué se comprobó

- Las tablas quedan iguales al 1.3, y las 9 reglas dan lo mismo que el código de PlayStation en 1500 casos al azar cada una.
- Visto en el juego: primeras batallas en los dos modos, menús, tienda, aprender y guardar; en Enhanced, además, los 11 dibujos en batalla, los 19 jefes en el menú y los dos trabajos nuevos.
- **Sin comprobar uno por uno en el juego**: la mayoría de las habilidades de los jefes, robar y romper, caza, tesoros, y los jefes sumándose a lo largo de toda la historia. Nadie avisó todavía que lo haya terminado.

Hecho por ZeroCool933 con Claude (Anthropic) como programador. Créditos y licencias en [NOTICE.md](NOTICE.md).
