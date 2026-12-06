#!/usr/bin/env python3
import sys
import os
import math

sys.path.append("/etc/mvsleeig")
from respaldo import generar_respaldo_completo
from moderno import ejecutar_ataque_moderno
from combinador import particionar_lista, ejecutar_325_rutas, ejecutar_ataque_masivo, ejecutar_ataque_diccionario, ejecutar_k4_crib, ejecutar_cicada29, ejecutar_cicada29_dic, ejecutar_running_key, ejecutar_coordenadas_k2, cargar_diccionario, detectar_palabras

ALFA_EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALFA_ES = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"
ALFA_KRYPTOS = "KRYPTOSABCDEFGHIJLMNQUVWXZ"

MAPA_ALFAS = {
    ALFA_EN: {c: i for i, c in enumerate(ALFA_EN)},
    ALFA_ES: {c: i for i, c in enumerate(ALFA_ES)},
    ALFA_KRYPTOS: {c: i for i, c in enumerate(ALFA_KRYPTOS)}
}

FREQ_ES = {'E': 13.7, 'A': 12.5, 'O': 8.7, 'S': 8.0, 'R': 6.9, 'N': 6.7, 'I': 6.2, 'D': 5.9, 'L': 5.0, 'C': 4.7, 'T': 4.6, 'U': 3.9, 'M': 3.1, 'P': 2.5, 'B': 1.4, 'G': 1.0, 'V': 0.9, 'Y': 0.9, 'Q': 0.9, 'H': 0.7, 'F': 0.7, 'Z': 0.5, 'J': 0.4, 'Ñ': 0.3, 'X': 0.2, 'K': 0.1, 'W': 0.1}
FREQ_EN = {'E': 12.7, 'T': 9.1, 'A': 8.2, 'O': 7.5, 'I': 7.0, 'N': 6.7, 'S': 6.3, 'H': 6.1, 'R': 6.0, 'D': 4.3, 'L': 4.0, 'C': 2.8, 'U': 2.8, 'M': 2.4, 'W': 2.4, 'F': 2.2, 'G': 2.0, 'Y': 2.0, 'P': 1.9, 'B': 1.5, 'V': 1.0, 'K': 0.8, 'J': 0.15, 'X': 0.15, 'Q': 0.1, 'Z': 0.07}

RUTA_K4 = "/etc/mvsleeig/k4.txt"

def cargar_texto(entrada):
    if entrada.lower() == "k4" and os.path.exists(RUTA_K4):
        with open(RUTA_K4, "r") as f:
            return f.read().strip().upper()
    return entrada.upper()

def limpiar(texto, alfabeto):
    mapa = MAPA_ALFAS.get(alfabeto, set(alfabeto))
    return "".join(c for c in texto if c in mapa)

def puntuar_logica(texto, idioma):
    freqs = FREQ_ES if idioma == "es" else FREQ_EN
    total = sum(freqs.get(c, 0) for c in texto)
    return round(total / max(len(texto), 1), 2)

def polibio(texto, clave, alfabeto, encriptar=False):
    """Cifrado de Polibio 5x5 con palabra clave secreta."""
    base = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    cl = "".join(dict.fromkeys((clave + base).upper().replace("J", "I")))
    cuadro = [c for c in cl if c in base][:25]
    if encriptar:
        t = texto.upper().replace("J", "I")
        return " ".join(f"{cuadro.index(c)//5 + 1}{cuadro.index(c)%5 + 1}" for c in t if c in cuadro)
    else:
        digs = [ch for ch in texto if ch in "12345"]
        out = []
        for i in range(0, len(digs) - 1, 2):
            f_idx, c_idx = int(digs[i]) - 1, int(digs[i+1]) - 1
            out.append(cuadro[f_idx * 5 + c_idx])
        return "".join(out)

def gronsfeld(texto, clave, alfabeto, encriptar=False):
    """Cifrado Gronsfeld (variante numerica de Vigenere usando digitos como clave)."""
    n = len(alfabeto)
    mapa = MAPA_ALFAS[alfabeto]
    digitos = [int(ch) for ch in str(clave) if ch.isdigit()]
    if not digitos:
        digitos = [mapa[ch] % 10 for ch in clave if ch in mapa] or [3, 8, 5, 7]
    lk = len(digitos)
    signo = 1 if encriptar else -1
    return "".join(alfabeto[(mapa[c] + signo * digitos[i % lk]) % n] for i, c in enumerate(texto))

def vigenere(texto, clave, alfabeto, encriptar=False):
    n = len(alfabeto)
    mapa = MAPA_ALFAS[alfabeto]
    k_vals = [mapa[c] for c in clave]
    lk = len(k_vals)
    signo = 1 if encriptar else -1
    return "".join(alfabeto[(mapa[c] + signo * k_vals[i % lk]) % n] for i, c in enumerate(texto))

def autokey(texto, clave, alfabeto, encriptar=False):
    n = len(alfabeto)
    mapa = MAPA_ALFAS[alfabeto]
    k_vals = [mapa[c] for c in clave]
    res = []
    for i, c in enumerate(texto):
        if encriptar:
            idx_c = mapa[c]
            res.append(alfabeto[(idx_c + k_vals[i]) % n])
            k_vals.append(idx_c)
        else:
            clara_idx = (mapa[c] - k_vals[i]) % n
            res.append(alfabeto[clara_idx])
            k_vals.append(clara_idx)
    return "".join(res)

def quagmire(texto, clave, _alfabeto_ignorado, encriptar=False):
    mapa_kr = MAPA_ALFAS[ALFA_KRYPTOS]
    texto_26 = [c for c in texto if c in mapa_kr]
    clave_26 = [c for c in clave if c in mapa_kr] or ["K"]
    k_vals = [mapa_kr[c] for c in clave_26]
    lk = len(k_vals)
    signo = 1 if encriptar else -1
    return "".join(ALFA_KRYPTOS[(mapa_kr[c] + signo * k_vals[i % lk]) % 26] for i, c in enumerate(texto_26))

def cesar(texto, clave, alfabeto, encriptar=False):
    mapa = MAPA_ALFAS[alfabeto]
    paso = mapa[next(iter(clave))]
    n = len(alfabeto)
    signo = 1 if encriptar else -1
    return "".join(alfabeto[(mapa[c] + signo * paso) % n] for c in texto)

def atbash(texto, _clave, alfabeto, encriptar=False):
    mapa = MAPA_ALFAS[alfabeto]
    inv = alfabeto[::-1]
    return "".join(inv[mapa[c]] for c in texto)

def transposicion_columnar(texto, clave, _alfabeto, encriptar=False):
    cols = len(clave)
    if cols < 2:
        return texto
    filas = math.ceil(len(texto) / cols)
    orden = sorted(range(cols), key=lambda k: clave[k])
    if encriptar:
        matriz = [list(texto[r*cols:(r+1)*cols]) for r in range(filas)]
        return "".join(matriz[r][c] for c in orden for r in range(filas) if c < len(matriz[r]))
    huecos = (cols * filas) - len(texto)
    matriz = [[''] * cols for _ in range(filas)]
    idx = 0
    for col in orden:
        alto = filas - 1 if col >= cols - huecos else filas
        for f in range(alto):
            if idx < len(texto):
                matriz[f][col] = texto[idx]
                idx += 1
    return "".join("".join(fila) for fila in matriz)

def bifid(texto, clave, _alfabeto_ignorado, encriptar=False):
    """Cifrado Bífido de Delastelle (rejilla 5x5 + fraccionamiento de coordenadas)."""
    alfa_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    clave_limpia = "".join(c for c in clave.replace("J", "I") if c in alfa_25)
    rejilla = []
    for c in clave_limpia + alfa_25:
        if c not in rejilla:
            rejilla.append(c)
    pos = {c: (i // 5, i % 5) for i, c in enumerate(rejilla)}
    t = "".join(c for c in texto.replace("J", "I") if c in alfa_25)
    n = len(t)
    if n == 0:
        return ""
    if encriptar:
        filas = [r for r, _ in (pos[c] for c in t)]
        cols = [col for _, col in (pos[c] for c in t)]
        comb = filas + cols
        return "".join(rejilla[comb[i] * 5 + comb[i+1]] for i in range(0, len(comb), 2))
    coords = []
    for c in t:
        r, col = pos[c]
        coords.extend([r, col])
    filas = coords[:n]
    cols = coords[n:]
    return "".join(rejilla[filas[i] * 5 + cols[i]] for i in range(n))

def porta(texto, clave, _alfabeto_ignorado, encriptar=False):
    """Cifrado recíproco de Giovanni Battista della Porta (13 alfabetos partidos)."""
    mapa = MAPA_ALFAS[ALFA_EN]
    t = [c for c in texto if c in mapa]
    k_vals = [mapa[c] // 2 for c in clave if c in mapa] or [0]
    lk = len(k_vals)
    res = []
    for i, c in enumerate(t):
        idx = mapa[c]
        k = k_vals[i % lk]
        if idx < 13:
            res.append(ALFA_EN[13 + ((idx + k) % 13)])
        else:
            res.append(ALFA_EN[(idx - 13 - k) % 13])
    return "".join(res)

def enigma(texto, clave, _alfabeto_ignorado, encriptar=False):
    """Simulador Enigma M3 (Rotores I, II, III + Reflector UKW-B, recíproco)."""
    mapa = MAPA_ALFAS[ALFA_EN]
    t = [c for c in texto if c in mapa]
    r1_w = [mapa[c] for c in "EKMFLGDQVZNTOWYHXUSPAIBRCJ"]
    r2_w = [mapa[c] for c in "AJDKSIRUXBLHWTMCQGZNPYFVOE"]
    r3_w = [mapa[c] for c in "BDFHJLCPRTXVZNYEIWGAKMUSQO"]
    refl = [mapa[c] for c in "YRUHQSLDPXNGOKMIEBFZCWVJAT"]

    def inv_w(w):
        inv = [0] * 26
        for i, v in enumerate(w):
            inv[v] = i
        return inv

    r1_inv, r2_inv, r3_inv = inv_w(r1_w), inv_w(r2_w), inv_w(r3_w)
    k_chars = [c for c in clave if c in mapa]
    while len(k_chars) < 3:
        k_chars.append("A")
    it = iter(k_chars)
    p1, p2, p3 = mapa[next(it)], mapa[next(it)], mapa[next(it)]

    res = []
    for c in t:
        p3 = (p3 + 1) % 26
        if p3 == 21:
            p2 = (p2 + 1) % 26
            if p2 == 4:
                p1 = (p1 + 1) % 26
        x = mapa[c]
        x = (r3_w[(x + p3) % 26] - p3) % 26
        x = (r2_w[(x + p2) % 26] - p2) % 26
        x = (r1_w[(x + p1) % 26] - p1) % 26
        x = refl[x]
        x = (r1_inv[(x + p1) % 26] - p1) % 26
        x = (r2_inv[(x + p2) % 26] - p2) % 26
        x = (r3_inv[(x + p3) % 26] - p3) % 26
        res.append(ALFA_EN[x])
    return "".join(res)

def playfair(texto, clave, _alfabeto_ignorado, encriptar=False):
    alfa_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    clave_limpia = "".join(c for c in clave.replace("J", "I") if c in alfa_25)
    rejilla = []
    for c in clave_limpia + alfa_25:
        if c not in rejilla:
            rejilla.append(c)
    pos = {c: (i // 5, i % 5) for i, c in enumerate(rejilla)}
    t = "".join(c for c in texto.replace("J", "I") if c in alfa_25)
    if len(t) % 2 != 0:
        t += "X"
    paso = 1 if encriptar else -1
    res = []
    for i in range(0, len(t), 2):
        r1, c1 = pos[t[i]]
        r2, c2 = pos[t[i+1]]
        if r1 == r2:
            res.append(rejilla[r1 * 5 + (c1 + paso) % 5])
            res.append(rejilla[r2 * 5 + (c2 + paso) % 5])
        elif c1 == c2:
            res.append(rejilla[((r1 + paso) % 5) * 5 + c1])
            res.append(rejilla[((r2 + paso) % 5) * 5 + c2])
        else:
            res.append(rejilla[r1 * 5 + c2])
            res.append(rejilla[r2 * 5 + c1])
    return "".join(res)

def hill(texto, clave, _alfabeto_ignorado, encriptar=False):
    mapa = MAPA_ALFAS[ALFA_EN]
    t = [c for c in texto if c in mapa]
    if len(t) % 2 != 0:
        t.append("X")
    k_chars = [c for c in clave if c in mapa]
    while len(k_chars) < 4:
        k_chars.extend(["H", "I", "L", "L"])
    it = iter(k_chars)
    a, b, c, d = mapa[next(it)], mapa[next(it)], mapa[next(it)], mapa[next(it)]
    det = (a * d - b * c) % 26
    if math.gcd(det, 26) != 1:
        return ""
    if encriptar:
        ma, mb, mc, md = a, b, c, d
    else:
        inv_det = pow(det, -1, 26)
        ma, mb, mc, md = (d * inv_det) % 26, (-b * inv_det) % 26, (-c * inv_det) % 26, (a * inv_det) % 26
    res = []
    for i in range(0, len(t), 2):
        v1, v2 = mapa[t[i]], mapa[t[i+1]]
        res.append(ALFA_EN[(ma * v1 + mb * v2) % 26])
        res.append(ALFA_EN[(mc * v1 + md * v2) % 26])
    return "".join(res)


def ejecutar_mutacion_genetica(texto, clave_base, alfabeto, herramientas, puntuar_fn, idioma):
    import itertools
    diccionario = cargar_diccionario(min_len=3, idioma=idioma)
    candidatas = set()
    # 1. Recortes y prefijos de la clave cercana (ej: ANATA -> ANA, ANAT)
    for k in range(3, len(clave_base) + 1):
        pref = clave_base[:k]
        candidatas.add(pref)
        # 2. Mutar 1 letra en cada posición del prefijo
        for pos in range(len(pref)):
            for letra in alfabeto:
                mut = pref[:pos] + letra + pref[pos+1:]
                candidatas.add(mut)
                # 3. Añadir 1 letra extra al final (ej: ANA + S -> ANAS)
                candidatas.add(mut + letra)

    print(f"[*] Refinando alrededor de '{clave_base}': evaluando {len(candidatas)} mutaciones vecinas...")
    resultados = []
    rutas_2 = list(itertools.permutations(herramientas.keys(), 2))
    for cl in candidatas:
        for r1, r2 in rutas_2:
            t1 = herramientas[r1](texto, cl, alfabeto)
            if not t1:
                continue
            t2 = herramientas[r2](t1, cl, alfabeto)
            if not t2:
                continue
            pals = detectar_palabras(t2, diccionario, min_len=3)
            if len(pals) >= 2:
                sc = round(puntuar_fn(t2, idioma) + sum(len(p) * 4 for p in pals), 2)
                resultados.append((sc, t2, f"[{cl}] {r1} -> {r2}", pals))
    return resultados


def mostrar_ayuda():
    texto_ayuda = """
===============================================================================================
  MVSLEEIG v4.5 — SUITE COMPLETA DE CRIPTOANÁLISIS Y CIFRADO MULTICAPA
===============================================================================================

USO GENERAL:
  mvsleeig <texto | k4> <metodo> [clave] [idioma: es | en] [-cantidad] [opciones]

1. CIFRADOS INDIVIDUALES (13 algoritmos disponibles):
   - vigenere      : Sustitución polialfabética clásica.
   - autokey       : Cifrado autoclave (usa el propio texto claro como clave).
   - quagmire      : Variante Quagmire III con el alfabeto de Kryptos.
   - cesar         : Desplazamiento simple del abecedario.
   - atbash        : Cifrado espejo (invierte el alfabeto).
   - transposicion : Transposición columnar por orden alfabético de clave.
   - playfair      : Sustitución por pares en cuadrícula 5x5 (I=J).
   - hill          : Álgebra lineal con matrices 2x2 módulo 26.
   - bifid         : Rejilla 5x5 + fraccionamiento de coordenadas (Delastelle).
   - porta         : 13 alfabetos partidos recíprocos (Della Porta).
   - enigma        : Simulador Enigma M3 (Rotores I, II, III + Reflector UKW-B).
   - gronsfeld     : Sustitución polialfabética numérica (Vigenère con clave de dígitos).
   - polibio       : Rejilla 5x5 con clave secreta que transforma letras en coordenadas numéricas.

2. MODOS DE ATAQUE AUTOMÁTICO Y LABORATORIOS ESPECIALES:
   - supercombo    : Prueba combinaciones encadenadas de hasta 2 capas (con --dic) o 4 capas.
   - supercombo3   : Ataque multinúcleo especializado en 3 CAPAS ENCADENADAS (ENIGMA/PORTA/BIFID/VIG/TRAN/PLAY).
   - ataque_masivo : Barre la lista de 50 claves históricas de Kryptos (/etc/mvsleeig/claves.txt).
   - k4_crib       : Laboratorio especial para K4 (ingeniería inversa con EASTNORTHEAST y BERLINCLOCK).
   - auto_k4       : Ataque híbrido automático (--dic + --mutar) sobre K4 con BIFID, PORTA, ENIGMA, QUAG, VIG y TRAN.
   - running_key   : Ataque de Clave Continua con 30 textos históricos (K0 Morse, Independencia, Constitución) + Brújula de Bronce.
   - coordenadas   : Cifrado Gronsfeld y saltos mod 97 usando las coordenadas del objeto enterrado en K2 (38°57'6.5"N 77°08'44"W).
   - cicada29      : Laboratorio Gematria Primus (29 runas Futhark, números primos y totiente de Euler).
   - moderno       : Pelador de Base64/Hex/Binario + Fuerza bruta XOR (256 bytes y Cicada Mod 29).

3. OPCIONES ESPECIALES (FLAGS):
   - --dic         : Fuerza bruta multinúcleo usando el diccionario completo del idioma (es/en).
   - --mutar       : Refinador genético (muta letras vecinas de un "casi acierto" hasta dar con la clave).
   - --encriptar   : Cifra un mensaje en 1 o varias capas separadas por comas (ej. bifid,porta,enigma).
   - --moderno     : Activa el modo de decodificación moderna y ataque XOR.
   - --backup      : Regenera el PDF completo y el paquete ZIP en ~/mvsleeig_backup/.
   - --help / -h   : Muestra este manual completo.

4. EJEMPLOS RÁPIDOS DE USO:
   - Descifrar con clave conocida:
     mvsleeig MVSLEEIG vigenere ANAS en -5

   - Atacar un cifrado de 2 capas a ciegas en español:
     mvsleeig XLUMIYJTIZWYHCOLQNGYLEWQ supercombo --dic es -5

   - Atacar un cifrado militar de 3 CAPAS a ciegas en español:
     mvsleeig IBXHPKNBYURGRCKYVOZMLFYEUHIYAO supercombo3 --dic es -5

   - Refinar un "casi acierto" (mutación genética):
     mvsleeig XLUMIYJTIZWYHCOLQNGYLEWQ supercombo ANATA es --mutar -5

   - Encriptar un mensaje con triple capa (Bifid -> Porta -> Enigma):
     mvsleeig ELTESOROESTAOCULTOBAJOLATIERRA bifid,porta,enigma SOMBRA es --encriptar

   - Atacar Kryptos K4 (híbrido automático):
     mvsleeig k4 auto_k4 en -10

   - Atacar runas de Cicada 3301 (Gematria Primus 29):
     mvsleeig "ᚢᛠᛝᛋᛇᚠᚳᚱᛇᚢᚷᛈᛠᛠᚠᚹᛉᛏᚳᛚᛠᚣᛗᛠᛇᛏᚳᚾᚫᛝᛗᛡᛡᛗᛗᚹ" cicada29 -5
===============================================================================================
"""
    print(texto_ayuda)

def ejecutar_auto_k4(texto, alfabeto, herramientas, puntuar_fn, idioma, part_spec=None):
    import time
    import multiprocessing as mp
    from combinador import particionar_lista, cargar_diccionario, detectar_palabras, mostrar_barra, _init_worker, _procesar_lote_claves

    herr_k4 = {k: herramientas[k] for k in ["BIFID", "PORTA", "ENIGMA", "QUAG", "VIG", "TRAN"] if k in herramientas}
    dicc_completo = cargar_diccionario(min_len=3, idioma=idioma)
    claves_candidatas = particionar_lista([p for p in dicc_completo if 4 <= len(p) <= 9 and all(c in alfabeto for c in p)], part_spec)
    dicc_deteccion = cargar_diccionario(min_len=4, idioma=idioma)
    
    nucleos = mp.cpu_count()
    total = len(claves_candidatas)
    print(f"[*] FASE 1 (--dic K4): Barrido paralelo en {nucleos} núcleos ({total} palabras x 36 rutas con BIFID/PORTA/ENIGMA)...")
    
    tam_bloque = 500
    bloques = [claves_candidatas[i:i+tam_bloque] for i in range(0, total, tam_bloque)]
    mejores_fase1 = []
    procesadas = 0
    t0 = time.time()

    with mp.Pool(processes=nucleos, initializer=_init_worker, initargs=(texto, alfabeto, herr_k4, puntuar_fn, idioma, dicc_deteccion, "supercombo")) as pool:
        for res_bloque in pool.imap_unordered(_procesar_lote_claves, bloques):
            for item in res_bloque:
                sc, txt_res, etiq, pals = item
                for pista in ["EAST", "NORTHEAST", "BERLIN", "CLOCK"]:
                    if pista in txt_res:
                        sc += 100.0
                mejores_fase1.append((sc, txt_res, etiq, pals))
            procesadas = min(procesadas + tam_bloque, total)
            mostrar_barra(procesadas, total, t0)
    print("\n")

    mejores_fase1.sort(reverse=True, key=lambda x: next(iter(x)))
    top_claves = []
    for _, _, etiq, _ in mejores_fase1:
        cl = etiq.split("]")[0].replace("[", "").strip()
        if cl not in top_claves:
            top_claves.append(cl)
        if len(top_claves) == (1 if part_spec else 3):
            break

    print(f"[*] FASE 2 (--mutar K4): Refinando genéticamente las 3 claves ganadoras -> {top_claves}...")
    resultados_finales = list(mejores_fase1[:15])
    for cl_ganadora in top_claves:
        mutados = ejecutar_mutacion_genetica(texto, cl_ganadora, alfabeto, herr_k4, puntuar_fn, idioma)
        for sc, txt_res, etiq, pals in mutados:
            for pista in ["EAST", "NORTHEAST", "BERLIN", "CLOCK"]:
                if pista in txt_res:
                    sc += 100.0
            resultados_finales.append((sc, txt_res, f"[MUTADA] {etiq}", pals))

    return resultados_finales

def main():
    if '--backup' in sys.argv:
        generar_respaldo_completo()
        return
    if '--help' in sys.argv or '-h' in sys.argv:
        mostrar_ayuda()
        return
    usar_dic = "--dic" in sys.argv
    usar_mutar = "--mutar" in sys.argv
    usar_moderno = "--moderno" in sys.argv
    modo_enc = "--encriptar" in sys.argv
    args = [a for a in sys.argv if a not in ("--dic", "--encriptar", "--mutar", "--moderno")]

    if len(args) < 3:
        print("Uso: mvsleeig <texto|k4> <metodo|ruta> [clave|--dic] [es|en] [-cantidad] [--encriptar]")
        print("Error de sintaxis. Escribe: mvsleeig --help para ver todos los comandos y modos.")
        return

    args.pop(0)
    objetivo_nombre = args.pop(0)
    texto_crudo = cargar_texto(objetivo_nombre)
    metodo = args.pop(0).lower().replace("è", "e").replace("é", "e")

    clave_raw = "KRYPTOS"
    idioma = "en"
    cantidad = 15

    for token in args:
        if token.lower() in ["es", "en"]:
            idioma = token.lower()
        elif token.startswith("-") and token[1:].isdigit():
            cantidad = abs(int(token[1:]))
        elif token.isdigit() and ("grons" in metodo):
            clave_raw = token
        elif token.isdigit():
            cantidad = abs(int(token))
        else:
            clave_raw = token.upper()

    alfabeto = ALFA_ES if idioma == "es" else ALFA_EN
    texto = limpiar(texto_crudo, alfabeto)
    clave = clave_raw if (metodo == "gronsfeld" or "gronsfeld" in metodo) else (limpiar(clave_raw, alfabeto) or "K")

    herramientas = {
        "VIG": vigenere,
        "AUTO": autokey,
        "QUAG": quagmire,
        "CES": cesar,
        "ATB": atbash,
        "TRAN": transposicion_columnar,
        "PLAY": playfair,
        "HILL": hill,
        "BIFID": bifid,
        "PORTA": porta,
        "ENIGMA": enigma,
        "GRONS": gronsfeld,
        "POLIBIO": polibio
    }
    mapa_alias = {
        "vigenere": "VIG", "autokey": "AUTO", "quagmire": "QUAG", "cesar": "CES",
        "atbash": "ATB", "transposicion": "TRAN", "playfair": "PLAY", "hill": "HILL",
        "bifid": "BIFID", "porta": "PORTA", "enigma": "ENIGMA",
        "gronsfeld": "GRONS",
        "polibio": "POLIBIO"
    }

    if modo_enc:
        pasos = [p.strip().upper() for p in metodo.split(",")]
        actual = texto
        aplicados = []
        for p in pasos:
            cod = mapa_alias.get(p.lower(), p)
            if cod in herramientas:
                actual = herramientas[cod](actual, clave, alfabeto, encriptar=True)
                aplicados.append(cod)
        print(f"\n[*] MODO ENCRIPTACIÓN | Clave: {clave} | Capas: {' -> '.join(aplicados)}")
        print(f"[*] Original:   {texto}")
        print(f"[*] Encriptado: {actual}\n")
        return

    resultados = []
    if usar_moderno or metodo == 'moderno':
        resultados = ejecutar_ataque_moderno(objetivo_nombre, clave_raw, puntuar_logica, idioma)
    elif metodo == 'cicada29' and usar_dic:
        resultados = ejecutar_cicada29_dic(texto_crudo, puntuar_logica, part_spec=dic_part)
    elif metodo == 'cicada29':
        resultados = ejecutar_cicada29(texto_crudo, puntuar_logica)
    elif metodo.startswith('auto_k4'):
        resultados = ejecutar_auto_k4(texto, alfabeto, herramientas, puntuar_logica, idioma, part_spec=(metodo.split('/', 1)[1] if '/' in metodo else None))
    elif usar_mutar:
        resultados = ejecutar_mutacion_genetica(texto, clave, alfabeto, herramientas, puntuar_logica, idioma, part_spec=mutar_part)
    elif usar_dic:
        if metodo in ("gronsfeld", "grons"):
            import time
            dicc = cargar_diccionario(min_len=3, idioma=idioma)
            claves_num = list(dict.fromkeys([str(i) for i in range(10000)] + [f"{i:04d}" for i in range(10000)] + [f"{i:05d}" for i in range(10000, 100000)]))
            total = len(claves_num)
            print(f"[*] Modo Gronsfeld --dic ({idioma.upper()}): Barriendo {total} claves numericas (0 - 99999)...")
            t0 = time.time()
            resultados = []
            for idx, cl_n in enumerate(claves_num, 1):
                res = gronsfeld(texto, cl_n, alfabeto)
                pals = detectar_palabras(res, dicc, min_len=3)
                if len(pals) >= 2:
                    sc = round(puntuar_logica(res, idioma) + sum(len(p) * 4 for p in pals), 2)
                    resultados.append((sc, res, f"Gronsfeld [{cl_n}]", pals))
            print(f"[*] Barrido completado en {round(time.time() - t0, 2)}s.\n")
        else:
            metodo_dic = mapa_alias.get(metodo, metodo)
            resultados = ejecutar_ataque_diccionario(texto, metodo_dic, alfabeto, herramientas, puntuar_logica, idioma, part_spec=dic_part)
    elif metodo == "coordenadas":
        resultados = ejecutar_coordenadas_k2(texto, puntuar_logica)
    elif metodo == "running_key":
        resultados = ejecutar_running_key(texto, puntuar_logica)
    elif metodo == "k4_crib":
        resultados = ejecutar_k4_crib(texto, puntuar_logica, hill, playfair)
    elif metodo.startswith("ataque_masivo"):
        resultados = ejecutar_ataque_masivo(texto, alfabeto, herramientas, puntuar_logica, idioma, part_spec=(metodo.split("/", 1)[1] if "/" in metodo else None))
    elif metodo.startswith("supercombo"):
        resultados = ejecutar_325_rutas(texto, clave, alfabeto, herramientas, puntuar_logica, idioma)
    else:
        diccionario = cargar_diccionario(idioma=idioma)
        cod = mapa_alias.get(metodo)
        if not cod:
            print(f"Método '{metodo}' no reconocido. Escribe: mvsleeig --help para ver la guía completa.")
            return
        for i in range(cantidad):
            if cod in ["VIG", "AUTO"]:
                clave_iter = "".join(alfabeto[(alfabeto.index(c) + i) % len(alfabeto)] for c in clave)
                res = herramientas[cod](texto, clave_iter, alfabeto)
                detalle = f"Clave: {clave_iter}"
            elif cod == "QUAG":
                clave_iter = "".join(ALFA_KRYPTOS[(ALFA_KRYPTOS.index(c) + i) % 26] for c in limpiar(clave_raw, ALFA_KRYPTOS) or "K")
                res = quagmire(texto, clave_iter, ALFA_KRYPTOS)
                detalle = f"Clave: {clave_iter}"
            elif cod == "CES":
                res = cesar(texto, alfabeto[i % len(alfabeto)], alfabeto)
                detalle = f"Salto: -{i}"
            else:
                res = herramientas[cod](texto, clave, alfabeto)
                detalle = f"{cod} ({clave})"

            palabras = detectar_palabras(res, diccionario)
            score = round(puntuar_logica(res, idioma) + sum(len(p) * 4 for p in palabras), 2)
            resultados.append((score, res, detalle, palabras))
            if cod not in ["VIG", "AUTO", "QUAG", "CES"]:
                break

    resultados.sort(reverse=True, key=lambda x: next(iter(x)))

    print(f"\n[*] Objetivo: {objetivo_nombre.upper()} ({len(texto)} letras) | Hallazgos evaluados: {len(resultados)} | Top {min(cantidad, len(resultados))}\n")
    print("=" * 95)
    for idx, (score, res, det, palabras) in enumerate(resultados[:cantidad], 1):
        hallazgos = ", ".join(palabras) if palabras else "Ninguna palabra del diccionario"
        print(f"#{idx:<2} | {score:>6.2f} pt | Ruta: {det}")
        print(f"    Texto:    {res}")
        print(f"    Palabras: [{hallazgos}]")
        print("-" * 95)

if __name__ == "__main__":
    main()
