# Novedades de YouTube

Página simple con los últimos vídeos de mis canales de YouTube, sin
algoritmo ni recomendaciones, actualizada sola cada 45 minutos en GitHub
Pages. También genera un RSS combinado con todos los canales mezclados.

- Página: https://scabi69.github.io/MiFeeddeYoutube/
- RSS: https://scabi69.github.io/MiFeeddeYoutube/feed.xml
- Repositorio: https://github.com/scabi69/MiFeeddeYoutube

## Qué hace la página

- Muestra los 100 vídeos más recientes de todos los canales, mezclados y
  ordenados por fecha, con miniatura, título, canal y fecha y hora en
  horario de España (Europe/Madrid).
- Al pinchar en un vídeo se reproduce incrustado en la propia página y
  queda marcado como visto.
- Los vídeos sin ver se distinguen por el fondo azulado de su entrada; los
  vistos tienen el fondo casi negro, la miniatura atenuada y la marca
  «✓ visto». La atenuación nunca afecta al reproductor.
- Interruptor **Ocultar reproducidos**: esconde los vídeos ya vistos. El
  vídeo que se está reproduciendo no desaparece aunque esté marcado
  ocultar; se queda visible hasta recargar la página o reproducir otro.
- Selector **Canal**: permite ver solo los vídeos de un canal concreto o
  todos mezclados. Recuerda la última elección y se combina con el
  interruptor de ocultar reproducidos.
- Contador de vídeos sin ver en la cabecera.
- Botón en cada vídeo para marcarlo o desmarcarlo como visto a mano.

## Cómo se actualiza

- GitHub Actions ejecuta `generar.py` cada 45 minutos exactos. El programa
  lee el RSS nativo de YouTube de cada canal (sin clave de API; unos 15
  vídeos por canal), regenera `index.html` y `feed.xml` y los publica solo
  si hay vídeos nuevos; si no hay novedades, no se hace ningún commit.
- Si YouTube responde con un error pasajero para un canal, el programa
  reintenta unas veces; si un canal sigue sin responder, la página se
  genera con el resto en vez de fallar entera.
- Para forzar una actualización sin esperar: pestaña **Actions** del
  repositorio → *Actualizar novedades de YouTube* → **Run workflow** →
  confirmar. Tarda alrededor de un minuto; después hay que recargar la
  página en el navegador.
- La hora programada de GitHub no es exacta: en momentos de carga puede
  retrasarse unos minutos o saltarse una ejecución. Es normal.

## Cambiar los canales

Edita `canales.txt` en el repositorio (un canal por línea: URL del canal,
@usuario o ID que empieza por UC; las líneas con # se ignoran) y guarda el
cambio. En la siguiente actualización la página ya usa la lista nueva; para
verlo al momento, fuerza la actualización como se explica arriba.

Canales actuales: El Bar Domótico, Fabián C. Barrio, Fernando Díaz
Villanueva, Mira Quen Fala Galego, Apuntes IT, SCPC Informática y Yoyo
Fernández.

## Actualizar el programa

Cada mejora llega como un `generar.py` nuevo. Para aplicarla: en
https://github.com/scabi69/MiFeeddeYoutube/upload/main se arrastra solo ese
fichero, que reemplaza el anterior, y se pulsa **Commit changes**. Después
se fuerza una actualización o se espera a la siguiente automática. No hay
que tocar ningún otro fichero, y los vídeos marcados como vistos no se
pierden.

## Puesta en marcha desde cero (una sola vez)

1. En GitHub, crea un repositorio nuevo y **público**. No marques ninguna
   casilla de inicialización (sin README, sin .gitignore, sin licencia).
2. Sube **todo el contenido** de la carpeta del proyecto, incluida la
   carpeta oculta `.github`, con **uploading an existing file** o en
   `https://github.com/TU-USUARIO/TU-REPO/upload/main`, y confirma con
   **Commit changes**.
   - Ojo: si arrastras la carpeta entera en vez de su contenido, los
     archivos quedan dentro de una subcarpeta y no funcionará.
   - Si tu sistema no muestra `.github` por ser oculta, actívala en el
     explorador de archivos o crea ese archivo aparte con **Add file →
     Create new file**, escribiendo como nombre
     `.github/workflows/actualizar.yml` y pegando su contenido.
3. Ve a **Settings → Pages**. En *Build and deployment → Source* elige
   **Deploy from a branch**, rama **main** y carpeta **/ (root)**. Guarda.
4. Ve a **Settings → Actions → General → Workflow permissions** y marca
   **Read and write permissions**. Guarda. (Sin esto, la actualización
   automática no podrá publicar la página regenerada.)
5. Espera un par de minutos: la página estará en
   `https://TU-USUARIO.github.io/TU-REPO/` y el RSS combinado en
   `https://TU-USUARIO.github.io/TU-REPO/feed.xml`.
6. Para la primera actualización sin esperar, fuerza el workflow como se
   explica en «Cómo se actualiza». A partir de ahí se actualiza solo cada
   45 minutos.

## Notas y límites

- Los vídeos vistos se recuerdan en el navegador donde se reproducen
  (localStorage), igual que el canal elegido y el interruptor de ocultar.
  En otro navegador o dispositivo no constarán como vistos, y si se borran
  los datos del sitio se pierden las marcas.
- GitHub Pages solo sirve páginas estáticas y, en la cuenta gratuita, el
  repositorio y la página son públicos: cualquiera con la URL ve la lista
  de canales. Límites de Pages: sitio publicado de máximo 1 GB y ancho de
  banda con límite blando de 100 GB al mes; esta página pesa unos 70 KB.
- Si el repositorio pasa 60 días sin actividad, GitHub desactiva las
  tareas programadas y hay que reactivarlas con un clic en la pestaña
  Actions. Como cada vídeo nuevo genera un commit, en la práctica no
  ocurre.
- Si un canal desactiva la reproducción incrustada, ese vídeo no se podrá
  ver dentro de la página; habrá que abrirlo en YouTube.

## Historial de versiones

- 17-12-2026: primera versión. Página y RSS combinados de 7 canales,
  actualización cada 45 minutos, vídeos reproducidos marcados como vistos
  y opción de ocultarlos.
- 17-12-2026: horas en horario de España (Europe/Madrid) y sin commits
  cuando no hay vídeos nuevos.
- 17-12-2026: el vídeo en reproducción ya no desaparece aunque esté
  marcado ocultar reproducidos; selector para ver los canales por
  separado; reintentos ante errores pasajeros de YouTube.
- 17-12-2026: distinción de vistos y no vistos por el color de fondo de
  cada entrada, sin oscurecer el reproductor.
