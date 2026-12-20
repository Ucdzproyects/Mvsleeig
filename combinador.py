import sys

def particionar_lista(items, part_spec):
    if not part_spec:
        return items
    n = len(items)
    if part_spec in ("2", "2.1"): return items[:n//2]
    if part_spec == "2.2": return items[n//2:]
    if part_spec in ("4", "4.1"): return items[:n//4]
    if part_spec == "4.2": return items[n//4:n//2]
    if part_spec == "4.3": return items[n//2:(3*n)//4]
    if part_spec == "4.4": return items[(3*n)//4:]
    return items

import itertools
import os
import sys
import math
import multiprocessing as mp

RUTA_DICC = "/etc/mvsleeig/diccionario.txt"
RUTA_CLAVES = "/etc/mvsleeig/claves.txt"

def cargar_diccionario(min_len=3, idioma="en"):
    palabras = {"THE", "AND", "FOR", "ARE", "BUT", "NOT", "YOU", "ALL", "CAN", "HER", "WAS", "ONE", "OUR", "OUT"} if (min_len <= 3 and idioma == "en") else set()
    ruta_sistema = "/usr/share/dict/spanish" if idioma == "es" else "/usr/share/dict/american-english-huge"
    if os.path.exists(ruta_sistema):
        with open(ruta_sistema, "r", encoding="utf-8", errors="ignore") as f:
            for linea in f:
                p = linea.strip().upper()
                if p.isalpha() and len(p) >= min_len:
                    palabras.add(p)
    return palabras

def cargar_claves():
    if os.path.exists(RUTA_CLAVES):
        with open(RUTA_CLAVES, "r") as f:
            return [linea.strip().upper() for linea in f if linea.strip()]
    return ["KRYPTOS", "EASTNORTHEAST", "BERLINCLOCK"]

def detectar_palabras(texto, diccionario, min_len=3):
    if not texto or len(set(texto)) < 6 or max(texto.count(ch) for ch in set(texto)) > len(texto) * 0.28:
        return []
    encontradas = []
    n = len(texto)
    max_w = min(12, n)
    i = 0
    while i <= n - min_len:
        hallada = None
        for largo in range(max_w, min_len - 1, -1):
            if i + largo <= n:
                trozo = texto[i:i+largo]
                if trozo in diccionario:
                    hallada = trozo
                    break
        if hallada:
            encontradas.append(hallada)
            i += len(hallada)
        else:
            i += 1
    return encontradas

def mostrar_barra(actual, total, inicio_t):
    import time
    porcentaje = int((actual / total) * 100)
    bloques = int(porcentaje / 5)
    barra = "█" * bloques + "░" * (20 - bloques)
    transcurrido = max(time.time() - inicio_t, 0.1)
    velocidad = int(actual / transcurrido)
    sys.stdout.write(f"\r[*] Progreso: [{barra}] {porcentaje:>3}% ({actual}/{total} claves | {velocidad} claves/s)")
    sys.stdout.flush()

_G_TEXTO, _G_ALFA, _G_HERR, _G_PUNT, _G_IDIOMA, _G_DICC, _G_METODO = "", "", {}, None, "en", set(), ""

def _init_worker(texto, alfa, herr, punt, idioma, dicc, metodo):
    global _G_TEXTO, _G_ALFA, _G_HERR, _G_PUNT, _G_IDIOMA, _G_DICC, _G_METODO
    _G_TEXTO, _G_ALFA, _G_HERR, _G_PUNT, _G_IDIOMA, _G_DICC, _G_METODO = texto, alfa, herr, punt, idioma, dicc, metodo

def _procesar_lote_claves(lote_claves):
    hallazgos = []
    nombres = list(_G_HERR.keys())
    rutas_2 = []
    if _G_METODO.startswith("supercombo") and not _G_METODO.startswith("supercombo3"):
        for largo in (1, 2):
            rutas_2.extend(itertools.permutations(nombres, largo))
        if "/" in _G_METODO:
            rutas_2 = particionar_lista(rutas_2, _G_METODO.split("/", 1)[1])
    elif _G_METODO.startswith("supercombo3"):
        sub = [k for k in ["ENIGMA", "PORTA", "BIFID", "VIG", "TRAN", "PLAY"] if k in nombres]
        rutas_2.extend(itertools.permutations(sub, 3))
        if "/" in _G_METODO:
            rutas_2 = particionar_lista(rutas_2, _G_METODO.split("/", 1)[1])

    for clave in lote_claves:
        if _G_METODO.startswith("supercombo"):
            for ruta in rutas_2:
                txt = _G_TEXTO
                for paso in ruta:
                    txt = _G_HERR[paso](txt, clave, _G_ALFA)
                pals = detectar_palabras(txt, _G_DICC, 4)
                if len(pals) >= 2:
                    sc = round(_G_PUNT(txt, _G_IDIOMA) + sum(len(p) ** 2 for p in pals), 2)
                    hallazgos.append((sc, txt, f"[{clave}] " + " -> ".join(ruta), pals))
        elif _G_METODO in _G_HERR:
            txt = _G_HERR[_G_METODO](_G_TEXTO, clave, _G_ALFA)
            pals = detectar_palabras(txt, _G_DICC, 4)
            if len(pals) >= 2:
                sc = round(_G_PUNT(txt, _G_IDIOMA) + sum(len(p) ** 2 for p in pals), 2)
                hallazgos.append((sc, txt, f"[{clave}] {_G_METODO}", pals))
    return hallazgos

def ejecutar_ataque_diccionario(texto, metodo, alfabeto, herramientas, puntuar_fn, idioma):
    import time
    dicc_completo = cargar_diccionario(min_len=3, idioma=idioma)
    claves_candidatas = particionar_lista([p for p in dicc_completo if 4 <= len(p) <= 10 and all(c in alfabeto for c in p)], part_spec)
    dicc_deteccion = cargar_diccionario(min_len=4, idioma=idioma)
    
    nucleos = mp.cpu_count()
    total = len(claves_candidatas)
    print(f"[*] Modo --dic ({idioma.upper()}): Usando {nucleos} núcleos de CPU para {total} palabras...")
    
    tam_bloque = 500
    bloques = [claves_candidatas[i:i+tam_bloque] for i in range(0, total, tam_bloque)]
    mejores = []
    procesadas = 0
    t0 = time.time()

    with mp.Pool(processes=nucleos, initializer=_init_worker, initargs=(texto, alfabeto, herramientas, puntuar_fn, idioma, dicc_deteccion, metodo)) as pool:
        for res_bloque in pool.imap_unordered(_procesar_lote_claves, bloques):
            mejores.extend(res_bloque)
            procesadas = min(procesadas + tam_bloque, total)
            mostrar_barra(procesadas, total, t0)
    print("\n")
    return mejores

def ejecutar_325_rutas(texto, clave, alfabeto, herramientas, puntuar_fn, idioma, diccionario=None, min_len=3):
    resultados = []
    nombres = list(herramientas.keys())
    if diccionario is None:
        diccionario = cargar_diccionario(min_len, idioma)
    for largo in range(1, min(len(nombres) + 1, 5)):
        for ruta in itertools.permutations(nombres, largo):
            texto_actual = texto
            for paso in ruta:
                texto_actual = herramientas[paso](texto_actual, clave, alfabeto)
            palabras_reales = detectar_palabras(texto_actual, diccionario, min_len)
            bonus_dicc = sum(len(p) ** 2 for p in palabras_reales)
            score = round(puntuar_fn(texto_actual, idioma) + bonus_dicc, 2)
            etiqueta = f"[{clave}] " + " -> ".join(ruta)
            resultados.append((score, texto_actual, etiqueta, palabras_reales))
    return resultados

def ejecutar_ataque_masivo(texto, alfabeto, herramientas, puntuar_fn, idioma):
    import time
    claves = particionar_lista(cargar_claves(), part_spec)
    diccionario = cargar_diccionario(min_len=4, idioma=idioma)
    todos_resultados = []
    t0 = time.time()
    print(f"[*] Iniciando barrido masivo: {len(claves)} claves x rutas combinadas...")
    for idx, clave_raw in enumerate(claves, 1):
        clave = "".join(c for c in clave_raw if c in alfabeto)
        if not clave:
            continue
        lote = ejecutar_325_rutas(texto, clave, alfabeto, herramientas, puntuar_fn, idioma, diccionario, min_len=4)
        for score, txt, etiq, pals in lote:
            if score > 15.0:
                todos_resultados.append((score, txt, etiq, pals))
        mostrar_barra(idx, len(claves), t0)
    print("\n")
    return todos_resultados

def _autokey_propagar(cifrado, semilla, alfabeto):
    n = len(alfabeto)
    clave_dinamica = list(semilla)
    res = []
    for i, c in enumerate(cifrado):
        k = clave_dinamica[i]
        letra_clara = alfabeto[(alfabeto.index(c) - alfabeto.index(k)) % n]
        res.append(letra_clara)
        clave_dinamica.append(letra_clara)
    return "".join(res)

def _inv26(a, b, c, d):
    det = (a * d - b * c) % 26
    if math.gcd(det, 26) != 1:
        return None
    inv = pow(det, -1, 26)
    return ((d * inv) % 26, (-b * inv) % 26, (-c * inv) % 26, (a * inv) % 26)

def _resolver_hill_algebraico(texto, puntuar_fn, dicc):
    alfa = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    mapa = {ch: idx for idx, ch in enumerate(alfa)}
    pistas = [(texto[21:34], "EASTNORTHEAST"), (texto[63:74], "BERLINCLOCK")]
    extra = []
    for cif, cla in pistas:
        for i in range(0, len(cla) - 3):
            p_inv = _inv26(mapa[cla[i]], mapa[cla[i+2]], mapa[cla[i+1]], mapa[cla[i+3]])
            if not p_inv:
                continue
            pa, pb, pc, pd = p_inv
            ca, cb, cc, cd = mapa[cif[i]], mapa[cif[i+2]], mapa[cif[i+1]], mapa[cif[i+3]]
            ka = (ca * pa + cb * pc) % 26
            kb = (ca * pb + cb * pd) % 26
            kc = (cc * pa + cd * pc) % 26
            kd = (cc * pb + cd * pd) % 26
            k_inv = _inv26(ka, kb, kc, kd)
            if not k_inv:
                continue
            ia, ib, ic, id_v = k_inv
            letras = [ch for ch in texto if ch in mapa]
            if len(letras) % 2 != 0:
                letras.append("X")
            salida = []
            for j in range(0, len(letras), 2):
                v1, v2 = mapa[letras[j]], mapa[letras[j+1]]
                salida.append(alfa[(ia * v1 + ib * v2) % 26])
                salida.append(alfa[(ic * v1 + id_v * v2) % 26])
            desc = "".join(salida)
            pals = detectar_palabras(desc, dicc, min_len=4)
            sc = round(puntuar_fn(desc, "en") + sum(len(p) ** 2 for p in pals), 2)
            extra.append((sc, desc, f"Hill Algebraico [{cla[i:i+4]}->{cif[i:i+4]}]", pals))
    return extra

def ejecutar_k4_crib(texto, puntuar_fn, hill_fn=None, playfair_fn=None):
    diccionario = cargar_diccionario(min_len=4, idioma="en")
    resultados = []
    alfa_en = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    alfa_kr = "KRYPTOSABCDEFGHIJLMNQUVWXZ"

    claves_k4 = ["KRYPTOS", "EASTNORTHEAST", "BERLINCLOCK", "WELTZEITUHR", "COMPASS", "SHADOW", "SANBORN", "SCHEIDT"]
    for ck in claves_k4:
        if playfair_fn:
            res_pf = playfair_fn(texto, ck, alfa_en)
            pals_pf = detectar_palabras(res_pf, diccionario, min_len=4)
            sc_pf = round(puntuar_fn(res_pf, "en") + sum(len(p) ** 2 for p in pals_pf), 2)
            resultados.append((sc_pf, res_pf, f"Playfair K4 [{ck}]", pals_pf))
        if hill_fn:
            res_hl = hill_fn(texto, ck, alfa_en)
            pals_hl = detectar_palabras(res_hl, diccionario, min_len=4)
            sc_hl = round(puntuar_fn(res_hl, "en") + sum(len(p) ** 2 for p in pals_hl), 2)
            resultados.append((sc_hl, res_hl, f"Hill 2x2 K4 [{ck}]", pals_hl))

    cola_pista1 = texto[34:]
    cola_pista2 = texto[74:]
    for nombre_alfa, alfa in [("EN", alfa_en), ("KRYPTOS", alfa_kr)]:
        prop1 = _autokey_propagar(cola_pista1, "EASTNORTHEAST", alfa)
        pals1 = detectar_palabras(prop1, diccionario, min_len=4)
        sc1 = round(puntuar_fn(prop1, "en") + sum(len(p) ** 2 for p in pals1), 2)
        resultados.append((sc1, f"[EASTNORTHEAST]->{prop1}", f"Autokey Semilla EASTNORTHEAST ({nombre_alfa})", pals1))

        prop2 = _autokey_propagar(cola_pista2, "BERLINCLOCK", alfa)
        pals2 = detectar_palabras(prop2, diccionario, min_len=4)
        sc2 = round(puntuar_fn(prop2, "en") + sum(len(p) ** 2 for p in pals2), 2)
        resultados.append((sc2, f"[BERLINCLOCK]->{prop2}", f"Autokey Semilla BERLINCLOCK ({nombre_alfa})", pals2))

    resultados.extend(_resolver_hill_algebraico(texto, puntuar_fn, diccionario))
    return resultados

GEMATRIA_RUNAS = [
    "F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P",
    "X", "S", "T", "B", "E", "M", "L", "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"
]
PRIMOS_29 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109]
MAPA_GEMATRIA = {r: i for i, r in enumerate(GEMATRIA_RUNAS)}


RUNAS_UNICODE = {
    "ᚠ": "F", "ᚢ": "U", "ᚦ": "TH", "ᚩ": "O", "ᚱ": "R", "ᚳ": "C", "ᚷ": "G",
    "ᚹ": "W", "ᚻ": "H", "ᚾ": "N", "ᛁ": "I", "ᛄ": "J", "ᛇ": "EO", "ᛈ": "P",
    "ᛉ": "X", "ᛋ": "S", "ᛏ": "T", "ᛒ": "B", "ᛖ": "E", "ᛗ": "M", "ᛚ": "L",
    "ᛝ": "NG", "ᛟ": "OE", "ᛞ": "D", "ᚪ": "A", "ᚫ": "AE", "ᚣ": "Y", "ᛡ": "IA", "ᛠ": "EA"
}

def normalizar_runas(texto):
    salida = []
    for ch in texto:
        if ch in RUNAS_UNICODE:
            salida.append(RUNAS_UNICODE[ch])
        else:
            salida.append(ch)
    return "".join(salida)

def tokenizar_gematria(texto):
    """Convierte letras latinas en índices de 0 a 28 respetando dígrafos rúnicos (TH, NG, EO, etc.)."""
    t = normalizar_runas(texto).upper().replace("K", "C").replace("Q", "C").replace("V", "U").replace("Z", "S").replace("IO", "IA")
    tokens = []
    i = 0
    while i < len(t):
        if i + 1 < len(t) and t[i:i+2] in MAPA_GEMATRIA:
            tokens.append(MAPA_GEMATRIA[t[i:i+2]])
            i += 2
        elif t[i] in MAPA_GEMATRIA:
            tokens.append(MAPA_GEMATRIA[t[i]])
            i += 1
        else:
            i += 1
    return tokens

def _vig_mod29(tokens_c, tokens_k, autokey=False, f_skip=False):
    res = []
    clave_din = list(tokens_k)
    idx_k = 0
    for c in tokens_c:
        if f_skip and c == 0:
            res.append(GEMATRIA_RUNAS[0])
            continue
        k = clave_din[idx_k] if autokey else clave_din[idx_k % len(clave_din)]
        claro_idx = (c - k) % 29
        res.append(GEMATRIA_RUNAS[claro_idx])
        if autokey:
            clave_din.append(claro_idx)
        idx_k += 1
    return "".join(res)

def ejecutar_cicada29(texto, puntuar_fn):
    """Ataca textos del Liber Primus usando la tabla de 29 runas (Gematria Primus) y números primos."""
    dicc = cargar_diccionario(min_len=4, idioma="en")
    tokens_c = tokenizar_gematria(texto)
    resultados = []

    # 1. Barrido con palabras clave famosas del universo Cicada 3301 (Vigenere y Autokey mod 29)
    claves_cicada = [
        "DIVINITY", "PRIMES", "TOTIENT", "FIRFUMFERENFE", "INSTAR", "EMERGENCE",
        "CIRCUMFERENCE", "PILGRIM", "WISDOM", "TRUTH", "PARABLE", "LIBERPRIMUS",
        "KOAN", "MASTER", "CONSUMPTION", "PRESERVATION", "ENLIGHTENMENT", "SELF"
    ]
    for cl in claves_cicada:
        tk = tokenizar_gematria(cl)
        if not tk:
            continue
        modos = [
            (False, False, "Vigenere Mod29"),
            (False, True,  "Vigenere Mod29 + F-Skip"),
            (True,  False, "Autokey Mod29"),
            (True,  True,  "Autokey Mod29 + F-Skip")
        ]
        for modo_ak, usar_fskip, nombre_m in modos:
            desc = _vig_mod29(tokens_c, tk, autokey=modo_ak, f_skip=usar_fskip)
            pals = detectar_palabras(desc, dicc, min_len=4)
            sc = round(puntuar_fn(desc, "en") + sum(len(p) ** 2 for p in pals), 2)
            resultados.append((sc, desc, f"Cicada29 [{cl}] ({nombre_m})", pals))

    # 2. Ataques con secuencias de números primos (desplazamiento primo directo y primo - 1)
    for offset_primo in [0, -1, 1]:
        desc_p = []
        for i, c in enumerate(tokens_c):
            p_val = PRIMOS_29[i % len(PRIMOS_29)] + offset_primo
            desc_p.append(GEMATRIA_RUNAS[(c - p_val) % 29])
        txt_p = "".join(desc_p)
        pals_p = detectar_palabras(txt_p, dicc, min_len=4)
        sc_p = round(puntuar_fn(txt_p, "en") + sum(len(p) * 4 for p in pals_p), 2)
        resultados.append((sc_p, txt_p, f"Cicada29 Secuencia Primos (ajuste {offset_primo})", pals_p))

    # 3. Cifrado espejo (Atbash Mod 29: invertir las 29 runas)
    txt_atb29 = "".join(GEMATRIA_RUNAS[28 - c] for c in tokens_c)
    pals_atb = detectar_palabras(txt_atb29, dicc, min_len=4)
    sc_atb = round(puntuar_fn(txt_atb29, "en") + sum(len(p) * 4 for p in pals_atb), 2)
    resultados.append((sc_atb, txt_atb29, "Cicada29 Atbash Rúnico (Mod 29)", pals_atb))


    # 4. Desplazamiento por Totiente de Euler phi(p) = p - 1 (usado en Liber Primus)
    desc_tot = []
    for i, c in enumerate(tokens_c):
        phi = PRIMOS_29[i % len(PRIMOS_29)] - 1
        desc_tot.append(GEMATRIA_RUNAS[(c - phi) % 29])
    txt_tot = "".join(desc_tot)
    pals_tot = detectar_palabras(txt_tot, dicc, min_len=4)
    sc_tot = round(puntuar_fn(txt_tot, "en") + sum(len(p) * 4 for p in pals_tot), 2)
    resultados.append((sc_tot, txt_tot, "Cicada29 Totiente Euler phi(p) = p - 1", pals_tot))

    return resultados

_G_TOKENS_C = []

def _init_cicada29(tokens_c, punt, dicc):
    global _G_TOKENS_C, _G_PUNT, _G_DICC
    _G_TOKENS_C, _G_PUNT, _G_DICC = tokens_c, punt, dicc

def _procesar_lote_cicada29(lote_claves):
    hallazgos = []
    for cl in lote_claves:
        tk = tokenizar_gematria(cl)
        if not tk:
            continue
        # Probamos Vigenere Mod29 y Autokey Mod29 por cada palabra del diccionario
        for modo_ak, etiqueta_m in [(False, "Vig29"), (True, "Auto29")]:
            desc = _vig_mod29(_G_TOKENS_C, tk, autokey=modo_ak)
            pals = detectar_palabras(desc, _G_DICC, 4)
            if len(pals) >= 2:
                sc = round(_G_PUNT(desc, "en") + sum(len(p) ** 2 for p in pals), 2)
                hallazgos.append((sc, desc, f"Cicada29 [{cl}] ({etiqueta_m})", pals))
    return hallazgos

def ejecutar_cicada29_dic(texto, puntuar_fn, part_spec=None):
    import time
    dicc_completo = cargar_diccionario(min_len=3, idioma="en")
    claves_candidatas = particionar_lista([p for p in dicc_completo if 4 <= len(p) <= 10 and p.isalpha()], part_spec)
    dicc_deteccion = cargar_diccionario(min_len=4, idioma="en")
    tokens_c = tokenizar_gematria(texto)

    nucleos = mp.cpu_count()
    total = len(claves_candidatas)
    print(f"[*] Modo cicada29 --dic: Usando {nucleos} núcleos en Módulo 29 para {total} palabras...")

    tam_bloque = 500
    bloques = [claves_candidatas[i:i+tam_bloque] for i in range(0, total, tam_bloque)]
    mejores = []
    procesadas = 0
    t0 = time.time()

    with mp.Pool(processes=nucleos, initializer=_init_cicada29, initargs=(tokens_c, puntuar_fn, dicc_deteccion)) as pool:
        for res_bloque in pool.imap_unordered(_procesar_lote_cicada29, bloques):
            mejores.extend(res_bloque)
            procesadas = min(procesadas + tam_bloque, total)
            mostrar_barra(procesadas, total, t0)
    print("\n")
    return mejores


def ejecutar_running_key(texto, puntuar_fn):
    """Ataque de Clave Continua con 30 textos historicos + Brujula de Bronce (directo, inverso 180 y salto ENE)."""
    from libros_rk import LIBROS_RUNNING_KEY
    dicc = cargar_diccionario(min_len=4, idioma="en")
    alfas = [("EN", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), ("KRYPTOS", "KRYPTOSABCDEFGHIJLMNQUVWXZ")]
    resultados = []
    n = len(texto)

    print(f"[*] Analizando {len(LIBROS_RUNNING_KEY)} textos historicos + Brujula de Bronce (Directo, Sur 180, Salto ENE=6/16)...")
    for nombre_libro, libro in LIBROS_RUNNING_KEY.items():
        base = "".join(ch for ch in libro.upper() if ch.isalpha())
        if len(base) < n:
            base = base * 3
        variantes_brujula = [
            ("Directo", base),
            ("Brujula_Sur_180", base[::-1]),
            ("Brujula_ENE_Salto6", "".join(base[i::6] for i in range(6))),
            ("Brujula_Rosa16", "".join(base[i::16] for i in range(16)))
        ]
        for modo_b, seq in variantes_brujula:
            max_offset = len(seq) - n + 1
            for nombre_a, alfa in alfas:
                mapa = {ch: idx for idx, ch in enumerate(alfa)}
                for offset in range(max_offset):
                    ventana = seq[offset:offset+n]
                    desc = "".join(alfa[(mapa[texto[i]] - mapa[ventana[i]]) % 26] for i in range(n))
                    pals = detectar_palabras(desc, dicc, min_len=4)
                    bonus = sum(100.0 for p in ["EAST", "NORTHEAST", "BERLIN", "CLOCK"] if p in desc)
                    if len(pals) >= 2 or bonus > 0:
                        sc = round(puntuar_fn(desc, "en") + sum(len(p) ** 2 for p in pals) + bonus, 2)
                        resultados.append((sc, desc, f"RK [{nombre_libro} | {modo_b} +{offset}] ({nombre_a})", pals))
    return resultados


def ejecutar_coordenadas_k2(texto, puntuar_fn):
    """Aplica las coordenadas exactas del objeto enterrado en K2 (38 57 6.5 N, 77 08 44 W) como clave numerica (Gronsfeld) y saltos."""
    dicc = cargar_diccionario(min_len=4, idioma="en")
    alfas = [("EN", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), ("KRYPTOS", "KRYPTOSABCDEFGHIJLMNQUVWXZ")]
    secuencias = [
        ("Coord_Completa_38576577844", [3, 8, 5, 7, 6, 5, 7, 7, 8, 4, 4]),
        ("Coord_Sin_Decimal_38576770844", [3, 8, 5, 7, 6, 7, 7, 0, 8, 4, 4]),
        ("Coord_Invertida_44877567583", [4, 4, 8, 7, 7, 5, 6, 7, 5, 8, 3]),
        ("Grados_Min_Seg_38_57_65_77_8_44", [38, 57, 65, 77, 8, 44])
    ]
    resultados = []
    n = len(texto)

    for nombre_seq, nums in secuencias:
        for nombre_a, alfa in alfas:
            mapa = {ch: idx for idx, ch in enumerate(alfa)}
            # Resta y suma modular (Gronsfeld)
            for signo, etiq_s in [(-1, "Resta"), (1, "Suma")]:
                desc = "".join(alfa[(mapa[texto[i]] + signo * nums[i % len(nums)]) % 26] for i in range(n))
                pals = detectar_palabras(desc, dicc, min_len=4)
                bonus = sum(100.0 for p in ["EAST", "NORTHEAST", "BERLIN", "CLOCK"] if p in desc)
                sc = round(puntuar_fn(desc, "en") + sum(len(p) ** 2 for p in pals) + bonus, 2)
                resultados.append((sc, desc, f"ObjetoEnterrado [{nombre_seq} | {etiq_s}] ({nombre_a})", pals))

    # Tambien probamos lectura por saltos usando los numeros de las coordenadas (38, 57, 77, 44, 65)
    for salto in [38, 57, 65, 77, 44, 8, 6]:
        reord = "".join(texto[(i * salto) % n] for i in range(n))
        pals = detectar_palabras(reord, dicc, min_len=4)
        bonus = sum(100.0 for p in ["EAST", "NORTHEAST", "BERLIN", "CLOCK"] if p in reord)
        sc = round(puntuar_fn(reord, "en") + sum(len(p) ** 2 for p in pals) + bonus, 2)
        resultados.append((sc, reord, f"ObjetoEnterrado Salto Modular ({salto} mod 97)", pals))

    return resultados
