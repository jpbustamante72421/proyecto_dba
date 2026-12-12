import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ConexionBD:
    def __init__(self):
        self._conexion = None
        self.avisos = []

    def conectar(self):
        if self._conexion is not None and not self._conexion.closed:
            return self._conexion

        load_dotenv(PROJECT_ROOT / ".env")

        required_variables = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
        missing_variables = [
            name for name in required_variables if os.getenv(name) is None
        ]
        if missing_variables:
            raise RuntimeError(
                "Faltan variables de configuración de base de datos: "
                + ", ".join(missing_variables)
            )

        try:
            port = int(os.environ["DB_PORT"])
        except ValueError as exc:
            raise ValueError("DB_PORT debe ser un número entero.") from exc

        conexion = psycopg.connect(
            host=os.environ["DB_HOST"],
            port=port,
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            row_factory=dict_row,
        )
        try:
            conexion.add_notice_handler(self._capturar_aviso)
        except Exception:
            conexion.close()
            raise

        self._conexion = conexion
        return conexion

    def desconectar(self):
        if self._conexion is not None and not self._conexion.closed:
            self._conexion.close()

    def obtener_conexion(self):
        if self._conexion is None or self._conexion.closed:
            raise RuntimeError("La conexión a PostgreSQL no está abierta.")
        return self._conexion

    def commit(self):
        self.obtener_conexion().commit()

    def rollback(self):
        self.obtener_conexion().rollback()

    def limpiar_avisos(self):
        self.avisos.clear()

    def _capturar_aviso(self, diagnostico):
        self.avisos.append(diagnostico.message_primary or str(diagnostico))
