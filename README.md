# Novedades de YouTube

Página simple con los últimos vídeos de mis canales de YouTube, sin
algoritmo ni recomendaciones, actualizada sola cada 45 minutos en GitHub
Pages. También genera un RSS combinado con todos los canales mezclados.

- Página: https://scabi69.github.io/MiFeeddeYoutube/
- RSS: https://scabi69.github.io/MiFeeddeYoutube/feed.xml
- Repositorio: https://github.com/scabi69/MiFeeddeYoutube

## Qué hace la página

- Muestra los 100 vídeos más recientes de todos los canales, mezclados y
  ordenados por fecha, con miniatura, título, canal, fecha y hora en
  horario de España (Europe/Madrid) y duración total del vídeo junto a
  la fecha. El RSS de YouTube no trae la duración: la averigua el
  navegador al abrir la página (sin reproducir los vídeos) y la
  recuerda, así que la primera vez puede tardar un poco en aparecer en
  todos y después solo se pregunta por los vídeos nuevos.
- Al pinchar en un vídeo se reproduce incrustado en la propia página.
  Solo queda marcado como visto cuando llega al final: si se deja a
  medias (al recargar la página, cambiar de canal o poner otro vídeo),
  sigue contando como sin ver y reaparece aunque esté activado ocultar
  reproducidos. Además se guarda el punto por donde iba —en su entrada
  se ve «seguir en m:ss»— y al volver a él continúa ahí, aunque se
  haya recargado la página; al llegar al final el punto se borra.
  También se puede marcar o desmarcar a mano con su botón.
- Los vídeos sin ver se distinguen por el fondo azulado de su entrada; los
  vistos tienen el fondo casi negro, la miniatura atenuada y la marca
  «✓ visto». La atenuación nunca afecta al reproductor.
- Interruptor **Ocultar reproducidos**: esconde los vídeos ya vistos. El
  vídeo que se está reproduciendo no desaparece aunque esté marcado
  ocultar; se queda visible hasta recargar la página o reproducir otro.
- Interruptor **Reproducir el siguiente al terminar**: al acabar un
  vídeo de forma natural se pone el siguiente sin ver de la lista tal
  como se está viendo (canal y orden elegidos), también con la
  ventana oculta o la pantalla apagada: el reproductor del siguiente
  se prepara ya mientras suena el actual, y si el aviso de fin no
  llega en fondo, la página lo detecta por la posición del vídeo y
  por un temporizador puesto para cuando debería terminar. Los ya
  vistos se saltan y, si no queda ninguno sin ver, la reproducción
  se para. Se recuerda entre visitas.
- Botón **Orden** en la cabecera: alterna entre recientes primero y
  antiguos primero, con el texto indicando el orden actual. Recuerda la
  última elección y se combina con el selector de canal. Cambiar el
  orden no interrumpe el vídeo que esté en pantalla ni reanuda uno
  pausado.
- Selector **Canal**: permite ver solo los vídeos de un canal concreto o
  todos mezclados. Recuerda la última elección y se combina con el
  interruptor de ocultar reproducidos.
- Contador de vídeos sin ver en la cabecera: con «Todos» cuenta el total
  y al seleccionar un canal cuenta solo los sin ver de ese canal.
- Botón en cada vídeo para marcarlo o desmarcarlo como visto a mano, y
  botón **Pantalla completa** que reproduce el vídeo a pantalla completa
  (si ya se está reproduciendo, lo amplía sin reiniciarlo). En pantalla
  completa el reproductor 16/9 va centrado de verdad: en apaisado en
  horizontal y en retrato en vertical, con todos sus controles a la
  vista. Y botón **Mini**: deja el vídeo en un mini reproductor
  flotante en una esquina mientras se recorre la lista, sin recargarlo
  ni perder el punto (se cierra con su ✕ o con «Cerrar mini»; si
  encadena al siguiente, el mini pasa a ese vídeo). Es un PiP dentro
  de la página: el PiP sobre otras aplicaciones no es posible con el
  reproductor incrustado de YouTube en Brave, porque el vídeo vive
  dentro de un marco de youtube.com al que la página no puede acceder.
- **Pie de controles** fijo al pie de la página mientras hay un vídeo
  en reproducción, que permanece al desplazarla: vídeo anterior y
  siguiente en la lista tal como se ve (canal, orden y ocultar
  reproducidos incluidos), retroceder y avanzar 10 segundos, y
  play/pausa en un solo botón que cambia según esté sonando o no
  (también si la pausa o la reanudación vienen de YouTube o de los
  auriculares), con el título del vídeo en curso. En los extremos de
  la lista, el botón de anterior o siguiente se desactiva. Si el mini
  reproductor está abierto, queda por encima del pie.
- Selector **Velocidad** en la cabecera (0,5× a 2×): la velocidad elegida
  se aplica a todos los vídeos que se reproduzcan y también al que esté
  sonando si se cambia sobre la marcha. Recuerda la última elección y
  se reaplica sola al reanudar tras una pausa, porque YouTube a veces
  vuelve a 1× al reanudar.
- **Pantalla apagada (Brave en Android)**: la reproducción en segundo
  plano de Brave funciona en la página de YouTube, pero no con el
  reproductor incrustado en otra página. Para intentarlo aquí, mientras
  un vídeo suena la página mantiene un audio casi silencioso en bucle y
  se anuncia en los controles multimedia del sistema (pantalla de
  bloqueo), y si YouTube pausa al apagar la pantalla se le pide seguir.
  En los auriculares Bluetooth, la doble pulsación sigue siendo
  play/reanudar, como siempre, y la triple avanza 10 segundos, como
  la doble pulsación en la pantalla de YouTube, sin cambiar de
  vídeo; retroceder 10 segundos queda en los botones de la pantalla
  de bloqueo, que también puede saltar a una posición concreta.
  Al pausar con los auriculares o la pantalla de bloqueo, el audio de
  fondo se para —nada suena en pausa— y la sesión multimedia queda
  declarada en pausa, con su título y posición, reafirmándose durante
  45 minutos para que el play de los auriculares siga llegando a la
  página y reanude el vídeo aunque pase un rato con la pantalla
  apagada; pasado ese tiempo la sesión se suelta sola. Si Android mata
  Brave en segundo plano, la sesión se pierde igualmente y tocará
  abrir la página. Y al apagar o desconectar los auriculares
  Bluetooth mientras un vídeo suena, la reproducción se pausa en vez
  de seguir por el altavoz del móvil: la página lo detecta por el
  cambio de dispositivos de audio y, además, una pausa que llegue con
  la pantalla ya apagada desde hace rato se respeta como manual y no
  se reanuda sola (solo se le pide seguir a YouTube si pausa justo al
  apagar la pantalla o justo al reanudar). Si Brave no anuncia la
  desconexión de ninguna manera, no podrá detectarlo.
  Si en el móvil no basta, cada vídeo tiene el botón **Abrir en
  YouTube**, que lo abre en YouTube en el punto guardado, donde el
  segundo plano de Brave sí actúa; se vuelve con «atrás». Ojo: en
  YouTube no manda el selector de velocidad de esta página ni se
  actualiza el punto ni la marca de visto mientras se escucha allí.
- Se puede instalar como aplicación desde el navegador (en Brave,
  menú ⋮ → «Instalar aplicación»): abre a pantalla completa, sin barra
  de direcciones, con su icono. Para eso van en el repositorio
  `manifest.webmanifest`, `sw.js` y los iconos `icon-192.png` e
  `icon-512.png`, que solo hay que subir una vez. Sin conexión abre la
  última copia guardada de la página; con conexión, siempre la fresca.
- Solo suena un vídeo a la vez: al reproducir otro, el anterior se pausa
  sin perder el punto por el que iba, y se reanuda si se vuelve a él,
  también si el nuevo se pone desde los controles de YouTube o tras
  cambiar de canal. El vídeo en reproducción tampoco desaparece al
  cambiar de canal.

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
- Si no hay vídeos nuevos, la página no se reescribe (para no hacer
  commits cada 45 minutos). Para regenerarla igualmente —por ejemplo tras
  subir un `generar.py` nuevo—, en el formulario de **Run workflow** marca
  la casilla *Regenerar la página aunque no haya vídeos nuevos* antes de
  confirmar.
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

Cada mejora llega como un `generar.py` nuevo y, de vez en cuando, también
un `actualizar.yml` o este README. Para aplicarla: en
https://github.com/scabi69/MiFeeddeYoutube/upload/main se arrastran los
ficheros recibidos, que reemplazan los anteriores, y se pulsa **Commit
changes**. Ojo: `actualizar.yml` vive en `.github/workflows/`, así que si
se sube suelto a la raíz no tendrá efecto; hay que editar el existente en
GitHub o subirlo respetando esa ruta. Después se fuerza una actualización
(con la casilla de regenerar si no hay vídeos nuevos) o se espera a la
siguiente automática. Los vídeos marcados como vistos no se pierden.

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
  (localStorage), igual que el punto por donde iba cada vídeo a medias,
  el canal elegido y el interruptor de ocultar.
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

- 31-12-2026: pie de controles fijo al pie de la página
  mientras hay un vídeo en reproducción, que permanece al
  desplazarla: vídeo anterior y siguiente en la lista tal como
  se ve, retroceder y avanzar 10 segundos, y play/pausa en un
  solo botón que cambia según esté sonando o no, con el título
  del vídeo en curso.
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
- 17-12-2026: selector de velocidad de reproducción para todos los
  vídeos, botón de pantalla completa en cada vídeo y casilla en
  **Run workflow** para regenerar la página aunque no haya vídeos nuevos.
- 17-12-2026: acciones de GitHub actualizadas a `actions/checkout@v7` y
  `actions/setup-python@v7` (Node.js 24), para quitar el aviso de
  obsolescencia de Node.js 20.
- 17-12-2026: el contador de vídeos sin ver cuenta solo los del canal
  seleccionado, y el total al elegir «Todos».
- 17-12-2026: botón de orden en la cabecera para ver los vídeos de
  antiguos a recientes o al revés.
- 17-12-2026: solo suena un vídeo a la vez (al poner otro, el anterior
  se pausa y se reanuda donde iba si se vuelve a él) y el vídeo en
  reproducción no desaparece al cambiar de canal.
- 21-12-2026: corregida la pantalla completa en pantallas más
  panorámicas que 16/9 (móvil apaisado): la caja del vídeo ya no
  mantiene su proporción 16/9 al ampliarse, así que el vídeo queda
  centrado y la fila de botones bajo la barra de progreso ya no se
  sale por el borde inferior.
- 21-12-2026: un vídeo solo se marca como visto cuando llega al
  final, no al empezar a reproducirlo; si se deja a medias sigue
  contando como sin ver.
- 21-12-2026: se guarda el punto por donde iba cada vídeo dejado a
  medias y al volver a él continúa ahí, aunque se recargue la página;
  la entrada muestra «seguir en m:ss».
- 21-12-2026: corregido que al cambiar el orden de la lista un vídeo
  pausado se pusiera a reproducir perdiendo el punto: el orden ahora
  se cambia sin mover las tarjetas, y un vídeo pausado a mano no se
  reanuda solo aunque el reproductor se recargue.
- 22-12-2026: la velocidad del selector se reaplica al reanudar tras
  una pausa (YouTube a veces volvía a 1×) y si el reproductor la
  cambia por su cuenta.
- 22-12-2026: corregido que pudieran sonar dos vídeos a la vez al
  cambiar de canal y reproducir otro: en cuanto un vídeo empieza a
  sonar, por la vía que sea, los demás se pausan.
- 22-12-2026: intento de que el vídeo siga sonando con la pantalla
  apagada en Brave (audio casi silencioso de fondo, sesión multimedia
  con controles de bloqueo y reintento si YouTube pausa al ocultarse
  la página; el reproductor pasa a youtube.com) y botón **Abrir en
  YouTube** en cada vídeo como vía segura para el segundo plano.
- 22-12-2026: duración total de cada vídeo junto a su fecha de
  publicación, averiguada por el navegador y recordada entre visitas.
- 24-12-2026: al pausar con los auriculares, la sesión multimedia
  queda declarada en pausa y se reafirma durante 45 minutos, sin audio
  sonando, para poder reanudar con su play aunque pase un rato con la
  pantalla apagada.
- 24-12-2026: instalable como aplicación desde el navegador
  (manifiesto, service worker e iconos).
- 25-12-2026: al apagar o desconectar los auriculares Bluetooth
  mientras un vídeo suena, la reproducción se pausa en vez de seguir
  por el altavoz del móvil. Antes, la pausa del sistema al
  desconectarlos podía tratarse como la pausa automática de apagar la
  pantalla y la página le pedía a YouTube seguir sonando.
- 25-12-2026: al subir una versión nueva de `generar.py` (o del
  propio workflow), la página se regenera al momento forzando la
  actualización, sin esperar a la ejecución programada.
- 25-12-2026: opción «Reproducir el siguiente al terminar»: al
  acabar un vídeo de forma natural se pone el siguiente sin ver de
  la lista tal como se está viendo (canal y orden elegidos),
  también con la pantalla apagada; si no queda ninguno sin ver, se
  para. La opción se recuerda entre visitas.
- 26-12-2026: controles Bluetooth y de pantalla de bloqueo para
  avanzar y retroceder segundos, como la doble pulsación en la
  pantalla de YouTube, no para cambiar de vídeo. En los
  auriculares de Xabi la doble pulsación es play/reanudar y la
  triple avanza 10 segundos; retroceder queda en los botones de
  la pantalla de bloqueo.
- 26-12-2026: encadenado con la pantalla apagada reforzado tras
  la prueba de Xabi (no avanzaba hasta encenderla): el barrido que
  detecta el fin también lo impulsa el audio de fondo, que sigue
  sonando, se detecta el fin por posición estancada al final o por
  una pausa justo al llegar al final sin aviso de fin, el
  siguiente arranca silenciado y se desilencia al sonar, y se
  insiste hasta 10 minutos en vez de 20 segundos (apagar los
  auriculares mientras espera lo cancela).
- 26-12-2026: en `canales.txt` se puede añadir `SINSHORTS` al
  final de la línea de un canal para que no se carguen sus shorts
  (el RSS los distingue por su enlace `/shorts/`); sin esa palabra
  se cargan todos los vídeos, como hasta ahora.
- 26-12-2026: botón «Actualizar» a la derecha del título, que
  recarga la página guardando antes el punto del vídeo en curso.
- 25-12-2026: el encadenado al siguiente vídeo también funciona
  con la ventana oculta o la pantalla apagada. Antes, si el aviso
  de fin del reproductor no llegaba en fondo, no se ponía el
  siguiente hasta volver a la página. Ahora el reproductor del
  siguiente sin ver se prepara ya mientras suena el actual (al
  terminar solo hay que darle al play, sin crear uno nuevo en
  fondo), la comprobación periódica detecta el fin por el estado o
  la posición del vídeo, un temporizador programado para cuando
  debería terminar encadena aunque no llegue ningún aviso, y si
  YouTube pausa el vídeo que encadena al arrancar en fondo se le
  pide seguir hasta que suene (una pausa externa posterior, como
  apagar los auriculares, se sigue respetando).
- 25-12-2026: cabecera reordenada en tres líneas bajo el título:
  actualizado (DD/MM/AA HH:MM, sin zona horaria) y contador de sin
  ver; selector de canal (máximo media página) y velocidad; y
  «Ocultar reproducidos», «Reproducir siguiente» y el botón
  «Orden ↑/↓» según vayan recientes o antiguos primero.
- 28-12-2026: pantalla completa centrada de verdad (la caja usa
  el hueco que da el sistema y centra el reproductor 16/9: en
  apaisado en horizontal y en retrato en vertical) y botón
  «Mini» por vídeo, un mini reproductor flotante en una esquina
  mientras se recorre la lista, sin recargar el reproductor. El
  PiP sobre otras aplicaciones no es posible con el reproductor
  incrustado de YouTube en Brave.
