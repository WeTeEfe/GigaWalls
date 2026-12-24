# Novedades de GigaWalls

<!-- Lo lee instalacion.py (va dentro del .exe): «## versión — fecha» y debajo una línea «- cambio» por cada cambio,
     la más nueva arriba. release.py no publica si falta la sección de la versión nueva. -->

## 1.4.0 — 24/12/2026
- Nuevo aspecto con el estilo de GigaTech: fondo negro, verde en los botones, logotipo nuevo e iconos más sobrios.
- Los interruptores y las listas desplegables se distinguen mejor, y la miniatura elegida ya no se tiñe de azul.

## 1.3.16 — 24/12/2026
- Arreglado: la vista previa de los wallpapers nuevos de DesktopHut vuelve a verse (el sitio los cambió de servidor).
- DesktopHut: ya no aparecen los wallpapers «Scene» (paquetes de Wallpaper Engine que no son video y fallaban al descargar).

## 1.3.15 — 21/12/2026
- Nuevo sitio de búsqueda: WallpaperWaifu, con cientos de fondos animados de anime y juegos que no están en los otros sitios.

## 1.3.14 — 21/12/2026
- DesktopHut: ya no aparecen los wallpapers «WEB» (paquetes HTML que no son video, sin vista previa y que no sirven de fondo).

## 1.3.13 — 21/12/2026
- Arreglado: la vista previa de MoeWalls vuelve a verse (el sitio cambió el formato de sus clips).

## 1.3.12 — 19/12/2026
- Nuevas transiciones al cambiar de fondo: deslizar, cortinilla, círculo, mosaico y panal. Elige una (o «al azar») debajo de la rotación.

## 1.3.11 — 19/12/2026
- Arreglado: al cambiar de fondo ya no aparece un resplandor blanco antes de la transición.

## 1.3.10 — 19/12/2026
- La rotación de fondos ahora funciona como una baraja: salen todos al azar antes de repetir ninguno, aunque reinicies la PC.

## 1.3.9 — 19/12/2026
- Arreglado: la casilla «Abrir al encender la PC» ahora reconoce el arranque programado y ya no deja GigaWalls registrado dos veces en el inicio de Windows.

## 1.3.8 — 11/12/2026
- El cambio entre fondos ya no es brusco: el fondo anterior se desvanece suavemente sobre el nuevo.
- Nuevo botón «🔀 Al azar» en la biblioteca: muestra tus videos en orden aleatorio (los favoritos siguen primero).

## 1.3.7 — 11/12/2026
- Arreglado: al encender la PC podían abrirse dos copias de GigaWalls a la vez y el fondo nuevo quedaba tapado por el de la otra copia. Ahora solo se abre una.

## 1.3.6 — 08/12/2026
- Arreglado: al encender la PC, el fondo animado podía quedar encima de los iconos del escritorio y el clic derecho del escritorio dejaba de funcionar. Ahora espera a que el escritorio esté listo y se coloca siempre detrás de los iconos.

## 1.3.5 — 08/12/2026
- Las actualizaciones se descargan ahora de github.com/WeTeEfe/GigaWalls-releases, una página pública solo con los instaladores.

## 1.3.4 — 08/12/2026
- Al iniciar sesión en Windows arranca enseguida, con una tarea programada, en vez de esperar su turno detrás de los demás programas de inicio.

## 1.3.3 — 02/12/2026
- Si al actualizar un archivo del programa queda abierto por otro programa, el aviso dice cuál es (nombre y número de proceso) para cerrarlo, en vez de pedir reiniciar la PC.

## 1.3.2 — 28/11/2026
- Si al actualizar hay que cerrar a la fuerza una versión vieja de GigaWalls (las anteriores no siempre salían solas), su ícono junto al reloj ya no queda como «fantasma»: el instalador limpia la bandeja.

## 1.3.1 — 28/11/2026
- Al actualizar ya no hay un rato en que no se ve nada: tras la descarga, GigaWalls dice «Instalando…» hasta que el instalador arranca, y el instalador muestra en qué va (cerrando GigaWalls, copiando los archivos nuevos, abriendo la versión nueva) hasta que la versión nueva está en pantalla.

## 1.3.0 — 27/11/2026
- La biblioteca muestra la calidad de cada video: «Ahorro · 720p», «Full · 1080p» o «Pesado» (más de lo necesario). Al pasar el ratón se ve el detalle (resolución, fps y bitrate).
- Nuevo en Biblioteca → Herramientas: «Pasar toda la biblioteca a 720p» (con el modo ahorro) u «Optimizar toda la biblioteca» (sin él), en vez de ir video por video.

## 1.2.9 — 27/11/2026
- Usa unos 225 MB menos de memoria: una librería de cálculo que viene incluida reservaba memoria por cada núcleo del procesador sin necesitarla.
- Al minimizar o restaurar una ventana maximizada, el fondo vuelve a moverse al instante (antes se quedaba quieto hasta un segundo).

## 1.2.8 — 27/11/2026
- Si una copia de GigaWalls quedó trabada y no deja reemplazar sus archivos, el instalador deja la versión anterior intacta y pide reiniciar la PC, en vez de dejarla a medio actualizar.

## 1.2.7 — 26/11/2026
- El instalador ya no falla con «Acceso denegado» cuando una copia de GigaWalls quedó trabada y Windows no deja cerrarla: aparta los archivos en uso y actualiza igual.
- Corregido un cierre inesperado que podía pasar mientras buscaba, descargaba o revisaba actualizaciones (la limpieza de memoria ahora se hace siempre en el hilo principal).

## 1.2.6 — 26/11/2026
- «Buscar actualizaciones» ya funciona en PCs con los certificados de Windows desactualizados (antes salía «CERTIFICATE_VERIFY_FAILED»).

## 1.2.5 — 26/11/2026
- El fondo se recupera solo si la tarjeta de video se reinicia (al actualizar el driver o volver de suspensión): si deja de llegar imagen, se vuelve a armar en segundos en vez de quedarse congelado.
- Si GigaWalls llegara a cerrarse de golpe, Windows lo vuelve a abrir solo, minimizado junto al reloj.

## 1.2.4 — 26/11/2026
- Al actualizar ya no queda un ícono fantasma de GigaWalls junto al reloj: el instalador le pide a la app que se cierre sola (y quite su ícono) en vez de cerrarla de golpe.

## 1.2.3 — 26/11/2026
- El botón «＋ Más» ya no desaparece al elegir una de sus categorías: queda resaltado y la categoría activa sale marcada con ✔ en el menú.

## 1.2.2 — 26/11/2026
- Las etiquetas de búsqueda vuelven a la barra lateral y llenan el espacio que quedaba vacío: 7 a la vista en dos columnas y «＋ Más» con el resto. El catálogo empieza directo en los fondos.
- «En tu escritorio» ya no se aplasta en ventanas bajas.

## 1.2.1 — 26/11/2026
- Vuelve el negro, ahora con más vida: tarjetas con relieve que se despegan del fondo y se iluminan en morado al pasar el mouse, toques lavanda claros, botones con degradado y un brillo morado en la barra lateral.
- Letra nueva: Nunito, más redonda y amigable. Viene dentro de la app, así que se ve igual en cualquier PC.
- 14 etiquetas de búsqueda rápida con ícono bajo el buscador: Anime, Juegos, Cyberpunk, Espacio, Lluvia, Naturaleza, Océano, Fantasía, Superhéroes, Lofi, Pixel art, Autos, Películas y Cartoons.
- La barra de descargas ya no tapa nada: queda fija abajo y solo aparece mientras hay algo descargándose.

## 1.2.0 — 26/11/2026
- Progreso mucho más visible: cada descarga tiene su tarjeta abajo, con la miniatura, las etapas (Descargar › Optimizar › Aplicar), una barra grande con el % y cuánto falta. Al terminar se pone verde, con «Volver al anterior» o «Usar como fondo».
- Puedes pedir varios fondos seguidos: se descargan uno tras otro en una cola, y cualquiera se puede cancelar.
- En el catálogo, el fondo que se está bajando muestra su % encima de la miniatura, y lo que ya tienes lleva la marca «✔ En tu biblioteca».
- El botón de GigaWalls en la barra de tareas de Windows se llena mientras descarga o convierte.
- Al aplicar un fondo sale un aviso propio de GigaWalls con la miniatura, «Volver a mis ventanas» y «Deshacer».
- Interfaz más clara: el mismo estilo oscuro, pero con más contraste y textos más fáciles de leer. La ventana se abre más grande en pantallas Full HD.

## 1.1.9 — 26/11/2026
- GigaWalls se actualiza solo: revisa al abrir y cada 6 horas si hay una versión nueva, te avisa, la descarga y se vuelve a abrir actualizado, con tus ajustes y tu biblioteca intactos.
- «Buscar actualizaciones ahora» en el menú del ícono junto al reloj y en «Acerca de», para revisar en el momento.

## 1.1.8 — 26/11/2026
- El fondo ya no se pausa al minimizar todo cuando está instalado el overlay de NVIDIA GeForce: Windows lo confundía con una app a pantalla completa.

## 1.1.7 — 24/11/2026
- Al poner un fondo, un aviso confirma que quedó instalado y se minimizan las ventanas para que lo veas en el escritorio. Haz clic en el aviso para que tus ventanas vuelvan.
- La rotación automática y «Siguiente fondo» cambian el fondo sin minimizar nada.

## 1.1.6 — 24/11/2026
- «Pausar si lo tapan» ya no congela el fondo sin motivo: solo pausa cuando una ventana cubre de verdad la pantalla (antes bastaba con que alguna app, overlay o ventana invisible se declarara maximizada).
- También pausa con juegos y videos en pantalla completa sin bordes, y detecta bien cada monitor aunque tengan distinto escalado.

## 1.1.5 — 19/11/2026
- El fondo ya no se queda negro ni congelado en los monitores después de que se apaguen o entren en reposo: sigue animándose.

## 1.1.4 — 19/11/2026
- Apagar o desconectar un monitor, o volver de suspensión, ya no provoca un error interno en el fondo animado: espera a que Windows termine de reacomodar las pantallas.

## 1.1.3 — 18/11/2026
- La ventana se abre centrada y entera dentro de la pantalla: antes la parte de abajo (y «Versión · Acerca de») quedaba tapada por la barra de tareas.

## 1.1.2 — 18/11/2026
- La cuadrícula del catálogo y de la biblioteca muestra siempre filas completas: los nombres de la última fila ya no salen cortados (las tarjetas se ajustan al alto de la ventana).
- La rueda del ratón avanza de fila en fila.

## 1.1.1 — 18/11/2026
- «Acerca de GigaWalls…»: versión, dónde está instalado, dónde está tu biblioteca y acceso a las novedades. Está en el menú del ícono junto al reloj y al pie de la barra lateral («Versión · Acerca de»).

## 1.1.0 — 18/11/2026
- Abre mucho más rápido: ahora se instala como carpeta y ya no descomprime todo en cada arranque.
- El GigaWalls.exe que se descarga es solo el instalador (instalar, actualizar, abrir, reinstalar o desinstalar); ya no corre suelto con «Solo abrir».
- Al actualizar se conservan tus ajustes y tu biblioteca; si vienes de una versión antigua también ves lo nuevo.

## 1.0.9 — 17/11/2026
- Borrar un fondo y «Limpiar biblioteca» usan el cuadro con el estilo de la app; la limpieza muestra la lista de lo que se borra.

## 1.0.8 — 17/11/2026
- «Novedades…» en el menú del ícono junto al reloj: el historial de versiones.
- Al instalar, reinstalar o actualizar, GigaWalls lo confirma; al actualizar muestra lo que cambió.

## 1.0.7 — 17/11/2026
- El cuadro de instalar, actualizar y desinstalar tiene el estilo de la app: logo, chip de versión y barra de título oscura.
- Según lo que haya en la PC ofrece instalar, actualizar, abrir, reinstalar o desinstalar.

## 1.0.6 — 17/11/2026
- Prueba completa antes de publicar: si algo falla, no se publica la versión.

## 1.0.5 — 17/11/2026
- Fondos de escritorio animados con video, biblioteca propia, descargas desde varios sitios de fondos, detección de duplicados y optimización de videos.
