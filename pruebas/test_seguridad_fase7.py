import re
import secrets
import string
import unittest
from unittest.mock import patch

import psycopg

import server
from modelo.dao.producto_dao import ProductoDAO
from modelo.login_rate_limiter import LimitadorIntentosLogin


_TOKEN_RE = re.compile(rb'name="csrf_token" value="([^"]+)"')


class RelojControlado:
    def __init__(self, ahora=1000.0):
        self.ahora = ahora

    def __call__(self):
        return self.ahora


def extraer_token(response):
    coincidencia = _TOKEN_RE.search(response.data)
    if coincidencia is None:
        raise AssertionError("El formulario no contiene csrf_token.")
    return coincidencia.group(1).decode("ascii")


class PruebasLimitadorLogin(unittest.TestCase):
    def setUp(self):
        self.reloj = RelojControlado()
        self.limitador = LimitadorIntentosLogin(reloj=self.reloj)

    def _fallar_intento(self, origen="192.0.2.1", nickname="alumno"):
        self.assertTrue(self.limitador.reservar(origen, nickname))
        self.limitador.registrar_fallo(origen, nickname)

    def test_quinto_fallo_bloquea_sexto_en_ventana(self):
        for _ in range(5):
            self._fallar_intento()
        self.assertFalse(self.limitador.reservar("192.0.2.1", "alumno"))

    def test_expiracion_permite_intento_y_limpia_entradas(self):
        for _ in range(5):
            self._fallar_intento()

        self.reloj.ahora += 301
        self.assertGreater(self.limitador.limpiar_expirados(), 0)
        self.assertEqual(self.limitador.tamanos(), (0, 0))
        self.assertTrue(self.limitador.reservar("192.0.2.1", "alumno"))

    def test_cambiar_nickname_no_omite_limite_por_origen(self):
        for numero in range(5):
            self._fallar_intento(nickname="usuario{}".format(numero))
        self.assertFalse(self.limitador.reservar("192.0.2.1", "otro"))

    def test_exito_limpia_combinacion_pero_conserva_origen(self):
        for _ in range(4):
            self._fallar_intento()

        self.assertTrue(self.limitador.reservar("192.0.2.1", "alumno"))
        self.limitador.registrar_exito("192.0.2.1", "alumno")

        estado_origen = self.limitador._origenes["192.0.2.1"]
        self.assertEqual(len(estado_origen.fallos), 4)
        self.assertNotIn(
            ("192.0.2.1", "alumno"), self.limitador._combinaciones
        )
        self.assertTrue(self.limitador.reservar("192.0.2.1", "alumno"))
        self.limitador.registrar_fallo("192.0.2.1", "alumno")
        self.assertFalse(self.limitador.reservar("192.0.2.1", "otro"))

    def test_concurrencia_no_supera_cinco_reservas_por_origen(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        barrera = Barrier(20)

        def intentar(numero):
            nickname = "u{:02d}".format(numero)
            barrera.wait()
            permitido = self.limitador.reservar("192.0.2.8", nickname)
            if permitido:
                self.limitador.registrar_fallo("192.0.2.8", nickname)
            return permitido

        with ThreadPoolExecutor(max_workers=20) as executor:
            resultados = list(executor.map(intentar, range(20)))
        self.assertEqual(sum(resultados), 5)

    def test_capacidad_cierra_nuevos_origenes_hasta_expiracion(self):
        self.limitador.MAX_ORIGENES = 1
        self._fallar_intento(origen="192.0.2.1")
        self.assertFalse(self.limitador.reservar("192.0.2.2", "alumno"))

        self.reloj.ahora += 301
        self.assertTrue(self.limitador.reservar("192.0.2.2", "alumno"))

    def test_capacidad_de_combinaciones_tambien_es_acotada(self):
        self.limitador.MAX_COMBINACIONES = 1
        self._fallar_intento(nickname="alumno")
        self.assertFalse(
            self.limitador.reservar("192.0.2.1", "otro-alumno")
        )

        self.reloj.ahora += 301
        self.assertTrue(
            self.limitador.reservar("192.0.2.1", "otro-alumno")
        )

    def test_estado_no_contiene_contrasenas(self):
        self._fallar_intento()
        representacion = repr(
            (self.limitador._origenes, self.limitador._combinaciones)
        )
        self.assertNotIn("password", representacion.lower())
        self.assertNotIn("contraseña", representacion.lower())


class PruebasCsrfYLogin(unittest.TestCase):
    def setUp(self):
        self.config_anterior = server.app.config.get("TESTING", False)
        server.app.config["TESTING"] = True
        self.limitador_anterior = server.limitador_login
        server.limitador_login = LimitadorIntentosLogin()
        self.client = server.app.test_client()

    def tearDown(self):
        server.app.config["TESTING"] = self.config_anterior
        server.limitador_login = self.limitador_anterior

    def _token_login(self, client=None):
        client = client or self.client
        return extraer_token(client.get("/login"))

    def _autenticar_sesion(self, client=None):
        client = client or self.client
        with client.session_transaction() as sesion:
            sesion["nickname"] = "alumno"
            sesion["nombre"] = "Usuario de prueba"

    def test_formularios_post_renderizados_incluyen_token(self):
        token_login = self._token_login()
        self.assertTrue(token_login)

        self._autenticar_sesion()
        with patch.object(
            ProductoDAO,
            "consultar",
            return_value=[
                {
                    "clave": "ABC123",
                    "descripcion": "Producto",
                    "unidad": "PZA",
                    "precio": 1,
                    "existencia": 1,
                }
            ],
        ):
            listado = self.client.get("/productos")
        self.assertEqual(listado.status_code, 200)

        with patch.object(ProductoDAO, "buscar", return_value={
            "clave": "ABC123",
            "descripcion": "Producto",
            "unidad": "PZA",
            "precio": 1,
            "existencia": 1,
        }):
            edicion = self.client.get("/productos/editar/ABC123")
        alta = self.client.get("/productos/nuevo")

        self.assertEqual(edicion.status_code, 200)
        self.assertEqual(alta.status_code, 200)
        self.assertIn(b'name="csrf_token"', edicion.data)
        self.assertIn(b'name="csrf_token"', alta.data)
        self.assertIn(b'name="csrf_token"', listado.data)

    def test_csrf_ausente_rechaza_todos_los_post_antes_del_dao(self):
        with (
            patch.object(server.UsuarioDAO, "validar") as validar_usuario,
            patch.object(ProductoDAO, "buscar") as buscar_producto,
            patch.object(ProductoDAO, "insertar") as insertar_producto,
            patch.object(ProductoDAO, "modificar") as modificar_producto,
            patch.object(ProductoDAO, "eliminar") as eliminar_producto,
        ):
            respuestas = (
                self.client.post("/login", data={"nickname": "alumno"}),
                self.client.post("/productos/nuevo"),
                self.client.post("/productos/editar/ABC123"),
                self.client.post("/productos/eliminar/ABC123"),
            )

        self.assertEqual([respuesta.status_code for respuesta in respuestas], [400] * 4)
        validar_usuario.assert_not_called()
        buscar_producto.assert_not_called()
        insertar_producto.assert_not_called()
        modificar_producto.assert_not_called()
        eliminar_producto.assert_not_called()

    def test_token_incorrecto_y_de_otra_sesion_se_rechazan(self):
        token = self._token_login()
        with patch.object(server.UsuarioDAO, "validar") as validar_usuario:
            incorrecto = self.client.post(
                "/login",
                data={
                    "csrf_token": "token-incorrecto",
                    "nickname": "alumno",
                    "password": "invalida",
                },
            )

            otro_cliente = server.app.test_client()
            token_otra_sesion = self._token_login(otro_cliente)
            cruzado = otro_cliente.post(
                "/login",
                data={
                    "csrf_token": token,
                    "nickname": "alumno",
                    "password": "invalida",
                },
            )

        self.assertNotEqual(token, token_otra_sesion)
        self.assertEqual(incorrecto.status_code, 400)
        self.assertEqual(cruzado.status_code, 400)
        validar_usuario.assert_not_called()

    def test_login_valido_renueva_token_y_login_invalido_no_autentica(self):
        token_anterior = self._token_login()
        usuario = {"nickname": "alumno", "nombre": "Nombre de prueba"}
        with patch.object(
            server.UsuarioDAO, "validar", return_value=usuario
        ) as validar_usuario:
            respuesta = self.client.post(
                "/login",
                data={
                    "csrf_token": token_anterior,
                    "nickname": "alumno",
                    "password": "clave",
                },
            )

        self.assertEqual(respuesta.status_code, 302)
        validar_usuario.assert_called_once_with("alumno", "clave")
        with self.client.session_transaction() as sesion:
            self.assertEqual(sesion.get("nickname"), "alumno")
            token_nuevo = sesion.get("_csrf_token")
        self.assertNotEqual(token_anterior, token_nuevo)

        otro = server.app.test_client()
        token_otro = self._token_login(otro)
        with patch.object(server.UsuarioDAO, "validar", return_value=None):
            fallo = otro.post(
                "/login",
                data={
                    "csrf_token": token_otro,
                    "nickname": "desconocido",
                    "password": "incorrecta",
                },
            )
        self.assertEqual(fallo.status_code, 401)

    def test_sexto_intento_responde_429_sin_consultar_dao(self):
        self._autenticar_sesion()
        reloj = RelojControlado()
        server.limitador_login = LimitadorIntentosLogin(reloj=reloj)
        client = server.app.test_client()

        with patch.object(server.UsuarioDAO, "validar", return_value=None) as validar:
            for _ in range(5):
                token = self._token_login(client)
                respuesta = client.post(
                    "/login",
                    data={
                        "csrf_token": token,
                        "nickname": "alumno",
                        "password": "incorrecta",
                    },
                    environ_base={"REMOTE_ADDR": "198.51.100.8"},
                )
                self.assertEqual(respuesta.status_code, 401)

            otro_navegador = server.app.test_client()
            token = self._token_login(otro_navegador)
            bloqueado = otro_navegador.post(
                "/login",
                data={
                    "csrf_token": token,
                    "nickname": "otro-nickname",
                    "password": "incorrecta",
                },
                environ_base={"REMOTE_ADDR": "198.51.100.8"},
            )

        self.assertEqual(bloqueado.status_code, 429)
        self.assertIn(b"cinco minutos", bloqueado.data)
        self.assertEqual(validar.call_count, 5)

    def test_bloqueo_login_expira_sin_espera_real(self):
        reloj = RelojControlado()
        server.limitador_login = LimitadorIntentosLogin(reloj=reloj)
        for _ in range(5):
            self.assertTrue(
                server.limitador_login.reservar("198.51.100.9", "alumno")
            )
            server.limitador_login.registrar_fallo(
                "198.51.100.9", "alumno"
            )

        token = self._token_login()
        reloj.ahora += 301
        with patch.object(
            server.UsuarioDAO,
            "validar",
            return_value={"nickname": "alumno", "nombre": "Alumno"},
        ):
            respuesta = self.client.post(
                "/login",
                data={
                    "csrf_token": token,
                    "nickname": "alumno",
                    "password": "valida",
                },
                environ_base={"REMOTE_ADDR": "198.51.100.9"},
            )
        self.assertEqual(respuesta.status_code, 302)

    def test_error_de_conexion_no_revela_detalle_y_libera_reserva(self):
        token = self._token_login()
        with patch.object(
            server.UsuarioDAO,
            "validar",
            side_effect=psycopg.OperationalError("DETALLE_PRIVADO"),
        ):
            respuesta = self.client.post(
                "/login",
                data={
                    "csrf_token": token,
                    "nickname": "alumno",
                    "password": "clave",
                },
            )

        self.assertEqual(respuesta.status_code, 503)
        self.assertNotIn(b"DETALLE_PRIVADO", respuesta.data)
        self.assertEqual(server.limitador_login.tamanos(), (0, 0))

    def test_rutas_publicas_login_logout_y_ruta_privada(self):
        for ruta in ("/", "/servicios", "/contacto"):
            self.assertEqual(self.client.get(ruta).status_code, 200)

        self.assertEqual(self.client.get("/productos").status_code, 302)
        token = self._token_login()
        with patch.object(
            server.UsuarioDAO,
            "validar",
            return_value={"nickname": "alumno", "nombre": "Alumno"},
        ):
            login = self.client.post(
                "/login",
                data={
                    "csrf_token": token,
                    "nickname": "alumno",
                    "password": "valida",
                },
            )
        self.assertEqual(login.status_code, 302)
        logout = self.client.get("/logout")
        self.assertEqual(logout.status_code, 302)
        self.assertEqual(self.client.get("/productos").status_code, 302)

    def test_post_privado_con_token_sin_sesion_redirige_a_login(self):
        token = self._token_login()
        with patch.object(ProductoDAO, "insertar") as insertar:
            respuesta = self.client.post(
                "/productos/nuevo",
                data={"csrf_token": token},
            )
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/login", respuesta.headers["Location"])
        insertar.assert_not_called()


class PruebasRegresionPostgres(unittest.TestCase):
    def setUp(self):
        self.config_anterior = server.app.config.get("TESTING", False)
        server.app.config["TESTING"] = True
        self.limitador_anterior = server.limitador_login
        server.limitador_login = LimitadorIntentosLogin()
        self.client = server.app.test_client()
        with self.client.session_transaction() as sesion:
            sesion["nickname"] = "prueba_fase7"
            sesion["nombre"] = "Prueba de Fase 7"
        self.dao = ProductoDAO()
        self.claves_propias = set()

    def tearDown(self):
        try:
            for clave in tuple(self.claves_propias):
                producto = self.dao.buscar(clave)
                if producto is not None:
                    self.dao.eliminar(clave)
                if self.dao.buscar(clave) is not None:
                    raise AssertionError(
                        "No se pudo limpiar el producto temporal {}.".format(clave)
                    )
        finally:
            server.app.config["TESTING"] = self.config_anterior
            server.limitador_login = self.limitador_anterior

    def _token(self, ruta):
        return extraer_token(self.client.get(ruta))

    def _clave_libre(self):
        alfabeto = string.ascii_uppercase + string.digits
        for _ in range(100):
            clave = "".join(secrets.choice(alfabeto) for _ in range(6))
            if self.dao.buscar(clave) is None:
                return clave
        raise RuntimeError("No se pudo reservar una clave temporal libre.")

    def test_alta_edicion_eliminacion_y_duplicado_reales(self):
        clave = self._clave_libre()
        clave_manipulada = self._clave_libre()
        while clave_manipulada == clave:
            clave_manipulada = self._clave_libre()
        descripcion_peligrosa = "<script>alert(1)</script>"
        datos = {
            "clave": clave,
            "descripcion": descripcion_peligrosa,
            "unidad": "PZA",
            "precio": "0",
            "existencia": "0",
        }

        token = self._token("/productos/nuevo")
        alta = self.client.post(
            "/productos/nuevo",
            data=dict(datos, csrf_token=token),
            follow_redirects=True,
        )
        producto = self.dao.buscar(clave)
        if (
            alta.status_code == 200
            and b"Producto insertado correctamente." in alta.data
            and producto is not None
            and producto["descripcion"] == descripcion_peligrosa
        ):
            self.claves_propias.add(clave)
        self.assertEqual(alta.status_code, 200)
        self.assertIn(b"Producto insertado correctamente.", alta.data)
        self.assertIsNotNone(producto)
        self.assertEqual(producto["precio"], 0)
        self.assertEqual(producto["existencia"], 0)

        duplicado = self.client.post(
            "/productos/nuevo",
            data=dict(datos, csrf_token=token),
        )
        self.assertEqual(duplicado.status_code, 409)
        original = self.dao.buscar(clave)
        self.assertEqual(original["descripcion"], descripcion_peligrosa)

        formulario_edicion = self.client.get(
            "/productos/editar/{}".format(clave)
        )
        token_edicion = extraer_token(formulario_edicion)
        rechazo_edicion = self.client.post(
            "/productos/editar/{}".format(clave),
            data={
                "csrf_token": token_edicion,
                "clave": clave,
                "descripcion": "   ",
                "unidad": "PZA",
                "precio": "2",
                "existencia": "1",
            },
        )
        self.assertEqual(rechazo_edicion.status_code, 400)
        self.assertEqual(
            self.dao.buscar(clave)["descripcion"], descripcion_peligrosa
        )

        listado = self.client.get("/productos?clave={}".format(clave))
        self.assertEqual(listado.status_code, 200)
        self.assertIn(b"&lt;script&gt;alert(1)&lt;/script&gt;", listado.data)
        self.assertNotIn(b"<script>alert(1)</script>", listado.data)

        formulario_edicion = self.client.get(
            "/productos/editar/{}".format(clave)
        )
        self.assertEqual(formulario_edicion.status_code, 200)
        self.assertRegex(
            formulario_edicion.data,
            rb'name="clave"[^>]*readonly|readonly[^>]*name="clave"',
        )
        self.assertIn(b'href="/productos"', formulario_edicion.data)
        token_edicion = extraer_token(formulario_edicion)
        cancelar = self.client.get("/productos")
        self.assertEqual(cancelar.status_code, 200)
        self.assertEqual(
            self.dao.buscar(clave)["descripcion"], descripcion_peligrosa
        )
        edicion = self.client.post(
            "/productos/editar/{}".format(clave),
            data={
                "csrf_token": token_edicion,
                "clave": clave_manipulada,
                "descripcion": "F7 producto actualizado",
                "unidad": "CAJA",
                "precio": "12.34",
                "existencia": "2",
            },
            follow_redirects=True,
        )
        self.assertEqual(edicion.status_code, 200)
        self.assertIn(b"Producto modificado correctamente.", edicion.data)
        actualizado = self.dao.buscar(clave)
        self.assertEqual(actualizado["descripcion"], "F7 producto actualizado")
        self.assertIsNone(self.dao.buscar(clave_manipulada))

        listado_actualizado = self.client.get(
            "/productos?clave={}".format(clave)
        )
        self.assertIn(b"F7 producto actualizado", listado_actualizado.data)

        self.assertEqual(
            self.client.get("/productos/eliminar/{}".format(clave)).status_code,
            405,
        )
        self.assertIsNotNone(self.dao.buscar(clave))

        formulario_productos = self.client.get("/productos")
        token_eliminacion = extraer_token(formulario_productos)
        self.assertIn(b'method="post"', formulario_productos.data)
        self.assertIn(b'name="csrf_token"', formulario_productos.data)
        eliminacion = self.client.post(
            "/productos/eliminar/{}".format(clave),
            data={"csrf_token": token_eliminacion},
            follow_redirects=True,
        )
        self.assertEqual(eliminacion.status_code, 200)
        self.assertIn(b"Producto eliminado correctamente.", eliminacion.data)
        self.assertIsNone(self.dao.buscar(clave))
        self.claves_propias.discard(clave)

    def test_datos_invalidos_no_persisten_y_error_db_es_generico(self):
        clave = self._clave_libre()
        token = self._token("/productos/nuevo")
        respuesta = self.client.post(
            "/productos/nuevo",
            data={
                "csrf_token": token,
                "clave": clave,
                "descripcion": "  ",
                "unidad": "PZA",
                "precio": "-1",
                "existencia": "1.5",
            },
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIsNone(self.dao.buscar(clave))

        with patch.object(
            ProductoDAO,
            "consultar",
            side_effect=psycopg.OperationalError("DETALLE_PRIVADO"),
        ):
            error_db = self.client.get("/productos")
        self.assertEqual(error_db.status_code, 503)
        self.assertNotIn(b"DETALLE_PRIVADO", error_db.data)


if __name__ == "__main__":
    unittest.main()
