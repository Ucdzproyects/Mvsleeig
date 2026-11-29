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
        f.write(f"""# MVSLEEIG — Suite de Criptoanalisis y Cifrado Multicapa
Actualizado automaticamente el: {fecha}

## Caracteristicas principales
- **11 algoritmos clasicos e historicos:** Vigenere, Autokey, Quagmire III, Cesar, Atbash, Transposicion Columnar, Playfair, Hill 2x2, Bifid, Porta y Enigma M3.
- **Motor multinucleo (`--dic`):** Fuerza bruta paralela usando todos los nucleos de la CPU.
- **Refinador genetico (`--mutar`):** Mutacion de claves vecinas para resolver "casi aciertos".
- **Laboratorio Kryptos K4 (`k4_crib` y `auto_k4`):** Ingenieria inversa sobre EASTNORTHEAST y BERLINCLOCK.
- **Modulo Cicada 3301 (`cicada29`):** Gematria Primus de 29 runas Futhark, numeros primos y totiente de Euler.
- **Creador de retos (`--encriptar`):** Cifrado multicapa personalizado.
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

    # 4. Empaquetar todo en un ZIP listo para compartir
    ruta_zip = os.path.join(usuario_home, "MVSLEEIG_Proyecto_Completo")
    shutil.make_archive(ruta_zip, "zip", carpeta_destino)

    print(f"\n[*] ¡RESPALDO ACTUALIZADO AL 100%!")
    print(f"[*] Carpeta con archivos: {carpeta_destino}/")
    print(f"[*] Documento PDF listo:  {ruta_pdf}")
    print(f"[*] Paquete ZIP completo: {ruta_zip}.zip\n")
