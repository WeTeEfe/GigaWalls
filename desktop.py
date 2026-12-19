"""Reproduce un video en bucle detras de los iconos del escritorio (truco WorkerW)."""
import ctypes
import math
import random
import threading
import time
from ctypes import wintypes

import cv2
from PySide6.QtCore import QTimer, QUrl, Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QVideoSink
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import QApplication, QLabel

import glitches

user32 = ctypes.windll.user32
user32.FindWindowW.restype = wintypes.HWND
user32.FindWindowExW.restype = wintypes.HWND
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.IsWindow.argtypes = [wintypes.HWND]

gdi32 = ctypes.windll.gdi32
for _f in (gdi32.CreateRectRgn, gdi32.CreateEllipticRgn):
    _f.restype, _f.argtypes = ctypes.c_void_p, [ctypes.c_int] * 4
gdi32.CombineRgn.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_int]
gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
gdi32.CreatePolygonRgn.restype = ctypes.c_void_p
gdi32.CreatePolygonRgn.argtypes = [ctypes.POINTER(wintypes.POINT), ctypes.c_int, ctypes.c_int]
user32.SetWindowRgn.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.BOOL]

# formas de cambiar de fondo: todas retiran poco a poco la copia fija del viejo
EFECTOS = ("fundido", "deslizar", "cortinilla", "circulo", "mosaico", "panal")
_COLUMNAS, _FILAS = 24, 14  # cuadros del mosaico (casi cuadrados en 16:9)

shell32 = ctypes.windll.shell32
dwmapi = ctypes.windll.dwmapi
user32.MonitorFromWindow.restype = ctypes.c_void_p
user32.MonitorFromPoint.restype = ctypes.c_void_p
user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]

SHELL_CLASSES = {"Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd"}

# QUNS_BUSY (pantalla completa), QUNS_RUNNING_D3D_FULL_SCREEN, QUNS_PRESENTATION_MODE
FULLSCREEN_STATES = {2, 3, 4}
_QUNS_BUSY = 2

# comandos de la barra de tareas: «Minimizar todo» y deshacerlo (lo mismo que Win+M / Win+Shift+M)
_MINIMIZAR_TODO, _DESHACER_MINIMIZAR = 419, 416


def _cuadros(ancho, alto):
    """Piezas del mosaico: esquinas de cada cuadro."""
    xs = [ancho * c // _COLUMNAS for c in range(_COLUMNAS + 1)]
    ys = [alto * f // _FILAS for f in range(_FILAS + 1)]
    return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for y0, y1 in zip(ys, ys[1:]) for x0, x1 in zip(xs, xs[1:])]


def _hexagonos(ancho, alto):
    """Piezas del panal: hexágonos con punta arriba que cubren toda la pantalla."""
    paso = ancho / 12                 # ancho de cada celda
    radio = paso / math.sqrt(3)
    r, m = radio + 1, paso / 2 + 1    # 1 px de más: sin él quedaban rayitas entre celdas vecinas
    piezas = []
    for fila in range(int(alto / (radio * 1.5)) + 2):
        y = fila * radio * 1.5
        for col in range(13 + (fila % 2 == 0)):
            x = col * paso + (paso / 2 if fila % 2 else 0)
            piezas.append([(round(x + dx), round(y + dy)) for dx, dy in
                           ((0, -r), (m, -r / 2), (m, r / 2), (0, r), (-m, r / 2), (-m, -r / 2))])
    return piezas


def _barra_tareas(comando):
    barra = user32.FindWindowW("Shell_TrayWnd", None)
    if barra:
        user32.PostMessageW(barra, 0x0111, comando, 0)  # WM_COMMAND


def minimizar_ventanas():
    """Minimiza todas las ventanas para que se vea el escritorio con el fondo nuevo."""
    _barra_tareas(_MINIMIZAR_TODO)


def restaurar_ventanas():
    """Devuelve las ventanas que minimizó minimizar_ventanas()."""
    _barra_tareas(_DESHACER_MINIMIZAR)


def _find_workerw(respaldo=False):
    """Devuelve el HWND del WorkerW que queda detras de los iconos, o None si el escritorio del
    Explorador todavia no existe (inicio de sesion, o el Explorador se esta reiniciando).

    Con `respaldo`, si esa capa no aparece se devuelve Progman: ahi el video comparte padre con los
    iconos y hay que dejarlo debajo de ellos (ver _al_fondo). Sin respaldo nunca se devuelve Progman:
    al iniciar sesion GigaWalls puede arrancar antes que el escritorio, y antes se incrustaba en
    Progman ENCIMA de los iconos (no se veian y el clic derecho del escritorio dejaba de funcionar)."""
    progman = user32.FindWindowW("Progman", None)
    if not progman:
        return None
    for wparam, lparam in ((0xD, 1), (0, 0)):
        workerw = _buscar_workerw(progman, wparam, lparam)
        if workerw:
            return workerw
    if user32.FindWindowExW(progman, None, "SHELLDLL_DefView", None):
        # Windows 11 24H2+: los iconos se quedan en Progman y el WorkerW del fondo va dentro, debajo
        workerw = user32.FindWindowExW(progman, None, "WorkerW", None)
        if workerw:
            return workerw
        return progman if respaldo else None
    return None  # aun no hay capa de iconos: el escritorio esta a medio crear


def _buscar_workerw(progman, wparam, lparam):
    """Pide al Explorador separar los iconos de Progman (mensaje 0x052C) y devuelve el WorkerW que
    queda detras de ellos, o None. En algunas PCs con Windows 10 solo funciona con (0xD, 1)."""
    result = wintypes.DWORD()
    user32.SendMessageTimeoutW(progman, 0x052C, wparam, lparam, 0, 1000, ctypes.byref(result))

    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum(hwnd, _):
        if hwnd != progman and user32.FindWindowExW(hwnd, None, "SHELLDLL_DefView", None):
            # los iconos ya pasaron a un WorkerW propio: el WorkerW hermano siguiente es el del fondo
            found.append(user32.FindWindowExW(None, hwnd, "WorkerW", None))
        return True

    user32.EnumWindows(enum, 0)
    return next((h for h in found if h), None)


_SWP_FONDO = 0x0001 | 0x0002 | 0x0010 | 0x0200  # NOSIZE | NOMOVE | NOACTIVATE | NOOWNERZORDER
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.GetWindow.restype = wintypes.HWND
user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]


def _al_fondo(hwnd):
    """Manda la ventana al fondo entre sus hermanas (debajo de la capa de iconos si comparten padre)."""
    user32.SetWindowPos(hwnd, wintypes.HWND(1), 0, 0, 0, 0, _SWP_FONDO)  # HWND_BOTTOM


def _tapa_iconos(hwnd):
    """True si la ventana quedo por encima de SHELLDLL_DefView (su hermana) en el orden Z."""
    h = user32.GetWindow(hwnd, 2)  # GW_HWNDNEXT: las que estan debajo
    while h:
        if _class_name(h) == "SHELLDLL_DefView":
            return True
        h = user32.GetWindow(h, 2)
    return False


class _MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


user32.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.POINTER(_MONITORINFO)]
user32.GetWindowLongW.restype = ctypes.c_long
user32.GetLayeredWindowAttributes.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD),
                                              ctypes.POINTER(ctypes.c_ubyte),
                                              ctypes.POINTER(wintypes.DWORD)]

# WS_EX_TRANSPARENT, WS_EX_TOOLWINDOW, WS_EX_NOACTIVATE: overlays y ventanas auxiliares que no tapan
_IGNORED_EXSTYLE = 0x20 | 0x80 | 0x08000000
_WS_EX_LAYERED = 0x80000


def _frame_rect(hwnd):
    """Rectangulo visible de la ventana (sin el borde invisible que Windows anade al maximizar)."""
    r = wintypes.RECT()
    if dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:  # EXTENDED_FRAME_BOUNDS
        user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r


def _invisible_layered(hwnd, exstyle):
    """Ventana en capas totalmente transparente (overlays de juegos, grabadores, etc.)."""
    if not exstyle & _WS_EX_LAYERED:
        return False
    alpha, flags = ctypes.c_ubyte(), wintypes.DWORD()
    if not user32.GetLayeredWindowAttributes(hwnd, None, ctypes.byref(alpha), ctypes.byref(flags)):
        return False
    return bool(flags.value & 0x2) and alpha.value < 10  # LWA_ALPHA casi 0


def _covering_monitor(hwnd):
    """Monitor que `hwnd` tapa de verdad (cubre casi toda su area de trabajo), o None.

    No basta con IsZoomed ni con el tamano: muchas apps (Spotify, overlays de NVIDIA/Steam/Discord,
    ventanas auxiliares) se declaran maximizadas o miden lo que la pantalla siendo invisibles."""
    if not hwnd or not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
        return None
    if _class_name(hwnd) in SHELL_CLASSES:
        return None
    exstyle = user32.GetWindowLongW(hwnd, -20) & 0xFFFFFFFF
    if exstyle & _IGNORED_EXSTYLE or _invisible_layered(hwnd, exstyle):
        return None
    cloaked = ctypes.c_int()  # ventanas de apps UWP ocultas o de otro escritorio virtual
    dwmapi.DwmGetWindowAttribute(hwnd, 14, ctypes.byref(cloaked), 4)
    if cloaked.value:
        return None
    monitor = user32.MonitorFromWindow(hwnd, 2)
    info = _MONITORINFO(cbSize=ctypes.sizeof(_MONITORINFO))
    if not monitor or not user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
        return None
    r, work = _frame_rect(hwnd), info.rcWork
    ix = max(0, min(r.right, work.right) - max(r.left, work.left))
    iy = max(0, min(r.bottom, work.bottom) - max(r.top, work.top))
    area = (work.right - work.left) * (work.bottom - work.top)
    return monitor if area > 0 and ix * iy >= 0.9 * area else None


def _covered_monitors():
    """Monitores que de verdad quedan tapados por una ventana maximizada o a pantalla completa."""
    covered = set()

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum(hwnd, _):
        monitor = _covering_monitor(hwnd)
        if monitor:
            covered.add(monitor)
        return True

    user32.EnumWindows(enum, 0)
    return covered


def _fullscreen_app():
    """True si hay una app a pantalla completa (juego, video, presentacion).

    El aviso de Windows de «pantalla completa» (QUNS_BUSY) se fija en la ventana de arriba que mide
    lo que el monitor, aunque sea invisible: el overlay de NVIDIA GeForce (CEF-OSC-WIDGET, 1920x1080)
    lo dispara al minimizar todo y el fondo se pausaba con el escritorio a la vista. Por eso ese aviso
    solo vale si la ventana en primer plano de verdad tapa su monitor; los de Direct3D exclusivo y
    modo presentacion se respetan siempre."""
    state = ctypes.c_int()
    shell32.SHQueryUserNotificationState(ctypes.byref(state))
    if state.value not in FULLSCREEN_STATES:
        return False
    if state.value == _QUNS_BUSY:
        return _covering_monitor(user32.GetForegroundWindow()) is not None
    return True


# Avisos de Windows cuando una ventana cambia (SetWinEventHook). Con ellos el fondo se reanuda en el
# momento en que se minimiza o restaura la ventana que lo tapaba, en vez de esperar a la revisión de
# cada segundo (se veía congelado un rato al volver de una ventana maximizada al escritorio).
_WinEventProc = ctypes.WINFUNCTYPE(None, wintypes.HANDLE, wintypes.DWORD, wintypes.HWND,
                                   wintypes.LONG, wintypes.LONG, wintypes.DWORD, wintypes.DWORD)
user32.SetWinEventHook.restype = wintypes.HANDLE
user32.SetWinEventHook.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, _WinEventProc,
                                   wintypes.DWORD, wintypes.DWORD, wintypes.DWORD]
user32.GetAncestor.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
_EVENTOS_VENTANA = (
    (0x0003, 0x0003),  # EVENT_SYSTEM_FOREGROUND: cambió la ventana activa (también Win+D)
    (0x000B, 0x000B),  # EVENT_SYSTEM_MOVESIZEEND: terminó de arrastrar/redimensionar
    (0x0016, 0x0017),  # EVENT_SYSTEM_MINIMIZESTART / MINIMIZEEND
    (0x8002, 0x8003),  # EVENT_OBJECT_SHOW / HIDE: se abrió o cerró una ventana
    (0x800B, 0x800B),  # EVENT_OBJECT_LOCATIONCHANGE: maximizar/restaurar con el botón
)


def _vigilar_ventanas(aviso):
    """Llama `aviso()` cuando cambia alguna ventana principal. Devuelve lo que hay que mantener vivo."""
    def proc(_hook, evento, hwnd, objeto, hijo, _hilo, _t):
        # solo la ventana en sí (no el cursor ni sus controles) y solo ventanas principales
        if objeto != 0 or hijo != 0 or not hwnd:
            return
        if evento in (0x8002, 0x8003, 0x800B) and user32.GetAncestor(hwnd, 2) != hwnd:  # GA_ROOT
            return
        aviso()
    callback = _WinEventProc(proc)
    # WINEVENT_OUTOFCONTEXT | WINEVENT_SKIPOWNPROCESS: llegan por la cola de mensajes del hilo principal
    hooks = [user32.SetWinEventHook(a, b, None, callback, 0, 0, 0x0000 | 0x0002) for a, b in _EVENTOS_VENTANA]
    return callback, hooks


def _class_name(hwnd):
    buf = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, buf, 256)
    return buf.value


def _embed(widget, screen, workerw):
    """Coloca el widget detras de los iconos, cubriendo exactamente `screen`."""
    virtual = QApplication.primaryScreen().virtualGeometry()
    geo = screen.geometry()
    widget.setWindowFlags(Qt.FramelessWindowHint)
    widget.hwnd = int(widget.winId())  # fuerza la creacion del HWND; se guarda para saber si sigue vivo
    user32.SetParent(widget.hwnd, workerw)
    widget.setGeometry(geo.x() - virtual.x(), geo.y() - virtual.y(), geo.width(), geo.height())
    widget.show()
    _al_fondo(widget.hwnd)


class _ScreenWallpaper(QVideoWidget):
    def __init__(self, screen, workerw):
        super().__init__()
        self.target_screen = screen  # screen() no sirve: tras incrustarla en WorkerW da siempre la principal
        self.setAspectRatioMode(Qt.KeepAspectRatioByExpanding)
        _embed(self, screen, workerw)


class _StillWallpaper(QLabel):
    """Fotograma fijo del video para pantallas donde no merece la pena reproducirlo."""

    def __init__(self, screen, workerw, frame):
        super().__init__()
        self.target_screen = screen
        size = screen.geometry().size() * screen.devicePixelRatio()
        pm = QPixmap.fromImage(frame).scaled(size, Qt.KeepAspectRatioByExpanding,
                                             Qt.SmoothTransformation)
        x, y = (pm.width() - size.width()) // 2, (pm.height() - size.height()) // 2
        self.setPixmap(pm.copy(x, y, size.width(), size.height()))
        _embed(self, screen, workerw)


def _first_frame(path):
    """Fotograma representativo (~1 s) del video como QImage, o None."""
    cap = cv2.VideoCapture(path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, 30)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return None
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    h, w, _ = rgb.shape
    return QImage(rgb.data, w, h, 3 * w, QImage.Format_RGB888).copy()


class DesktopWallpaper:
    def __init__(self, glitch_cache=None):
        self._glitch_cache = glitches.Cache(glitch_cache) if glitch_cache else None
        self._skip = []  # tramos (inicio_us, fin_us) del video actual que no se muestran (ver glitches.py)
        self.all_screens = False  # False: video en la principal, imagen fija en las demas
        self.pause_when_covered = True
        self._videos = []  # pantallas que reproducen video
        self._stills = []  # pantallas con imagen fija
        self._player = None
        self._path = None
        self._workerw = None  # None con _path puesto: fondo pendiente, el escritorio aun no esta listo
        self._en_progman = False  # respaldo: incrustado en Progman junto a los iconos (ver _find_workerw)
        self._esperando_desde = None  # desde cuando se espera la capa del fondo del escritorio
        self._busqueda = 0.0  # ultima vez que se busco la capa correcta estando en Progman
        self._sink = None  # recibe los fotogramas del reproductor; de aqui se reparten a las pantallas
        self._visible = []  # pantallas de video a las que se les reparten fotogramas (las que se ven)
        self._paused_by_user = False
        self._auto_paused = False
        self._timer = QTimer()
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._check_fullscreen)
        # Win+P o enchufar/apagar un monitor: se espera a que Windows termine de reacomodar y se recoloca el fondo
        self._relayout = QTimer()
        self._relayout.setSingleShot(True)
        self._relayout.setInterval(1500)
        self._relayout.timeout.connect(self._on_screens_changed)
        self._hooked = False
        # Revisión inmediata al cambiar una ventana: a los 80 ms y otra vez a los 450 ms (la animación de
        # minimizar/restaurar tarda; la segunda ve el estado final). Arrastrar una ventana manda decenas
        # de avisos: mientras el temporizador está en marcha no se reinicia, así se revisa a lo sumo cada 80 ms.
        self._pronto, self._final = QTimer(), QTimer()
        for t, ms in ((self._pronto, 80), (self._final, 450)):
            t.setSingleShot(True)
            t.setInterval(ms)
            t.timeout.connect(self._check_fullscreen)
        self._vigia = None
        # Transición entre fondos: el último fotograma del fondo viejo queda encima y se va retirando
        self.transicion = "fundido"  # uno de EFECTOS, "azar" o "ninguna"
        self._efecto = "fundido"     # el que se está usando en el cambio en curso
        self._origen = {}            # hwnd -> (x, y, ancho, alto) de cada copia al empezar
        self._teselas = {}           # mosaico y panal: hwnd -> [región que queda, piezas quitadas, piezas]
        self._salientes = []   # imágenes fijas (ventanas) del fondo anterior, mientras se desvanecen
        self._fundido_listo = False  # True: al llegar el primer fotograma nuevo arranca el desvanecimiento
        self._fundiendo = None       # instante (monotonic) en que empezó el desvanecimiento
        self._fade = QTimer()
        self._fade.setTimerType(Qt.PreciseTimer)
        self._fade.setInterval(16)
        self._fade.timeout.connect(self._paso_fundido)
        # Vigilante: si el reproductor deja de entregar fotogramas (la tarjeta de video se reinició al
        # actualizar el driver, volver de suspensión...) se rearma todo. Antes el fondo quedaba congelado.
        self._ultimo_fotograma = time.monotonic()
        self._recuperaciones = []  # cuándo se rearmó (para no entrar en bucle si el video está roto)
        self.gpu_perdida = False   # lo pone el registro de Qt al ver «decoder pool»: se rearma en <1 s
        self.registro = lambda texto: None  # main lo conecta a crash.log

    SIN_FOTOGRAMAS = 8  # segundos reproduciendo sin recibir imagen antes de rearmar
    ESPERA_ESCRITORIO = 20  # segundos esperando la capa del fondo antes de usar Progman de respaldo

    def _hook_screens(self):
        if self._hooked:
            return
        self._hooked = True
        app = QApplication.instance()
        for signal in (app.screenAdded, app.screenRemoved, app.primaryScreenChanged):
            signal.connect(lambda *_: self._relayout.start())
        self._vigia = _vigilar_ventanas(self._ventana_cambio)

    def _ventana_cambio(self):
        if not self._videos:
            return
        if not self._pronto.isActive():
            self._pronto.start()
        self._final.start()

    def _on_screens_changed(self):
        if self._path:
            self.set_video(self._path)

    def _make_player(self):
        player = QMediaPlayer()
        audio = QAudioOutput()
        audio.setMuted(True)
        player.setAudioOutput(audio)
        player.setLoops(QMediaPlayer.Loops.Infinite)
        player._audio = audio  # evita que el GC lo destruya
        return player

    DURACION_FUNDIDO = 0.8  # segundos

    def _capturar(self):
        """Lo que se ve ahora en cada pantalla: (pantalla, QImage)."""
        out = []
        for w in self._videos + self._stills:
            try:
                video = isinstance(w, _ScreenWallpaper)
                img = w.videoSink().videoFrame().toImage() if video else w.pixmap().toImage()
            except Exception:  # noqa: BLE001 - sin imagen simplemente no hay fundido
                continue
            if not img.isNull():
                out.append((w.target_screen, img))
        return out

    def _cubrir(self):
        """Pone encima del fondo actual una copia fija ya pintada y la devuelve. Se hace ANTES de
        destruir el viejo: una ventana recién creada no se pinta hasta volver al bucle de eventos, y
        montar el video nuevo tarda; en ese hueco la pantalla daba un fogonazo casi blanco."""
        workerw = self._workerw
        if not workerw or not user32.IsWindow(workerw):
            return []
        # en Progman (respaldo) los iconos son hermanas: la copia va justo debajo de ellos
        encima = None
        if self._en_progman:
            encima = user32.FindWindowExW(workerw, None, "SHELLDLL_DefView", None)
        copias = []
        for screen, img in self._capturar():
            try:
                w = _StillWallpaper(screen, workerw, img)
                # en capas desde ya: ponerlo al empezar el fundido hacía parpadear la ventana
                user32.SetWindowLongW(w.hwnd, -20, user32.GetWindowLongW(w.hwnd, -20) | _WS_EX_LAYERED)
                user32.SetLayeredWindowAttributes(w.hwnd, 0, 255, 2)  # LWA_ALPHA
                user32.SetWindowPos(w.hwnd, encima, 0, 0, 0, 0, _SWP_FONDO)  # None = HWND_TOP
                w.repaint()
                copias.append(w)
            except Exception as e:  # noqa: BLE001
                self.registro(f"No se pudo preparar el fundido: {e}")
        return copias

    def set_video(self, path, fundido=False):
        """fundido: el cambio lo pidió el usuario o la rotación; se hace con la transición elegida en vez de
        cortar en seco."""
        copias, anterior = [], self._workerw
        if fundido and self._videos and self.transicion != "ninguna":
            if self._salientes and self._fundiendo is None:
                # cambio tras cambio: el anterior aún no tenía imagen, se conserva la copia que hay
                copias, self._salientes = self._salientes, []
            else:
                copias = self._cubrir()
        self.stop()
        self._hook_screens()
        self._path = path
        workerw = _find_workerw()
        if workerw:
            self._esperando_desde = None
        else:
            ahora = time.monotonic()
            if self._esperando_desde is None:
                self._esperando_desde = ahora
            elif ahora - self._esperando_desde > self.ESPERA_ESCRITORIO:
                workerw = _find_workerw(respaldo=True)
        self._workerw = workerw
        self._en_progman = bool(workerw) and _class_name(workerw) == "Progman"
        if self._en_progman:
            self.registro("El escritorio no creó la capa del fondo: se usa Progman, debajo de los iconos")
        self._salientes = copias
        if workerw != anterior:  # el escritorio cambió: las copias se quedaron en la capa vieja
            self._quitar_salientes()
        if not workerw:
            # Sin escritorio (el Explorador aun no arranco o se esta reiniciando) no hay donde incrustar
            # el video: se deja pendiente y _check_fullscreen lo reintenta cada 2 s.
            self._timer.start()
            return
        primary_screen = QApplication.primaryScreen()
        screens = QApplication.screens()
        screens.sort(key=lambda s: s is not primary_screen)  # la principal primero
        still = None if self.all_screens else _first_frame(path)
        for screen in screens:
            if self.all_screens or screen is primary_screen or still is None:
                self._videos.append(_ScreenWallpaper(screen, workerw))
            else:
                self._stills.append(_StillWallpaper(screen, workerw, still))
        # Un solo reproductor: se decodifica una vez hacia un sumidero propio y los fotogramas se
        # reparten solo a las pantallas que se ven (ver _route). Una pantalla tapada conserva su
        # ultimo fotograma y no gasta GPU en dibujar.
        self._player = self._make_player()
        self._player.errorOccurred.connect(self._on_error)
        self._ultimo_fotograma = time.monotonic()
        self.gpu_perdida = False
        self._sink = QVideoSink()
        self._sink.videoFrameChanged.connect(self._on_frame)
        self._load_glitches(path)
        self._player.setVideoOutput(self._sink)
        self._route(self._videos)
        self._player.setSource(QUrl.fromLocalFile(path))
        self._player.play()
        self._paused_by_user = False
        self._timer.start()
        if self._salientes:
            self._fundido_listo = True
            QTimer.singleShot(2500, self._iniciar_fundido)  # si el nuevo video tarda, no dejar el viejo congelado

    def _iniciar_fundido(self):
        if not self._salientes or self._fundiendo is not None:
            return
        self._fundido_listo = False
        if self.transicion in EFECTOS:
            self._efecto = self.transicion
        else:  # al azar, sin repetir el anterior
            self._efecto = random.choice([e for e in EFECTOS if e != self._efecto])
        self._origen = {}
        for w in self._salientes:
            r, padre = wintypes.RECT(), wintypes.POINT(0, 0)
            user32.GetWindowRect(w.hwnd, ctypes.byref(r))
            user32.ClientToScreen(self._workerw, ctypes.byref(padre))
            self._origen[w.hwnd] = (r.left - padre.x, r.top - padre.y, r.right - r.left, r.bottom - r.top)
        self._fundiendo = time.monotonic()
        self._fade.start()

    def _paso_fundido(self):
        t = (time.monotonic() - (self._fundiendo or 0)) / self.DURACION_FUNDIDO
        if t >= 1:
            self._quitar_salientes()
            return
        avance = t * t * (3 - 2 * t)  # suavizado (entra y sale despacio)
        for w in self._salientes:
            try:
                self._retirar(w.hwnd, avance)
            except Exception:  # noqa: BLE001
                pass

    def _retirar(self, hwnd, avance):
        """Deja la copia del fondo viejo como toca cuando la transición va por `avance` (de 0 a 1)."""
        if self._efecto == "fundido":
            user32.SetLayeredWindowAttributes(hwnd, 0, int(255 * (1 - avance)), 2)
            return
        x, y, ancho, alto = self._origen[hwnd]
        if self._efecto in ("mosaico", "panal"):
            user32.SetWindowRgn(hwnd, self._region_teselas(hwnd, ancho, alto, avance), True)
            return
        corte = int(ancho * avance)
        if self._efecto == "circulo":  # un agujero que crece desde el centro
            radio = int(math.hypot(ancho, alto) / 2 * avance) + 1
            region = gdi32.CreateRectRgn(0, 0, ancho, alto)
            hueco = gdi32.CreateEllipticRgn(ancho // 2 - radio, alto // 2 - radio,
                                            ancho // 2 + radio, alto // 2 + radio)
            gdi32.CombineRgn(region, region, hueco, 4)  # RGN_DIFF
            gdi32.DeleteObject(hueco)
        else:  # cortinilla y deslizar: queda la parte derecha de la copia
            region = gdi32.CreateRectRgn(corte, 0, ancho, alto)
        user32.SetWindowRgn(hwnd, region, True)  # Windows se queda con la región
        if self._efecto == "deslizar":
            # se corre a la izquierda; el recorte evita que se asome en el monitor de al lado
            user32.SetWindowPos(hwnd, None, x - corte, y, 0, 0, 0x0001 | 0x0004 | 0x0010)

    def _region_teselas(self, hwnd, ancho, alto, avance):
        """Mosaico y panal: región con las piezas que aún quedan; solo se restan las que tocan en este paso."""
        estado = self._teselas.get(hwnd)
        if estado is None:
            piezas = _hexagonos(ancho, alto) if self._efecto == "panal" else _cuadros(ancho, alto)
            random.shuffle(piezas)
            estado = self._teselas[hwnd] = [gdi32.CreateRectRgn(0, 0, ancho, alto), 0, piezas]
        total = int(len(estado[2]) * avance)
        for puntos in estado[2][estado[1]:total]:
            pieza = gdi32.CreatePolygonRgn((wintypes.POINT * len(puntos))(*puntos), len(puntos), 1)  # ALTERNATE
            gdi32.CombineRgn(estado[0], estado[0], pieza, 4)  # RGN_DIFF
            gdi32.DeleteObject(pieza)
        estado[1] = total
        copia = gdi32.CreateRectRgn(0, 0, 0, 0)
        gdi32.CombineRgn(copia, estado[0], None, 5)  # RGN_COPY: la ventana se queda con la que recibe
        return copia

    def _quitar_salientes(self):
        self._fade.stop()
        for estado in self._teselas.values():
            gdi32.DeleteObject(estado[0])
        self._teselas = {}
        for w in self._salientes:
            w.hide()
            w.deleteLater()
        self._salientes = []
        self._fundido_listo = False
        self._fundiendo = None

    def stop(self):
        self._timer.stop()
        self._quitar_salientes()
        # Orden de cierre: cortar el reenvio de fotogramas, parar el reproductor y soltar la salida
        # de video ANTES de destruir los widgets; el reproductor se libera despues (deleteLater),
        # no en medio de una decodificacion.
        self._route([])
        if self._player:
            player, self._player = self._player, None
            player.stop()
            player.setVideoOutput(None)
            player.setSource(QUrl())
            player.deleteLater()
            player._audio.deleteLater()
        if self._sink:
            try:
                self._sink.videoFrameChanged.disconnect(self._on_frame)
            except (RuntimeError, TypeError):
                pass
            self._sink.deleteLater()
            self._sink = None
        for w in self._videos + self._stills:
            w.hide()
            w.deleteLater()
        self._videos.clear()
        self._stills.clear()
        self._path = None
        self._workerw = None

    @property
    def active(self):
        return bool(self._videos)

    @property
    def paused(self):
        return self._paused_by_user

    def toggle_pause(self):
        self._paused_by_user = not self._paused_by_user
        self._apply_state()

    def _apply_state(self):
        pause = self._paused_by_user or self._auto_paused
        if self._player:
            self._player.pause() if pause else self._player.play()

    @staticmethod
    def _monitor_of(w):
        """Monitor de Windows (HMONITOR) donde esta la pantalla de video `w`."""
        # Por su propio HWND: calcularlo desde la geometria de Qt falla con monitores de distinto
        # escalado (Qt no escala la esquina de cada pantalla).
        monitor = user32.MonitorFromWindow(w.hwnd, 2) if user32.IsWindow(w.hwnd) else None
        if monitor:
            return monitor
        g = w.target_screen.geometry()
        r = w.target_screen.devicePixelRatio()
        pt = wintypes.POINT(int((g.x() + g.width() / 2) * r), int((g.y() + g.height() / 2) * r))
        return user32.MonitorFromPoint(pt, 2)  # MONITOR_DEFAULTTONEAREST

    def _route(self, visible):
        """Envia fotogramas solo a las pantallas de `visible`; las demas conservan el ultimo."""
        self._visible = list(visible)

    def _load_glitches(self, path):
        """Busca los fotogramas defectuosos del video (en segundo plano la primera vez)."""
        self._skip = []
        cache = self._glitch_cache
        if not cache:
            return
        spans = cache.get(path)
        if spans is not None:
            self._skip = spans
            return

        def job():
            try:
                found = glitches.analyze(path)
            except Exception:  # noqa: BLE001 - sin analisis se reproduce tal cual
                return
            cache.put(path, found)
            if self._path == path:
                self._skip = found
        threading.Thread(target=job, daemon=True).start()

    def _on_frame(self, frame):
        # Fotogramas que no se pasan a la pantalla (esta conserva el ultimo bueno): los vacios que
        # puede mandar el reproductor al dar la vuelta y los defectuosos del propio archivo, que en
        # bucle se ven como un destello en cada vuelta.
        if not frame.isValid():
            return
        self._ultimo_fotograma = time.monotonic()
        t = frame.startTime()
        if t >= 0:
            for t0, t1 in self._skip:
                if t0 - 3000 <= t < t1 - 3000:
                    return
        for w in self._visible:
            w.videoSink().setVideoFrame(frame)
        if self._fundido_listo:  # ya hay imagen nueva debajo: se desvanece el fondo viejo
            QTimer.singleShot(60, self._iniciar_fundido)
            self._fundido_listo = False

    def _desktop_alive(self):
        """False si el Explorador se reinicio: al morir destruye su escritorio y, con el, nuestras
        ventanas incrustadas."""
        return bool(self._workerw and user32.IsWindow(self._workerw)
                    and all(user32.IsWindow(w.hwnd) for w in self._videos + self._stills))

    def _rebuild(self):
        """Vuelve a poner el fondo tras perder el escritorio (o cuando por fin aparece). Seguir
        reproduciendo sobre ventanas destruidas congela la interfaz 2 s por fotograma."""
        path, paused = self._path, self._paused_by_user
        self.set_video(path)  # si el escritorio nuevo aun no esta listo, queda pendiente otra vez
        self._paused_by_user = paused
        self._auto_paused = False
        self._apply_state()

    def _on_error(self, error, texto=""):
        if error != QMediaPlayer.Error.NoError:
            self.registro(f"Error del reproductor ({texto or error}): se rearma el fondo")
            QTimer.singleShot(1500, lambda: self._recuperar("error del reproductor"))

    def _atascado(self):
        """True si debería estar mostrando imagen y hace rato que no llega ninguna."""
        if not self._player or self._paused_by_user or self._auto_paused or not self._visible:
            return False
        if self._player.playbackState() != QMediaPlayer.PlaybackState.PlayingState:
            return False
        return time.monotonic() - self._ultimo_fotograma > self.SIN_FOTOGRAMAS

    def _recuperar(self, motivo):
        """Rearma reproductor y pantallas desde cero. A lo sumo 3 veces cada 5 minutos: si el video en sí
        está dañado no tiene sentido insistir sin parar."""
        if not self._path:
            return
        ahora = time.monotonic()
        self._recuperaciones = [t for t in self._recuperaciones if ahora - t < 300]
        if len(self._recuperaciones) >= 3:
            self._ultimo_fotograma = ahora  # se vuelve a intentar cuando pasen los 5 minutos
            return
        self._recuperaciones.append(ahora)
        self.registro(f"Fondo rearmado ({motivo})")
        self._rebuild()

    def _check_fullscreen(self):
        """Deja de dibujar donde no se ve: en cada pantalla tapada por una ventana maximizada se corta
        el video (las demas siguen), y si estan todas tapadas o hay una app a pantalla completa se
        pausa el reproductor. Tambien repone el fondo si el Explorador se reinicio."""
        if self._path and not self._desktop_alive():
            self._rebuild()
            return
        if self._en_progman and self._path and time.monotonic() - self._busqueda > 2:
            self._busqueda = time.monotonic()
            if _find_workerw():  # ya aparecio la capa correcta: mudarse ahi
                self._rebuild()
                return
            for w in self._videos + self._stills:  # que nunca quede encima de los iconos
                if _tapa_iconos(w.hwnd):
                    _al_fondo(w.hwnd)
        if not self._videos:
            return
        if self.gpu_perdida:  # el decodificador perdió la tarjeta de video: rearmar antes de que se trabe
            self.gpu_perdida = False
            self._recuperar("la tarjeta de video se reinició")
            return
        if self._atascado():
            self._recuperar(f"{self.SIN_FOTOGRAMAS} s sin fotogramas")
            return
        full = _fullscreen_app()
        visible = self._videos
        if not full and self.pause_when_covered:
            covered = _covered_monitors()
            try:
                visible = [w for w in self._videos if self._monitor_of(w) not in covered]
            except RuntimeError:
                # Se apago o desconecto un monitor (o la PC volvio de suspension): Qt ya destruyo su
                # QScreen pero _relayout aun no rehizo las pantallas (espera 1,5 s). Se espera a eso.
                self._relayout.start()
                return
            full = not visible
        if not full:
            self._route(visible)
        if full != self._auto_paused:
            self._auto_paused = full
            self._apply_state()
