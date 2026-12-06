# MVSLEEIG v8.6 — Suite de Criptoanalisis y Cifrado Multicapa
Actualizado automaticamente el: 2026-12-06 20:54

## 🌐 CONSOLA WEB INTERACTIVA (SIN INSTALAR NADA)
👉 **https://ucdzproyects.github.io/Mvsleeig/**

> **Te recomiendo muchísimo usarlo:** No hace falta que descargues ni instales el código en Linux. Aquí tienes una consola web interactiva lista para usar en Windows, Android, iOS, macOS o Linux, con test de velocidad CPU/RAM y variantes de comandos por partes (`/2.1..2.2` y `/4.1..4.4`) por si tu dispositivo no soporta los comandos pesados.


## Caracteristicas principales
- **13 algoritmos clasicos e historicos:** Vigenere, Autokey, Quagmire III, Cesar, Atbash, Transposicion Columnar, Playfair, Hill 2x2, Bifid, Porta, Enigma M3, Gronsfeld y Polibio 5x5.
- **Motor multinucleo (`--dic`):** Fuerza bruta paralela usando todos los nucleos de la CPU (incluyendo barrido numerico `0-99999` para Gronsfeld).
- **Ataque de triple capa (`supercombo3`):** Rompe combinaciones encadenadas de hasta 3 cifrados distintos a ciegas.
- **Refinador genetico (`--mutar`):** Mutacion de claves vecinas para resolver "casi aciertos".
- **Laboratorio Kryptos K4 (`k4_crib`, `auto_k4`, `running_key`, `coordenadas`):** Ingenieria inversa sobre EASTNORTHEAST y BERLINCLOCK, clave continua con 30 textos historicos (K0 Morse, Declaracion de Independencia, Howard Carter), Brujula de Bronce y coordenadas del K2.
- **Modulo Cicada 3301 (`cicada29`):** Traductor nativo de runas Futhark a la Gematria Primus de 29 simbolos, numeros primos y totiente de Euler.
- **Decodificador moderno (`--moderno`):** Pelador en cadena de Base64, Hexadecimal y Binario + fuerza bruta XOR (256 bytes y modulo 29).
- **Creador de retos (`--encriptar`):** Cifrado multicapa personalizado en 1, 2 o 3 capas.

## Instalacion rapida en Linux
```bash
sudo mkdir -p /etc/mvsleeig
sudo cp combinador.py moderno.py libros_rk.py respaldo.py k4.txt claves.txt /etc/mvsleeig/
sudo cp mvsleeig.py /usr/local/bin/mvsleeig
sudo chmod +x /usr/local/bin/mvsleeig
mvsleeig --help
```
