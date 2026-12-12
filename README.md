# Desarrolladores
Juan Pablo Bustamante Martínez
Jonathan Rafá Villalobos Ramírez

## 1. Nombre del proyecto

Mi Empresa.

## 2. Descripción

Mi Empresa es una aplicación web académica para un proyecto de autenticación de
usuarios y administración de productos. La interfaz inicial está construida con
Flask, Jinja2 y Bootstrap. La integración con PostgreSQL, la autenticación y las
operaciones CRUD están previstas para fases posteriores y todavía no están
implementadas.

## 3. Objetivo académico

Desarrollar el proyecto para la materia Estructura de Datos en Memoria Principal
de la Universidad de León, aplicando una arquitectura por capas y utilizando
funciones y procedimientos almacenados para el acceso futuro a la base de datos.

## 4. Estado actual del desarrollo

La Fase 1 — Plantilla base con Bootstrap — está técnicamente completada. Incluye
el punto de entrada inicial de Flask, una plantilla compartida, estilos
personalizados y páginas públicas provisionales.

- Hay cuatro rutas GET públicas.
- Hay cinco plantillas hijas: inicio, servicios, contacto, productos y error de
  base de datos.
- La página de productos es provisional y no consulta ni muestra datos.
- El botón «Iniciar sesión» todavía no autentica usuarios.
- Los módulos DAO y `ConexionBD` existen como estructura, pero no tienen
  funcionalidad de acceso a datos.
- No hay conexión PostgreSQL ni operaciones CRUD implementadas.
- El repositorio Git todavía no se ha inicializado; el cierre de la fase mediante
  Git queda pendiente.

## 5. Tecnologías utilizadas

Versiones comprobadas en el entorno virtual o en los archivos actuales:

| Tecnología | Versión | Estado |
|---|---:|---|
| Python | 3.10.11 | Intérprete del entorno virtual |
| Flask | 3.1.3 | Aplicación web |
| psycopg | 3.3.10 | Dependencia instalada; integración posterior |
| python-dotenv | 1.2.4 | Carga de variables locales |
| Bootstrap | 5.3.8 | CSS y JavaScript desde CDN |
| PostgreSQL | 18.7 | Entorno señalado para integración posterior; no conectado ni verificado mediante conexión |

`requirements.txt` conserva 12 dependencias con versiones fijadas. La
configuración de la interfaz y las plantillas usa Jinja2, incluido como
dependencia de Flask.

## 6. Arquitectura prevista

```text
Navegador → Flask → DAO → ConexionBD → PostgreSQL
```

La aplicación Flask atenderá las solicitudes y delegará el acceso a datos a los
DAO. `ConexionBD` centralizará la conexión con PostgreSQL. Las operaciones
futuras utilizarán exclusivamente funciones y procedimientos almacenados, sin
consultas directas contra tablas.

Las capas DAO y `ConexionBD` están preparadas en la estructura, pero todavía no
están implementadas funcionalmente.

## 7. Estructura de directorios

```text
proyecto_dba/
├── server.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── .env                         # configuración local ignorada por Git
├── modelo/
│   ├── __init__.py
│   ├── conexion/
│   │   ├── __init__.py
│   │   └── conexionbd.py
│   └── dao/
│       ├── __init__.py
│       ├── producto_dao.py
│       └── usuario_dao.py
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html              # plantilla reservada, sin login funcional
│   ├── productos.html
│   ├── producto_form.html      # plantilla reservada
│   ├── servicios.html
│   ├── contactos.html
│   └── errorbd.html
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── main.js
├── sql/
│   └── .gitkeep
├── pruebas/
│   └── .gitkeep
└── documentacion/
    ├── bitacora.md
    └── evidencias/
        ├── .gitkeep
        ├── F01_01_inicio.pdf
        ├── F01_02_servicios.pdf
        ├── F01_03_contacto.pdf
        └── F01_04_productos.pdf
```

Los archivos `login.html`, `producto_form.html` y los módulos Python de conexión
y DAO forman parte de la estructura, pero sus funcionalidades correspondientes
siguen pendientes.

## 8. Requisitos previos

- Windows y PowerShell.
- Python 3.10.11.
- Acceso a Internet para cargar Bootstrap 5.3.8 desde CDN.
- Git para el cierre de fase posterior; el repositorio aún no está inicializado.
- PostgreSQL 18.7 está previsto para la integración posterior. No es necesario
  para ejecutar las páginas actuales.

## 9. Instalación del entorno virtual

Desde la raíz del proyecto, crear el entorno virtual si aún no existe:

```powershell
py -3.10 -m venv venv
```

También se puede activar en PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Si la política local impide la activación, se puede invocar directamente el
intérprete del entorno con `.\venv\Scripts\python.exe`.

## 10. Instalación de dependencias

Con el entorno virtual existente:

```powershell
& .\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Este comando instala las versiones fijadas en `requirements.txt`. No se
requieren dependencias adicionales para la Fase 1.

## 11. Configuración de variables de entorno

`.env.example` contiene las variables de referencia sin contraseñas ni claves
secretas. Crear `.env` solo cuando todavía no exista:

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
} else {
    Write-Output ".env ya existe; se conserva sin cambios."
}
```

Para generar una `SECRET_KEY` local segura mediante `secrets.token_hex(32)` y
escribirla en `.env` sin mostrar su valor, primero debe existir el archivo y la
variable debe estar vacía:

```powershell
@'
from pathlib import Path
import re
import secrets

env_file = Path(".env")
if not env_file.is_file():
    raise SystemExit("Crea .env desde .env.example antes de generar la clave.")

content = env_file.read_text(encoding="utf-8")
matches = list(re.finditer(r"(?m)^SECRET_KEY=\s*$", content))
if len(matches) != 1:
    raise SystemExit("Se esperaba exactamente una SECRET_KEY vacía; no se modificó .env.")

content = re.sub(
    r"(?m)^SECRET_KEY=\s*$",
    "SECRET_KEY=" + secrets.token_hex(32),
    content,
    count=1,
)
env_file.write_text(content, encoding="utf-8")
print("SECRET_KEY generada y guardada; el valor no se muestra.")
'@ | & .\venv\Scripts\python.exe -
```

No sobrescribas una clave ya configurada. `.env` está excluido por `.gitignore`;
no debe compartirse ni añadirse a Git. Mantén `DB_PASSWORD` vacía mientras no se
configure la conexión de la fase posterior.

## 12. Ejecución local

Con `.env` configurado:

```powershell
& .\venv\Scripts\python.exe server.py
```

El servidor escucha en `127.0.0.1:5000` y mantiene debug desactivado. No se inicia
al importar `server.py`.

## 13. Rutas disponibles

| Método | Ruta | Endpoint | Estado |
|---|---|---|---|
| GET | `/` | `index` | Página institucional |
| GET | `/servicios` | `servicios` | Información de módulos previstos |
| GET | `/contacto` | `contactos` | Información de contacto pendiente |
| GET | `/productos` | `productos` | Vista provisional; no consulta la base de datos |

La ruta de productos no muestra productos ficticios. El botón de inicio de sesión
es provisional y no implementa autenticación. Las rutas `/login` y `/logout`
todavía no existen.

## 14. Pruebas realizadas

La Fase 1 cuenta con nueve grupos de pruebas automatizadas complementarias
aprobados, cero grupos fallidos y código de salida 0. Incluyeron navegación
activa, estructura HTML, enlaces del contenido, renderizado, sesiones simuladas,
mensajes flash, manejo de `SECRET_KEY`, MIME JavaScript y método HTTP no
permitido.

El usuario confirmó además doce comprobaciones visuales manuales aprobadas.
Estas se registran como validación manual reportada por el usuario, no como una
prueba visual ejecutada por Copilot.

## 15. Seguridad y restricciones

- `.env` contiene configuración local y está excluido por `.gitignore`.
- `.env.example` no incluye secretos reales.
- No se debe compartir ni registrar `SECRET_KEY` o contraseñas.
- La aplicación no conecta todavía a PostgreSQL y no ejecuta SQL.
- No se ha implementado autenticación, autorización ni CRUD.
- La ruta `/productos` no está protegida y es únicamente una vista provisional.
- La ejecución local usa `debug=False`.
- No se debe afirmar que la aplicación está lista para producción.

## 16. Plan de desarrollo por fases

1. **Plantilla base con Bootstrap** — técnicamente completada; pendiente de
   cierre mediante Git.
2. **Conexión PostgreSQL y ProductoDAO** — pendiente.
3. **Autenticación de usuarios** — pendiente.
4. **Listado y búsqueda de productos** — pendiente.
5. **Registro de productos** — pendiente.
6. **Modificación y eliminación de productos** — pendiente.
7. **Auditoría de seguridad** — pendiente.

No se declara completada ninguna fase posterior a la Fase 1.

## 17. Documentación y evidencias

La bitácora está en [documentacion/bitacora.md](documentacion/bitacora.md). Los
siguientes archivos aparecen en el directorio de evidencias:

- [F01_01_inicio.pdf](documentacion/evidencias/F01_01_inicio.pdf)
- [F01_02_servicios.pdf](documentacion/evidencias/F01_02_servicios.pdf)
- [F01_03_contacto.pdf](documentacion/evidencias/F01_03_contacto.pdf)
- [F01_04_productos.pdf](documentacion/evidencias/F01_04_productos.pdf)

Se inventariaron los nombres, pero no se inspeccionó visualmente el contenido
interno de los PDF. No se encontraron otros archivos de evidencia aparte de
`.gitkeep` y estos cuatro PDF.
