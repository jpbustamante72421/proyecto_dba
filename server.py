import os
import re
import secrets
from decimal import Decimal, InvalidOperation
from functools import wraps

import psycopg
from psycopg.errors import UniqueViolation
from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from modelo.dao.producto_dao import OperacionRechazada, ProductoDAO
from modelo.dao.usuario_dao import UsuarioDAO
from modelo.login_rate_limiter import LimitadorIntentosLogin


MAX_PRECIO_MONEY = Decimal("92233720368547758.07")
MAX_EXISTENCIA_INTEGER = 2_147_483_647


def validar_producto(formulario):
    errores = {}
    producto = {}

    for campo, longitud_maxima in (
        ("clave", 6),
        ("descripcion", 80),
        ("unidad", 10),
    ):
        valor = formulario.get(campo, "")
        valor = valor.strip() if isinstance(valor, str) else ""
        if not valor:
            errores[campo] = "Este campo es obligatorio."
        elif len(valor) > longitud_maxima:
            errores[campo] = "No puede exceder {} caracteres.".format(
                longitud_maxima
            )
        else:
            producto[campo] = valor

    precio_texto = formulario.get("precio", "")
    precio_texto = precio_texto.strip() if isinstance(precio_texto, str) else ""
    if not precio_texto:
        errores["precio"] = "El precio es obligatorio."
    else:
        try:
            precio = Decimal(precio_texto)
        except InvalidOperation:
            errores["precio"] = "Ingresa un precio numérico válido."
        else:
            if not precio.is_finite():
                errores["precio"] = "El precio debe ser un número finito."
            elif precio < 0:
                errores["precio"] = "El precio no puede ser negativo."
            elif precio.as_tuple().exponent < -2:
                errores["precio"] = "El precio admite como máximo dos decimales."
            elif precio > MAX_PRECIO_MONEY:
                errores["precio"] = "El precio excede el rango admitido."
            else:
                producto["precio"] = precio

    existencia_texto = formulario.get("existencia", "")
    existencia_texto = (
        existencia_texto.strip() if isinstance(existencia_texto, str) else ""
    )
    if not existencia_texto:
        errores["existencia"] = "La existencia es obligatoria."
    elif re.fullmatch(r"[+-]?[0-9]+", existencia_texto) is None:
        errores["existencia"] = "La existencia debe ser un número entero."
    else:
        digitos = existencia_texto.lstrip("+-").lstrip("0") or "0"
        es_negativa = existencia_texto.startswith("-") and digitos != "0"
        excede_rango = len(digitos) > 10 or (
            len(digitos) == 10 and digitos > str(MAX_EXISTENCIA_INTEGER)
        )
        if es_negativa:
            errores["existencia"] = "La existencia no puede ser negativa."
        elif excede_rango:
            errores["existencia"] = "La existencia excede el rango de PostgreSQL."
        else:
            producto["existencia"] = int(digitos) * (-1 if es_negativa else 1)

    return producto, errores


def validar_clave_producto(clave):
    clave_normalizada = clave.strip() if isinstance(clave, str) else ""
    if not clave_normalizada or len(clave_normalizada) > 6:
        return None
    return clave_normalizada


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__)

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError(
        "SECRET_KEY no está configurada. Define una clave segura en el "
        "archivo .env antes de iniciar la aplicación."
    )

app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

limitador_login = LimitadorIntentosLogin()
_CLAVE_TOKEN_CSRF = "_csrf_token"


def _obtener_token_csrf():
    token = session.get(_CLAVE_TOKEN_CSRF)
    if not isinstance(token, str) or not token.isascii():
        token = secrets.token_urlsafe(32)
        session[_CLAVE_TOKEN_CSRF] = token
    return token


app.jinja_env.globals["csrf_token"] = _obtener_token_csrf


@app.before_request
def validar_token_csrf():
    if request.method != "POST":
        return None

    token_esperado = session.get(_CLAVE_TOKEN_CSRF)
    token_recibido = request.form.get("csrf_token")
    if (
        not isinstance(token_esperado, str)
        or not token_esperado.isascii()
        or not isinstance(token_recibido, str)
        or not token_recibido.isascii()
        or not secrets.compare_digest(token_esperado, token_recibido)
    ):
        return render_template("error400.html"), 400
    return None


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("nickname"):
            flash("Inicia sesión para acceder a productos.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/servicios")
def servicios():
    return render_template("servicios.html")


@app.get("/contacto")
def contactos():
    return render_template("contactos.html")


@app.get("/productos")
@login_required
def productos():
    clave = request.args.get("clave", "").strip()
    if len(clave) > 6:
        return (
            render_template(
                "productos.html",
                productos=[],
                clave=clave,
                error_clave=True,
                sin_coincidencias=False,
            ),
            400,
        )

    try:
        producto_dao = ProductoDAO()
        if clave:
            producto = producto_dao.buscar(clave)
            productos_encontrados = [producto] if producto is not None else []
        else:
            productos_encontrados = producto_dao.consultar()
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Product listing failed (type %s).",
            type(exc).__name__,
        )
        return render_template("errorbd.html"), 503

    return render_template(
        "productos.html",
        productos=productos_encontrados,
        clave=clave,
        error_clave=False,
        sin_coincidencias=bool(clave and not productos_encontrados),
    )


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_producto():
    if request.method == "GET":
        return render_template(
            "producto_form.html",
            producto={},
            errores={},
            error_general=None,
        )

    valores_formulario = {
        campo: request.form.get(campo, "")
        for campo in ("clave", "descripcion", "unidad", "precio", "existencia")
    }
    producto, errores = validar_producto(valores_formulario)
    if errores:
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores=errores,
                error_general="Revisa los campos indicados.",
            ),
            400,
        )

    try:
        mensaje = ProductoDAO().insertar(
            producto["clave"],
            producto["descripcion"],
            producto["unidad"],
            producto["precio"],
            producto["existencia"],
        )
    except OperacionRechazada as exc:
        mensaje = " ".join(exc.avisos) or "El procedimiento rechazó el producto."
        flash(mensaje, "danger")
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general=None,
            ),
            409,
        )
    except UniqueViolation:
        flash("Ya existe un producto con esa clave.", "danger")
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general=None,
            ),
            409,
        )
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Product insert failed (type %s).",
            type(exc).__name__,
        )
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general="No se pudo guardar el producto en este momento.",
            ),
            503,
        )

    flash(mensaje, "success")
    return redirect(url_for("productos"))


@app.route("/productos/editar/<clave>", methods=["GET", "POST"])
@login_required
def editar_producto(clave):
    clave_identificador = validar_clave_producto(clave)
    if clave_identificador is None:
        flash("La clave del producto no es válida.", "danger")
        return redirect(url_for("productos"))

    producto_dao = ProductoDAO()
    try:
        producto_existente = producto_dao.buscar(clave_identificador)
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Product lookup for editing failed (type %s).",
            type(exc).__name__,
        )
        return render_template("errorbd.html"), 503

    if producto_existente is None:
        flash("No se encontró el producto solicitado.", "danger")
        return redirect(url_for("productos"))

    if request.method == "GET":
        return render_template(
            "producto_form.html",
            producto=producto_existente,
            errores={},
            error_general=None,
            titulo="Editar producto",
            modo_edicion=True,
        )

    valores_formulario = {
        campo: request.form.get(campo, "")
        for campo in ("descripcion", "unidad", "precio", "existencia")
    }
    valores_formulario["clave"] = clave_identificador
    producto, errores = validar_producto(valores_formulario)
    if errores:
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores=errores,
                error_general="Revisa los campos indicados.",
                titulo="Editar producto",
                modo_edicion=True,
            ),
            400,
        )

    try:
        mensaje = producto_dao.modificar(
            clave_identificador,
            producto["descripcion"],
            producto["unidad"],
            producto["precio"],
            producto["existencia"],
        )
    except OperacionRechazada as exc:
        mensaje = str(exc) or "El procedimiento rechazó la modificación."
        flash(mensaje, "danger")
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general=None,
                titulo="Editar producto",
                modo_edicion=True,
            ),
            409,
        )
    except UniqueViolation:
        flash(
            "La modificación entra en conflicto con un registro existente.",
            "danger",
        )
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general=None,
                titulo="Editar producto",
                modo_edicion=True,
            ),
            409,
        )
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Product update failed (type %s).",
            type(exc).__name__,
        )
        return (
            render_template(
                "producto_form.html",
                producto=valores_formulario,
                errores={},
                error_general="No se pudo modificar el producto en este momento.",
                titulo="Editar producto",
                modo_edicion=True,
            ),
            503,
        )

    flash(mensaje, "success")
    return redirect(url_for("productos"))


@app.post("/productos/eliminar/<clave>")
@login_required
def eliminar_producto(clave):
    clave_identificador = validar_clave_producto(clave)
    if clave_identificador is None:
        flash("La clave del producto no es válida.", "danger")
        return redirect(url_for("productos"))

    producto_dao = ProductoDAO()
    try:
        producto_existente = producto_dao.buscar(clave_identificador)
        if producto_existente is None:
            flash("No se encontró el producto solicitado.", "danger")
            return redirect(url_for("productos"))
        mensaje = producto_dao.eliminar(clave_identificador)
    except OperacionRechazada as exc:
        mensaje = str(exc) or "El procedimiento rechazó la eliminación."
        flash(mensaje, "danger")
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Product deletion failed (type %s).",
            type(exc).__name__,
        )
        flash("No se pudo eliminar el producto en este momento.", "danger")
    else:
        flash(mensaje, "success")
    return redirect(url_for("productos"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("nickname"):
            return redirect(url_for("productos"))
        return render_template("login.html")

    nickname = request.form.get("nickname", "")
    password = request.form.get("password", "")
    origen = request.remote_addr
    if not limitador_login.reservar(origen, nickname):
        flash(
            "Demasiados intentos. Espera cinco minutos antes de volver a intentarlo.",
            "warning",
        )
        return render_template("login.html", nickname=nickname), 429

    if not nickname.strip() or not password.strip():
        limitador_login.registrar_fallo(origen, nickname)
        flash("Ingresa el nickname y la contraseña.", "danger")
        return render_template("login.html", nickname=nickname), 400

    if len(nickname) > 15 or len(password) > 10:
        limitador_login.registrar_fallo(origen, nickname)
        flash("El nickname o la contraseña exceden la longitud permitida.", "danger")
        return render_template("login.html", nickname=nickname), 400

    try:
        usuario = UsuarioDAO().validar(nickname, password)
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        limitador_login.cancelar(origen, nickname)
        app.logger.error(
            "Authentication validation failed (type %s).",
            type(exc).__name__,
        )
        flash("No fue posible validar las credenciales en este momento.", "danger")
        return render_template("login.html", nickname=nickname), 503

    if usuario is None:
        limitador_login.registrar_fallo(origen, nickname)
        flash("Nickname o contraseña incorrectos.", "danger")
        return render_template("login.html", nickname=nickname), 401

    limitador_login.registrar_exito(origen, nickname)
    session.clear()
    session["nickname"] = usuario["nickname"]
    session["nombre"] = usuario["nombre"]
    _obtener_token_csrf()
    flash(
        "Bienvenido, {}.".format(usuario["nombre"] or usuario["nickname"]),
        "success",
    )
    return redirect(url_for("productos"))


@app.get("/logout")
def logout():
    session.clear()
    flash("La sesión se cerró correctamente.", "info")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
