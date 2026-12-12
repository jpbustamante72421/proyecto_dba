from modelo.conexion.conexionbd import ConexionBD


class UsuarioDAO:
    def validar(self, nickname, password):
        conexion_bd = ConexionBD()
        conexion = None
        try:
            conexion = conexion_bd.conectar()
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT nickname, nombre
                    FROM mantenimiento.fn_validar_usuario(%s, %s)
                    """,
                    (nickname, password),
                )
                usuario = cursor.fetchone()

            conexion_bd.commit()
            if usuario is None:
                return None

            return {
                "nickname": usuario["nickname"],
                "nombre": usuario["nombre"],
            }
        except Exception:
            if conexion is not None and not conexion.closed:
                conexion_bd.rollback()
            raise
        finally:
            conexion_bd.desconectar()
