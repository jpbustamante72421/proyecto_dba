# Desarrolladores
Juan Pablo Bustamante Martínez
Jonathan Rafá Villalobos Ramírez

## 1. Nombre del proyecto

Mi Empresa.

## 2. Descripción

Mi Empresa es una aplicación web académica para un proyecto de autenticación de
usuarios y administración de productos. La aplicación está construida con
Flask, Jinja2 y Bootstrap. La autenticación consulta PostgreSQL mediante una
función almacenada; el alta, listado, búsqueda, modificación y eliminación de
productos están integrados a través de `ProductoDAO`.

## 3. Objetivo académico

Desarrollar el proyecto para la materia Estructura de Datos en Memoria Principal
de la Universidad de León, aplicando una arquitectura por capas y utilizando
funciones y procedimientos almacenados para acceder a PostgreSQL.

## 4. Estado actual del desarrollo

Las Fases 1 y 2 están implementadas, probadas y versionadas en Git. La
implementación de la Fase 3 agrega autenticación y protección de `/productos`;
el usuario confirmó manualmente que el login con una cuenta autorizada funcionó
y redirigió a Productos. No se compartieron credenciales en esta conversación.

- Las páginas públicas existentes son Inicio, Servicios y Contacto. `/login`
  ofrece autenticación; `/productos` requiere sesión.
- Hay siete plantillas hijas: inicio, servicios, contacto, productos, error de
  base de datos, inicio de sesión y formulario de producto.
- La página de productos lista datos reales y permite buscar por clave.
- El alta, la edición y la eliminación de productos están disponibles para
  usuarios autenticados.
- `ConexionBD` centraliza conexiones psycopg, transacciones y avisos NOTICE.
- `ProductoDAO` consulta, busca, inserta, modifica y elimina productos mediante
  las funciones y procedimientos almacenados existentes.
- Las pruebas de integración confirmaron las operaciones contra PostgreSQL,
  rollback, persistencia entre conexiones independientes y cierre de conexiones.
- `ProductoDAO.consultar()` y `ProductoDAO.buscar()` están conectados a la ruta
  protegida `/productos`.
- El formulario de alta invoca `ProductoDAO.insertar()` con datos validados.
- El formulario reutilizable invoca `ProductoDAO.modificar()` para editar; la
  clave de la URL es el identificador definitivo.
- La eliminación requiere POST, comprueba previamente la existencia mediante
  `ProductoDAO.buscar()` y llama a `ProductoDAO.eliminar()`.
- `UsuarioDAO` y las rutas de login/logout validan credenciales mediante
  `mantenimiento.fn_validar_usuario`.
- Las rutas de modificación y eliminación forman parte de la Fase 6.

## 5. Tecnologías utilizadas

Versiones comprobadas en el entorno virtual o en los archivos actuales:

| Tecnología | Versión | Estado |
|---|---:|---|
| Python | 3.10.11 | Intérprete del entorno virtual |
| Flask | 3.1.3 | Aplicación web |
| psycopg | 3.3.10 | Conexión y acceso a datos |
| python-dotenv | 1.2.4 | Carga de variables locales |
| Bootstrap | 5.3.8 | CSS y JavaScript desde CDN |
| PostgreSQL | 18.7 | Conexión verificada; pruebas de `ProductoDAO` y función de autenticación |

`requirements.txt` conserva 12 dependencias con versiones fijadas. La interfaz
y las plantillas usan Jinja2, incluido como dependencia de Flask. No se
instalaron dependencias adicionales para la Fase 3.

## 6. Arquitectura prevista

```text
Navegador → Flask → DAO → ConexionBD → PostgreSQL
```

La aplicación Flask atenderá las solicitudes y delegará el acceso a datos a los
DAO. `ConexionBD` centraliza la conexión con PostgreSQL. El DAO de productos
utiliza las funciones y procedimientos almacenados existentes; no ejecuta DML
directo contra la tabla `producto`. `ConexionBD` gestiona configuración,
conexiones y transacciones.

La conexión, `ProductoDAO`, `UsuarioDAO`, autenticación, listado, búsqueda y
operaciones de alta, edición y eliminación de productos están implementados.
El DAO de usuarios invoca la función almacenada existente, no consulta la tabla
de usuarios directamente. La validación satisfactoria con una cuenta real fue
confirmada manualmente por el usuario.

## 7. Estructura de directorios

```text
proyecto_dba/
├── server.py
├── prueba_dao.py                # pruebas reales de aceptación de ProductoDAO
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
│       └── usuario_dao.py       # autenticación mediante función almacenada
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── productos.html
│   ├── producto_form.html      # alta y edición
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

`producto_form.html` se reutiliza para el alta y la edición; en edición presenta
la clave en solo lectura y envía los cambios a la ruta asociada a la clave URL.
`login.html` presenta la autenticación implementada, cuya prueba manual correcta
fue confirmada por el usuario.

## 8. Requisitos previos

- Windows y PowerShell.
- Python 3.10.11.
- Acceso a Internet para cargar Bootstrap 5.3.8 desde CDN.
- Git; las Fases 1 y 2 están versionadas.
- PostgreSQL 18.7 para ejecutar las pruebas de integración de `ProductoDAO`.
  También se requiere para autenticar usuarios y registrar productos. No es
  necesario para abrir las páginas públicas de Inicio, Servicios y Contacto.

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
instalaron dependencias adicionales para la Fase 3.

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
no debe compartirse ni añadirse a Git. Configura `DB_PASSWORD` localmente para
que la aplicación pueda conectarse; no compartas ese valor.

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
| GET | `/productos` | `productos` | Listado y búsqueda por clave; requiere sesión |
| GET, POST | `/productos/nuevo` | `nuevo_producto` | Alta de producto; requiere sesión |
| GET, POST | `/productos/editar/<clave>` | `editar_producto` | Edición; requiere sesión |
| POST | `/productos/eliminar/<clave>` | `eliminar_producto` | Eliminación; requiere sesión |
| GET, POST | `/login` | `login` | Formulario y validación de credenciales |
| GET | `/logout` | `logout` | Cierre de sesión |

Las operaciones de productos usan `ProductoDAO`; no se muestran datos ficticios.
El listado y las rutas de escritura requieren una sesión autenticada. La ruta de
eliminación no acepta GET y devuelve HTTP 405 para ese método.

## 14. Pruebas realizadas

La Fase 1 cuenta con nueve grupos de pruebas automatizadas complementarias
aprobados, cero grupos fallidos y código de salida 0. Incluyeron navegación
activa, estructura HTML, enlaces del contenido, renderizado, sesiones simuladas,
mensajes flash, manejo de `SECRET_KEY`, MIME JavaScript y método HTTP no
permitido.

El usuario confirmó además doce comprobaciones visuales manuales aprobadas.
Estas se registran como validación manual reportada por el usuario, no como una
prueba visual ejecutada por Copilot.

La Fase 2 se validó ejecutando:

```powershell
& .\venv\Scripts\python.exe -m py_compile modelo\conexion\conexionbd.py modelo\dao\producto_dao.py prueba_dao.py
& .\venv\Scripts\python.exe prueba_dao.py
```

La suite de `prueba_dao.py` terminó con código 0: 12 pruebas aprobadas, 0
fallidas y 0 omitidas. El preflight verificó las cinco rutinas utilizadas y que
las operaciones de escritura estuvieran acotadas a la clave recibida. Se
probaron consulta, inserción, búsqueda, modificación, eliminación, rechazo de
un campo obligatorio vacío, rollback y cierre de conexiones. Los mensajes
NOTICE de éxito y rechazo coincidieron con los esperados; las conexiones
independientes confirmaron persistencia y eliminación. La limpieza eliminó
únicamente el producto temporal creado por la prueba.

La Fase 3 se probó con Flask `test_client`, datos ficticios y llamadas a la
función PostgreSQL para valores vacíos, nulos, incorrectos y un intento de
inyección SQL: 23 PASS, 0 FAIL, código de salida 0. Además, dos pruebas del DAO
comprobaron el mapeo de usuario y rollback/cierre ante excepción: 2 PASS, 0 FAIL,
con código de salida 0. En total, 25 comprobaciones automatizadas aprobaron. Se
comprobaron la sesión sin contraseña, logout, protección de `/productos`,
errores de conexión con respuesta genérica, configuración de cookies y
disponibilidad de las rutas públicas.

El flujo de éxito web se probó con `UsuarioDAO` simulado para no inventar una
cuenta. Después, el usuario confirmó que una prueba manual con una cuenta
autorizada inició sesión correctamente y redirigió a Productos; las credenciales
no se compartieron ni fueron inspeccionadas.

La Fase 4 se probó con 15 comprobaciones automatizadas: 15 PASS, 0 FAIL,
0 SKIP y código de salida 0. Se verificaron lecturas y búsqueda reales mediante
`ProductoDAO`, junto con fixtures para lista vacía, errores, valores nulos/cero
y escape HTML. No se realizaron escrituras en PostgreSQL. `py_compile` terminó
con código 0.

La Fase 5 se probó con 14 casos automatizados: 14 PASS, 0 FAIL, 0 SKIP y código
de salida 0; `py_compile` también terminó con código 0. Se validaron límites de
campos, precios `Decimal`, rango de `money` e integer, rechazo de duplicados,
errores genéricos, cancelación y regresión de listado/autenticación. Una alta
real con precio y existencia en cero fue confirmada mediante `ProductoDAO` y
apareció en el listado. La repetición de su clave no modificó el registro.
Eliminé ese único registro temporal en `finally` mediante `ProductoDAO.eliminar`;
no se modificaron productos preexistentes.

La Fase 6 se validó con Flask `test_client` y PostgreSQL: la suite principal
terminó con 10 PASS, 0 FAIL; dos comprobaciones adicionales de rechazo de
procedimiento también aprobaron. Se probaron edición real, clave URL
autoritaria ante una clave manipulada en el formulario, validación, ausencia de
producto, mensajes de procedimientos, protección, listado/búsqueda, escape
HTML, respuesta 405 para GET de eliminación y errores de PostgreSQL simulados
sin revelar detalles. La primera ejecución del arnés tuvo cuatro aserciones
incorrectas y un fixture editado no coincidió con el filtro original de limpieza;
se localizó por su carga temporal conocida, se eliminó mediante
`ProductoDAO.eliminar` y se confirmó su ausencia antes de repetir las pruebas.
En total, las ejecuciones crearon cinco productos temporales con claves
verificadas como inexistentes; dos se eliminaron por la ruta POST y los otros
tres mediante `ProductoDAO.eliminar` durante la limpieza. Se verificó que los
cinco ya no existían y no se modificaron productos preexistentes. No se ejecutó
una prueba visual/manual del modal en navegador. Node.js no estaba disponible,
así que no se ejecutó un analizador de sintaxis JavaScript independiente.

## 15. Seguridad y restricciones

- `.env` contiene configuración local y está excluido por `.gitignore`.
- `.env.example` no incluye secretos reales.
- No se debe compartir ni registrar `SECRET_KEY` o contraseñas.
- `ConexionBD` carga la configuración local sin imprimir credenciales.
- `ProductoDAO` utiliza parámetros enlazados y rutinas almacenadas; no modifica
  directamente la tabla.
- `UsuarioDAO` llama a `mantenimiento.fn_validar_usuario` con parámetros y no
  consulta directamente la tabla de usuarios.
- Por requisito académico, la tabla conserva la contraseña en texto plano y la
  función compara directamente el valor recibido; no utiliza hashing. Esta
  limitación no es adecuada para producción: no reutilices contraseñas reales
  ni expongas credenciales.
- `prueba_dao.py` genera claves temporales libres y elimina solo el registro
  creado por la propia prueba.
- La autenticación y la protección de las rutas de productos están
  implementadas; no se han definido roles ni permisos diferenciados.
- El alta y la edición validan los datos en servidor antes de invocar los
  métodos de escritura de `ProductoDAO`. La clave URL identifica el producto
  durante una edición.
- La eliminación solo acepta POST, comprueba la existencia con
  `ProductoDAO.buscar()` y llama a `ProductoDAO.eliminar()`. GET devuelve 405.
- La ejecución local usa `debug=False`.
- No se debe afirmar que la aplicación está lista para producción.

## 16. Plan de desarrollo por fases

1. **Plantilla base con Bootstrap** — completada y versionada en Git.
2. **Conexión PostgreSQL y ProductoDAO** — implementada, probada y versionada.
3. **Autenticación de usuarios** — implementada y probada con test_client y
   credenciales negativas; login real correcto confirmado manualmente por el
   usuario.
4. **Listado y búsqueda de productos** — implementados y probados; las lecturas
  pasan por `ProductoDAO`.
5. **Registro de productos** — implementado y probado; el alta usa validación de
   servidor y `ProductoDAO`.
6. **Modificación y eliminación de productos** — implementadas y probadas.
7. **Auditoría y correcciones autorizadas** — auditoría 7A completada; A-02
   (CSRF) y A-03 (limitación de intentos) corregidos en 7B y probados.

Las Fases 1 a 6 están implementadas y validadas según los registros previos. La
Fase 7 está implementada en el árbol de trabajo; sus cambios aún no están
versionados en un commit. Solo se corrigieron A-02 y A-03. La aplicación no está
preparada para producción.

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

## 18. Fase 7: auditoría y correcciones de seguridad

La auditoría 7A identificó once hallazgos. En 7B se corrigieron exclusivamente
A-02 y A-03, sin cambios a PostgreSQL, rutinas almacenadas, DAOs,
`requirements.txt` ni `.env`.

- **A-02 — CSRF:** se genera un token con `secrets`, se conserva en la sesión y
  se compara con `secrets.compare_digest` antes de atender cualquier POST. Los
  formularios de login, alta/edición y eliminación lo envían como campo oculto.
  Tokens ausentes o incorrectos devuelven HTTP 400 antes de invocar un DAO. El
  token se renueva después de iniciar sesión.
- **A-03 — intentos de login:** el limitador cuenta hasta cinco fallos en una
  ventana móvil de cinco minutos por origen y por origen+nickname. Usa
  `request.remote_addr`, `time.monotonic` y un `Lock`; no guarda contraseñas.
  Los intentos bloqueados devuelven HTTP 429. La autenticación exitosa borra
  únicamente el contador de la combinación, no los fallos generales del
  origen. El almacenamiento tiene límites de 1.024 orígenes y 8.192
  combinaciones, y limpia entradas expiradas.

El limitador en memoria es apropiado para este proyecto académico local de un
solo proceso. Se reinicia al detener Flask y no coordina varias instancias; no
es una solución distribuida ni para producción. La limitación académica de
contraseñas en texto plano permanece. En producción se requeriría una migración
aprobada a hashes adaptativos con sal, como Argon2id, además de un limitador
compartido.

### Diagnóstico 7A: once hallazgos

La gravedad y evidencia describen el estado observado durante la auditoría 7A.
El estado indica si la corrección autorizada de 7B modificó ese hallazgo.

| Hallazgo, gravedad y evidencia de 7A | Riesgo | Corrección recomendada y estado |
|---|---|---|
| **A-01 — Alto, limitación académica confirmada.** `modelo/dao/usuario_dao.py:11-16` enviaba la contraseña a la función PostgreSQL sin hashing; `README.md:339` documentaba la comparación en texto plano. | La filtración podría exponer credenciales reutilizables. La rutina y el esquema no se modificaron ni se reexaminaron en 7A. | Mantener la restricción académica en este proyecto. Para producción, migrar a un verificador de hash adaptativo con sal y evitar contraseñas reales. **Pendiente por restricción; no modificado.** |
| **A-02 — Medio, confirmado.** Los POST de `templates/login.html:12`, `templates/producto_form.html:25` y `templates/productos.html:182` no incluían token CSRF; rutas mutables en `server.py:182,259,369`. | Un navegador puede ser inducido a enviar solicitudes no deseadas. SameSite no sustituye un token CSRF. | Token generado con `secrets`, asociado a la sesión y validado con `compare_digest` en todos los POST. **Corregido y probado en 7B.** |
| **A-03 — Medio, ausencia en aplicación confirmada; infraestructura externa no verificada.** `server.py:398` no limitaba intentos de login. | Facilita intentos automatizados de adivinar credenciales. | Limitador en memoria por origen y origen+nickname, bloqueo HTTP 429 y expiración a cinco minutos. **Corregido y probado en 7B para un único proceso; proxy/infraestructura externa no verificados.** |
| **A-04 — Medio, condicional al despliegue.** `server.py:114` configuraba `SESSION_COOKIE_SECURE=False`, compatible con HTTP local pero no con producción HTTPS. | Si se reutiliza en HTTPS, la cookie podría enviarse por HTTP. | Mantenerlo solo para desarrollo HTTP y activar `Secure` tras verificar HTTPS/proxy. **Pendiente; no modificado.** |
| **A-05 — Medio, confirmado en la respuesta local probada.** `test_client` no recibió CSP, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` ni `Permissions-Policy`; no se halló configuración en `server.py:104-114`. | Menor defensa en profundidad frente a framing, MIME sniffing y contenido no autorizado. | Añadir y probar cabeceras apropiadas; configurar HSTS solo bajo TLS. **Pendiente; no modificado.** |
| **A-06 — Medio, confirmado.** `templates/base.html:8,129` cargaba Bootstrap 5.3.8 de CDN sin `integrity` ni `crossorigin`. | Dependencia de la cadena de suministro del CDN. | Añadir SRI verificado para los recursos exactos o servirlos localmente. **Pendiente; no modificado.** |
| **A-07 — Medio, brecha de patrón confirmada; no se encontró un respaldo actual.** `.gitignore:21-27` ignoraba varios respaldos, pero `backup.sql` no quedaba excluido según `git check-ignore`. | Un respaldo SQL podría contener información sensible y agregarse accidentalmente. | Añadir patrones específicos de respaldos sin excluir scripts SQL de estructura; revisar antes de versionar. **Pendiente; no modificado.** |
| **A-08 — Medio, valor local requiere verificación.** `server.py:104-111` comprobaba que `SECRET_KEY` no estuviera vacía, pero no la longitud ni entropía. El valor de `.env` no se inspeccionó ni se mostró; `load_dotenv` lo cargó en memoria para ejecutar la aplicación y las pruebas. | Una clave débil permitiría falsificar cookies de sesión. | Validar una política mínima y generar la clave con aleatoriedad criptográfica; verificar sin imprimirla. **Pendiente; `.env` no se modificó ni se expuso.** |
| **A-09 — Medio, requiere verificación completa de rutinas.** `conexionbd.py:74` captura `NOTICE`; `server.py:318,384` presenta rechazos de procedimientos. No se auditó el contenido de todos los avisos en 7A. | Un `NOTICE` podría exponer detalles internos si una rutina los incluyera. | Auditar cada ruta de aviso y mostrar solo mensajes aprobados. En la ejecución 7B se observaron los NOTICE esperados de inserción, modificación, eliminación y rechazo; no se auditó exhaustivamente cada camino. **Verificación parcial; pendiente.** |
| **A-10 — Bajo, confirmado.** `conexionbd.py:23-36` comprobaba presencia y convertía el puerto a entero, pero no rechazaba campos vacíos ni validaba el rango del puerto. | Errores de configuración aparecen al conectar y no al iniciar. | Validar espacios, campos requeridos y rango del puerto; conservar vacíos los secretos de `.env.example`. **Pendiente; no modificado.** |
| **A-11 — Bajo, confirmado.** `templates/index.html:48-49` y `templates/servicios.html:30` describían autenticación como futura, aunque ya existía. | Información institucional desactualizada. | Actualizar esos textos en una fase autorizada. **Pendiente; no modificado.** |

### Evidencias y pruebas de 7B

La suite `pruebas/test_seguridad_fase7.py` terminó con **19 pruebas aprobadas,
0 fallidas**. Incluyó CSRF ausente, incorrecto y cruzado entre sesiones;
bloqueo de DAO antes de CSRF; login correcto y renovación de token; los cinco
intentos y respuesta 429 del sexto; expiración con reloj controlado; concurrencia,
cambio de nickname/navegador, contadores sin contraseñas y capacidad acotada.
Las pruebas con PostgreSQL insertaron, buscaron, modificaron y eliminaron
productos temporales creados por la propia prueba, comprobaron duplicado,
validaciones, escape HTML, POST de borrado y rechazo de GET. `tearDown` consultó
cada clave temporal y confirmó su ausencia.

La suite existente `prueba_dao.py` terminó con **12 PASS, 0 FAIL, 0 SKIP**.
Verificó el preflight de cinco rutinas, NOTICE esperados, persistencia,
rollback, cierre de conexiones y limpieza de su registro temporal. `compileall`
terminó con código 0 y `pip check` informó que no había dependencias rotas. Los
errores de PostgreSQL de las pruebas web fueron simulados; las escrituras válidas
de productos sí se ejecutaron contra PostgreSQL. Las pruebas de login correcto
usan `UsuarioDAO` simulado y no utilizan credenciales reales.

No se generaron capturas nuevas. La carpeta de evidencias contiene los cuatro
PDF `F01_01` a `F01_04` y `.gitkeep`; faltan evidencias visuales de las Fases 2
a 7, incluyendo capturas de la interfaz final. La interacción visual del modal
no se declara validada en navegador.

## 19. Contrato PostgreSQL observado y estado de producción

El preflight ejecutado en 7B confirmó estas firmas/nombres usados por la capa
DAO: `inventarios.consultar_productos` (INOUT `refcursor`),
`inventarios.fn_buscar_producto`, `inventarios.insertar_producto` (sin prefijo
`sp_`), `inventarios.sp_modificar_producto` e
`inventarios.sp_eliminar_producto`. La autenticación usa
`mantenimiento.fn_validar_usuario`. Los nombres físicos de columnas verificados
para producto incluyen `unidad ` y `existencia ` con espacio final; la
normalización de resultados los elimina antes de exponerlos a la aplicación.
No se modificaron PostgreSQL ni sus rutinas. El preflight verificó las cinco
rutinas de productos; no constituye una auditoría exhaustiva de todas las
funciones del servidor.

El uso de contraseñas en texto plano, cookies de desarrollo sin `Secure`, falta
de cabeceras/SRI, validación incompleta de configuración, verificación parcial
de NOTICE y textos desactualizados permanecen como riesgos o tareas según el
alcance indicado. La limitación en memoria no es distribuida, y no se probaron
HTTPS, proxy de producción ni defensa externa contra intentos. Por tanto, este
proyecto académico **no está preparado para producción**.
