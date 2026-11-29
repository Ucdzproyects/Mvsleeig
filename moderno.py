import base64
import binascii
import codecs
from combinador import cargar_diccionario, detectar_palabras, tokenizar_gematria, GEMATRIA_RUNAS, PRIMOS_29

def pelar_codificaciones(texto):
    """Intenta decodificar capas de Binario, Hexadecimal y Base64 de forma recursiva."""
    capas = []
    actual = texto.strip()
    
    for _ in range(5):
        limpio = actual.replace(" ", "").replace("\n", "")
        # 1. Comprobar Binario (solo 0 y 1, multiplo de 8)
        if len(limpio) >= 8 and len(limpio) % 8 == 0 and set(limpio).issubset({"0", "1"}):
            try:
                dec = "".join(chr(int(limpio[i:i+8], 2)) for i in range(0, len(limpio), 8))
                if dec.isprintable():
                    capas.append(("Binario", dec))
                    actual = dec
                    continue
            except Exception:
                pass

        # 2. Comprobar Hexadecimal
        if len(limpio) >= 4 and len(limpio) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in limpio):
            try:
                dec = bytes.fromhex(limpio).decode("utf-8", errors="ignore")
                if len(dec) >= 2 and sum(c.isprintable() for c in dec) > len(dec) * 0.8:
                    capas.append(("Hexadecimal", dec))
                    actual = dec
                    continue
            except Exception:
                pass

        # 3. Comprobar Base64
        if len(limpio) >= 4 and len(limpio) % 4 == 0:
            try:
                raw = base64.b64decode(limpio, validate=True)
                dec = raw.decode("utf-8", errors="ignore")
                if len(dec) >= 3 and sum(c.isprintable() for c in dec) > len(dec) * 0.85 and dec != actual:
                    capas.append(("Base64", dec))
                    actual = dec
                    continue
            except Exception:
                pass
        break

    return actual, capas

def ejecutar_ataque_moderno(texto_crudo, clave_opcional, puntuar_fn, idioma="en"):
    dicc = cargar_diccionario(min_len=4, idioma=idioma)
    resultados = []

    # Fase A: Pelar codificaciones (Binario / Hex / Base64)
    texto_pelado, capas = pelar_codificaciones(texto_crudo)
    if capas:
        ruta_capas = " -> ".join(nombre for nombre, _ in capas)
        solo_letras = "".join(ch for ch in texto_pelado.upper() if ch.isalpha())
        pals = detectar_palabras(solo_letras, dicc, min_len=4)
        sc = round(puntuar_fn(solo_letras, idioma) + sum(len(p) * 5 for p in pals) + 30.0, 2)
        resultados.append((sc, texto_pelado, f"Decodificacion [{ruta_capas}]", pals))

    # Fase B: ROT13 directo
    rot13_txt = codecs.decode(texto_pelado, "rot_13")
    solo_rot = "".join(ch for ch in rot13_txt.upper() if ch.isalpha())
    pals_rot = detectar_palabras(solo_rot, dicc, min_len=4)
    if pals_rot:
        sc_rot = round(puntuar_fn(solo_rot, idioma) + sum(len(p) * 4 for p in pals_rot), 2)
        resultados.append((sc_rot, rot13_txt, "ROT13", pals_rot))

    # Fase C: Fuerza bruta XOR de 1 byte (256 llaves) sobre bytes crudos o decodificados desde Hex
    datos_bytes = texto_pelado.encode("utf-8", errors="ignore")
    limpio_hex = texto_pelado.strip().replace(" ", "")
    if len(limpio_hex) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in limpio_hex):
        datos_bytes = bytes.fromhex(limpio_hex)

    for key_byte in range(1, 256):
        xor_chars = [chr(b ^ key_byte) for b in datos_bytes]
        if all(32 <= ord(ch) <= 126 for ch in xor_chars):
            cand = "".join(xor_chars)
            solo_let = "".join(ch for ch in cand.upper() if ch.isalpha())
            pals = detectar_palabras(solo_let, dicc, min_len=4)
            if pals or len(solo_let) > len(cand) * 0.7:
                sc = round(puntuar_fn(solo_let, idioma) + sum(len(p) * 5 for p in pals), 2)
                resultados.append((sc, cand, f"XOR 1-Byte (0x{key_byte:02X} / '{chr(key_byte)}')", pals))

    # Fase D: XOR con clave multi-byte si el usuario paso una clave
    if clave_opcional and clave_opcional != "KRYPTOS":
        kb = clave_opcional.encode("utf-8")
        xor_multi = "".join(chr(datos_bytes[i] ^ kb[i % len(kb)]) for i in range(len(datos_bytes)))
        if all(32 <= ord(ch) <= 126 for ch in xor_multi):
            solo_let = "".join(ch for ch in xor_multi.upper() if ch.isalpha())
            pals = detectar_palabras(solo_let, dicc, min_len=4)
            sc = round(puntuar_fn(solo_let, idioma) + sum(len(p) * 5 for p in pals) + 15.0, 2)
            resultados.append((sc, xor_multi, f"XOR Multi-Byte [{clave_opcional}]", pals))

    # Fase E: XOR Runico Mod 29 (Especial Cicada 3301 - Pagina 18)
    tokens_c = tokenizar_gematria(texto_crudo)
    if tokens_c:
        # 1. Runa XOR Primos mod 29
        desc_xp = [GEMATRIA_RUNAS[(c ^ PRIMOS_29[i % len(PRIMOS_29)]) % 29] for i, c in enumerate(tokens_c)]
        txt_xp = "".join(desc_xp)
        pals_xp = detectar_palabras(txt_xp, dicc, min_len=4)
        sc_xp = round(puntuar_fn(txt_xp, "en") + sum(len(p) * 4 for p in pals_xp), 2)
        resultados.append((sc_xp, txt_xp, "Cicada29 XOR con Primos (Mod 29)", pals_xp))

        # 2. Runa XOR con claves famosas de Cicada mod 29
        for cl_c in ["DIVINITY", "FIRFUMFERENFE", "TOTIENT", "PRIMES", "INSTAR"]:
            tk = tokenizar_gematria(cl_c)
            desc_xc = [GEMATRIA_RUNAS[(c ^ tk[i % len(tk)]) % 29] for i, c in enumerate(tokens_c)]
            txt_xc = "".join(desc_xc)
            pals_xc = detectar_palabras(txt_xc, dicc, min_len=4)
            sc_xc = round(puntuar_fn(txt_xc, "en") + sum(len(p) * 4 for p in pals_xc), 2)
            resultados.append((sc_xc, txt_xc, f"Cicada29 XOR [{cl_c}] (Mod 29)", pals_xc))

    return resultados
