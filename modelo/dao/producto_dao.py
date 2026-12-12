from decimal import Decimal, InvalidOperation

from psycopg import sql

from modelo.conexion.conexionbd import ConexionBD


class OperacionRechazada(RuntimeError):
    def __init__(self, avisos):
        self.avisos = tuple(avisos)
        mensaje = "; ".join(self.avisos) or "La rutina no confirmó la operación."
        super().__init__(mensaje)


class ProductoDAO:
    _MENSAJES_EXITO = {
        "insertar": "Producto insertado correctamente.",
        "modificar": "Producto modificado correctamente.",
        "eliminar": "Producto eliminado correctamente.",
    }

    def _ejecutar(self, operacion):
        conexion_bd = ConexionBD()
        conexion = None
        try:
            conexion = conexion_bd.conectar()
            conexion_bd.limpiar_avisos()
            resultado = operacion(conexion, conexion_bd)
            conexion_bd.commit()
            return resultado
        except Exception:
            if conexion is not None and not conexion.closed:
                conexion_bd.rollback()
            raise
        finally:
            conexion_bd.desconectar()

    @staticmethod
    def _decimal(precio):
        if precio is None:
            return None
        try:
            resultado = precio if isinstance(precio, Decimal) else Decimal(str(precio))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("El precio debe ser un importe decimal válido.") from exc
        if not resultado.is_finite():
            raise ValueError("El precio debe ser un importe decimal finito.")
        return resultado

    @staticmethod
    def _normalizar_registro(registro):
        valores = {str(nombre).strip(): valor for nombre, valor in registro.items()}
        clave = valores.get("clave")
        unidad = valores.get("unidad")
        return {
            "clave": clave.strip() if isinstance(clave, str) else clave,
            "descripcion": valores.get("descripcion"),
            "unidad": unidad.strip() if isinstance(unidad, str) else unidad,
            "precio": ProductoDAO._decimal(valores.get("precio")),
            "existencia": valores.get("existencia"),
        }

    @staticmethod
    def _validar_aviso_exito(conexion_bd, operacion):
        avisos = tuple(conexion_bd.avisos)
        esperado = ProductoDAO._MENSAJES_EXITO[operacion]
        if avisos != (esperado,):
            raise OperacionRechazada(avisos)
        return esperado

    def consultar(self):
        def operacion(conexion, conexion_bd):
            nombre_cursor = "cursor_productos_dao"
            claves = []
            with conexion.cursor() as cursor:
                cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                cursor.execute(
                    "CALL inventarios.consultar_productos(%s)",
                    (nombre_cursor,),
                )
                if cursor.description is not None:
                    cursor.fetchall()

                cursor.execute(
                    sql.SQL("FETCH ALL FROM {}").format(
                        sql.Identifier(nombre_cursor)
                    )
                )
                claves = [
                    str(fila["clave"]).strip()
                    for fila in cursor.fetchall()
                    if fila.get("clave") is not None
                ]

                if not claves:
                    return []

                # La rutina de consulta devuelve money. Volvemos a obtener los
                # importes mediante la función existente y los convertimos en
                # PostgreSQL a numeric, evitando analizar símbolos regionales.
                cursor.execute(
                    """
                    SELECT producto.clave,
                           producto.descripcion,
                           producto.unidad,
                           producto.precio::numeric AS precio,
                           producto.existencia
                    FROM unnest(%s::char(6)[]) WITH ORDINALITY AS solicitados(clave, orden)
                    CROSS JOIN LATERAL
                        inventarios.fn_buscar_producto(solicitados.clave) AS producto
                    ORDER BY solicitados.orden
                    """,
                    (claves,),
                )
                return [
                    self._normalizar_registro(fila)
                    for fila in cursor.fetchall()
                ]

        return self._ejecutar(operacion)

    def buscar(self, clave):
        clave_normalizada = clave.strip() if isinstance(clave, str) else clave

        def operacion(conexion, conexion_bd):
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT producto.clave,
                           producto.descripcion,
                           producto.unidad,
                           producto.precio::numeric AS precio,
                           producto.existencia
                    FROM inventarios.fn_buscar_producto(%s::char(6)) AS producto
                    """,
                    (clave_normalizada,),
                )
                registro = cursor.fetchone()
                return (
                    self._normalizar_registro(registro)
                    if registro is not None
                    else None
                )

        return self._ejecutar(operacion)

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        return self._modificar_datos(
            "insertar",
            "CALL inventarios.insertar_producto("
            "%s::char(6), %s::varchar(80), %s::char(10), "
            "(%s::numeric)::money, %s::integer)",
            (clave, descripcion, unidad, precio, existencia),
        )

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        return self._modificar_datos(
            "modificar",
            "CALL inventarios.sp_modificar_producto("
            "%s::char(6), %s::varchar(80), %s::char(10), "
            "(%s::numeric)::money, %s::integer)",
            (clave, descripcion, unidad, precio, existencia),
        )

    def eliminar(self, clave):
        return self._modificar_datos(
            "eliminar",
            "CALL inventarios.sp_eliminar_producto(%s::char(6))",
            (clave,),
        )

    def _modificar_datos(self, tipo, consulta, parametros):
        clave = parametros[0]
        clave = clave.strip() if isinstance(clave, str) else clave
        if tipo == "eliminar":
            valores = (clave,)
        else:
            descripcion, unidad, precio, existencia = parametros[1:]
            unidad = unidad.strip() if isinstance(unidad, str) else unidad
            valores = (
                clave,
                descripcion,
                unidad,
                self._decimal(precio),
                existencia,
            )

        def operacion(conexion, conexion_bd):
            with conexion.cursor() as cursor:
                cursor.execute(consulta, valores)
            return self._validar_aviso_exito(conexion_bd, tipo)

        return self._ejecutar(operacion)
