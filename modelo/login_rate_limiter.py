from collections import OrderedDict, deque
from threading import Lock
import time


class _EstadoIntentos:
    def __init__(self):
        self.fallos = deque()
        self.pendientes = 0


class LimitadorIntentosLogin:
    MAX_INTENTOS = 5
    VENTANA_SEGUNDOS = 5 * 60
    MAX_ORIGENES = 1024
    MAX_COMBINACIONES = 8192
    INTERVALO_LIMPIEZA = 30

    def __init__(self, reloj=None):
        self._reloj = reloj if reloj is not None else time.monotonic
        self._origenes = OrderedDict()
        self._combinaciones = OrderedDict()
        self._ultima_limpieza = None
        self._lock = Lock()

    def reservar(self, origen, nickname):
        ahora = self._reloj()
        origen = self._normalizar_origen(origen)
        combinacion = (origen, self._normalizar_nickname(nickname))

        with self._lock:
            self._limpiar_si_corresponde(ahora)
            limite = ahora - self.VENTANA_SEGUNDOS

            estado_origen = self._obtener_estado(
                self._origenes, origen, self.MAX_ORIGENES, ahora
            )
            if estado_origen is None:
                return False
            self._expirar_fallos(estado_origen, limite)
            if (
                len(estado_origen.fallos) + estado_origen.pendientes
                >= self.MAX_INTENTOS
            ):
                return False

            estado_combinacion = self._obtener_estado(
                self._combinaciones,
                combinacion,
                self.MAX_COMBINACIONES,
                ahora,
            )
            if estado_combinacion is None:
                self._descartar_vacio(self._origenes, origen, estado_origen)
                return False
            self._expirar_fallos(estado_combinacion, limite)
            if (
                len(estado_combinacion.fallos) + estado_combinacion.pendientes
                >= self.MAX_INTENTOS
            ):
                self._descartar_vacio(
                    self._origenes, origen, estado_origen
                )
                return False

            estado_origen.pendientes += 1
            estado_combinacion.pendientes += 1
            self._origenes.move_to_end(origen)
            self._combinaciones.move_to_end(combinacion)
            return True

    def registrar_fallo(self, origen, nickname):
        ahora = self._reloj()
        origen = self._normalizar_origen(origen)
        combinacion = (origen, self._normalizar_nickname(nickname))

        with self._lock:
            estado_origen, estado_combinacion = self._obtener_pendientes(
                origen, combinacion
            )
            estado_origen.pendientes -= 1
            estado_combinacion.pendientes -= 1
            estado_origen.fallos.append(ahora)
            estado_combinacion.fallos.append(ahora)
            self._origenes.move_to_end(origen)
            self._combinaciones.move_to_end(combinacion)

    def registrar_exito(self, origen, nickname):
        origen = self._normalizar_origen(origen)
        combinacion = (origen, self._normalizar_nickname(nickname))

        with self._lock:
            estado_origen, estado_combinacion = self._obtener_pendientes(
                origen, combinacion
            )
            estado_origen.pendientes -= 1
            estado_combinacion.pendientes -= 1
            estado_combinacion.fallos.clear()
            self._descartar_vacio(
                self._combinaciones, combinacion, estado_combinacion
            )
            self._descartar_vacio(self._origenes, origen, estado_origen)

    def cancelar(self, origen, nickname):
        origen = self._normalizar_origen(origen)
        combinacion = (origen, self._normalizar_nickname(nickname))

        with self._lock:
            estado_origen, estado_combinacion = self._obtener_pendientes(
                origen, combinacion
            )
            estado_origen.pendientes -= 1
            estado_combinacion.pendientes -= 1
            self._descartar_vacio(
                self._combinaciones, combinacion, estado_combinacion
            )
            self._descartar_vacio(self._origenes, origen, estado_origen)

    def limpiar_expirados(self):
        ahora = self._reloj()
        with self._lock:
            return self._limpiar_expirados(ahora)

    def tamanos(self):
        with self._lock:
            return len(self._origenes), len(self._combinaciones)

    def _limpiar_si_corresponde(self, ahora):
        if (
            self._ultima_limpieza is None
            or ahora - self._ultima_limpieza >= self.INTERVALO_LIMPIEZA
        ):
            self._limpiar_expirados(ahora)

    def _limpiar_expirados(self, ahora):
        limite = ahora - self.VENTANA_SEGUNDOS
        eliminados = 0
        for estados in (self._origenes, self._combinaciones):
            for clave, estado in list(estados.items()):
                self._expirar_fallos(estado, limite)
                if not estado.fallos and estado.pendientes == 0:
                    del estados[clave]
                    eliminados += 1
        self._ultima_limpieza = ahora
        return eliminados

    @staticmethod
    def _expirar_fallos(estado, limite):
        while estado.fallos and estado.fallos[0] <= limite:
            estado.fallos.popleft()

    def _obtener_estado(self, estados, clave, capacidad, ahora):
        estado = estados.get(clave)
        if estado is not None:
            estados.move_to_end(clave)
            return estado

        if len(estados) >= capacidad:
            self._limpiar_expirados(ahora)
            if len(estados) >= capacidad:
                return None

        estado = _EstadoIntentos()
        estados[clave] = estado
        return estado

    def _obtener_pendientes(self, origen, combinacion):
        estado_origen = self._origenes.get(origen)
        estado_combinacion = self._combinaciones.get(combinacion)
        if (
            estado_origen is None
            or estado_combinacion is None
            or estado_origen.pendientes <= 0
            or estado_combinacion.pendientes <= 0
        ):
            raise RuntimeError("No existe una reserva de intento de login.")
        return estado_origen, estado_combinacion

    @staticmethod
    def _descartar_vacio(estados, clave, estado):
        if not estado.fallos and estado.pendientes == 0:
            estados.pop(clave, None)

    @staticmethod
    def _normalizar_origen(origen):
        if not isinstance(origen, str) or not origen:
            return "unknown"
        return origen[:64]

    @staticmethod
    def _normalizar_nickname(nickname):
        if not isinstance(nickname, str):
            return ""
        return nickname[:15]
