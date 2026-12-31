#!/usr/bin/env python3
"""Genera index.html y feed.xml con las novedades de los canales de canales.txt.

Lee el RSS nativo de YouTube de cada canal (sin clave de API), mezcla los
vídeos ordenados por fecha y escribe una página simple. Los vídeos vistos se
marcan en el navegador (localStorage), no aquí.
"""
import html
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).parent
# En GitHub el programa corre en UTC; las horas de la página van en hora
# de España, no en la del servidor.
TZ = ZoneInfo("Europe/Madrid")
UA = {"User-Agent": "Mozilla/5.0 (compatible; novedades-youtube/1.0)"}
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}
MAX_VIDEOS = 100

# Nombre de cada canal de canales.txt, para poder conservar sus vídeos
# anteriores si YouTube falla al leerlo (ver videos_anteriores).
NOMBRES_CONOCIDOS = {
    "@bardomotico": "El Bar Domótico",
    "UCDwflVe6kxtJTDdF8CPs6jw": "Fabián C. Barrio",
    "@diazvillanueva": "Fernando Díaz Villanueva",
    "UCzl3jvhyLbmrfBx8-WZG7PA": "Mira Quen Fala Galego",
    "@apuntesit": "Apuntes IT",
    "@scpc_informatica": "SCPC Informática",
    "UC8wPvex9PvWCX6c7bgJf72g": "Yoyo Fernández",
}


def nombre_conocido(linea):
    m = re.search(r"(UC[\w-]{22})", linea)
    if m and m.group(1) in NOMBRES_CONOCIDOS:
        return NOMBRES_CONOCIDOS[m.group(1)]
    m = re.search(r"@([\w.\-]+)", linea)
    if m:
        return NOMBRES_CONOCIDOS.get("@" + m.group(1).lower())
    return None


def descargar(url):
    # YouTube a veces responde 503 de forma pasajera, sobre todo desde
    # GitHub: reintentar varias veces con esperas crecientes.
    for intento in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception:
            if intento == 3:
                raise
            time.sleep(5 * (2**intento))


def resolver_id(linea):
    """Devuelve el ID de canal (UC...) a partir de una URL, @usuario o ID."""
    linea = linea.strip()
    m = re.search(r"(UC[\w-]{22})", linea)
    if m:
        return m.group(1)
    m = re.search(r"@([\w.\-]+)", linea)
    if not m:
        raise ValueError(f"No reconozco el canal: {linea}")
    pagina = descargar(f"https://www.youtube.com/@{m.group(1)}").decode(
        "utf-8", "ignore"
    )
    for patron in (r'"externalId":"(UC[\w-]{22})"', r'"channelId":"(UC[\w-]{22})"'):
        m2 = re.search(patron, pagina)
        if m2:
            return m2.group(1)
    raise ValueError(f"No encontré el ID de @{m.group(1)}")


def videos_del_canal(channel_id, sin_shorts=False):
    datos = descargar(
        f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    )
    raiz = ET.fromstring(datos)
    canal = raiz.findtext("atom:title", default="", namespaces=NS)
    videos = []
    for e in raiz.findall("atom:entry", NS):
        vid = e.findtext("yt:videoId", default="", namespaces=NS)
        if not vid:
            continue
        if sin_shorts:
            # El enlace del RSS distingue los shorts: van a
            # youtube.com/shorts/<id> en vez de a /watch?v=<id>.
            enlace = e.find("atom:link", NS)
            if enlace is not None and "/shorts/" in enlace.get("href", ""):
                continue
        grupo = e.find("media:group", NS)
        miniatura = ""
        if grupo is not None:
            thumb = grupo.find("media:thumbnail", NS)
            if thumb is not None:
                miniatura = thumb.get("url", "")
        videos.append(
            {
                "id": vid,
                "titulo": e.findtext("atom:title", default="", namespaces=NS),
                "canal": canal,
                "publicado": e.findtext(
                    "atom:published", default="", namespaces=NS
                ),
                "miniatura": miniatura
                or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            }
        )
    return canal, videos


PLANTILLA = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Novedades de YouTube</title>
<link rel="alternate" type="application/rss+xml" title="Novedades de YouTube" href="feed.xml">
<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#111111">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<style>
  body {{ font-family: system-ui, sans-serif; margin: 0; background: #111; color: #eee; }}
  header {{ position: sticky; top: 0; background: #1a1a1a; padding: .6rem 1rem;
           display: flex; flex-direction: column; gap: .45rem; z-index: 5; }}
  header .fila {{ display: flex; justify-content: space-between;
                  align-items: center; gap: 1rem; }}
  header .fila-canal label:first-child {{ max-width: 50%; display: flex;
                  align-items: center; gap: .4rem; }}
  header .fila-canal select {{ max-width: 100%; min-width: 0; flex: 1 1 auto; }}
  header .fila-checks {{ gap: .6rem; }}
  header .check {{ display: flex; align-items: center; gap: .4rem; }}
  header .check span {{ line-height: 1.15; }}
  header h1 {{ font-size: 1.1rem; margin: 0; }}
  header .cuando {{ color: #999; font-size: .85rem; }}
  label {{ font-size: .9rem; cursor: pointer; }}
  main {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
         gap: 1rem; padding: 1rem; max-width: 1400px; margin: auto; }}
  .video {{ background: #1e1e1e; border-radius: 10px; overflow: hidden; }}
  .video .mini {{ position: relative; cursor: pointer; aspect-ratio: 16/9; background: #000; }}
  .video img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .video iframe {{ width: 100%; height: 100%; border: 0; display: block; }}
  /* En pantalla completa la caja deja de mandar con su 16/9: si lo
     mantuviera, en una pantalla más panorámica (móvil apaisado) la caja
     sería más alta que la pantalla y la parte inferior del reproductor
     —la fila de botones bajo la barra de progreso— quedaría fuera.
     Aquí ocupa la pantalla entera y YouTube centra el vídeo dentro. */
  /* La caja ocupa el hueco de pantalla completa que da el sistema
     (100%, no 100vw/100dvh: con muesca o barras, 100vw desborda y
     el vídeo quedaba desplazado) y centra el reproductor 16/9:
     en apaisado sobra ancho y queda centrado en horizontal, en
     retrato sobra alto y queda centrado en vertical. */
  .video .mini:fullscreen, .video .mini:-webkit-full-screen {{
    width: 100%; height: 100%; aspect-ratio: auto; margin: 0;
    max-width: none; max-height: none; background: #000;
    display: flex; align-items: center; justify-content: center; }}
  .video .mini:fullscreen iframe,
  .video .mini:-webkit-full-screen iframe {{
    width: min(100%, calc(100dvh * 16 / 9)); height: auto;
    aspect-ratio: 16/9; max-height: 100%; }}
  .video iframe:fullscreen, .video iframe:-webkit-full-screen {{
    width: 100%; height: 100%; margin: 0;
    max-width: none; max-height: none; background: #000; }}
  /* Mini reproductor flotante (PiP dentro de la página): el vídeo
     queda fijo en una esquina mientras se recorre la lista. Es
     solo CSS sobre la misma caja, sin moverla en el documento,
     para que el reproductor no se recargue ni pierda el punto. */
  .video.en-mini .mini:not(:fullscreen) {{
    position: fixed; right: .6rem; bottom: .6rem; z-index: 50;
    width: min(62vw, 340px); aspect-ratio: 16/9;
    border-radius: 8px; overflow: hidden;
    box-shadow: 0 4px 24px rgba(0,0,0,.7); }}
  /* Con el pie de controles visible, el mini queda por encima de él. */
  body.con-pie .video.en-mini .mini:not(:fullscreen) {{
    bottom: calc(4.2rem + env(safe-area-inset-bottom)); }}
  .video .cerrar-mini {{ display: none; }}
  .video.en-mini .cerrar-mini {{
    display: block; position: absolute; top: .25rem; right: .25rem;
    z-index: 2; margin: 0; padding: .1rem .45rem;
    background: rgba(0,0,0,.65); color: #fff; border-radius: 6px; }}
  .video .mini:fullscreen .cerrar-mini {{ display: none; }}
  .video .play {{ position: absolute; inset: 0; display: grid; place-items: center;
                  font-size: 3rem; color: #fff; text-shadow: 0 2px 12px #000; }}
  .video .info {{ padding: .7rem .9rem; }}
  .video h2 {{ font-size: .98rem; margin: 0 0 .35rem; line-height: 1.35; }}
  .video .meta {{ color: #aaa; font-size: .85rem; }}
  .video .punto {{ color: #9cf; }}
  .video .duracion {{ color: #ccc; }}
  .video button {{ margin-top: .55rem; background: #333; color: #eee; border: 0;
                   border-radius: 6px; padding: .35rem .7rem; cursor: pointer; }}
  .video.visto {{ background: #141414; box-shadow: inset 0 0 0 1px #2c2c2c; }}
  .video:not(.visto) {{ background: #26313d; box-shadow: inset 0 0 0 1px #3d5a73; }}
  .video.visto img {{ opacity: .4; }}
  .video.visto .info {{ opacity: .6; }}
  .video.visto h2::after {{ content: " ✓ visto"; color: #7c7; font-size: .8rem; }}
  body.ocultar-vistos .video.visto:not(.reproduciendo) {{ display: none; }}
  .video.fuera-canal:not(.reproduciendo) {{ display: none; }}
  header button {{ background: #333; color: #eee; border: 0; border-radius: 6px;
                   padding: .35rem .7rem; cursor: pointer; font-size: .9rem; }}
  select {{ background: #333; color: #eee; border: 0; border-radius: 6px; padding: .35rem .5rem; }}
  /* Pie de controles fijo: permanece al desplazar la página
     mientras hay un vídeo en reproducción. */
  body.con-pie {{ padding-bottom: 4.2rem; }}
  #pie {{ position: fixed; left: 0; right: 0; bottom: 0; z-index: 40;
         background: #1a1a1a; border-top: 1px solid #333;
         padding: .45rem .6rem calc(.45rem + env(safe-area-inset-bottom));
         display: none; align-items: center; gap: .45rem; }}
  body.con-pie #pie {{ display: flex; }}
  #pie button {{ background: #333; color: #eee; border: 0;
                border-radius: 8px; padding: .55rem .7rem;
                font-size: 1.05rem; cursor: pointer; flex: none; }}
  #pie button:disabled {{ opacity: .35; cursor: default; }}
  #pie-titulo {{ flex: 1 1 auto; min-width: 0; font-size: .85rem;
                color: #ccc; white-space: nowrap; overflow: hidden;
                text-overflow: ellipsis; }}
</style>
</head>
<body>
<header>
  <div class="fila">
    <h1>Novedades de YouTube</h1>
    <button type="button" id="actualizar">Actualizar</button>
  </div>
  <div class="fila">
    <span class="cuando">Actualizado: {actualizado}</span>
    <span class="cuando" id="contador"></span>
  </div>
  <div class="fila fila-canal">
    <label>Canal: <select id="canal"><option value="">Todos</option>{opciones_canales}</select></label>
    <label>Velocidad: <select id="velocidad">
      <option value="0.5">0,5×</option><option value="0.75">0,75×</option>
      <option value="1">1×</option><option value="1.25">1,25×</option>
      <option value="1.5">1,5×</option><option value="1.75">1,75×</option>
      <option value="2">2×</option></select></label>
  </div>
  <div class="fila fila-checks">
    <label class="check"><input type="checkbox" id="ocultar"><span>Ocultar<br>reproducidos</span></label>
    <label class="check"><input type="checkbox" id="siguiente"><span>Reproducir<br>siguiente</span></label>
    <button type="button" id="orden" title="Orden: recientes primero">Orden ↑</button>
  </div>
</header>
<main>
{tarjetas}
</main>
<footer id="pie">
  <button type="button" id="pie-anterior" title="Vídeo anterior"
    aria-label="Vídeo anterior">⏮</button>
  <button type="button" id="pie-retroceder" title="Retroceder 10 segundos"
    aria-label="Retroceder 10 segundos">⏪</button>
  <button type="button" id="pie-play" title="Reproducir"
    aria-label="Reproducir">▶</button>
  <button type="button" id="pie-avanzar" title="Avanzar 10 segundos"
    aria-label="Avanzar 10 segundos">⏩</button>
  <button type="button" id="pie-siguiente" title="Vídeo siguiente"
    aria-label="Vídeo siguiente">⏭</button>
  <span id="pie-titulo"></span>
</footer>
<script>
const CLAVE = "videos-vistos";
const vistos = new Set(JSON.parse(localStorage.getItem(CLAVE) || "[]"));
document.getElementById("actualizar").addEventListener("click", () => {{
  guardarPuntoActual();
  location.reload();
}});
const ocultar = document.getElementById("ocultar");
ocultar.checked = localStorage.getItem("ocultar-vistos") === "1";
const siguiente = document.getElementById("siguiente");
siguiente.checked = localStorage.getItem("reproducir-siguiente") === "1";
siguiente.addEventListener("change", () => {{
  localStorage.setItem("reproducir-siguiente", siguiente.checked ? "1" : "0");
  // Si se activa con un vídeo sonando, el siguiente se prepara ya.
  if (siguiente.checked && tarjetaReproduciendo)
    prepararSiguiente(tarjetaReproduciendo);
}});
const selectorCanal = document.getElementById("canal");
selectorCanal.value = localStorage.getItem("canal-elegido") || "";
if (selectorCanal.selectedIndex < 0) selectorCanal.value = "";

function guardar() {{
  localStorage.setItem(CLAVE, JSON.stringify([...vistos].slice(-2000)));
  actualizar();
}}

// Punto por donde iba cada vídeo dejado a medias (id -> segundos), para
// continuarlo ahí al volver a él, aunque se recargue la página.
const puntos = JSON.parse(localStorage.getItem("videos-punto") || "{{}}");
function guardarPuntos() {{
  localStorage.setItem("videos-punto", JSON.stringify(puntos));
}}
function guardarPunto(id, segundos, duracion) {{
  // Ni al principio (se empieza de cero) ni pegado al final. El 0 exacto
  // no borra el punto: es lo que marca el reproductor recién creado o
  // recargado antes de saltar al punto guardado, no una vuelta atrás.
  if (segundos >= 10 && (!duracion || segundos < duracion - 5))
    puntos[id] = Math.floor(segundos);
  else if (segundos > 0 && segundos < 10) delete puntos[id];
  guardarPuntos();
  actualizar(); // que se vea «seguir en m:ss» sin esperar a recargar
}}
function borrarPunto(id) {{
  if (id in puntos) {{ delete puntos[id]; guardarPuntos(); actualizar(); }}
}}
function formatoPunto(segundos) {{
  const h = Math.floor(segundos / 3600), m = Math.floor(segundos % 3600 / 60),
        sg = String(Math.floor(segundos % 60)).padStart(2, "0");
  return h ? h + ":" + String(m).padStart(2, "0") + ":" + sg : m + ":" + sg;
}}
// Duración total de cada vídeo (id -> segundos). El RSS de YouTube no
// la incluye: la averigua el navegador con un reproductor oculto que
// va preparando los vídeos sin reproducirlos (cueVideoById) y se
// recuerda aquí para no volver a preguntarla.
const duraciones = JSON.parse(
  localStorage.getItem("videos-duracion") || "{{}}");
function guardarDuraciones() {{
  localStorage.setItem("videos-duracion", JSON.stringify(duraciones));
}}
function anotarDuracion(id, segundos) {{
  segundos = Math.floor(segundos || 0);
  if (segundos > 0 && duraciones[id] !== segundos) {{
    duraciones[id] = segundos;
    guardarDuraciones();
    actualizar();
  }}
}}
function actualizar() {{
  document.body.classList.toggle("ocultar-vistos", ocultar.checked);
  localStorage.setItem("ocultar-vistos", ocultar.checked ? "1" : "0");
  localStorage.setItem("canal-elegido", selectorCanal.value);
  let pendientes = 0;
  document.querySelectorAll(".video").forEach(t => {{
    t.classList.toggle("fuera-canal",
      selectorCanal.value !== "" && t.dataset.canal !== selectorCanal.value);
    const visto = vistos.has(t.dataset.id);
    t.classList.toggle("visto", visto);
    t.querySelector(".visto-btn").textContent = visto ? "Marcar como no visto" : "Marcar como visto";
    const duracion = duraciones[t.dataset.id];
    t.querySelector(".duracion").textContent =
      duracion ? "· " + formatoPunto(duracion) + " " : "";
    const punto = puntos[t.dataset.id];
    t.querySelector(".punto").textContent =
      punto ? "· seguir en " + formatoPunto(punto) : "";
    if (!visto && (selectorCanal.value === "" ||
        t.dataset.canal === selectorCanal.value)) pendientes++;
  }});
  document.getElementById("contador").textContent = pendientes + " sin ver";
  // El canal y ocultar reproducidos cambian qué vídeos son el
  // anterior y el siguiente en el pie de controles.
  actualizarPie();
}}
ocultar.addEventListener("change", actualizar);
selectorCanal.addEventListener("change", actualizar);

const selectorVelocidad = document.getElementById("velocidad");
selectorVelocidad.value = localStorage.getItem("velocidad") || "1";
if (selectorVelocidad.selectedIndex < 0) selectorVelocidad.value = "1";
let reproductor = null;
let tarjetaReproduciendo = null;
function aplicarVelocidad(repr) {{
  if (!repr || !repr.setPlaybackRate) return;
  try {{
    const deseada = parseFloat(selectorVelocidad.value) || 1;
    const disponibles = repr.getAvailablePlaybackRates
      ? repr.getAvailablePlaybackRates() : null;
    if (disponibles && disponibles.length &&
        !disponibles.includes(deseada)) return;
    if (!repr.getPlaybackRate || repr.getPlaybackRate() !== deseada)
      repr.setPlaybackRate(deseada);
  }} catch (e) {{}}
}}
selectorVelocidad.addEventListener("change", () => {{
  localStorage.setItem("velocidad", selectorVelocidad.value);
  document.querySelectorAll(".video").forEach(t =>
    aplicarVelocidad(t._reproductor));
}});

// Pantalla apagada / segundo plano (Brave en Android): la reproducción
// en segundo plano de Brave funciona en la página de YouTube, pero no
// con el reproductor incrustado en otra página: al apagar la pantalla
// YouTube lo pausa. Para intentar que siga sonando, mientras un vídeo
// suena la página reproduce también un audio casi silencioso en bucle
// (mantiene viva la página como reproductor de audio) y se anuncia en
// la sesión multimedia del sistema con sus controles de bloqueo; si
// aun así YouTube pausa al ocultarse la página, se le pide seguir
// unas cuantas veces. Si en el móvil no basta, cada vídeo tiene el
// botón «Abrir en YouTube», donde el segundo plano de Brave sí actúa.
const audioFondo = new Audio("data:audio/wav;base64,UklGRmQfAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YUAfAAAAAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/wAAAwAHAAoADgAQABMAFQAWABcAGAAXABYAFQATABAADgAKAAcAAwAAAP3/+f/2//L/8P/t/+v/6v/p/+j/6f/q/+v/7f/w//L/9v/5//3/AAADAAcACgAOABAAEwAVABYAFwAYABcAFgAVABMAEAAOAAoABwADAAAA/f/5//b/8v/w/+3/6//q/+n/6P/p/+r/6//t//D/8v/2//n//f8AAAMABwAKAA4AEAATABUAFgAXABgAFwAWABUAEwAQAA4ACgAHAAMAAAD9//n/9v/y//D/7f/r/+r/6f/o/+n/6v/r/+3/8P/y//b/+f/9/w==");
audioFondo.loop = true;
let fondoDeseado = false;
let fondoSonando = false;
audioFondo.addEventListener("playing", () => {{ fondoSonando = true; }});
function mantenerFondo() {{
  fondoDeseado = true;
  const promesa = audioFondo.play();
  if (promesa && promesa.catch) promesa.catch(() => {{}});
}}
function pararFondo() {{
  fondoDeseado = false;
  fondoSonando = false;
  audioFondo.pause();
}}
// Si el sistema para el audio de fondo sin que la página lo pida
// (auriculares apagados o desconectados, una llamada, pérdida del
// foco de audio), el vídeo se pausa como si la pausa fuera manual,
// en vez de seguir sonando por el altavoz del móvil.
audioFondo.addEventListener("pause", () => {{
  if (!fondoDeseado || !fondoSonando) return;
  fondoSonando = false;
  const t = tarjetaReproduciendo;
  if (t && t._esperandoArranque) {{
    // El siguiente aún no sonaba y el sistema paró el audio de
    // fondo (auriculares apagados): no debe arrancar solo después
    // por el altavoz.
    t._esperandoArranque = false;
    t._pausaManual = true;
    t._pausadoPorUsuario = true;
    sesionMultimedia(t, "paused");
    mantenerSesionEnPausa();
    return;
  }}
  if (t && t._reproductor && t._reproductor.getPlayerState &&
      window.YT &&
      t._reproductor.getPlayerState() === YT.PlayerState.PLAYING)
    pausarComoManual(t);
}});
// Al pausar a mano (auriculares, pantalla de bloqueo) el audio de fondo
// se para: nada suena en pausa. Lo que se mantiene es la sesión
// multimedia declarada en pausa, con título y posición, reafirmada en
// el intervalo de abajo durante un rato: si la sesión se borra o queda
// en «none», al cabo de un rato Android la da por muerta y el play de
// los auriculares ya no llega a la página. Pasado ese tiempo se suelta
// sola. Si Android mata Brave en segundo plano, la sesión se pierde
// igualmente y tocará abrir la página.
let temporizadorFondo = null;
let sesionPausadaHasta = 0;
let momentoPausaSesion = 0;
// Cuándo se ocultó la página (pantalla apagada o salir de Brave):
// sirve para distinguir la pausa automática de ese momento de una
// pausa que llega mucho después, ya en fondo (ver onStateChange).
let momentoOcultacion = 0;
function mantenerSesionEnPausa() {{
  momentoPausaSesion = Date.now();
  sesionPausadaHasta = Date.now() + 45 * 60 * 1000;
  pararFondo();
  clearTimeout(temporizadorFondo);
  temporizadorFondo = setTimeout(() => {{
    sesionPausadaHasta = 0;
    pararFondo();
    if ("mediaSession" in navigator) {{
      try {{ navigator.mediaSession.playbackState = "none"; }}
      catch (e) {{}}
    }}
  }}, 45 * 60 * 1000);
}}
function cancelarSesionEnPausa() {{
  clearTimeout(temporizadorFondo);
  temporizadorFondo = null;
  sesionPausadaHasta = 0;
}}
// Posición y duración para los controles del sistema. En pausa se
// anuncia igual, para que la pantalla de bloqueo enseñe el punto por
// el que iba y no dé la sesión por terminada.
function posicionSesion(t) {{
  if (!("mediaSession" in navigator) ||
      !navigator.mediaSession.setPositionState) return;
  if (!t._reproductor || !t._reproductor.getDuration) return;
  try {{
    const duracion = t._reproductor.getDuration() || 0;
    if (!duracion) return;
    navigator.mediaSession.setPositionState({{
      duration: duracion,
      position: Math.min(t._reproductor.getCurrentTime() || 0, duracion),
      playbackRate: t._reproductor.getPlaybackRate
        ? t._reproductor.getPlaybackRate() : 1
    }});
  }} catch (e) {{}}
}}
function sesionMultimedia(t, estado) {{
  if (!("mediaSession" in navigator)) return;
  try {{
    navigator.mediaSession.metadata = new MediaMetadata({{
      title: t.querySelector("h2").textContent,
      artist: t.dataset.canal,
      artwork: [{{ src: "https://i.ytimg.com/vi/" + t.dataset.id +
                        "/hqdefault.jpg",
                   sizes: "480x360", type: "image/jpeg" }}]
    }});
    navigator.mediaSession.playbackState = estado;
    navigator.mediaSession.setActionHandler("play", () => {{
      t._pausaManual = false; t._pausadoPorUsuario = false;
      t._pausadoPorCambio = false;
      // Reanudando con la pantalla apagada: si YouTube pausa nada más
      // arrancar, es su pausa automática por estar en fondo y se le
      // pide seguir (ver onStateChange), no una pausa externa.
      t._reanudarHasta = Date.now() + 4000;
      cancelarSesionEnPausa();
      mantenerFondo();
      navigator.mediaSession.playbackState = "playing";
      if (t._reproductor && t._reproductor.playVideo) {{
        t._reproductor.playVideo();
        // Tras un rato en pausa con la pantalla apagada, el primer
        // play a veces no arranca el reproductor: se reintenta un par
        // de veces si sigue sin sonar (y no se ha vuelto a pausar).
        [900, 2500].forEach(espera => setTimeout(() => {{
          if (!t._pausaManual && tarjetaReproduciendo === t &&
              t._reproductor && t._reproductor.getPlayerState &&
              window.YT &&
              t._reproductor.getPlayerState() !==
                YT.PlayerState.PLAYING &&
              t._reproductor.getPlayerState() !==
                YT.PlayerState.BUFFERING)
            t._reproductor.playVideo();
        }}, espera));
      }}
    }});
    navigator.mediaSession.setActionHandler("pause", () => {{
      t._pausaManual = true; t._pausadoPorUsuario = true;
      t._esperandoArranque = false;
      if (t._reproductor && t._reproductor.pauseVideo)
        t._reproductor.pauseVideo();
      navigator.mediaSession.playbackState = "paused";
      posicionSesion(t);
      mantenerSesionEnPausa();
    }});
    navigator.mediaSession.setActionHandler("stop", () => {{
      t._pausaManual = true; t._pausadoPorUsuario = true;
      t._esperandoArranque = false;
      if (t._reproductor && t._reproductor.pauseVideo)
        t._reproductor.pauseVideo();
      cancelarSesionEnPausa();
      pararFondo();
      navigator.mediaSession.playbackState = "none";
    }});
    // Avanzar y retroceder segundos, como la doble pulsación en
    // la pantalla de YouTube, no cambiar de vídeo. La pantalla
    // de bloqueo manda seekbackward/seekforward y se traduce a
    // saltar 10 segundos (o los que pida el sistema); los
    // auriculares van aparte, ver nexttrack/previoustrack.
    const saltar = segundos => {{
      if (!t._reproductor || !t._reproductor.seekTo ||
          !t._reproductor.getCurrentTime) return;
      const duracion = t._reproductor.getDuration
        ? t._reproductor.getDuration() || 0 : 0;
      let destino = t._reproductor.getCurrentTime() + segundos;
      if (destino < 0) destino = 0;
      if (duracion && destino > duracion) destino = duracion;
      t._reproductor.seekTo(destino, true);
      guardarPunto(t.dataset.id, destino, duracion);
      posicionSesion(t);
    }};
    navigator.mediaSession.setActionHandler("seekbackward",
      detalles => saltar(-((detalles && detalles.seekOffset) || 10)));
    navigator.mediaSession.setActionHandler("seekforward",
      detalles => saltar((detalles && detalles.seekOffset) || 10));
    // En los auriculares de Xabi la doble pulsación es
    // play/reanudar y la triple es avanzar: Android traduce la
    // doble a «siguiente pista» y la triple a «pista anterior»,
    // así que aquí «siguiente pista» reanuda y «pista anterior»
    // avanza 10 segundos. Retroceder queda en los botones de la
    // pantalla de bloqueo (seekbackward, arriba).
    navigator.mediaSession.setActionHandler("nexttrack", () => {{
      t._pausaManual = false; t._pausadoPorUsuario = false;
      t._pausadoPorCambio = false;
      t._reanudarHasta = Date.now() + 4000;
      cancelarSesionEnPausa();
      mantenerFondo();
      if ("mediaSession" in navigator)
        navigator.mediaSession.playbackState = "playing";
      if (t._reproductor && t._reproductor.playVideo)
        t._reproductor.playVideo();
    }});
    navigator.mediaSession.setActionHandler("previoustrack",
      () => saltar(10));
    navigator.mediaSession.setActionHandler("seekto", detalles => {{
      if (detalles && typeof detalles.seekTime === "number" &&
          t._reproductor && t._reproductor.seekTo) {{
        t._reproductor.seekTo(detalles.seekTime, true);
        guardarPunto(t.dataset.id, detalles.seekTime,
          t._reproductor.getDuration
            ? t._reproductor.getDuration() || 0 : 0);
        posicionSesion(t);
      }}
    }});
  }} catch (e) {{}}
}}
// Pausa como si la hubiera pedido el usuario: no se reanuda sola, el
// audio de fondo se para y la sesión queda declarada en pausa para
// poder seguir con el play de los auriculares o la pantalla de
// bloqueo. La usan la desconexión de auriculares y la parada del
// audio de fondo por el sistema.
function pausarComoManual(t) {{
  t._pausaManual = true;
  t._pausadoPorUsuario = true;
  t._esperandoArranque = false;
  t._intentosFondo = 99;
  if (t._reproductor && t._reproductor.pauseVideo)
    t._reproductor.pauseVideo();
  sesionMultimedia(t, "paused");
  posicionSesion(t);
  mantenerSesionEnPausa();
}}
function intentarSeguirEnFondo(t) {{
  t._intentosFondo = (t._intentosFondo || 0) + 1;
  // Al vídeo que encadena tras terminar otro se le insiste más: aún
  // no ha sonado y YouTube puede tardar en dejarlo arrancar en fondo.
  if (t._intentosFondo > (t._esperandoArranque ? 20 : 5)) {{
    // YouTube no deja seguir en fondo: la sesión queda en pausa, viva,
    // para poder reanudar con el play de los auriculares.
    sesionMultimedia(t, "paused");
    posicionSesion(t);
    mantenerSesionEnPausa();
    return;
  }}
  setTimeout(() => {{
    if (document.hidden && tarjetaReproduciendo === t &&
        !t._pausaManual && t._reproductor &&
        t._reproductor.getPlayerState &&
        [-1, YT.PlayerState.PAUSED, YT.PlayerState.CUED]
          .includes(t._reproductor.getPlayerState())) {{
      if (t._esperandoArranque && t._reproductor.mute) {{
        t._silenciadoParaArrancar = true;
        t._reproductor.mute();
      }}
      t._reproductor.playVideo();
    }}
  }}, 600);
}}

let apiLista = null;
function cargarApi() {{
  if (!apiLista) apiLista = new Promise(resolver => {{
    if (window.YT && YT.Player) return resolver();
    window.onYouTubeIframeAPIReady = resolver;
    const guion = document.createElement("script");
    guion.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(guion);
  }});
  return apiLista;
}}

// Solo suena un vídeo: si uno empieza a sonar por cualquier vía
// (pinchando su miniatura, desde los controles de YouTube de un
// reproductor ya creado o desde la pantalla de bloqueo), cualquier
// otro que estuviera sonando se pausa sin perder su punto.
function soloSuena(t) {{
  document.querySelectorAll(".video").forEach(o => {{
    if (o === t) return;
    o.classList.remove("reproduciendo");
    if (o._reproductor && o._reproductor.pauseVideo &&
        o._reproductor.getPlayerState && window.YT &&
        o._reproductor.getPlayerState() === YT.PlayerState.PLAYING) {{
      o._pausadoPorCambio = true;
      o._reproductor.pauseVideo();
    }}
  }});
  t.classList.add("reproduciendo");
  tarjetaReproduciendo = t;
  if (t._reproductor) reproductor = t._reproductor;
}}

// El siguiente vídeo sin ver tras t en el orden en que se ve la
// lista (el orden se cambia con style.order, sin mover las tarjetas),
// respetando el canal elegido. Los ya vistos se saltan.
function siguienteSinVer(t) {{
  const tarjetas = [...document.querySelectorAll(".video")]
    .map((c, i) => [parseInt(c.style.order || "0", 10), i, c])
    .sort((a, b) => a[0] - b[0] || a[1] - b[1])
    .map(x => x[2]);
  const desde = tarjetas.indexOf(t);
  for (let i = desde + 1; i < tarjetas.length; i++) {{
    const c = tarjetas[i];
    if (vistos.has(c.dataset.id)) continue;
    if (selectorCanal.value !== "" &&
        c.dataset.canal !== selectorCanal.value) continue;
    return c;
  }}
  return null;
}}

// Con forzar (el salto automático al siguiente al terminar un
// vídeo), el vídeo se pone a sonar aunque antes se hubiera pausado
// a mano o ya hubiera llegado a su final en una reproducción
// anterior: la opción de seguir con el siguiente manda.
// Al acabar un vídeo de forma natural: se marca visto y, con
// «Reproducir siguiente», se pone el siguiente sin ver. Lo llama el
// evento de fin del reproductor, la comprobación periódica y un
// temporizador puesto para cuando debería terminar, porque con la
// ventana oculta o la pantalla apagada ese evento a veces no llega
// y el encadenado se quedaba sin hacer hasta volver a la página.
function alTerminar(t) {{
  if (t._avanceHecho) return;
  t._avanceHecho = true;
  t._sonando = false;
  clearTimeout(t._temporizadorFin);
  borrarPunto(t.dataset.id); vistos.add(t.dataset.id); guardar();
  const proximo = siguiente.checked && tarjetaReproduciendo === t
    ? siguienteSinVer(t) : null;
  if (proximo) {{
    reproducir(proximo, true);
    // Si el que termina estaba en mini, el mini pasa al que empieza.
    if (t.classList.contains("en-mini")) {{
      t.classList.remove("en-mini"); t.style.paddingTop = "";
      t.querySelector(".pip").textContent = "Mini";
      // El hueco que deja la caja en su tarjeta: ancho de la
      // tarjeta por 9/16 (vale también en pantalla completa).
      proximo.style.paddingTop = (proximo.clientWidth * 9 / 16) + "px";
      proximo.classList.add("en-mini");
      proximo.querySelector(".pip").textContent = "Cerrar mini";
    }}
    if (document.fullscreenElement) {{
      const miniProximo = proximo.querySelector(".mini");
      if (miniProximo.requestFullscreen) {{
        const promesa = miniProximo.requestFullscreen();
        if (promesa && promesa.catch) promesa.catch(() => {{}});
      }}
    }} else if (!document.hidden)
      proximo.scrollIntoView({{block: "center", behavior: "smooth"}});
  }} else if (tarjetaReproduciendo === t) {{
    cancelarSesionEnPausa();
    pararFondo();
    sesionMultimedia(t, "none");
  }}
}}

// Temporizador de fin: mientras un vídeo suena se programa para el
// momento en que debería terminar (posición y velocidad actuales;
// la comprobación periódica lo reprograma, así que buscar o cambiar
// la velocidad lo ajusta). Si llega ese momento y el evento de fin
// no ha llegado —ventana oculta, pantalla apagada—, se encadena
// desde aquí. No actúa si el vídeo se pausó a mano o por fuera antes
// de llegar al final: entonces ni marca visto ni salta.
function programarFin(t) {{
  clearTimeout(t._temporizadorFin);
  if (!t._reproductor || !t._reproductor.getDuration) return;
  try {{
    const duracion = t._reproductor.getDuration() || 0;
    if (!duracion) return;
    const velocidad = t._reproductor.getPlaybackRate
      ? t._reproductor.getPlaybackRate() || 1 : 1;
    const restante = (duracion - (t._reproductor.getCurrentTime() || 0)) /
      velocidad;
    if (restante <= 0) return;
    t._temporizadorFin = setTimeout(() => {{
      if (tarjetaReproduciendo !== t || t._pausaManual ||
          t._pausadoPorUsuario || !t._reproductor ||
          !t._reproductor.getPlayerState || !window.YT) return;
      const estado = t._reproductor.getPlayerState();
      const dur = t._reproductor.getDuration() || 0;
      const posicion = t._reproductor.getCurrentTime() || 0;
      if (estado === YT.PlayerState.ENDED ||
          (dur > 0 && posicion >= dur - 1) ||
          // Sin aviso de pausa y ya pasó el tiempo que quedaba: el
          // vídeo terminó aunque el reproductor no lo haya contado.
          (t._sonando && estado !== YT.PlayerState.PAUSED))
        alTerminar(t);
      else if (estado === YT.PlayerState.PLAYING ||
               estado === YT.PlayerState.BUFFERING)
        programarFin(t);
    }}, restante * 1000 + 2000);
  }} catch (e) {{}}
}}

// Con «Reproducir siguiente», el reproductor del siguiente vídeo sin
// ver se crea ya mientras suena el actual, sin reproducirlo. Así, al
// terminar, solo hay que darle al play a un reproductor que ya
// existe: crear uno nuevo con la ventana oculta o la pantalla
// apagada puede quedar diferido o en pausa hasta volver a la página,
// y el encadenado no sonaba.
function prepararSiguiente(t) {{
  if (!siguiente.checked) return;
  const proximo = siguienteSinVer(t);
  if (proximo && !proximo.querySelector(".mini").querySelector("iframe")) {{
    proximo._preparado = true;
    crearReproductor(proximo);
  }}
}}

// Pie de controles fijo al pie de la página: vídeo anterior y
// siguiente en la lista tal como se ve (canal y orden elegidos),
// retroceder y avanzar 10 segundos, y play/pausa en un solo botón
// que cambia según esté sonando o no.
const pie = document.getElementById("pie");
const piePlay = document.getElementById("pie-play");
const pieTitulo = document.getElementById("pie-titulo");
const pieAnterior = document.getElementById("pie-anterior");
const pieSiguiente = document.getElementById("pie-siguiente");
function tarjetasEnOrden() {{
  return [...document.querySelectorAll(".video")]
    .map((c, i) => [parseInt(c.style.order || "0", 10), i, c])
    .sort((a, b) => a[0] - b[0] || a[1] - b[1])
    .map(x => x[2])
    .filter(c => c.offsetParent !== null ||
                 c === tarjetaReproduciendo);
}}
function vecino(delta) {{
  const tarjetas = tarjetasEnOrden();
  const i = tarjetas.indexOf(tarjetaReproduciendo);
  return i < 0 ? null : (tarjetas[i + delta] || null);
}}
function pintarPlayPie(sonando) {{
  piePlay.textContent = sonando ? "⏸" : "▶";
  piePlay.title = sonando ? "Pausar" : "Reproducir";
  piePlay.setAttribute("aria-label", sonando ? "Pausar" : "Reproducir");
}}
function actualizarPie() {{
  const t = tarjetaReproduciendo;
  document.body.classList.toggle("con-pie", !!t);
  if (!t) return;
  pieTitulo.textContent = t.querySelector("h2").textContent;
  // Cargando también cuenta como sonando: el botón debe ofrecer
  // pausar, no volver a dar al play. Y si el reproductor aún se
  // está creando, manda la intención: sonará salvo pausa a mano.
  const estado = t._reproductor && t._reproductor.getPlayerState &&
    window.YT ? t._reproductor.getPlayerState() : null;
  const sonando = estado !== null
    ? estado === YT.PlayerState.PLAYING ||
      estado === YT.PlayerState.BUFFERING
    : !t._pausadoPorUsuario;
  pintarPlayPie(sonando);
  pieAnterior.disabled = !vecino(-1);
  pieSiguiente.disabled = !vecino(1);
}}
function saltarPie(segundos) {{
  const t = tarjetaReproduciendo;
  if (!t || !t._reproductor || !t._reproductor.seekTo) return;
  const duracion = t._reproductor.getDuration
    ? t._reproductor.getDuration() || 0 : 0;
  let destino = (t._reproductor.getCurrentTime
    ? t._reproductor.getCurrentTime() : 0) + segundos;
  if (destino < 0) destino = 0;
  if (duracion && destino > duracion) destino = duracion;
  t._reproductor.seekTo(destino, true);
  guardarPunto(t.dataset.id, destino, duracion);
}}
piePlay.addEventListener("click", () => {{
  const t = tarjetaReproduciendo;
  if (!t) return;
  if (!t._reproductor) {{
    // El reproductor aún se está creando: se anota la intención y
    // su onReady la respeta (no arranca si se pausó desde el pie).
    t._pausadoPorUsuario = !t._pausadoPorUsuario;
    t._pausaManual = t._pausadoPorUsuario;
    pintarPlayPie(!t._pausadoPorUsuario);
    return;
  }}
  const estado = t._reproductor.getPlayerState && window.YT
    ? t._reproductor.getPlayerState() : null;
  const sonando = estado === YT.PlayerState.PLAYING ||
    estado === YT.PlayerState.BUFFERING;
  if (sonando) {{
    t._pausaManual = true; t._pausadoPorUsuario = true;
    t._esperandoArranque = false;
    t._reproductor.pauseVideo();
    pintarPlayPie(false);
  }} else {{
    t._pausaManual = false; t._pausadoPorUsuario = false;
    t._pausadoPorCambio = false;
    t._reanudarHasta = Date.now() + 4000;
    cancelarSesionEnPausa();
    mantenerFondo();
    // Si ya había terminado, vuelve al punto guardado o al principio.
    if (estado === YT.PlayerState.ENDED && t._reproductor.seekTo)
      t._reproductor.seekTo(Math.floor(puntos[t.dataset.id] || 0), true);
    t._reproductor.playVideo();
    pintarPlayPie(true);
  }}
}});
document.getElementById("pie-retroceder")
  .addEventListener("click", () => saltarPie(-10));
document.getElementById("pie-avanzar")
  .addEventListener("click", () => saltarPie(10));
pieAnterior.addEventListener("click", () => {{
  const v = vecino(-1);
  if (v) {{ reproducir(v, true);
           v.scrollIntoView({{block: "center"}}); }}
}});
pieSiguiente.addEventListener("click", () => {{
  const v = vecino(1);
  if (v) {{ reproducir(v, true);
           v.scrollIntoView({{block: "center"}}); }}
}});

function reproducir(t, forzar) {{
  const id = t.dataset.id;
  if (forzar) {{ t._pausadoPorUsuario = false; t._pausaManual = false;
                 t._avanceHecho = false;
                 // Si YouTube pausa el vídeo que encadena por estar
                 // en fondo, que se trate como pausa automática y se
                 // le pida seguir, igual que al reanudar con los
                 // auriculares. _esperandoArranque distingue ese
                 // arranque (aún no ha sonado) de una pausa externa
                 // posterior, que sí se respeta.
                 t._esperandoArranque = true;
                 // Sin caducidad corta: con la pantalla apagada el
                 // arranque puede tardar en ser aceptado, y a los
                 // 20 segundos se dejaba de insistir y el siguiente
                 // solo empezaba al encender la pantalla. Se insiste
                 // mientras la página siga en fondo y nadie pause;
                 // apagar los auriculares lo cancela (ver el aviso
                 // de pausa del audio de fondo).
                 t._reanudarHasta = Date.now() + 10 * 60 * 1000; }}
  cancelarSesionEnPausa();
  // Solo suena un vídeo a la vez: al poner otro, el anterior se pausa
  // (sin perder el punto por el que iba).
  if (tarjetaReproduciendo && tarjetaReproduciendo !== t &&
      tarjetaReproduciendo._reproductor &&
      tarjetaReproduciendo._reproductor.pauseVideo) {{
    tarjetaReproduciendo._reproductor.pauseVideo();
    tarjetaReproduciendo._pausadoPorCambio = true;
  }}
  document.querySelectorAll(".video.reproduciendo").forEach(o =>
    o.classList.remove("reproduciendo"));
  t.classList.add("reproduciendo");
  tarjetaReproduciendo = t;
  actualizarPie();
  // No se marca como visto al empezar: solo cuando el vídeo llega al
  // final (ver onStateChange). Si se deja a medias, sigue contando
  // como sin ver y reaparece aunque esté activado ocultar reproducidos.
  const mini = t.querySelector(".mini");
  if (mini.querySelector("iframe")) {{
    // Ya tenía reproductor: si lo pausamos al cambiar a otro vídeo, se
    // reanuda donde iba y a la velocidad elegida; si ya sonaba (botón de
    // pantalla completa), no se toca.
    reproductor = t._reproductor || null;
    if ((t._pausadoPorCambio || t._preparado || forzar) && reproductor &&
        reproductor.playVideo) {{
      t._pausadoPorCambio = false;
      t._preparado = false;
      aplicarVelocidad(reproductor);
      mantenerFondo();
      // Si ya había llegado a su final antes, se vuelve al punto
      // guardado (o al principio) para que suene de verdad.
      try {{
        if (reproductor.getPlayerState &&
            reproductor.getPlayerState() === YT.PlayerState.ENDED &&
            reproductor.seekTo)
          reproductor.seekTo(Math.floor(puntos[id] || 0), true);
      }} catch (e) {{}}
      // Encadenando con la pantalla apagada, el play con sonido
      // puede quedar bloqueado hasta volver a la página: se arranca
      // silenciado, que sí se acepta en fondo, y se quita el
      // silencio en cuanto suena (ver PLAYING).
      if (forzar && document.hidden && reproductor.mute) {{
        t._silenciadoParaArrancar = true;
        reproductor.mute();
      }}
      reproductor.playVideo();
    }}
    return;
  }}
  mantenerFondo();
  crearReproductor(t);
}}

// Crea el reproductor de una tarjeta sin ponerla a sonar: si es la
// que está en reproducción, su onReady le da al play; si es el
// siguiente preparado, queda en pausa esperando su turno.
function crearReproductor(t) {{
  const id = t.dataset.id;
  const mini = t.querySelector(".mini");
  if (mini.querySelector("iframe")) return;
  mini.innerHTML = '<div id="reproductor-' + id + '"></div>';
  // Vaciar la caja se llevó la ✕ del mini reproductor: se repone.
  if (t._cerrarMini) mini.appendChild(t._cerrarMini);
  cargarApi().then(() => {{
    if (t._reproductor) return;
    t._reproductor = new YT.Player("reproductor-" + id, {{
      host: "https://www.youtube.com",
      videoId: id,
      playerVars: {{ autoplay: 0, rel: 0, start: Math.floor(puntos[id] || 0) }},
      events: {{ onReady: e => {{
        aplicarVelocidad(e.target);
        if (tarjetaReproduciendo === t && !t._pausadoPorUsuario) {{
          // Encadenando en fondo sin reproductor previo: también
          // arranca silenciado y se desilencia al sonar.
          if (t._esperandoArranque && document.hidden && e.target.mute) {{
            t._silenciadoParaArrancar = true;
            e.target.mute();
          }}
          e.target.playVideo();
        }}
        else if (tarjetaReproduciendo !== t) {{
          e.target.pauseVideo(); t._pausadoPorCambio = true;
        }}
      }}, onStateChange: e => {{
        // Solo al llegar al final se marca como visto. La tarjeta en
        // reproducción no desaparece en ese momento aunque esté
        // activado ocultar reproducidos; se ocultará al poner otro
        // vídeo o recargar la página.
        if (e.data === YT.PlayerState.PLAYING) {{
          soloSuena(t);
          t._pausadoPorUsuario = false;
          t._pausaManual = false;
          t._sonando = true;
          t._intentosFondo = 0;
          t._esperandoArranque = false;
          t._cargandoDesde = 0;
          t._avanceHecho = false;
          if (t._silenciadoParaArrancar) {{
            t._silenciadoParaArrancar = false;
            if (e.target.unMute) e.target.unMute();
          }}
          // Al reanudar tras una pausa YouTube a veces vuelve a 1x:
          // la velocidad del selector se reaplica en cuanto suena.
          aplicarVelocidad(e.target);
          anotarDuracion(id, e.target.getDuration());
          cancelarSesionEnPausa();
          mantenerFondo();
          sesionMultimedia(t, "playing");
          programarFin(t);
          prepararSiguiente(t);
        }}
        if (e.data === YT.PlayerState.PAUSED) {{
          const estabaSonando = t._sonando;
          t._sonando = false;
          guardarPunto(id, e.target.getCurrentTime(), e.target.getDuration());
          // Solo se intenta seguir en fondo si la pausa llega justo
          // al ocultarse la página o justo al reanudar con la
          // pantalla apagada: es la pausa automática de YouTube por
          // estar en fondo. Si llega con la página oculta desde hace
          // rato, es una pausa externa —apagar o desconectar los
          // auriculares, una llamada— y resucitarla haría que el
          // vídeo siguiera por el altavoz del móvil: se respeta como
          // pausa manual y la sesión queda en pausa, sin reanudar
          // sola.
          const recienOculta = Date.now() - momentoOcultacion < 4000;
          const reanudando = Date.now() < (t._reanudarHasta || 0);
          // El vídeo que encadena tras terminar otro aún no ha
          // sonado cuando YouTube lo pausa por estar en fondo:
          // también es pausa automática y se le pide seguir. Una
          // pausa externa posterior ya lo encuentra sonando y con
          // la página oculta desde hace rato, y se respeta.
          const arranque = t._esperandoArranque && reanudando;
          if (estabaSonando && tarjetaReproduciendo === t &&
              e.target.getDuration && e.target.getDuration() > 0 &&
              e.target.getCurrentTime() >= e.target.getDuration() - 1) {{
            // Pausa justo al llegar al final, sin aviso de fin: con
            // la pantalla apagada YouTube a veces pausa en vez de
            // dar el vídeo por terminado, y tratarla como pausa
            // externa paraba el audio de fondo y el encadenado no
            // llegaba hasta encender la pantalla. Es el final.
            alTerminar(t);
          }} else if (document.hidden &&
              tarjetaReproduciendo === t && !t._pausaManual &&
              !t._pausadoPorCambio &&
              ((estabaSonando && (recienOculta || reanudando)) ||
               arranque)) {{
            sesionMultimedia(t, "playing");
            intentarSeguirEnFondo(t);
          }} else {{
            if (!t._pausadoPorCambio) {{
              t._pausadoPorUsuario = true;
              if (document.hidden && estabaSonando)
                t._pausaManual = true;
            }}
            if (tarjetaReproduciendo === t) {{
              sesionMultimedia(t, "paused");
              posicionSesion(t);
              mantenerSesionEnPausa();
            }}
          }}
        }}
        if (e.data === YT.PlayerState.ENDED) alTerminar(t);
        // El play/pausa del pie cambia en el acto, también si la
        // pausa o la reanudación vienen de YouTube o los auriculares.
        actualizarPie();
      }}, onPlaybackRateChange: e => {{
        // Si el reproductor cambia la velocidad por su cuenta (al
        // reanudar, al cambiar de calidad...), vuelve la del selector.
        aplicarVelocidad(e.target);
      }} }}
    }});
    if (tarjetaReproduciendo === t) reproductor = t._reproductor;
  }});
}}

document.querySelectorAll(".video").forEach(t => {{
  const id = t.dataset.id;
  t.querySelector(".mini").addEventListener("click", () => reproducir(t));
  t.querySelector(".visto-btn").addEventListener("click", () => {{
    if (vistos.has(id)) vistos.delete(id);
    else {{ vistos.add(id); borrarPunto(id); }}
    guardar();
  }});
  t.querySelector(".completa").addEventListener("click", () => {{
    reproducir(t);
    const mini = t.querySelector(".mini");
    if (mini.requestFullscreen) mini.requestFullscreen();
  }});
  // Mini reproductor flotante: solo uno a la vez. Al fijar la caja
  // en la esquina, la tarjeta conserva su hueco con un relleno
  // superior de la misma altura, para que la lista no salte.
  const botonMini = t.querySelector(".pip");
  const cerrarMini = document.createElement("button");
  cerrarMini.type = "button";
  cerrarMini.className = "cerrar-mini";
  cerrarMini.textContent = "✕";
  cerrarMini.title = "Cerrar el mini reproductor";
  cerrarMini.setAttribute("aria-label", "Cerrar el mini reproductor");
  t._cerrarMini = cerrarMini;
  t.querySelector(".mini").appendChild(cerrarMini);
  function ponerMini(activo) {{
    const mini = t.querySelector(".mini");
    if (activo) {{
      document.querySelectorAll(".video.en-mini").forEach(o => {{
        if (o !== t) {{
          o.classList.remove("en-mini");
          o.style.paddingTop = "";
          o.querySelector(".pip").textContent = "Mini";
        }}
      }});
      reproducir(t);
      t.style.paddingTop = mini.offsetHeight + "px";
      t.classList.add("en-mini");
      botonMini.textContent = "Cerrar mini";
    }} else {{
      t.classList.remove("en-mini");
      t.style.paddingTop = "";
      botonMini.textContent = "Mini";
    }}
  }}
  botonMini.addEventListener("click",
    () => ponerMini(!t.classList.contains("en-mini")));
  cerrarMini.addEventListener("click", e => {{
    e.stopPropagation();
    ponerMini(false);
  }});
  t.querySelector(".en-youtube").addEventListener("click", () => {{
    // En la página de YouTube la reproducción en segundo plano de
    // Brave sí funciona con la pantalla apagada. Se guarda el punto
    // antes de salir y se abre ahí mismo; al volver con «atrás» la
    // página sigue como estaba.
    if (tarjetaReproduciendo === t) guardarPuntoActual();
    const punto = Math.floor(puntos[id] || 0);
    location.href = "https://www.youtube.com/watch?v=" + id +
      (punto > 10 ? "&t=" + punto + "s" : "");
  }});
}});
const botonOrden = document.getElementById("orden");
let inverso = localStorage.getItem("orden-inverso") === "1";
function aplicarOrden() {{
  // Sin mover las tarjetas en el documento: moverlas recargaba el
  // reproductor y un vídeo pausado se ponía a sonar desde el principio.
  // Con la propiedad order solo cambia el orden visual.
  document.querySelectorAll(".video").forEach((t, i) => {{
    t.style.order = inverso ? -i : i;
  }});
  botonOrden.textContent = inverso ? "Orden ↓" : "Orden ↑";
  botonOrden.title = inverso ? "Orden: antiguos primero"
                             : "Orden: recientes primero";
  actualizarPie();
}}
if (inverso) aplicarOrden();
botonOrden.addEventListener("click", () => {{
  inverso = !inverso;
  localStorage.setItem("orden-inverso", inverso ? "1" : "0");
  aplicarOrden();
}});
// Mientras suena un vídeo, su punto se guarda cada 5 segundos, y
// también al salir de la página o recargarla, para no perderlo.
function guardarPuntoActual() {{
  const t = tarjetaReproduciendo;
  if (t && t._reproductor && t._reproductor.getCurrentTime) {{
    try {{
      guardarPunto(t.dataset.id, t._reproductor.getCurrentTime(),
                   t._reproductor.getDuration());
    }} catch (e) {{}}
  }}
}}
function barrido() {{
  actualizarPie();
  const t = tarjetaReproduciendo;
  if (t) soloSuena(t);
  const estado = t && t._reproductor && t._reproductor.getPlayerState &&
    window.YT ? t._reproductor.getPlayerState() : null;
  if (t && t._esperandoArranque &&
      ((window.YT && estado === YT.PlayerState.PLAYING) ||
       Date.now() > (t._reanudarHasta || 0)))
    t._esperandoArranque = false;
  if (t && estado !== null && !t._esperandoArranque &&
      (estado === YT.PlayerState.ENDED ||
       (t._sonando && t._reproductor.getDuration &&
        t._reproductor.getDuration() > 0 &&
        t._reproductor.getCurrentTime() >=
          t._reproductor.getDuration() - 1 &&
        estado !== YT.PlayerState.PLAYING &&
        estado !== YT.PlayerState.BUFFERING))) {{
    // El evento de fin no llegó (ventana oculta, pantalla apagada):
    // el vídeo ya terminó según su estado o su posición, así que se
    // marca visto y, con la opción activada, se encadena desde aquí.
    alTerminar(t);
  }} else if (t && t._esperandoArranque && !t._pausaManual &&
      window.YT &&
      [-1, YT.PlayerState.PAUSED, YT.PlayerState.CUED,
       YT.PlayerState.BUFFERING].includes(estado)) {{
    // El vídeo que encadenó sigue sin arrancar en fondo: se le pide
    // otra vez, silenciado, hasta que suene o pase la ventana de
    // arranque. Si lleva un rato cargando sin sonar, también se le
    // vuelve a pedir, por si quedó atascado en ese estado.
    if (estado === YT.PlayerState.BUFFERING) {{
      if (!t._cargandoDesde) t._cargandoDesde = Date.now();
      if (Date.now() - t._cargandoDesde < 15000) return;
      t._cargandoDesde = Date.now();
    }} else t._cargandoDesde = 0;
    if (t._reproductor.mute) {{
      t._silenciadoParaArrancar = true;
      t._reproductor.mute();
    }}
    t._reproductor.playVideo();
  }} else if (t && window.YT && estado === YT.PlayerState.PLAYING &&
      t._reproductor.getDuration && t._reproductor.getDuration() > 0 &&
      t._reproductor.getCurrentTime() >=
        t._reproductor.getDuration() - 1 &&
      t._posicionEstancada === t._reproductor.getCurrentTime()) {{
    // Dice que suena pero la posición no avanza y está al final:
    // terminó y el aviso de fin no llegó (pantalla apagada).
    alTerminar(t);
  }} else if (t && window.YT && estado === YT.PlayerState.PLAYING) {{
    t._posicionEstancada = t._reproductor.getCurrentTime
      ? t._reproductor.getCurrentTime() : null;
    guardarPuntoActual();
    aplicarVelocidad(t._reproductor);
    posicionSesion(t);
    programarFin(t);
    prepararSiguiente(t);
  }} else if (t && sesionPausadaHasta > Date.now() &&
             "mediaSession" in navigator) {{
    // Sesión declarada en pausa, sin audio sonando: se reafirma el
    // estado y la posición ante el sistema, para que no la dé por
    // muerta ni por terminada y el play de los auriculares siga
    // llegando aquí.
    try {{ navigator.mediaSession.playbackState = "paused"; }}
    catch (e) {{}}
    posicionSesion(t);
  }}
}}
setInterval(barrido, 5000);
// Con la pantalla apagada los temporizadores pueden quedar
// estrangulados o congelados hasta volver a la página, y entonces
// el fin del vídeo no se detectaba y el siguiente solo empezaba al
// encenderla. El audio de fondo, en cambio, sigue sonando y avisa
// de su avance: ese aviso impulsa el mismo barrido cada segundo.
let ultimoBarridoAudio = 0;
audioFondo.addEventListener("timeupdate", () => {{
  const ahora = Date.now();
  if (ahora - ultimoBarridoAudio < 1000) return;
  ultimoBarridoAudio = ahora;
  barrido();
}});
// Al apagar o desconectar los auriculares Bluetooth, Android pasa el
// sonido al altavoz y el vídeo seguiría sonando por ahí. La página no
// recibe un aviso directo, pero sí el cambio de dispositivos de audio:
// si desaparece una salida mientras un vídeo suena, se pausa como si
// la pausa fuera manual (sesión en pausa, sin reanudar solo). Sin
// permiso de micrófono, Brave puede enumerar solo la salida por
// defecto y la desaparición no se ve en la lista; en ese caso, con la
// pantalla apagada, cualquier cambio de dispositivos mientras suena
// se toma por desconexión de auriculares. Con la página visible no:
// conectar unos auriculares viendo el vídeo no debe pausarlo.
let salidasAudio = null;
function salidasActuales() {{
  if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices)
    return Promise.resolve(null);
  return navigator.mediaDevices.enumerateDevices()
    .then(ds => ds.filter(d => d.kind === "audiooutput")
                  .map(d => d.deviceId || ""))
    .catch(() => null);
}}
salidasActuales().then(ids => {{ salidasAudio = ids; }});
if (navigator.mediaDevices && navigator.mediaDevices.addEventListener)
  navigator.mediaDevices.addEventListener("devicechange", () => {{
    salidasActuales().then(ids => {{
      const antes = salidasAudio;
      salidasAudio = ids;
      const t = tarjetaReproduciendo;
      if (!t || !t._reproductor || !t._reproductor.getPlayerState ||
          !window.YT ||
          t._reproductor.getPlayerState() !== YT.PlayerState.PLAYING)
        return;
      const desaparecio = antes !== null && ids !== null &&
        (ids.length < antes.length ||
         antes.some(id => id && !ids.includes(id)));
      const sinInfo = antes === null || ids === null ||
        antes.length <= 1 || ids.length <= 1;
      if (desaparecio || (sinInfo && document.hidden))
        pausarComoManual(t);
    }});
  }});
window.addEventListener("pagehide", guardarPuntoActual);
document.addEventListener("visibilitychange", () => {{
  if (document.hidden) {{
    momentoOcultacion = Date.now();
    guardarPuntoActual();
  }}
}});
// Medidor de duraciones: un reproductor oculto que prepara (sin
// reproducir) los vídeos cuya duración aún no se conoce, uno a uno,
// y anota cuánto duran. Con la caché de arriba, en visitas siguientes
// solo pregunta por los vídeos nuevos.
function medirDuraciones() {{
  const pendientes = [...document.querySelectorAll(".video")]
    .map(t => t.dataset.id).filter(id => !duraciones[id]);
  if (!pendientes.length) return;
  const hueco = document.createElement("div");
  hueco.style.cssText = "position:absolute;width:1px;height:1px;" +
    "opacity:0;pointer-events:none;overflow:hidden";
  hueco.innerHTML = '<div id="medidor"></div>';
  document.body.appendChild(hueco);
  cargarApi().then(() => {{
    let indice = 0, temporizador = null, medidor = null, esperando = null;
    function siguiente() {{
      clearTimeout(temporizador);
      if (indice >= pendientes.length) {{
        esperando = null;
        if (medidor && medidor.destroy) medidor.destroy();
        hueco.remove();
        return;
      }}
      esperando = pendientes[indice++];
      // Si un vídeo no responde, se salta y se sigue con el siguiente.
      temporizador = setTimeout(siguiente, 5000);
      medidor.cueVideoById(esperando);
    }}
    function comprobar() {{
      // Solo vale la respuesta del vídeo que se está esperando: un
      // aviso tardío del anterior no debe saltarse el actual. Si la
      // duración aún marca 0 (metadatos sin cargar), se reintenta un
      // poco antes de darlo por perdido hasta la próxima visita.
      const id = esperando;
      if (!id) return;
      let intentos = 0;
      (function reintentar() {{
        if (esperando !== id) return;
        let datos = null, duracion = 0;
        try {{
          datos = medidor.getVideoData ? medidor.getVideoData() : null;
          duracion = medidor.getDuration ? medidor.getDuration() : 0;
        }} catch (e) {{}}
        if (datos && datos.video_id && datos.video_id !== id) {{
          if (++intentos < 10) setTimeout(reintentar, 200);
          return;
        }}
        if (duracion > 0) {{
          anotarDuracion(id, duracion);
          esperando = null;
          setTimeout(siguiente, 120);
        }} else if (++intentos < 10) setTimeout(reintentar, 200);
        else {{ esperando = null; siguiente(); }}
      }})();
    }}
    medidor = new YT.Player("medidor", {{
      host: "https://www.youtube.com",
      playerVars: {{ autoplay: 0, rel: 0 }},
      events: {{ onReady: siguiente,
        onStateChange: e => {{
          if (e.data === YT.PlayerState.CUED) comprobar();
        }},
        onError: () => {{
          if (esperando) {{ esperando = null; setTimeout(siguiente, 120); }}
        }} }}
    }});
  }});
}}

// Fuera los puntos de vídeos que ya no están en la lista.
const idsEnPagina = new Set(
  [...document.querySelectorAll(".video")].map(t => t.dataset.id));
Object.keys(puntos).forEach(id => {{
  if (!idsEnPagina.has(id)) delete puntos[id];
}});
guardarPuntos();
Object.keys(duraciones).forEach(id => {{
  if (!idsEnPagina.has(id)) delete duraciones[id];
}});
guardarDuraciones();
actualizar();
medirDuraciones();
// Service worker: sin él, el navegador solo ofrece un acceso directo;
// con él (y el manifiesto), la página se puede instalar como app.
if ("serviceWorker" in navigator)
  navigator.serviceWorker.register("sw.js").catch(() => {{}});
</script>
</body>
</html>
"""

TARJETA = """<article class="video" data-id="{id}" data-canal="{canal}">
  <div class="mini"><img loading="lazy" src="{miniatura}" alt=""><span class="play">▶</span></div>
  <div class="info">
    <h2>{titulo}</h2>
    <div class="meta">{canal} · {fecha} <span class="duracion"></span><span class="punto"></span></div>
    <button type="button" class="visto-btn">Marcar como visto</button>
    <button type="button" class="completa">Pantalla completa</button>
    <button type="button" class="pip" title="Mini reproductor flotante en una esquina mientras recorres la lista">Mini</button>
    <button type="button" class="en-youtube"
      title="Abre el vídeo en YouTube, donde Brave sigue sonando con la pantalla apagada">Abrir en YouTube</button>
  </div>
</article>"""


def videos_anteriores():
    """Vídeos de la página ya publicada, leídos de index.html.

    Sirven de red de seguridad: si YouTube falla en un canal, se conservan
    sus vídeos anteriores en vez de publicar la página sin ese canal.
    """
    destino = BASE / "index.html"
    if not destino.exists():
        return []
    texto = destino.read_text(encoding="utf-8")
    patron = re.compile(
        r'<article class="video" data-id="(?P<id>[^"]+)"'
        r' data-canal="(?P<canal>[^"]*)">.*?'
        r'<img[^>]+src="(?P<miniatura>[^"]*)".*?'
        r"<h2>(?P<titulo>.*?)</h2>\s*"
        r'<div class="meta">.*? · (?P<fecha>[^<]+?)\s*'
        r'(?:<span class="duracion"></span>)?'
        r'(?:<span class="punto"></span>)?</div>',
        re.DOTALL,
    )
    videos = []
    for m in patron.finditer(texto):
        try:
            publicado = (
                datetime.strptime(m.group("fecha").strip(), "%d/%m/%Y %H:%M")
                .replace(tzinfo=TZ)
                .isoformat()
            )
        except ValueError:
            publicado = ""
        videos.append(
            {
                "id": html.unescape(m.group("id")),
                "titulo": html.unescape(m.group("titulo")),
                "canal": html.unescape(m.group("canal")),
                "publicado": publicado,
                "miniatura": html.unescape(m.group("miniatura")),
            }
        )
    return videos


def fecha_legible(iso):
    try:
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return d.astimezone(TZ).strftime("%d/%m/%Y %H:%M")
    except ValueError:
        return iso


def main():
    lineas = [
        l.strip()
        for l in (BASE / "canales.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.strip().startswith("#")
    ]
    todos, errores = [], []
    for i, linea in enumerate(lineas):
        if i:
            time.sleep(2)  # no pedir todos los canales de golpe
        # «SINSHORTS» al final de la línea en canales.txt: de ese canal
        # no se cargan
        # los shorts. Sin esa palabra, como hasta ahora, todos.
        sin_shorts = linea.upper().endswith("SINSHORTS")
        if sin_shorts:
            linea = linea[: -len("SINSHORTS")].strip()
        try:
            canal, videos = videos_del_canal(resolver_id(linea), sin_shorts)
            print(f"{canal}: {len(videos)} vídeos")
            todos.extend(videos)
        except Exception as e:  # un canal caído no debe tumbar la página
            errores.append(linea)
            print(f"ERROR {linea}: {e}", file=sys.stderr)

    if errores:
        # YouTube falla a veces en varios canales a la vez. Publicar solo
        # con los que respondieron borraría el resto de la página y del
        # feed, así que de los canales que fallaron se conservan los
        # vídeos que ya estaban publicados.
        anteriores = videos_anteriores()
        for linea in errores:
            nombre = nombre_conocido(linea)
            conservados = [v for v in anteriores if v["canal"] == nombre]
            if conservados:
                print(f"{nombre}: sin respuesta, conservo sus "
                      f"{len(conservados)} vídeos anteriores.")
                todos.extend(conservados)
        representados = {v["canal"] for v in todos}
        perdidos = {v["canal"] for v in anteriores} - representados
        if perdidos:
            # Ni conservando se mantiene la página completa: mejor no
            # tocar nada y reintentar en la siguiente actualización.
            print(f"La página perdería {', '.join(sorted(perdidos))}; "
                  "no se regenera y se reintenta en la siguiente "
                  "actualización.", file=sys.stderr)
            return 0

    if not todos:
        print("Sin vídeos; no se regenera la página.", file=sys.stderr)
        return 0 if (BASE / "index.html").exists() else 1

    unicos = {v["id"]: v for v in todos}
    ordenados = sorted(
        unicos.values(), key=lambda v: v["publicado"], reverse=True
    )[:MAX_VIDEOS]

    tarjetas = "\n".join(
        TARJETA.format(
            id=v["id"],
            miniatura=html.escape(v["miniatura"], quote=True),
            titulo=html.escape(v["titulo"]),
            canal=html.escape(v["canal"]),
            fecha=html.escape(fecha_legible(v["publicado"])),
        )
        for v in ordenados
    )
    canales = sorted({v["canal"] for v in ordenados})
    opciones = "".join(
        f'<option value="{html.escape(c, quote=True)}">{html.escape(c)}</option>'
        for c in canales
    )
    ahora = datetime.now(TZ).strftime("%d/%m/%y %H:%M")
    pagina = PLANTILLA.format(actualizado=ahora, tarjetas=tarjetas, opciones_canales=opciones)
    destino = BASE / "index.html"
    # Si lo único que cambia es la hora de «Actualizado», no se reescribe:
    # así GitHub no hace un commit cada 45 minutos sin vídeos nuevos.
    anterior = destino.read_text(encoding="utf-8") if destino.exists() else ""
    sin_hora = lambda texto: re.sub(r"Actualizado: [^<]*", "Actualizado:", texto)
    if os.environ.get("FORZAR") == "1" or sin_hora(anterior) != sin_hora(pagina):
        destino.write_text(pagina, encoding="utf-8")
    else:
        print("Sin vídeos nuevos; index.html queda como estaba.")

    items = []
    for v in ordenados:
        try:
            pub = format_datetime(
                datetime.fromisoformat(v["publicado"].replace("Z", "+00:00"))
            )
        except ValueError:
            pub = format_datetime(datetime.now(timezone.utc))
        items.append(
            "<item>"
            f"<title>{html.escape(v['canal'])}: {html.escape(v['titulo'])}</title>"
            f"<link>https://www.youtube.com/watch?v={v['id']}</link>"
            f"<guid isPermaLink=\"false\">{v['id']}</guid>"
            f"<pubDate>{pub}</pubDate>"
            "</item>"
        )
    (BASE / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0"><channel>'
        "<title>Novedades de YouTube</title>"
        "<description>Últimos vídeos de mis canales</description>"
        + "".join(items)
        + "</channel></rss>\n",
        encoding="utf-8",
    )
    print(f"Generados index.html y feed.xml con {len(ordenados)} vídeos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
