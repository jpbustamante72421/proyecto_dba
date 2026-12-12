import os

from dotenv import load_dotenv
from flask import Flask, render_template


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
def productos():
    return render_template("productos.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
