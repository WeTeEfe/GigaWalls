"""Prueba completa de GigaWalls antes de publicar (main.py --smoketest informe.txt).

Abre la ventana de verdad (sin tocar el fondo de escritorio ni los ajustes guardados), hace búsquedas
reales, carga más páginas, espera miniaturas, baja una vista previa, abre la biblioteca y revisa que
el indicador de "Buscando" aparezca y desaparezca. Funciona igual desde el código y desde el .exe,
así también detecta lo que falte en el empaquetado. Devuelve 0 si todo pasó.
"""
import os
import time
import traceback

from PySide6.QtCore import QEventLoop, QTimer


def _esperar(cond, segundos):
    """Procesa eventos de Qt hasta que cond() sea verdadero o se acabe el tiempo."""
    fin = time.monotonic() + segundos
    while time.monotonic() < fin:
        if cond():
            return True
        loop = QEventLoop()
        QTimer.singleShot(100, loop.quit)
        loop.exec()
    return cond()


def _cuadros_reproducidos(path, segundos=3):
    """Reproduce `path` sin mostrarlo y cuenta los cuadros que Qt llegó a decodificar."""
    from PySide6.QtCore import QUrl
    from PySide6.QtMultimedia import QMediaPlayer, QVideoSink
    player, sink, n = QMediaPlayer(), QVideoSink(), [0]
    player.setVideoOutput(sink)
    sink.videoFrameChanged.connect(lambda _f: n.__setitem__(0, n[0] + 1))
    player.setSource(QUrl.fromLocalFile(path))
    player.play()
    _esperar(lambda: n[0] >= 10, segundos)
    player.stop()
    player.setSource(QUrl())
    player.deleteLater()
    return n[0]


def run(main, out_path):
    lineas, fallos = [], 0

    def check(nombre, fn, fatal=True):
        nonlocal fallos
        try:
            lineas.append(f"OK     {nombre}: {fn()}")
        except Exception as e:  # noqa: BLE001
            if fatal:
                fallos += 1
            marca = "FALLA " if fatal else "AVISO "
            lineas.append(f"{marca} {nombre}: {type(e).__name__}: {e}")
            if fatal:
                lineas.append("       " + traceback.format_exc().strip().replace("\n", "\n       "))

    # Nada de lo que haga la prueba se guarda en el settings.json del usuario
    main.save_settings = lambda _data: None

    # 1) Lo que ya revisaba --selftest (ffmpeg, opencv, certificados, iconos...)
    tmp = out_path + ".selftest"

    def selftest():
        code = main.selftest(tmp)
        with open(tmp, encoding="utf-8") as f:
            texto = f.read()
        os.remove(tmp)
        if code:
            raise RuntimeError(texto.replace("\n", " | "))
        return "todo presente"
    check("dependencias (selftest)", selftest)

    # 2) La ventana se construye y la primera búsqueda arranca sin errores
    state = {}

    def ventana():
        wallpaper = main.DesktopWallpaper()
        state["win"] = win = main.MainWindow(wallpaper, {})
        win.show()
        return "construida"
    check("abrir ventana", ventana)
    win = state.get("win")
    if win is None:
        return _guardar(out_path, lineas, fallos)

    def indicador_visible():
        if not win.busy_spin.isVisibleTo(win) or not win.busy_label.text():
            raise RuntimeError("no se ve el indicador de búsqueda mientras busca")
        return win.busy_label.text()

    def busqueda(texto, minimo=1):
        def fn():
            win.search_box.setText(texto)
            win.search(texto)
            estado = indicador_visible()
            if not _esperar(lambda: not win.loading, 60):
                raise TimeoutError("la búsqueda no terminó en 60 s")
            if win.results.count() < minimo:
                raise RuntimeError(f"solo {win.results.count()} resultados (status: {win.status.currentMessage()})")
            if not _esperar(lambda: not win.busy_spin.isVisibleTo(win) or win.loading, 5):
                raise RuntimeError("el indicador de búsqueda no se ocultó al terminar")
            return f"{win.results.count()} resultados  ·  mientras buscaba: «{estado}»"
        return fn

    check("catálogo inicial (lo más nuevo)", busqueda(""))
    check("búsqueda en español traducida", busqueda("atardecer en la playa"))
    check("búsqueda de anime", busqueda("naruto"))

    def mas_paginas():
        antes, pagina = win.results.count(), win.page
        win.exhausted = False
        win.load_more()
        if not _esperar(lambda: not win.loading, 60):
            raise TimeoutError("la página siguiente no llegó en 60 s")
        if win.page <= pagina and not win.exhausted:
            raise RuntimeError("no avanzó de página")
        return f"página {win.page}: {antes} → {win.results.count()} resultados"
    check("cargar más páginas", mas_paginas)

    def miniaturas():
        def con_imagen():
            return sum(1 for i in range(win.results.count()) if not win.results.item(i).icon().isNull())
        _esperar(lambda: con_imagen() >= min(6, win.results.count()), 40)
        n = con_imagen()
        if n == 0:
            raise RuntimeError("no llegó ninguna miniatura en 40 s")
        return f"{n} de {win.results.count()} con imagen"
    check("miniaturas", miniaturas)

    def vista_previa():
        from PySide6.QtCore import Qt
        info = win.results.item(0).data(Qt.UserRole)
        path = main.fetch_preview(info)
        size = os.path.getsize(path)
        if size < 10_000:
            raise RuntimeError(f"archivo de vista previa muy chico ({size} bytes)")
        return f"{info['source']}: {size // 1024} KB"
    check("descargar vista previa", vista_previa)

    # 3) Cada origen por separado: si uno se cae se avisa, pero no frena la publicación
    for nombre, modulo in main.SOURCES.items():
        def origen(modulo=modulo):
            items = modulo.search("nature", 1)
            if not items:
                raise RuntimeError("0 resultados")
            return f"{len(items)} resultados"
        check(f"origen {nombre}", origen, fatal=False)

        def vista_previa_origen(modulo=modulo):
            # Que se VEA, no solo que baje: un códec que Qt no decodifica (AV1) deja la ventana negra,
            # y un resultado sin video (paquete WEB de DesktopHut) no tiene clip.
            items = modulo.search("", 1)[:3]
            if not items:
                raise RuntimeError("0 resultados")
            errores = []
            for info in items:
                try:
                    cuadros = _cuadros_reproducidos(main.fetch_preview(info))
                except Exception as e:  # noqa: BLE001
                    errores.append(f"{info['title'][:30]}: {e}")
                    continue
                if cuadros:
                    return f"{info['title'][:30]}: {cuadros} cuadros en 3 s"
                errores.append(f"{info['title'][:30]}: 0 cuadros (¿códec no soportado?)")
            raise RuntimeError(" | ".join(errores))
        check(f"vista previa se reproduce ({nombre})", vista_previa_origen, fatal=False)

    def desktophut_completo():
        # Todos los resultados, no solo uno: el sitio mezcla videos con paquetes .zip y cambia de servidor por partes
        from concurrent.futures import ThreadPoolExecutor
        dh = main.desktophut
        items = dh.search("", 1) + dh.search("", 2)
        if not items:
            raise RuntimeError("0 resultados")

        def revisar(info):
            r = dh._session.get(info["url"], timeout=30)
            r.raise_for_status()
            falta = [n for n, patron in (("video", dh._FILE_RE), ("vista previa", dh._PREVIEW_RE))
                     if not patron.search(r.text)]
            return f"{info['title'][:30]}: sin {' ni '.join(falta)}" if falta else ""
        with ThreadPoolExecutor(4) as ex:
            malos = [m for m in ex.map(revisar, items) if m]
        if malos:
            raise RuntimeError(f"{len(malos)} de {len(items)}: " + " | ".join(malos))
        return f"{len(items)} resultados, todos con video y vista previa"
    check("DesktopHut: video y vista previa en todos", desktophut_completo, fatal=False)

    def sin_resultados():
        win.search("zzqxjvwk qqzzxx")
        _esperar(lambda: not win.loading, 60)
        if win.busy_spin.isVisibleTo(win):
            raise RuntimeError("el indicador sigue girando sin resultados")
        return f"{win.results.count()} resultados, indicador oculto"
    check("búsqueda sin resultados", sin_resultados, fatal=False)

    def biblioteca():
        win._goto_page(1)
        _esperar(lambda: False, 1)
        win._goto_page(0)
        return f"{win.library.count()} videos en la biblioteca"
    check("abrir biblioteca", biblioteca)

    def cola_de_tareas():
        # dos operaciones seguidas: la segunda espera en la cola y arranca sola al terminar la primera
        from PySide6.QtCore import QTimer as _T
        orden = []

        def falsa(nombre):
            def arrancar(t):
                orden.append(nombre)
                t.etapa(0, "probando")
                t.avance(1, 2)
                _T.singleShot(300, lambda: (win._end(), t.terminar("Listo")))
            return arrancar
        t1, t2 = main.Tarea("prueba 1", ["Paso"]), main.Tarea("prueba 2", ["Paso"])
        win._encolar(t1, falsa("1"))
        win._encolar(t2, falsa("2"))
        if t2.estado != main.Tarea.COLA or t2.posicion != 1 or not win.panel_tareas.isVisible():
            raise RuntimeError(f"la segunda no quedó en cola (estado {t2.estado}, #{t2.posicion})")
        if not _esperar(lambda: t1.estado == t2.estado == main.Tarea.LISTA, 10):
            raise RuntimeError(f"no terminaron: {t1.estado}, {t2.estado}")
        if orden != ["1", "2"] or win._busy:
            raise RuntimeError(f"orden {orden}, ocupado={win._busy}")
        win.panel_tareas.quitar(t1)
        win.panel_tareas.quitar(t2)
        return "una después de la otra, con sus tarjetas"
    check("cola de descargas", cola_de_tareas)

    def recuperacion():
        # el fondo se rearma solo si deja de recibir imagen o si Qt avisa que el decodificador perdió la GPU
        import time as _t
        import desktop as d
        from PySide6.QtCore import qCritical
        from PySide6.QtMultimedia import QMediaPlayer
        w = d.DesktopWallpaper()
        rearmados = []

        class Reproductor:
            def playbackState(self):
                return QMediaPlayer.PlaybackState.PlayingState
        w._path, w._videos, w._visible, w._player = "prueba.mp4", [object()], [object()], Reproductor()
        w._desktop_alive = lambda: True
        w._rebuild = lambda: rearmados.append(_t.monotonic())
        w.pause_when_covered = False
        viejo_full = d._fullscreen_app
        d._fullscreen_app = lambda: False
        try:
            w._ultimo_fotograma = _t.monotonic()
            w._check_fullscreen()
            if rearmados:
                raise RuntimeError("se rearmó con imagen llegando bien")
            w._ultimo_fotograma = _t.monotonic() - 30  # 30 s sin imagen
            w._check_fullscreen()
            if len(rearmados) != 1:
                raise RuntimeError("no se rearmó tras 30 s sin imagen")
            main._al_perder_gpu = lambda: setattr(w, "gpu_perdida", True)
            qCritical("Unable to copy frame from decoder pool")  # el mensaje real del 26/11
            if not w.gpu_perdida:
                raise RuntimeError("el aviso de Qt no levantó la bandera")
            w._ultimo_fotograma = _t.monotonic()
            w._check_fullscreen()
            if len(rearmados) != 2:
                raise RuntimeError("no se rearmó al perder la GPU")
            for _ in range(5):  # video roto: no insistir sin parar
                w._ultimo_fotograma = _t.monotonic() - 30
                w._check_fullscreen()
            if len(rearmados) != 3:
                raise RuntimeError(f"se rearmó {len(rearmados)} veces (máximo 3 cada 5 min)")
        finally:
            d._fullscreen_app = viejo_full
            main._al_perder_gpu = None
        return "sin imagen 8 s o GPU perdida → se rearma (máx. 3 cada 5 min)"
    check("recuperación del fondo", recuperacion)

    def capa_del_fondo():
        # 08/12/2026: al iniciar sesión antes que el escritorio, el video se incrustó en Progman ENCIMA
        # de los iconos y el clic derecho del escritorio dejó de funcionar
        import desktop as d
        from PySide6.QtWidgets import QWidget
        workerw = d._find_workerw()
        if workerw and d._class_name(workerw) == "Progman":
            raise RuntimeError("sin respaldo devolvió Progman (taparía los iconos)")
        progman = d.user32.FindWindowW("Progman", None)
        prueba = QWidget()
        prueba.setWindowFlags(d.Qt.FramelessWindowHint)
        hwnd = int(prueba.winId())
        try:
            d.user32.SetParent(hwnd, progman)
            prueba.setGeometry(0, 0, 1, 1)
            prueba.show()
            d._al_fondo(hwnd)
            if d._tapa_iconos(hwnd):
                raise RuntimeError("una ventana en Progman quedó encima de los iconos")
        finally:
            prueba.hide()
            prueba.deleteLater()
        return f"capa {d._class_name(workerw) if workerw else 'pendiente'}, nunca encima de los iconos"
    check("capa del fondo detrás de los iconos", capa_del_fondo)

    def fundido():
        # 11/12/2026: el cambio entre fondos era un corte seco; ahora el viejo se desvanece sobre el nuevo
        import time as _t
        import desktop as d
        from PySide6.QtCore import QEventLoop, QTimer
        vids = main.library.videos(main.LIBRARY)
        if len(vids) < 2:
            return "omitido (hacen falta 2 videos en la biblioteca)"

        def esperar(ms):
            loop = QEventLoop()
            QTimer.singleShot(ms, loop.quit)
            loop.exec()
        w = d.DesktopWallpaper()
        try:
            w.set_video(vids[0])
            esperar(2000)
            w.set_video(vids[1], fundido=True)
            if not w._salientes:
                raise RuntimeError("no se preparó el fondo viejo para desvanecerlo")
            # se vigila cada poco: el fundido entero puede acabar en menos de 1 s y mirar una sola vez
            # fallaba a ratos. El límite queda por debajo del respaldo de 2,5 s de set_video.
            limite = _t.monotonic() + 2.0
            while w._fundiendo is None and _t.monotonic() < limite:
                esperar(30)
            if w._fundiendo is None:
                raise RuntimeError("el desvanecimiento no arrancó con el primer fotograma nuevo")
            esperar(1500)
            if w._salientes or w._fade.isActive():
                raise RuntimeError("el fondo viejo no se retiró al terminar el desvanecimiento")
            if not w.active:
                raise RuntimeError("el fondo nuevo no quedó activo")
            w.set_video(vids[0], fundido=True)  # cambio y luego otro enseguida: no debe dejar restos
            w.set_video(vids[1], fundido=True)
            esperar(200)
            w.stop()
            if w._salientes:
                raise RuntimeError("stop() dejó ventanas del fundido")
        finally:
            w.stop()
        return "el fondo viejo se desvanece sobre el nuevo y se retira solo"
    check("fundido entre fondos", fundido)

    def transiciones():
        import time as _t
        import desktop as d
        from PySide6.QtCore import QEventLoop, QTimer
        vids = main.library.videos(main.LIBRARY)
        if len(vids) < 2:
            return "omitido (hacen falta 2 videos en la biblioteca)"

        def esperar(hasta, limite):
            fin = _t.monotonic() + limite
            while not hasta() and _t.monotonic() < fin:
                loop = QEventLoop()
                QTimer.singleShot(30, loop.quit)
                loop.exec()
            return hasta()
        w = d.DesktopWallpaper()
        fallos = []
        w.registro = fallos.append
        try:
            w.set_video(vids[0])
            for i, efecto in enumerate((*d.EFECTOS, "azar"), 1):
                esperar(lambda: False, 0.8)
                w.transicion = efecto
                w.set_video(vids[i % 2], fundido=True)
                if not w._salientes or not esperar(lambda: w._fundiendo is not None, 2.0):
                    raise RuntimeError(f"{efecto}: no arrancó")
                hwnd = w._salientes[0].hwnd
                # a media transición la copia del fondo viejo ya tiene que haber cambiado
                esperar(lambda: False, 0.4)
                caja, alfa = d.wintypes.RECT(), d.ctypes.c_ubyte(255)
                recortada = d.user32.GetWindowRgnBox(hwnd, d.ctypes.byref(caja)) != 0
                d.user32.GetLayeredWindowAttributes(hwnd, None, d.ctypes.byref(alfa), None)
                if not (alfa.value < 255 if w._efecto == "fundido" else recortada):
                    raise RuntimeError(f"{w._efecto}: la copia vieja no cambia a mitad de camino")
                if not esperar(lambda: not w._salientes, 2.0):
                    raise RuntimeError(f"{efecto}: no se retiró el fondo viejo")
            w.transicion = "ninguna"
            w.set_video(vids[0], fundido=True)
            if w._salientes:
                raise RuntimeError("«Sin transición» preparó una copia del fondo viejo")
        finally:
            w.stop()
        return f"{len(d.EFECTOS)} efectos, al azar y sin transición"
    check("transiciones entre fondos", transiciones)

    def biblioteca_al_azar():
        win = state.get("win")
        if win is None:
            return "omitido"
        win.mezclar.setChecked(False)
        win.refresh_library()
        orden = [win.library.item(i).data(main.Qt.UserRole) for i in range(win.library.count())]
        distintos = 0
        for _ in range(3):
            win.mezclar.setChecked(False)
            win.mezclar.setChecked(True)
            azar = [win.library.item(i).data(main.Qt.UserRole) for i in range(win.library.count())]
            if sorted(azar) != sorted(orden):
                raise RuntimeError("al mezclar cambió qué videos se muestran")
            distintos += azar != orden
        win.mezclar.setChecked(False)
        if len(orden) > 3 and not distintos:
            raise RuntimeError("el orden al azar salió igual al alfabético 3 veces")
        return f"{len(orden)} videos, orden distinto en {distintos} de 3 intentos"
    check("biblioteca al azar", biblioteca_al_azar)

    def actualizaciones():
        # lo mismo que hace la copia instalada: consulta GitHub en un hilo (prueba también el SSL del .exe)
        from instalacion import INSTALACION, _en_hilo
        r = {}
        _en_hilo(INSTALACION.ultima_version, lambda info, error: r.update(info=info, error=error))
        if not _esperar(lambda: r, 20):
            raise RuntimeError("GitHub no respondió en 20 s")
        if r["error"]:
            raise r["error"]
        info = r["info"]
        if not info["url"].endswith("/" + INSTALACION.exe_nombre) or info["tamano"] < 10_000_000:
            raise RuntimeError(f"instalador publicado raro: {info['url']} ({info['tamano']} bytes)")
        return f"última publicada {info['version']} ({info['tamano'] / 1e6:.0f} MB), esta {INSTALACION.version}"
    check("buscar actualizaciones en GitHub", actualizaciones)

    win.tray.hide()
    win.hide()
    win._gen += 1  # que las miniaturas que sigan llegando se descarten
    # Salir con hilos de descarga vivos hace que Windows corte el proceso con 0xC0000005
    win.pool.clear()
    win.pool.waitForDone(30000)
    win.wallpaper.stop()
    win.deleteLater()
    _esperar(lambda: False, 0.5)
    return _guardar(out_path, lineas, fallos)


def _guardar(out_path, lineas, fallos):
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + f"\nRESULTADO: {'TODO OK' if not fallos else f'{fallos} FALLO(S)'}\n")
    return 0 if not fallos else 1
