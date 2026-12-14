from config.app_config import conectar_db, oracledb
from utils.metodos import bcrypt, hashear_clave

def ejecutar_consulta(consulta: str, parametros: tuple | None, msg_ok: str, msg_error: str, errores_posibles: dict[int, str] = None):
    conn = None
    cursor = None

    try:
        conn = conectar_db()

        if conn:
            cursor = conn.cursor()

            if parametros != None:
                cursor.execute(consulta, parametros)
            else:
                cursor.execute(consulta)

            conn.commit()
            print(f"[INFO] {msg_ok}")
    except oracledb.IntegrityError as e:
        if conn:
            conn.rollback()

        if errores_posibles != None:
            error = e.args[0]

            for codigo, texto in errores_posibles.items():
                if error == codigo:
                    print(f"[ERROR] {texto}")
        else:
            print(f"[ERROR] Error de integridad | {e}")
    except Exception as e:
        if conn:
            conn.rollback()

        print(f"[ERROR] {msg_error} | {e}")
    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()

def consultar_id_empleado(correo_empleado: str):
    if isinstance(correo_empleado, str):
        consulta_select_usuario = """
            select id from usuarios
            where usuarios.correo = :1;
        """
    
        consulta_select_empleado = """
            select id from empleados
            where empleados.id_usuario = :1;
        """

        conn = None
        cursor = None
    
        try:
            conn = conectar_db()
    
            if conn:
                cursor = conn.cursor()
    
                cursor.execute(consulta_select_usuario, (correo_empleado,))
                id_usuario = str(cursor.fetchone()[0])
    
                cursor.execute(consulta_select_empleado, (id_usuario,))
                id_empleado = str(cursor.fetchone()[0])
    
                return id_empleado
        except oracledb.IntegrityError as e:
            if conn:
                conn.rollback() # Si algo falla, nos aseguramos de que nada cambie en la bd
    
            print(f"[ERROR] Error de integridad | {e}")
        except Exception as e:
            if conn:
                conn.rollback()
    
            print(f"[ERROR] No se logro hacer consulta | {e}")
        finally:
            if cursor:
                cursor.close()
    
            if conn:
                conn.close()

def consultar(consulta: str, parametros: tuple =()):
    """Ejecuta un SELECT y devuelve la lista de filas (vacía si falla)."""
    conn = None
    cursor = None

    try:
        conn = conectar_db()

        if conn:
            cursor = conn.cursor()
            cursor.execute(consulta, parametros)

            return cursor.fetchall()
    except Exception as e:
        print(f"[ERROR] Consulta fallida | {e}")
    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()

    return []

def generar_sysadmin(correo: str, clave: str):
    validacion_usuarios = """
    create table if not exists usuarios (
        id NUMBER GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1) PRIMARY KEY,
        nombre varchar2(100) not null,
        correo varchar2(100) not null unique,
        clave varchar2(150) not null
    );"""

    validacion_empelados = """
    create table if not exists empleados (
        id NUMBER GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1) PRIMARY KEY,
        id_usuario number unique,
        direccion varchar2(75) not null,
        telefono varchar2(25) not null,
        fecha_inicio_contrato date not null,
        salario number not null,
        FOREIGN KEY(id_usuario) REFERENCES usuarios(id)
    );"""

    validacion_departamentos = """
    create table if not exists departamentos (
        id NUMBER GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1) PRIMARY KEY,
        nombre varchar2(100) not null unique,
        id_gerente number not null,
        FOREIGN KEY(id_gerente) REFERENCES empleados(id)
    );"""

    validacion_proyectos = """
    create table if not exists proyectos (
        id NUMBER GENERATED ALWAYS AS IDENTITY (START WITH 1 INCREMENT BY 1) PRIMARY KEY,
        nombre varchar2(100) not null,
        descripcion varchar2(200) not null,
        fecha_inicio date not null,
        id_encargado number not null,
        CONSTRAINT uq_proyecto UNIQUE (nombre, descripcion, fecha_inicio),
        FOREIGN KEY(id_encargado) REFERENCES empleados(id)
    );"""

    validacion_proyectos_por_empleado = """
    create table if not exists proyectos_por_empleado (
        id_empleado number not null,
        id_proyecto number not null,
        PRIMARY KEY(id_empleado, id_proyecto),
        FOREIGN KEY(id_empleado) REFERENCES empleados(id),
        FOREIGN KEY(id_proyecto) REFERENCES proyectos(id)
    );"""

    validacion_empleados_por_departamento = """
    create table if not exists empleados_por_departamento (
        id_empleado number not null unique,
        id_departamento number not null,
        FOREIGN KEY(id_empleado) REFERENCES empleados(id),
        FOREIGN KEY(id_departamento) REFERENCES departamentos(id)
    );"""

    insercion_usuario = """
    insert into usuarios (nombre, correo, clave)
    values (:1, :2, :3)"""

    insercion_empleado = """
    insert into empleados (
        id_usuario,
        direccion,
        telefono,
        fecha_inicio_contrato,
        salario
    ) 
    values (:1, :2, :3, to_date(:4,'dd-mm-yyyy'), :5);"""

    insercion_departemento = """
    insert into departamentos (
        nombre,
        id_gerente
    ) 
    values (:1, :2);
    """

    insercion_proyecto = """
    insert into proyectos (
        nombre,
        descripcion,
        fecha_inicio,
        id_encargado
    ) 
    values (:1, :2, :3, :4);
    """

    relacion_depto = """
    insert into empleados_por_departamento (
        id_empleado,
        id_departamento
    ) 
    values (:1, :2);
    """

    relacion_proyecto = """
    insert into proyectos_por_empleado (
        id_empleado,
        id_proyecto
    ) 
    values (:1, :2);
    """

    conn = None
    cursor = None

    try:
        conn = conectar_db()

        if conn:
            cursor = conn.cursor()

            cursor.execute(validacion_usuarios)
            cursor.execute(validacion_empelados)
            cursor.execute(validacion_departamentos)
            cursor.execute(validacion_proyectos)
            cursor.execute(validacion_empleados_por_departamento)
            cursor.execute(validacion_proyectos_por_empleado)

            cursor.execute(insercion_usuario, ["Sysadmin", correo, hashear_clave(clave)])
            cursor.execute("select id from usuarios where correo = :1", [correo,])
            id_usuario = str(cursor.fetchone()[0])

            cursor.execute(insercion_empleado, [id_usuario, "404", "404", "12-Dec-2026", "404"])
            cursor.execute("select id from empleados where id_usuario = :1", [id_usuario,])
            id_empleado = str(cursor.fetchone()[0])

            cursor.execute(insercion_departemento, ["recursos_humanos", id_empleado])
            cursor.execute("select id from departamentos where id_gerente = :1", [id_empleado,])
            id_depto = str(cursor.fetchone()[0])

            cursor.execute(insercion_proyecto, ["test_proyecto", "proyecto ficticio para propositos de testing", "12-Dec-2026", id_empleado])
            cursor.execute("select id from proyectos where id_encargado = :1", [id_empleado,])
            id_proyecto = str(cursor.fetchone()[0])

            cursor.execute(relacion_depto, [id_empleado, id_depto])

            cursor.execute(relacion_proyecto, [id_empleado, id_proyecto])
    except Exception as e:
        if conn:
            conn.rollback()
        
        print(f"[ERROR] Creacion de sysadmin fallida | {e}")
    else:
        if conn:
            conn.commit()
        
        print("Sysadmin creado y funcional")
    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()