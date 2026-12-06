import os
import shutil
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generar_respaldo_completo():
    usuario_home = os.path.expanduser("~")
    carpeta_destino = os.path.join(usuario_home, "mvsleeig_backup")
    os.makedirs(carpeta_destino, exist_ok=True)

    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    # 1. Copiar todos los archivos vivos del proyecto
    archivos_proyecto = {
        "mvsleeig.py": "/usr/local/bin/mvsleeig",
        "combinador.py": "/etc/mvsleeig/combinador.py",
        "moderno.py": "/etc/mvsleeig/moderno.py",
        "libros_rk.py": "/etc/mvsleeig/libros_rk.py",
        "index.html": "/etc/mvsleeig/index.html",
        "dic_es.txt": "/etc/mvsleeig/dic_es.txt",
        "dic_en.txt": "/etc/mvsleeig/dic_en.txt",
        "respaldo.py": "/etc/mvsleeig/respaldo.py",
        "k4.txt": "/etc/mvsleeig/k4.txt",
        "claves.txt": "/etc/mvsleeig/claves.txt"
    }

    for nombre_dest, ruta_orig in archivos_proyecto.items():
        if os.path.exists(ruta_orig):
            shutil.copy2(ruta_orig, os.path.join(carpeta_destino, nombre_dest))

    # 2. Crear README.md listo para compartir o subir a GitHub
    ruta_readme = os.path.join(carpeta_destino, "README.md")
    with open(ruta_readme, "w", encoding="utf-8") as f:
        f.write(f"""# MVSLEEIG v8.6 — Suite de Criptoanalisis y Cifrado Multicapa
Actualizado automaticamente el: {fecha}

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
""")

    # 3. Generar el PDF completo con guia + codigo fuente actualizado
    ruta_pdf = os.path.join(carpeta_destino, "Proyecto_MVSLEEIG.pdf")
    c = canvas.Canvas(ruta_pdf, pagesize=A4)
    ancho, alto = A4
    y = alto - 50

    def escribir_linea(texto, fuente="Helvetica", tam=10, salto=14):
        nonlocal y
        if y < 50:
            c.showPage()
            y = alto - 50
        c.setFont(fuente, tam)
        # Cortamos lineas muy largas para que no se salgan de la hoja
        while len(texto) > 95:
            c.drawString(40, y, texto[:95])
            texto = texto[95:]
            y -= salto
            if y < 50:
                c.showPage()
                y = alto - 50
                c.setFont(fuente, tam)
        c.drawString(40, y, texto)
        y -= salto

    escribir_linea("PROYECTO MVSLEEIG - SUITE DE CRIPTOANALISIS", "Helvetica-Bold", 16, 22)
    escribir_linea(f"Respaldo automatico generado: {fecha}", "Helvetica-Oblique", 10, 20)
    escribir_linea("1. COMANDOS PRINCIPALES:", "Helvetica-Bold", 12, 16)
    comandos = [
        "mvsleeig <texto|k4> <metodo> [clave] [es|en] [-cantidad]",
        "mvsleeig <texto> supercombo --dic en -5   (Ataque paralelo en todos los nucleos)",
        "mvsleeig <texto> supercombo <CLAVE> es --mutar -5   (Refinador genetico)",
        "mvsleeig <texto> bifid,enigma <CLAVE> es --encriptar   (Crear reto multicapa)",
        "mvsleeig k4 auto_k4 en -10   (Laboratorio automatico Kryptos K4)",
        "mvsleeig <runas> cicada29 --dic en -10   (Modulo Gematria Primus 29 runas)",
        "mvsleeig --backup   (Actualiza este PDF y el paquete ZIP al instante)"
    ]
    for cmd in comandos:
        escribir_linea(f"  * {cmd}", "Courier", 9, 13)

    y -= 10
    for titulo, ruta_f in [("CODIGO PRINCIPAL (/usr/local/bin/mvsleeig)", "/usr/local/bin/mvsleeig"),
                           ("MOTOR PARALELO (/etc/mvsleeig/combinador.py)", "/etc/mvsleeig/combinador.py")]:
        c.showPage()
        y = alto - 50
        escribir_linea(titulo, "Helvetica-Bold", 13, 20)
        if os.path.exists(ruta_f):
            with open(ruta_f, "r", encoding="utf-8", errors="ignore") as f:
                for linea in f:
                    escribir_linea(linea.rstrip("\n"), "Courier", 7.5, 10)

    c.save()

    ruta_pdf_ligero = os.path.join(carpeta_destino, "Comandos_Ligeros_MVSLEEIG.pdf")
    c2 = canvas.Canvas(ruta_pdf_ligero, pagesize=A4)
    y2 = alto - 50
    def esc2(txt, fn="Helvetica", sz=10, sl=15):
        nonlocal y2
        if y2 < 50:
            c2.showPage()
            y2 = alto - 50
        c2.setFont(fn, sz)
        c2.drawString(40, y2, txt)
        y2 -= sl

    esc2("MVSLEEIG v7.0 - GUIA DE COMANDOS POR PARTES (EQUIPOS LENTOS)", "Helvetica-Bold", 14, 22)
    esc2("Divide los ataques pesados en capitulos sin perder ni una clave:", "Helvetica-Oblique", 10, 20)
    esc2("1. DIAGNOSTICO ROJO (Equipo lento / poca RAM - Usar Cuartos):", "Helvetica-Bold", 11, 16)
    for l in [
        "  * Diccionario 4 partes: --dic/4.1 | --dic/4.2 | --dic/4.3 | --dic/4.4",
        "  * Doble capa 4 partes:  supercombo/4.1 | supercombo/4.2 | supercombo/4.3 | supercombo/4.4",
        "  * Triple capa 4 partes: supercombo3/4.1 | supercombo3/4.2 | supercombo3/4.3 | supercombo3/4.4",
        "  * Kryptos K4 4 partes:  auto_k4/4.1 | auto_k4/4.2 | auto_k4/4.3 | auto_k4/4.4",
        "  * Ataque masivo 4:      ataque_masivo/4.1 ... ataque_masivo/4.4",
        "  * Mutacion 4 partes:    --mutar/4.1 ... --mutar/4.4"
    ]:
        esc2(l, "Courier", 8.5, 13)
    y2 -= 10
    esc2("2. DIAGNOSTICO AMARILLO (Velocidad media - Usar Mitades):", "Helvetica-Bold", 11, 16)
    for l in [
        "  * Diccionario 2 mitades: --dic/2.1  y  --dic/2.2",
        "  * Doble capa 2 mitades:  supercombo/2.1  y  supercombo/2.2",
        "  * Triple capa 2 mitades: supercombo3/2.1  y  supercombo3/2.2",
        "  * Kryptos K4 2 mitades:  auto_k4/2.1  y  auto_k4/2.2",
        "  * Ataque masivo 2:       ataque_masivo/2.1  y  ataque_masivo/2.2",
        "  * Mutacion 2 mitades:    --mutar/2.1  y  --mutar/2.2"
    ]:
        esc2(l, "Courier", 8.5, 13)
    y2 -= 10
    esc2("3. DIAGNOSTICO VERDE (Equipo potente con margen seguro):", "Helvetica-Bold", 11, 16)
    esc2("  * Usa los comandos completos: --dic, supercombo, supercombo3, auto_k4, --mutar.", "Courier", 8.5, 13)
    c2.save()


    # 4. Empaquetar todo en un ZIP listo para compartir
    ruta_zip = os.path.join(usuario_home, "MVSLEEIG_Proyecto_Completo")
    shutil.make_archive(ruta_zip, "zip", carpeta_destino)

    print(f"\n[*] ¡RESPALDO ACTUALIZADO AL 100%!")
    print(f"[*] Carpeta con archivos: {carpeta_destino}/")
    print(f"[*] Documento PDF listo:  {ruta_pdf}")
    print(f"[*] Paquete ZIP completo: {ruta_zip}.zip\n")
