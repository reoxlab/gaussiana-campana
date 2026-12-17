"""Motor de render Reox Lab: esqueleto maestro §2.3 para vídeos 9:16.

Dibuja cabecera con logo v2, pastilla de herramienta, fases del esqueleto
(gancho con promesa, referencia, cambio, código breve, bucle abierto,
contraste, veredicto y tarjeta final), la simulación en movimiento dentro
de un panel grande y la cifra medida de cada plano. Codifica con ffmpeg
a 1080×1920, 30 fps, 45,0 s exactos, con el audio sintetizado por el modelo.
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ANCHO, ALTO, FPS, DURACION = 1080, 1920, 30, 45.0
CARBON = (19, 19, 21)
VINO = (128, 0, 30)
DORADO = (204, 167, 87)
BLANCO = (245, 242, 238)
GRIS = (170, 165, 158)
PANEL = (32, 30, 36)
CIAN = (110, 210, 220)
VERDE = (130, 220, 160)
ROSA = (240, 140, 170)
COLORES = [DORADO, CIAN, VERDE, ROSA, (250, 200, 110), (180, 160, 250), BLANCO]
PANEL_XY = (54, 500, 1026, 1410)
_cache_fuentes = {}


def fuente(tam, peso="Bold"):
    """Devuelve Montserrat del tamaño y peso pedidos, con caché.

    Parámetros: tam en píxeles, peso variable (Regular, SemiBold, Bold,
    ExtraBold). Devuelve un ImageFont reutilizable entre fotogramas.
    """
    clave = (tam, peso)
    if clave not in _cache_fuentes:
        ruta = Path.home() / ".fonts" / "Montserrat-Variable.ttf"
        if not ruta.exists():
            ruta = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        f = ImageFont.truetype(str(ruta), tam)
        try:
            f.set_variation_by_name(peso)
        except Exception:
            pass
        _cache_fuentes[clave] = f
    return _cache_fuentes[clave]


def envolver(dibujo, texto, tam, ancho_max, peso="Bold"):
    """Parte un texto en líneas que caben en ancho_max píxeles.

    Parámetros: dibujo ImageDraw para medir, texto, tamaño de fuente,
    ancho máximo y peso. Devuelve la lista de líneas.
    """
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        prueba = (actual + " " + p).strip()
        if dibujo.textlength(prueba, font=fuente(tam, peso)) <= ancho_max or not actual:
            actual = prueba
        else:
            lineas.append(actual)
            actual = p
    if actual:
        lineas.append(actual)
    return lineas


def texto_centrado(dibujo, texto, y, tam, color=BLANCO, peso="Bold", ancho_max=940, interlineado=1.12):
    """Escribe texto centrado y envuelto; devuelve la y siguiente libre.

    Parámetros: dibujo, texto, y inicial, tamaño, color, peso, ancho
    máximo e interlineado relativo. Devuelve la coordenada y tras el bloque.
    """
    for linea in envolver(dibujo, texto, tam, ancho_max, peso):
        dibujo.text((ANCHO / 2, y), linea, font=fuente(tam, peso), anchor="ma", fill=color)
        y += tam * interlineado
    return y


def fondo():
    """Crea el fondo carbón con resplandor vino en la parte alta.

    Sin parámetros. Devuelve una imagen RGB 1080×1920 reutilizable.
    """
    img = Image.new("RGB", (ANCHO, ALTO), CARBON)
    d = ImageDraw.Draw(img, "RGBA")
    for r in range(620, 0, -40):
        alfa = int(46 * (1 - r / 620))
        d.ellipse([ANCHO / 2 - r, -r * 0.72, ANCHO / 2 + r, r * 0.72], fill=VINO + (alfa,))
    d.rectangle([0, ALTO - 260, ANCHO, ALTO], fill=(24, 10, 16, 120))
    return img


def cargar_logo(tam=118):
    """Carga el logo v2 circuito dorado recortado en círculo.

    Parámetros: tam, lado en píxeles. Devuelve imagen RGBA tam×tam; si el
    archivo no existe, dibuja un nodo dorado equivalente.
    """
    for ruta in (Path("assets/logo-v2.png"), Path(__file__).parent / "assets" / "logo-v2.png",
                 Path.home() / "mayo2027" / "logo-v2.png"):
        if ruta.exists():
            logo = Image.open(ruta).convert("RGB").resize((tam, tam))
            mascara = Image.new("L", (tam, tam), 0)
            ImageDraw.Draw(mascara).ellipse([2, 2, tam - 2, tam - 2], fill=255)
            salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
            salida.paste(logo, (0, 0), mascara)
            return salida
    salida = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(salida)
    d.ellipse([4, 4, tam - 4, tam - 4], outline=DORADO, width=8)
    d.ellipse([tam / 2 - 14, tam / 2 - 14, tam / 2 + 14, tam / 2 + 14], fill=DORADO)
    return salida


def fase_en(t):
    """Devuelve el nombre de la fase del esqueleto §2.3 en el instante t.

    Parámetros: t en segundos. Devuelve gancho, referencia, cambio,
    codigo, bucle, contraste, veredicto o tarjeta.
    """
    for limite, nombre in [(3, "gancho"), (10, "referencia"), (20, "cambio"),
                           (24, "codigo"), (27, "bucle"), (36, "contraste"),
                           (42, "veredicto"), (45.1, "tarjeta")]:
        if t < limite:
            return nombre
    return "tarjeta"


def a_panel(xs, ys):
    """Convierte coordenadas normalizadas 0–1 a píxeles del panel.

    Parámetros: xs, ys arrays en 0–1 (y crece hacia arriba). Devuelve una
    lista de puntos (x, y) en píxeles, recortada al panel con margen.
    """
    x0, y0, x1, y1 = PANEL_XY
    mx, my = 46, 46
    px = x0 + mx + np.clip(xs, -0.05, 1.05) * (x1 - x0 - 2 * mx)
    py = y1 - my - np.clip(ys, -0.05, 1.05) * (y1 - y0 - 2 * my)
    return list(zip(px.tolist(), py.tolist()))


def rejilla_panel(dibujo):
    """Dibuja la rejilla tenue y los ejes del panel de simulación.

    Parámetros: dibujo ImageDraw. Sin valor de retorno.
    """
    x0, y0, x1, y1 = PANEL_XY
    for i in range(1, 6):
        x = x0 + (x1 - x0) * i / 6
        y = y0 + (y1 - y0) * i / 6
        dibujo.line([x, y0 + 18, x, y1 - 18], fill=(52, 50, 58), width=2)
        dibujo.line([x0 + 18, y, x1 - 18, y], fill=(52, 50, 58), width=2)


def dibujar_curvas(dibujo, datos, t):
    """Dibuja series normalizadas con barrido sincronizado y marcador.

    Parámetros: dibujo, datos con 'series' (lista de dicts xs/ys/color/
    etiqueta) y 'barrido' (segundos por pasada), t en segundos. Las series
    con 'desde'/'hasta' solo aparecen en su ventana temporal.
    """
    rejilla_panel(dibujo)
    barrido = datos.get("barrido", 6.0)
    frac = (t % barrido) / barrido
    for i, serie in enumerate(datos["series"]):
        if not (serie.get("desde", 0) <= t <= serie.get("hasta", 45)):
            continue
        xs, ys = np.asarray(serie["xs"], float), np.asarray(serie["ys"], float)
        paso = max(1, len(xs) // 450)
        xs, ys = xs[::paso], ys[::paso]
        color = serie.get("color", COLORES[i % len(COLORES)])
        puntos = a_panel(xs, ys)
        dibujo.line(puntos, fill=tuple(int(c * 0.38) for c in color), width=5, joint="curve")
        n = max(2, int(len(puntos) * frac)) if serie.get("barrido", True) else len(puntos)
        dibujo.line(puntos[:n], fill=color, width=9, joint="curve")
        mx, my = puntos[min(n - 1, len(puntos) - 1)]
        dibujo.ellipse([mx - 15, my - 15, mx + 15, my + 15], fill=color, outline=BLANCO, width=4)
        if serie.get("etiqueta"):
            dibujo.text((PANEL_XY[0] + 34, PANEL_XY[1] + 30 + i * 52), serie["etiqueta"],
                        font=fuente(40, "SemiBold"), fill=color)


def dibujar_rejilla_pasos(dibujo, datos, t):
    """Dibuja una rejilla de pasos tipo secuenciador con cabezal móvil.

    Parámetros: dibujo, datos con 'filas' (nombre, patrón 0/1, desde) y
    'bpm', t en segundos. Cada fila se enciende cuando entra su voz.
    """
    filas = datos["filas"]
    pasos = len(filas[0][1])
    x0, y0, x1, y1 = PANEL_XY
    paso_seg = 60.0 / datos.get("bpm", 120) / 4
    paso_actual = int(t / paso_seg) % pasos
    alto_fila = (y1 - y0 - 90) / len(filas)
    ancho_celda = (x1 - x0 - 250) / pasos
    for i, (nombre, patron, desde) in enumerate(filas):
        y = y0 + 50 + i * alto_fila
        activa = t >= desde
        color = COLORES[i % len(COLORES)] if activa else (90, 88, 92)
        dibujo.text((x0 + 30, y + alto_fila / 2), nombre, font=fuente(38, "SemiBold"),
                    anchor="lm", fill=color)
        for j, golpe in enumerate(patron):
            x = x0 + 240 + j * ancho_celda
            caja = [x + 4, y + 8, x + ancho_celda - 4, y + alto_fila - 8]
            if golpe and activa:
                relleno = color if j == paso_actual else tuple(int(c * 0.55) for c in color)
                dibujo.rounded_rectangle(caja, 14, fill=relleno)
            else:
                dibujo.rounded_rectangle(caja, 14, outline=(70, 68, 76), width=3)
    x = x0 + 240 + paso_actual * ancho_celda + ancho_celda / 2
    dibujo.line([x, y0 + 34, x, y1 - 34], fill=BLANCO, width=4)


def dibujar_puntos(dibujo, datos, t):
    """Dibuja trayectorias como estela de puntos con cabeza brillante.

    Parámetros: dibujo, datos con 'series' y 'barrido', t en segundos.
    Sirve para órbitas, atractores y formas paramétricas.
    """
    rejilla_panel(dibujo)
    barrido = datos.get("barrido", 9.0)
    frac = (t % barrido) / barrido
    for i, serie in enumerate(datos["series"]):
        if not (serie.get("desde", 0) <= t <= serie.get("hasta", 45)):
            continue
        xs, ys = np.asarray(serie["xs"], float), np.asarray(serie["ys"], float)
        paso = max(1, len(xs) // 600)
        xs, ys = xs[::paso], ys[::paso]
        color = serie.get("color", COLORES[i % len(COLORES)])
        puntos = a_panel(xs, ys)
        n = max(2, int(len(puntos) * frac)) if serie.get("barrido", True) else len(puntos)
        dibujo.line(puntos, fill=tuple(int(c * 0.30) for c in color), width=4, joint="curve")
        dibujo.line(puntos[max(0, n - 260):n], fill=color, width=8, joint="curve")
        mx, my = puntos[n - 1]
        dibujo.ellipse([mx - 17, my - 17, mx + 17, my + 17], fill=BLANCO, outline=color, width=6)
        if serie.get("etiqueta"):
            dibujo.text((PANEL_XY[0] + 34, PANEL_XY[1] + 30 + i * 52), serie["etiqueta"],
                        font=fuente(40, "SemiBold"), fill=color)


def dibujar_barras(dibujo, datos, t):
    """Dibuja barras animadas (espectro, notas, resoluciones).

    Parámetros: dibujo, datos con 'barras' (etiqueta, altura 0–1, desde)
    y opcional 'onda' (serie de fondo), t en segundos.
    """
    rejilla_panel(dibujo)
    if datos.get("onda") is not None:
        xs, ys = datos["onda"]
        dibujo.line(a_panel(np.asarray(xs), np.asarray(ys)), fill=(110, 100, 80), width=5)
    barras = datos["barras"]
    x0, y0, x1, y1 = PANEL_XY
    ancho = (x1 - x0 - 120) / len(barras)
    pulso = 0.92 + 0.08 * math.sin(2 * math.pi * t * 2)
    for i, (etiqueta, altura, desde) in enumerate(barras):
        if t < desde:
            continue
        crece = min(1.0, (t - desde) / 1.2)
        h = altura * crece * pulso * (y1 - y0 - 220)
        x = x0 + 60 + i * ancho
        color = COLORES[i % len(COLORES)]
        dibujo.rounded_rectangle([x + 8, y1 - 110 - h, x + ancho - 8, y1 - 110], 16, fill=color)
        dibujo.text((x + ancho / 2, y1 - 92), etiqueta, font=fuente(34, "SemiBold"),
                    anchor="ma", fill=BLANCO)


def dibujar_imagen(dibujo, datos, t):
    """Pega una imagen de datos (densidad, píxeles) escalada al panel.

    Parámetros: dibujo no basta (hay que pegar), así que datos trae
    'imagenes' (lista de arrays 0–1 o RGB) y 'tiempos'; devuelve la imagen
    PIL lista para pegar y su posición, o None. El llamador la pega.
    """
    imagenes = datos["imagenes"]
    tiempos = datos.get("tiempos")
    if tiempos is not None:
        idx = int(np.searchsorted(tiempos, t, side="right")) - 1
        idx = max(0, min(len(imagenes) - 1, idx))
    else:
        idx = min(len(imagenes) - 1, int(t / 42 * len(imagenes)))
    arr = np.asarray(imagenes[idx], float)
    if arr.ndim == 2:
        rgb = np.zeros(arr.shape + (3,), np.uint8)
        v = np.clip(arr, 0, 1)
        rgb[..., 0] = (30 + 200 * v).astype(np.uint8)
        rgb[..., 1] = (26 + 150 * v).astype(np.uint8)
        rgb[..., 2] = (34 + 60 * v).astype(np.uint8)
        rgb[v > 0.72] = DORADO
    else:
        rgb = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(rgb)
    x0, y0, x1, y1 = PANEL_XY
    caja_w, caja_h = x1 - x0 - 90, y1 - y0 - 150
    escala = min(caja_w / img.width, caja_h / img.height)
    nuevo = (max(1, int(img.width * escala)), max(1, int(img.height * escala)))
    metodo = Image.NEAREST if datos.get("pixelado") else Image.BILINEAR
    img = img.resize(nuevo, metodo)
    pos = (x0 + (x1 - x0 - nuevo[0]) // 2, y0 + 60 + (caja_h - nuevo[1]) // 2)
    return img, pos


DIBUJANTES = {"curvas": dibujar_curvas, "rejilla": dibujar_rejilla_pasos,
              "puntos": dibujar_puntos, "barras": dibujar_barras}


def fotograma(modelo, t, base, logo):
    """Compone un fotograma completo del vídeo en el instante t.

    Parámetros: modelo (dict del modelo), t en segundos, base (fondo
    reutilizable) y logo RGBA. Devuelve imagen RGB 1080×1920.
    """
    if t >= 42:
        img = Image.new("RGB", (ANCHO, ALTO), VINO)
        d = ImageDraw.Draw(img)
        grande = cargar_logo(300)
        img.paste(grande, ((ANCHO - 300) // 2, 430), grande)
        texto_centrado(d, "¡Suscríbete!", 800, 96, DORADO, "ExtraBold")
        texto_centrado(d, "Ciencia y tecnología sin humo", 960, 54, BLANCO, "SemiBold")
        texto_centrado(d, "@reoxlab", 1080, 72, DORADO, "ExtraBold")
        if modelo.get("palabra_clave"):
            texto_centrado(d, modelo["palabra_clave"], 1240, 44, BLANCO, "SemiBold")
        return img
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    img.paste(logo, (54, 44), logo)
    d.text((196, 66), "REOX LAB", font=fuente(64, "ExtraBold"), fill=BLANCO)
    d.text((198, 142), modelo["titulo"], font=fuente(38, "SemiBold"), fill=DORADO)
    pastilla = modelo["herramienta"]
    ancho_p = d.textlength(pastilla, font=fuente(36, "SemiBold")) + 56
    d.rounded_rectangle([54, 196, 54 + ancho_p, 262], 33, fill=VINO)
    d.text((54 + ancho_p / 2, 229), pastilla, font=fuente(36, "SemiBold"),
           anchor="mm", fill=BLANCO)
    fase = fase_en(t)
    textos = modelo["fases"][fase]
    y = texto_centrado(d, textos[0], 292, 58 if fase == "gancho" else 54,
                       BLANCO, "ExtraBold", 950)
    if fase == "gancho" and modelo.get("promesa"):
        texto_centrado(d, modelo["promesa"], y + 6, 42, DORADO, "SemiBold", 920)
    x0, y0, x1, y1 = PANEL_XY
    d.rounded_rectangle([x0, y0, x1, y1], 36, fill=PANEL, outline=(84, 72, 60), width=3)
    datos = modelo["datos"]
    if modelo["tipo"] == "imagen":
        pegada, pos = dibujar_imagen(d, datos, t)
        img.paste(pegada, pos)
        d = ImageDraw.Draw(img, "RGBA")
        if datos.get("etiqueta_en"):
            d.text((x0 + 34, y0 + 26), datos["etiqueta_en"](t), font=fuente(44, "Bold"), fill=DORADO)
    else:
        DIBUJANTES[modelo["tipo"]](d, datos, t)
    if fase == "codigo":
        d.rounded_rectangle([54, 1440, 1026, 1440 + 58 * len(modelo["codigo"]) + 44], 28,
                            fill=(24, 22, 28), outline=DORADO, width=3)
        for i, linea in enumerate(modelo["codigo"]):
            d.text((92, 1468 + i * 58), linea, font=fuente(40, "SemiBold"), fill=VERDE)
    else:
        cifra = textos[1] if len(textos) > 1 else ""
        if modelo.get("vivo") and fase in ("referencia", "cambio", "contraste"):
            etiqueta, valores, formato = modelo["vivo"]
            valor = float(np.interp(t, np.linspace(0, 42, len(valores)), valores))
            cifra = f"{etiqueta} {formato.format(valor)}".replace(".", ",")
        texto_centrado(d, cifra, 1452, 56, DORADO, "ExtraBold", 950)
    d.rounded_rectangle([54, 1646, 1026, 1662], 8, fill=(60, 56, 62))
    d.rounded_rectangle([54, 1646, 54 + 972 * min(t / 42, 1), 1662], 8, fill=DORADO)
    d.text((54, 1696), modelo.get("credito_audio", "Síntesis propia"), font=fuente(34, "SemiBold"), fill=GRIS)
    d.text((1026, 1696), "@reoxlab", font=fuente(34, "SemiBold"), anchor="ra", fill=GRIS)
    return img


def normalizar_audio(audio, sr=48000):
    """Ajusta el audio a 45,0 s, pico ≤ −1 dBFS y RMS cercano a −15 dBFS.

    Parámetros: audio mono float, sr en Hz. Devuelve array float32 estéreo
    entrelazado listo para ffmpeg.
    """
    n = int(DURACION * sr)
    a = np.asarray(audio, float)[:n]
    if len(a) < n:
        a = np.pad(a, (0, n - len(a)))
    a = a - np.mean(a)
    rms = np.sqrt(np.mean(a ** 2)) + 1e-12
    a = a * (10 ** (-15 / 20) / rms)
    pico = np.max(np.abs(a))
    if pico > 0.89:
        a = a * (0.89 / pico)
    fundido = int(0.25 * sr)
    a[-fundido:] *= np.linspace(1, 0, fundido)
    estereo = np.stack([a, a], axis=1).astype(np.float32)
    return estereo


def renderizar(modelo, salida_mp4, salida_portada=None):
    """Renderiza el vídeo completo y la portada a partir del modelo.

    Parámetros: modelo dict, ruta del mp4 y ruta opcional de portada PNG.
    Devuelve la ruta del mp4. Lanza RuntimeError si ffmpeg falla.
    """
    base, logo = fondo(), cargar_logo()
    audio = normalizar_audio(modelo["audio"])
    wav = Path(str(salida_mp4) + ".wav")
    import wave
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(48000)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    proceso = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
         "-r", str(FPS), "-i", "-", "-i", str(wav),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-t", str(DURACION), "-movflags", "+faststart", str(salida_mp4)],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    total = int(DURACION * FPS)
    for i in range(total):
        img = fotograma(modelo, i / FPS, base, logo)
        proceso.stdin.write(img.tobytes())
    proceso.stdin.close()
    error = proceso.stderr.read().decode()
    if proceso.wait() != 0:
        raise RuntimeError(f"ffmpeg falló: {error[-800:]}")
    wav.unlink(missing_ok=True)
    if salida_portada:
        portada = fotograma(modelo, 1.6, base, logo)
        d = ImageDraw.Draw(portada, "RGBA")
        d.rectangle([0, 1430, ANCHO, 1760], fill=(19, 19, 21, 225))
        texto_centrado(d, modelo["titulo"], 1470, 76, DORADO, "ExtraBold", 940)
        texto_centrado(d, modelo["cifra_final"], 1660, 46, BLANCO, "SemiBold", 920)
        portada.save(salida_portada)
    return salida_mp4


def fotogramas_control(modelo, carpeta):
    """Guarda fotogramas de control en t=1, 15, 30, 39 y 43,5 s.

    Parámetros: modelo y carpeta destino. Devuelve la lista de rutas.
    """
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    base, logo = fondo(), cargar_logo()
    rutas = []
    for t in (1, 15, 30, 39, 43.5):
        ruta = carpeta / f"fotograma-t{t}.png"
        fotograma(modelo, t, base, logo).save(ruta)
        rutas.append(ruta)
    return rutas
