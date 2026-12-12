import re
import secrets
import string
import sys
from decimal import Decimal
from unittest.mock import patch

import psycopg
from psycopg.pq import TransactionStatus

from modelo.conexion.conexionbd import ConexionBD
from modelo.dao.producto_dao import OperacionRechazada, ProductoDAO


_EXITO_INSERTAR = "Producto insertado correctamente."
_EXITO_MODIFICAR = "Producto modificado correctamente."
_EXITO_ELIMINAR = "Producto eliminado correctamente."
_RECHAZO_INSERTAR = (
    "Error: Todos los campos son obligatorios. No se realizó la inserción."
)

_conexiones = []
_resultados = []


class PruebaOmitida(Exception):
    pass


class PreflightBloqueado(Exception):
    pass


def _registrar(nombre, estado, detalle):
    _resultados.append((nombre, estado))
    print("{} {} — {}".format(nombre, estado, detalle))


def _ejecutar(nombre, prueba):
    try:
        detalle = prueba()
    except PruebaOmitida as exc:
        _registrar(nombre, "SKIP", str(exc))
        return False
    except Exception as exc:
        _registrar(nombre, "FAIL", type(exc).__name__)
        return False
    _registrar(nombre, "PASS", detalle)
    return True


def _conectar_rastreado(*args, **kwargs):
    conexion = _connect_original(*args, **kwargs)
    _conexiones.append(conexion)
    return conexion


def _invocar_dao(dao, metodo, *args):
    cantidad_anterior = len(_conexiones)
    resultado = getattr(dao, metodo)(*args)
    if len(_conexiones) != cantidad_anterior + 1:
        raise AssertionError("La operación no abrió exactamente una conexión.")
    if not _conexiones[-1].closed:
        raise AssertionError("La conexión de la operación no quedó cerrada.")
    return resultado


def _metadata_y_preflight():
    conexion_bd = ConexionBD()
    conexion = None
    try:
        conexion = conexion_bd.conectar()
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT column_name, data_type, character_maximum_length
                FROM information_schema.columns
                WHERE table_schema = 'inventarios'
                  AND table_name = 'producto'
                ORDER BY ordinal_position
                """
            )
            columnas = cursor.fetchall()
            nombres_columnas = [fila["column_name"] for fila in columnas]
            esperadas = [
                "clave",
                "descripcion",
                "unidad ",
                "precio",
                "existencia ",
            ]
            if nombres_columnas != esperadas:
                raise RuntimeError("Los nombres físicos de producto cambiaron.")

            cursor.execute(
                """
                SELECT p.proname, p.prokind,
                       pg_get_function_identity_arguments(p.oid) AS argumentos,
                       pg_get_functiondef(p.oid) AS definicion
                FROM pg_proc AS p
                JOIN pg_namespace AS n ON n.oid = p.pronamespace
                WHERE n.nspname = 'inventarios'
                  AND p.proname = ANY(%s)
                ORDER BY p.proname, argumentos
                """,
                (
                    [
                        "consultar_productos",
                        "fn_buscar_producto",
                        "insertar_producto",
                        "sp_modificar_producto",
                        "sp_eliminar_producto",
                    ],
                ),
            )
            rutinas = cursor.fetchall()
            por_nombre = {}
            for rutina in rutinas:
                por_nombre.setdefault(rutina["proname"], []).append(rutina)

            firmas = {
                "consultar_productos": ("p", "INOUT resultado refcursor"),
                "fn_buscar_producto": ("f", "p_clave character"),
                "insertar_producto": (
                    "p",
                    "IN p_clave character, IN p_descripcion character varying, "
                    "IN p_unidad character, IN p_precio money, "
                    "IN p_existencia integer",
                ),
                "sp_modificar_producto": (
                    "p",
                    "IN p_clave character, IN p_descripcion character varying, "
                    "IN p_unidad character, IN p_precio money, "
                    "IN p_existencia integer",
                ),
                "sp_eliminar_producto": ("p", "IN p_clave character"),
            }
            for nombre, (tipo, argumentos) in firmas.items():
                coincidencias = por_nombre.get(nombre, [])
                if len(coincidencias) != 1:
                    raise RuntimeError(
                        "La firma de la rutina {} no es única.".format(nombre)
                    )
                rutina = coincidencias[0]
                if rutina["prokind"] != tipo or rutina["argumentos"] != argumentos:
                    raise RuntimeError(
                        "La firma de la rutina {} cambió.".format(nombre)
                    )

            definiciones = {
                nombre: re.sub(
                    r"\s+",
                    " ",
                    re.sub(r"--[^\r\n]*", " ", coincidencias[0]["definicion"]).lower(),
                )
                for nombre, coincidencias in por_nombre.items()
            }

            def dml_targets(definicion):
                return re.findall(
                    r"\b(insert\s+into|update|delete\s+from)\s+"
                    r"([a-z0-9_.\"]+)",
                    definicion,
                )

            insertar = definiciones["insertar_producto"]
            if dml_targets(insertar) != [
                ("insert into", "inventarios.producto")
            ]:
                raise RuntimeError("La rutina de inserción tiene DML fuera de alcance.")
            if not re.search(
                r"values\s*\(\s*p_clave\s*,\s*p_descripcion\s*,"
                r"\s*p_unidad\s*,\s*p_precio\s*,\s*p_existencia\s*\)",
                insertar,
            ):
                raise RuntimeError(
                    "La inserción no utiliza exclusivamente los parámetros recibidos."
                )

            modificar = definiciones["sp_modificar_producto"]
            if dml_targets(modificar) != [("update", "inventarios.producto")]:
                raise RuntimeError("La rutina de modificación tiene DML fuera de alcance.")
            if not re.search(r"where\s+clave\s*=\s*p_clave\b", modificar):
                raise RuntimeError(
                    "La modificación no está limitada por la clave recibida."
                )

            eliminar = definiciones["sp_eliminar_producto"]
            if dml_targets(eliminar) != [
                ("delete from", "inventarios.producto")
            ]:
                raise RuntimeError("La rutina de eliminación tiene DML fuera de alcance.")
            if not re.search(r"where\s+clave\s*=\s*p_clave\b", eliminar):
                raise RuntimeError(
                    "La eliminación no está limitada por la clave recibida."
                )

            cursor.execute(
                """
                SELECT tgname
                FROM pg_trigger
                WHERE tgrelid = 'inventarios.producto'::regclass
                  AND NOT tgisinternal
                """
            )
            if cursor.fetchall():
                raise RuntimeError("La tabla tiene triggers externos no auditados.")

            cursor.execute(
                """
                SELECT rulename
                FROM pg_rules
                WHERE schemaname = 'inventarios' AND tablename = 'producto'
                """
            )
            if cursor.fetchall():
                raise RuntimeError("La tabla tiene reglas no auditadas.")

            cursor.execute(
                """
                SELECT policyname
                FROM pg_policies
                WHERE schemaname = 'inventarios' AND tablename = 'producto'
                """
            )
            if cursor.fetchall():
                raise RuntimeError("La tabla tiene políticas RLS no auditadas.")

            cursor.execute(
                """
                SELECT relrowsecurity, relforcerowsecurity
                FROM pg_class
                WHERE oid = 'inventarios.producto'::regclass
                """
            )
            rls = cursor.fetchone()
            if rls["relrowsecurity"] or rls["relforcerowsecurity"]:
                raise RuntimeError("La tabla tiene RLS habilitado.")

        conexion_bd.commit()
        return len(rutinas)
    except Exception:
        if conexion is not None and not conexion.closed:
            conexion_bd.rollback()
        raise
    finally:
        conexion_bd.desconectar()


def _nueva_clave(dao):
    alfabeto = string.ascii_uppercase + string.digits
    for _ in range(20):
        clave = "".join(secrets.choice(alfabeto) for _ in range(6))
        if _invocar_dao(dao, "buscar", clave) is None:
            return clave
    raise RuntimeError("No se pudo reservar una clave de prueba libre.")


def main():
    global _connect_original
    _connect_original = psycopg.connect
    dao = ProductoDAO()
    clave_prueba = None
    clave_invalida = None
    registro_creado = False
    registro_eliminado = False

    with patch("psycopg.connect", side_effect=_conectar_rastreado):
        try:
            try:
                cantidad_rutinas = _metadata_y_preflight()
            except Exception as exc:
                print("PREFLIGHT FAIL {}".format(type(exc).__name__))
                for numero in range(1, 13):
                    _registrar("PRUEBA-{:02d}".format(numero), "SKIP", "Preflight bloqueado")
                _resultados.append(("PREFLIGHT", "FAIL"))
                raise PreflightBloqueado from None
            print("PREFLIGHT PASS: {} rutinas verificadas; DML acotado a clave.".format(
                cantidad_rutinas
            ))

            def consultar_existentes():
                productos = _invocar_dao(dao, "consultar")
                if not isinstance(productos, list):
                    raise AssertionError("consultar() no devolvió una lista.")
                campos = {"clave", "descripcion", "unidad", "precio", "existencia"}
                if any(set(producto) != campos for producto in productos):
                    raise AssertionError("Un producto no tiene las claves normalizadas.")
                return "Consulta completada; productos encontrados: {}".format(
                    len(productos)
                )

            _ejecutar(
                "PRUEBA-01 consultar productos existentes",
                consultar_existentes,
            )

            def reservar_clave():
                nonlocal clave_prueba
                clave_prueba = _nueva_clave(dao)
                if len(clave_prueba) > 6:
                    raise AssertionError("La clave excede seis caracteres.")
                return "Clave libre de seis caracteres reservada."

            prueba_clave_aprobada = _ejecutar(
                "PRUEBA-02 generar clave libre",
                reservar_clave,
            )

            def insertar():
                nonlocal registro_creado
                aviso = _invocar_dao(
                    dao,
                    "insertar",
                    clave_prueba,
                    "Producto temporal QA",
                    "PZA",
                    Decimal("123.45"),
                    12,
                )
                if aviso != _EXITO_INSERTAR:
                    raise AssertionError("La inserción no devolvió el NOTICE esperado.")
                registro_creado = True
                return "NOTICE: {}".format(aviso)

            if prueba_clave_aprobada:
                _ejecutar("PRUEBA-03 insertar producto temporal", insertar)
            else:
                _registrar("PRUEBA-03 insertar producto temporal", "SKIP", "Clave no reservada")

            def buscar_insertado():
                producto = _invocar_dao(dao, "buscar", clave_prueba)
                if producto is None:
                    raise AssertionError("No se encontró el producto recién insertado.")
                esperado = {
                    "clave": clave_prueba,
                    "descripcion": "Producto temporal QA",
                    "unidad": "PZA",
                    "precio": Decimal("123.45"),
                    "existencia": 12,
                }
                if producto != esperado:
                    raise AssertionError("Los datos recuperados no coinciden.")
                return "Producto verificado en una conexión independiente."

            _ejecutar(
                "PRUEBA-04 buscar y validar datos insertados",
                buscar_insertado if registro_creado else lambda: _skip("Inserción no confirmada"),
            )

            def modificar():
                aviso = _invocar_dao(
                    dao,
                    "modificar",
                    clave_prueba,
                    "Producto temporal modificado",
                    "PZA",
                    Decimal("234.56"),
                    34,
                )
                if aviso != _EXITO_MODIFICAR:
                    raise AssertionError("La modificación no devolvió el NOTICE esperado.")
                return "NOTICE: {}".format(aviso)

            _ejecutar(
                "PRUEBA-05 modificar el producto temporal",
                modificar if registro_creado else lambda: _skip("Inserción no confirmada"),
            )

            def buscar_modificado():
                producto = _invocar_dao(dao, "buscar", clave_prueba)
                if producto is None:
                    raise AssertionError("No se encontró el producto modificado.")
                if (
                    producto["descripcion"] != "Producto temporal modificado"
                    or producto["precio"] != Decimal("234.56")
                    or producto["existencia"] != 34
                ):
                    raise AssertionError("Los cambios no quedaron confirmados.")
                return "Cambios verificados en una conexión independiente."

            _ejecutar(
                "PRUEBA-06 verificar cambios confirmados",
                buscar_modificado if registro_creado else lambda: _skip("Inserción no confirmada"),
            )

            def eliminar():
                nonlocal registro_eliminado
                aviso = _invocar_dao(dao, "eliminar", clave_prueba)
                if aviso != _EXITO_ELIMINAR:
                    raise AssertionError("La eliminación no devolvió el NOTICE esperado.")
                registro_eliminado = True
                return "NOTICE: {}".format(aviso)

            _ejecutar(
                "PRUEBA-07 eliminar producto temporal",
                eliminar if registro_creado else lambda: _skip("Inserción no confirmada"),
            )

            def confirmar_eliminacion():
                producto = _invocar_dao(dao, "buscar", clave_prueba)
                if producto is not None:
                    raise AssertionError("El producto temporal todavía existe.")
                return "La clave temporal ya no existe."

            if registro_eliminado:
                def confirmar_y_marcar():
                    nonlocal registro_creado
                    resultado = confirmar_eliminacion()
                    registro_creado = False
                    return resultado

                _ejecutar("PRUEBA-08 confirmar eliminación", confirmar_y_marcar)
            else:
                _registrar("PRUEBA-08 confirmar eliminación", "SKIP", "Eliminación no confirmada")

            def insertar_invalido():
                nonlocal clave_invalida
                clave_invalida = _nueva_clave(dao)
                try:
                    _invocar_dao(
                        dao,
                        "insertar",
                        clave_invalida,
                        "",
                        "PZA",
                        Decimal("1.00"),
                        1,
                    )
                except OperacionRechazada as exc:
                    if exc.avisos != (_RECHAZO_INSERTAR,):
                        raise AssertionError("El NOTICE de rechazo no coincide.")
                    return "NOTICE de rechazo: {}".format(exc.avisos[0])
                raise AssertionError("La rutina aceptó un campo obligatorio vacío.")

            _ejecutar("PRUEBA-09 rechazo por campo vacío", insertar_invalido)

            def confirmar_invalido():
                if clave_invalida is None:
                    raise AssertionError("No se generó la clave inválida.")
                if _invocar_dao(dao, "buscar", clave_invalida) is not None:
                    raise AssertionError("La rutina guardó un producto inválido.")
                return "El producto rechazado no existe."

            _ejecutar("PRUEBA-10 rechazo no persistido", confirmar_invalido)

            def rollback_controlado():
                conexion_bd = ConexionBD()
                conexion = None
                try:
                    conexion = conexion_bd.conectar()
                    with conexion.cursor() as cursor:
                        cursor.execute("SELECT 1")
                    try:
                        raise RuntimeError("Excepción controlada para probar rollback.")
                    except RuntimeError:
                        conexion_bd.rollback()
                    if conexion.info.transaction_status != TransactionStatus.IDLE:
                        raise AssertionError("La transacción no quedó en estado IDLE.")
                    return "Rollback controlado; transacción en estado IDLE."
                except Exception:
                    if conexion is not None and not conexion.closed:
                        conexion_bd.rollback()
                    raise
                finally:
                    conexion_bd.desconectar()

            _ejecutar("PRUEBA-11 rollback ante excepción", rollback_controlado)
        except PreflightBloqueado:
            pass
        finally:
            if registro_creado and clave_prueba is not None:
                try:
                    existente = _invocar_dao(dao, "buscar", clave_prueba)
                    if existente is not None:
                        aviso = _invocar_dao(dao, "eliminar", clave_prueba)
                        if aviso != _EXITO_ELIMINAR:
                            raise RuntimeError("La limpieza no confirmó la eliminación.")
                        print("LIMPIEZA PASS: solo se eliminó la clave creada por esta prueba.")
                    else:
                        print("LIMPIEZA PASS: la clave creada ya no existe.")
                except Exception as exc:
                    _registrar("LIMPIEZA", "FAIL", type(exc).__name__)
                    _resultados.append(("PRUEBA-12 cierre de conexiones", "FAIL"))
                else:
                    _resultados.append(
                        (
                            "PRUEBA-12 cierre de conexiones",
                            "PASS"
                            if all(conexion.closed for conexion in _conexiones)
                            else "FAIL",
                        )
                    )
            else:
                _resultados.append(
                    (
                        "PRUEBA-12 cierre de conexiones",
                        "PASS"
                        if all(conexion.closed for conexion in _conexiones)
                        else "FAIL",
                    )
                )
            estado_cierre = _resultados[-1][1]
            print(
                "PRUEBA-12 {} — conexiones abiertas: {}".format(
                    estado_cierre,
                    sum(not conexion.closed for conexion in _conexiones),
                )
            )

    aprobadas = sum(estado == "PASS" for _, estado in _resultados)
    fallidas = sum(estado == "FAIL" for _, estado in _resultados)
    omitidas = sum(estado == "SKIP" for _, estado in _resultados)
    print("TOTAL={} PASS={} FAIL={} SKIP={}".format(
        len(_resultados), aprobadas, fallidas, omitidas
    ))
    return 0 if fallidas == 0 and omitidas == 0 else 1


def _skip(motivo):
    raise PruebaOmitida(motivo)


if __name__ == "__main__":
    sys.exit(main())


if __name__ == "__main__":
    sys.exit(main())
