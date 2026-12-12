# Bitácora del proyecto

La columna «Prompt que usamos» conserva el identificador y el título o frase
literal del objetivo que está disponible en el historial. No transcribe el cuerpo
íntegro de cada prompt; por ello, estos registros son **resúmenes provisionales**
y no deben considerarse un archivo textual completo de prompts.

| Fase | Prompt que usamos | Qué tuvimos que corregir o ajustar | Qué aprendimos |
|---|---|---|---|
| 1.1 — Estructura inicial | Extracto literal: «TAREA ÚNICA: CREAR LA ESTRUCTURA INICIAL DEL PROYECTO». Resumen provisional. | Se creó la estructura solicitada conservando `venv/` y `requirements.txt`. Durante la inspección se detectó que `requirements.txt` usaba UTF-16 con BOM; la conversión se registró en 1.1.1. | Inspeccionar primero el directorio evita sobrescribir elementos existentes y permite limitar el cambio a los archivos faltantes. |
| 1.1.1 — Corrección de codificación | Extracto literal: «Verifica la codificación actual del archivo requirements.txt y, si efectivamente utiliza UTF-16, conviértelo a UTF-8 sin BOM». Resumen provisional. | `requirements.txt` se convirtió de UTF-16 con BOM a UTF-8 sin BOM. Se conservaron orden, nombres y versiones; se verificó igualdad del texto y se ejecutó `pip check`. | La codificación debe validarse con bytes y decodificación, y la integridad del contenido con una comparación antes/después, no con una regeneración de dependencias. |
| 1.2 — Configuración inicial Flask | Extracto literal: «TAREA ÚNICA: CONFIGURAR EL PUNTO DE ENTRADA DE FLASK EN SERVER.PY». Resumen provisional. | Se implementaron las rutas GET iniciales, carga de `.env`, validación de `SECRET_KEY` y ejecución local con debug desactivado. La compilación de `server.py` terminó con código 0. | El bloque `__main__` evita arrancar el servidor al importar el módulo; una clave obligatoria debe validarse antes de servir solicitudes. |
| 1.2.1 — Configuración local | Extracto literal: «TAREA ÚNICA: CONFIGURAR EL ENTORNO LOCAL Y VERIFICAR LA EJECUCIÓN DE FLASK». Resumen provisional. | Se verificó la exclusión de `.env`, se creó el archivo local con una clave generada en el entorno y se comprobaron rutas con `test_client`. No se creó repositorio Git. | La configuración local sensible debe permanecer fuera del control de versiones; las pruebas HTTP pueden ejecutarse sin conexión a PostgreSQL. |
| 1.3 — Plantilla base y navegación | Extracto literal: «TAREA ÚNICA: IMPLEMENTAR TEMPLATES/BASE.HTML». Resumen provisional. | La plantilla común incorporó navegación, sesión provisional, mensajes flash y bloques Jinja2. Unas comparaciones iniciales fallaron por la codificación de acentos en la consola; se repitieron con comparaciones compatibles y aprobaron. | Una prueba que compara texto Unicode debe considerar la codificación de la consola; un falso negativo del script no demuestra por sí solo un defecto de la plantilla. |
| 1.4 — Identidad visual y CSS | Extracto literal: «Fase 1 — Prompt 1.4: Identidad visual y estilos CSS». Resumen provisional. | Se implementó el sistema visual en `styles.css`. La primera revisión de contraste encontró `#64748B` sobre el fondo general con 4.40:1; se añadió una variante más oscura para texto sobre ese fondo. No había analizador CSS ni navegador disponibles. | Calcular el contraste de cada combinación efectiva puede revelar casos límite que no se ven al revisar la paleta de forma aislada. |
| 1.4.1 — Correcciones de calidad CSS | Extracto literal: «Fase 1 — Prompt 1.4.1: Correcciones de calidad CSS posteriores a auditoría técnica». Resumen provisional. | Se mejoró el borde de controles interactivos, se conservaron las imágenes de validación Bootstrap, se separaron acciones generales y de tablas, se ajustó el fondo del footer y se hicieron explícitos los contornos de foco. | Las reglas responsivas y los indicadores de foco deben revisarse por componente y contexto, no solo globalmente. |
| 1.5 — Implementación de plantillas públicas | Extracto literal: «Fase 1 — Prompt 1.5: Implementación de plantillas públicas y páginas provisionales». Resumen provisional. | Se implementaron cinco plantillas hijas con enlaces a endpoints existentes y contenido no funcional claramente presentado como provisional. Una comprobación temporal de texto falló por comparación Unicode en PowerShell; repetida con escapes Unicode explícitos, aprobó. | Las páginas provisionales deben distinguir planes futuros de funciones ya implementadas y no presentar datos ficticios como reales. |
| 1.6 — Auditoría integral | Extracto literal: «Fase 1 — Prompt 1.6: Auditoría integral y pruebas de aceptación». Resumen provisional. | En una comprobación se esperaba `text/javascript`, pero Flask devolvió el MIME válido `application/javascript`; se corrigió la expectativa de la prueba, no la aplicación. La falta de repositorio impidió verificar rastreo de `.env`. | Las pruebas deben aceptar los tipos MIME permitidos por el requisito y separar limitaciones del entorno de defectos del sistema. |
| 1.6.1 — Cierre de pruebas pendientes | Extracto literal: «Fase 1 — Prompt 1.6.1: Cierre de pruebas de aceptación pendientes». Resumen provisional. | Hubo errores en scripts de prueba: comillas/transmisión PowerShell, comparación Unicode, orden incorrecto de tuplas `_flashes`, expectativa equivocada de escape HTML y colisión entre el módulo `html` y una variable. Se corrigieron los scripts y la suite final aprobó 9 grupos, 0 fallidos, código 0. La validación visual de doce comprobaciones fue confirmada manualmente por el usuario; no fue ejecutada por Copilot. | Hay que verificar la estructura real de los datos de sesión, comparar el HTML según su escape esperado y evitar nombres que oculten módulos. La prueba debe aislar errores del arnés de los defectos de aplicación. |
| 1.7 — Cierre documental | Extracto literal: «Fase 1 — Prompt 1.7: Cierre documental de la Fase 1». Resumen provisional. | Se contrastaron versiones instaladas, rutas, estructura y nombres de evidencias. No se abrió `.env`; PostgreSQL no se verificó mediante conexión por estar fuera del alcance. | La documentación debe diferenciar versiones comprobadas localmente, datos declarados para fases futuras, evidencia solo inventariada y funcionalidad realmente implementada. |
| 2 — Conexión PostgreSQL y ProductoDAO | Extracto literal: «Implementar y probar la capa de acceso a datos de productos correspondiente a la Fase 2 del proyecto Mi Empresa». Resumen del prompt disponible en el historial. | Se confirmaron los nombres reales de las rutinas y las columnas físicas `unidad ` y `existencia ` (con espacio final), incluida la rutina `insertar_producto` sin prefijo `sp_` y la consulta con `refcursor`. Se implementaron `ConexionBD`, `ProductoDAO` y `prueba_dao.py`. Antes de la ejecución final se ajustó el arnés para reportar omisiones como SKIP y mantener el resumen ante un preflight bloqueado. La compilación terminó con código 0; la ejecución real terminó con 12 PASS, 0 FAIL, 0 SKIP y código 0. | Verificar metadatos y definiciones reales antes de integrar evita asumir nombres de columnas o firmas. Los avisos NOTICE deben distinguir confirmaciones de rechazos; las pruebas de escritura deben comprobar alcance, persistencia independiente, rollback y limpieza exclusiva de datos temporales propios. |
| 3 — Autenticación y protección de rutas | Extracto literal: «Implementar y probar la autenticación de usuarios y la protección de rutas correspondientes a la Fase 3 del proyecto Mi Empresa». Resumen del prompt disponible en el historial. | Se verificó `mantenimiento.fn_validar_usuario(p_nickname character varying, p_password character varying) RETURNS TABLE(nickname character varying, nombre character varying)`. La función rechaza valores vacíos o nulos y devuelve cero filas para credenciales incorrectas. Se implementaron `UsuarioDAO`, login/logout, protección de `/productos` y el formulario. La primera ejecución automatizada tuvo dos comparaciones de texto afectadas por Unicode en PowerShell; el arnés se ajustó con escapes Unicode explícitos. Las 23 pruebas Flask/PostgreSQL y 2 pruebas unitarias del DAO aprobaron; ambos procesos terminaron con código 0. El usuario confirmó manualmente login real correcto y redirección a Productos, sin compartir credenciales. | Inspeccionar la función existente permite conservar su contrato sin modificar PostgreSQL. Las contraseñas se comparan como están almacenadas por requisito académico; el almacenamiento en texto plano es una limitación grave que debe quedar explícita. Las pruebas automatizadas simulan la credencial válida; una confirmación manual aparte acredita el flujo real sin divulgar credenciales. |
| 4 — Listado y búsqueda de productos | Extracto literal: «Implementar el listado y la búsqueda de productos correspondientes a la Fase 4 del proyecto Mi Empresa». Resumen del prompt disponible en el historial. | La ruta protegida `/productos` se conectó con `ProductoDAO.consultar()` y `buscar()`. La clave se valida antes de llamar al DAO; se implementaron estados vacíos, errores genéricos, tabla responsiva, valores nulos/cero, formato Decimal y botones CRUD deshabilitados. Una primera aserción esperaba HTML sin espacios de formato; se ajustó el arnés para normalizar el HTML, no se cambió la aplicación por ese falso fallo. Las 15 pruebas terminaron PASS, 0 FAIL, 0 SKIP y código 0; `py_compile` terminó con código 0. | Reutilizar el DAO evita consultas directas en Flask. El escape automático de Jinja2 debe conservarse para datos de productos, y los valores nulos deben representarse aparte de cero. Las pruebas de lectura usan datos existentes; los estados vacíos y fallos se simulan sin escribir en la base de datos. |
| 5 — Registro de productos | Extracto literal: «Implementar y probar el registro de productos correspondiente a la Fase 5 del proyecto Mi Empresa». Resumen del prompt disponible en el historial. | Se agregó GET/POST `/productos/nuevo`, validación reutilizable para texto, `Decimal`, límite de `money` y rango integer, manejo de rechazo/duplicado y un formulario accesible reutilizable. Se habilitó Nuevo producto; Editar y Eliminar siguen deshabilitados. Una primera aserción sobre el HTML no toleraba los espacios de formato de la plantilla; se ajustó el arnés para normalizar la salida, sin cambiar el código de aplicación por ese falso fallo. La suite final terminó con 14 PASS, 0 FAIL, 0 SKIP y código 0; `py_compile` terminó con código 0. Una inserción real de prueba con precio/existencia cero se confirmó mediante el DAO; el duplicado no alteró el original y `finally` eliminó solo el registro de prueba mediante `ProductoDAO.eliminar`. | La validación del servidor debe preceder a cualquier llamada de escritura. `Decimal` evita errores de precisión y los límites del tipo `money` e integer deben validarse antes de llamar al procedimiento. Las pruebas HTML deben tolerar el espacio de formato irrelevante, y las pruebas de escritura deben reservar una clave libre y comprobar ownership antes de limpiar. |
| 6 — Modificación y eliminación de productos | Extracto literal: «Completar el CRUD de productos implementando la modificación y eliminación correspondientes a la Fase 6 del proyecto Mi Empresa». | Se añadieron GET/POST `/productos/editar/<clave>` y POST `/productos/eliminar/<clave>`, ambos protegidos. `producto_form.html` se reutiliza y la clave de URL prevalece sobre cualquier clave enviada en POST. Los botones CRUD se activaron y se añadió un modal compartido con un formulario POST; el JavaScript usa `textContent` para insertar descripción y clave sin ejecutarlas. La primera suite tuvo aserciones del arnés incorrectas por comparar `Decimal` con `float`, esperar HTTP 200 en `/login` para una sesión ya autenticada y comparar textos acentuados transmitidos por PowerShell. Además, un fixture editado dejó de coincidir con el marcador original de limpieza; se localizó por su carga de prueba conocida, se eliminó mediante `ProductoDAO.eliminar` y se verificó ausente antes de repetir. La suite corregida terminó con 10 PASS, 0 FAIL; dos pruebas adicionales de rechazo de procedimientos también aprobaron. En total se crearon cinco productos temporales con claves previamente libres: dos se borraron por POST y tres mediante `ProductoDAO.eliminar` durante las limpiezas. Se confirmó la ausencia de todos y no se modificaron productos preexistentes. | La clave que identifica la fila debe venir de la ruta, no del formulario. Las escrituras destructivas deben aceptar solo POST. Las pruebas deben comparar importes como `Decimal`, respetar el comportamiento de redirección de sesiones autenticadas y mantener propiedad de cada clave temporal durante la limpieza, incluso si cambian otros campos. El HTML del modal puede verificarse automáticamente, pero la interacción visual requiere navegador y quedó pendiente. |

| 7A — Auditoría de calidad y seguridad | Extracto literal: «Realizar la auditoría final de calidad y seguridad correspondiente a la Fase 7 del proyecto académico Mi Empresa». Resumen provisional; la bitácora registra el identificador y objetivo, no una transcripción íntegra del prompt. | Se efectuó diagnóstico de solo lectura y se documentaron once hallazgos A-01 a A-11 con evidencia, gravedad, riesgos, prioridades y límites de verificación. No se modificaron archivos, PostgreSQL ni `.env`, ni se ejecutaron pruebas destructivas. | Diferenciar hallazgos comprobados de los condicionales evita afirmar controles no verificados. El almacenamiento académico de contraseñas en texto plano debe permanecer documentado como riesgo, aunque no esté autorizado cambiarlo. |
| 7B — Corrección A-02 y A-03 | Extracto literal: «Corregir los dos hallazgos seleccionados en la auditoría de la Fase 7, ejecutar pruebas de seguridad y regresión, y finalizar la documentación del proyecto académico Mi Empresa». Resumen provisional; prompt registrado por separado de 7A, sin atribuir una transcripción completa. | Se añadieron tokens CSRF en todos los formularios POST, comparación `compare_digest`, rechazo HTTP 400 y renovación tras login. Se agregó limitación concurrente de cinco intentos/300 s por origen y origen+nickname, respuesta 429, reloj monotónico, limpieza y límites de memoria. No se modificaron DAOs, PostgreSQL, rutinas, `.env` ni dependencias. Una prueba unitaria asumió inicialmente que el contador individual vacío permanecía almacenado tras el éxito; se corrigió la expectativa para confirmar que se elimina. También se ajustó una aserción del fixture al cambiar la descripción por una carga XSS de prueba. La suite final terminó 19 PASS/0 FAIL; `prueba_dao.py`, 12 PASS/0 FAIL/0 SKIP; `compileall` y `pip check` aprobaron. Los casos con PostgreSQL eliminaron y verificaron ausentes sus claves temporales desde `tearDown`; la suite DAO limpió su registro temporal. | La reserva atómica antes de consultar el DAO evita que solicitudes concurrentes excedan el umbral. El contador general por origen debe sobrevivir a un login exitoso, mientras que el específico de la combinación se restablece. La memoria local sirve para un solo proceso académico, pero se reinicia y no sincroniza instancias. Los errores de DB simulados no sustituyen las operaciones válidas reales de producto. |

## Incidencias de pruebas y defectos de aplicación

Las incidencias reportadas para los prompts 1.3 a 1.6.1 fueron problemas del
arnés de pruebas o de las expectativas de comprobación, no defectos persistentes
de la aplicación:

- Comillas y transmisión de scripts desde PowerShell.
- Comparaciones de caracteres Unicode afectadas por la codificación de consola.
- Limitaciones iniciales al analizar HTML y distinguir enlaces dentro de `main`
  de los enlaces de navegación.
- Falsos positivos al comprobar enlaces internos fuera del contenedor esperado.
- Expectativa MIME demasiado restrictiva para JavaScript.
- Orden incorrecto de los elementos en las tuplas `_flashes`.
- Comparación inicial que no esperaba la representación escapada del HTML.
- Colisión de nombres entre el módulo estándar `html` y una variable del script.

Tras corregir los scripts, las pruebas correspondientes terminaron aprobadas.
No se registró un defecto de código que requiriera corrección en la aplicación.

En la Fase 2, el preflight confirmó que las escrituras observadas por el DAO
quedan limitadas al producto identificado por la clave suministrada. La prueba
real terminó con código de salida 0: 12 PASS, 0 FAIL y 0 SKIP. Los NOTICE de
inserción, modificación, eliminación y rechazo por campo vacío coincidieron
con las definiciones verificadas. Se confirmó rollback, conexiones cerradas
(cero abiertas al finalizar), persistencia mediante conexiones independientes
y eliminación del único registro temporal creado por la prueba. No se modificó
ningún producto preexistente.

En la Fase 3 se inspeccionó la definición de la función de autenticación sin
consultar directamente registros de usuarios. Las llamadas reales desde
`UsuarioDAO` devolvieron `None` para valores vacíos, nulos, incorrectos y un
intento de inyección SQL; también se comprobó el cierre de la conexión. La suite
Flask terminó con código 0: 23 PASS y 0 FAIL, incluyendo login simulado,
validación de campos, sesión sin contraseña, logout, protección de rutas,
errores de conexión con respuesta genérica y rutas públicas. Dos pruebas
adicionales del DAO comprobaron el mapeo de usuario y rollback/cierre ante
excepción; terminaron con código 0. La autenticación correcta contra una cuenta
real fue confirmada manualmente por el usuario. Las credenciales no se
proporcionaron al asistente ni se registraron.

En la Fase 4, las 15 comprobaciones incluyeron acceso protegido, listado y
búsqueda reales, clave inexistente, limpieza de búsqueda, rechazo de claves
largas, formato monetario, espacios en clave/unidad, estado vacío, error
genérico, escape HTML, acciones deshabilitadas y regresión de autenticación y
rutas públicas. La suite terminó con código 0. No se insertaron, modificaron ni
eliminaron productos.

En la Fase 5 se probaron credenciales de sesión simuladas y escrituras únicamente
para una clave temporal verificada como inexistente. La inserción real devolvió
el mensaje de éxito del procedimiento, guardó precio/existencia cero y apareció
en el listado. Un segundo POST con la misma clave fue rechazado y la consulta
posterior confirmó que el registro original seguía intacto. En `finally` se
eliminó exclusivamente el producto identificado por la clave y descripción
generadas por la prueba, mediante `ProductoDAO.eliminar`; se confirmó que ya no
existía. Las pruebas restantes cubrieron campos vacíos, espacios, longitudes,
precio no válido/negativo/fuera de rango, existencia decimal/negativa/fuera de
rango, respuesta genérica a errores de PostgreSQL, cancelación y regresión de
listado, búsqueda y autenticación. No se modificó ningún producto preexistente.

En la Fase 6, la suite principal de Flask `test_client` y PostgreSQL terminó
con 10 PASS y 0 FAIL. Dos comprobaciones adicionales verificaron los rechazos
explícitos emitidos como `OperacionRechazada`. Se verificaron protección de
rutas, formulario de edición con
clave de solo lectura, persistencia de cambios, autoridad de la clave URL frente
a una clave manipulada, rechazo de datos inválidos, manejo de productos
inexistentes, regresión de listado/búsqueda/autenticación, escape HTML, estructura
del modal y formulario POST, GET de eliminación con HTTP 405, borrado real y
mensajes de éxito de los procedimientos. Los errores PostgreSQL se simularon de
forma controlada y las respuestas no revelaron el marcador interno usado en la
prueba. Considerando las ejecuciones de prueba, se crearon cinco productos
temporales con claves verificadas como libres: dos se eliminaron por el endpoint
POST y tres mediante `ProductoDAO.eliminar` durante la limpieza, incluido el
fixture residual de la primera ejecución. Los cinco se consultaron al final y
se confirmó que ya no existían. No se hizo una comprobación visual/manual del
modal en navegador. Node.js no estaba disponible para ejecutar un analizador de
sintaxis JavaScript independiente.

## Evidencias inventariadas

Se verificaron únicamente los nombres de archivos existentes; el contenido
interno de los PDF no se inspeccionó:

- [F01_01_inicio.pdf](evidencias/F01_01_inicio.pdf)
- [F01_02_servicios.pdf](evidencias/F01_02_servicios.pdf)
- [F01_03_contacto.pdf](evidencias/F01_03_contacto.pdf)
- [F01_04_productos.pdf](evidencias/F01_04_productos.pdf)

No se encontraron otros archivos de evidencia aparte de `.gitkeep` y estos
cuatro PDF. No se encontraron capturas de las Fases 2 a 7 ni se crearon capturas
nuevas durante 7B; por tanto, falta evidencia visual de esas fases. La evidencia
de validación visual de la Fase 1 corresponde a la confirmación manual del
usuario de doce comprobaciones aprobadas; no se atribuye esa revisión visual a
Copilot. No se declaró aprobada la interacción visual del modal en navegador.

## Registros históricos pendientes

Los identificadores y objetivos citados arriba son extractos literales
disponibles en el historial, acompañados de resúmenes factuales. Los cuerpos
íntegros de los prompts no están transcritos en esta bitácora. Para convertir
estos registros provisionales en transcripciones completas, se necesita
incorporar el texto íntegro original de cada prompt.
