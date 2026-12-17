# Novedades de YouTube

Página simple con los últimos vídeos de mis canales, actualizada sola cada
45 minutos. Al reproducir un vídeo queda marcado como visto en ese navegador,
y se pueden ocultar los reproducidos con el interruptor de arriba.

## Puesta en marcha (una sola vez)

1. En GitHub, crea un repositorio nuevo y **público**, por ejemplo
   `novedades-youtube`. No marques ninguna casilla de inicialización
   (sin README, sin .gitignore, sin licencia).
2. En la página del repositorio vacío, pulsa **uploading an existing file**
   y arrastra **todo el contenido** de esta carpeta, incluida la carpeta
   oculta `.github`. Confirma con **Commit changes**.
   - Ojo: si arrastras la carpeta entera en vez de su contenido, los
     archivos quedan dentro de una subcarpeta y no funcionará.
   - Si tu sistema no muestra `.github` por ser oculta, actívala en el
     explorador de archivos o sube ese archivo aparte creando la ruta
     `.github/workflows/actualizar.yml` con **Add file → Create new file**
     y pegando su contenido.
3. Ve a **Settings → Pages**. En *Build and deployment → Source* elige
   **Deploy from a branch**, rama **main** y carpeta **/ (root)**. Guarda.
4. Ve a **Settings → Actions → General → Workflow permissions** y marca
   **Read and write permissions**. Guarda. (Sin esto, la actualización
   automática no podrá publicar la página regenerada.)
5. Espera un par de minutos: tu página estará en
   `https://TU-USUARIO.github.io/novedades-youtube/`
   y el RSS combinado en
   `https://TU-USUARIO.github.io/novedades-youtube/feed.xml`
6. Para la primera actualización sin esperar, ve a la pestaña **Actions**,
   elige *Actualizar novedades de YouTube* y pulsa **Run workflow**.
   A partir de ahí se actualiza solo cada 45 minutos.

## Cambiar los canales

Edita `canales.txt` en GitHub (un canal por línea: URL, @usuario o ID) y
guarda el cambio. En la siguiente actualización la página ya usa la lista
nueva; si no quieres esperar, lanza el workflow a mano como en el paso 6.

## Notas

- Los vídeos vistos se recuerdan en el navegador donde los reproduces
  (localStorage). En otro navegador o dispositivo no constarán como vistos,
  y si borras los datos del sitio se pierde la marca.
- YouTube da los últimos 15 vídeos de cada canal; la página muestra los
  100 más recientes entre todos.
- La actualización programada de GitHub puede retrasarse unos minutos en
  horas punta; es normal.
- Si un repositorio pasa 60 días sin actividad tuya, GitHub pausa las
  tareas programadas. Como esta tarea hace commits cuando hay novedades,
  en la práctica no se pausa; si ocurriera, se reactiva en la pestaña
  Actions con un clic.
