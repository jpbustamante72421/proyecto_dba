import os
from functools import wraps

import psycopg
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

from modelo.dao.producto_dao import ProductoDAO
from modelo.dao.usuario_dao import UsuarioDAO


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


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("nickname"):
            return redirect(url_for("productos"))
        return render_template("login.html")

    nickname = request.form.get("nickname", "")
    password = request.form.get("password", "")

    if not nickname.strip() or not password.strip():
        flash("Ingresa el nickname y la contraseña.", "danger")
        return render_template("login.html", nickname=nickname), 400

    if len(nickname) > 15 or len(password) > 10:
        flash("El nickname o la contraseña exceden la longitud permitida.", "danger")
        return render_template("login.html", nickname=nickname), 400

    try:
        usuario = UsuarioDAO().validar(nickname, password)
    except (psycopg.Error, RuntimeError, ValueError) as exc:
        app.logger.error(
            "Authentication validation failed (type %s).",
            type(exc).__name__,
        )
        flash("No fue posible validar las credenciales en este momento.", "danger")
        return render_template("login.html", nickname=nickname), 503

    if usuario is None:
        flash("Nickname o contraseña incorrectos.", "danger")
        return render_template("login.html", nickname=nickname), 401

    session.clear()
    session["nickname"] = usuario["nickname"]
    session["nombre"] = usuario["nombre"]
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
