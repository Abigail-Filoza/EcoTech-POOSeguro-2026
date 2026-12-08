import os
from getpass import getpass
from model.usuario import Usuario
from model.empleado import Empleado
from model.adminrrhh import AdminRRHH
from model.departamento import Departamento
from utils.metodos import pedir_entero
from utils.metodos_bd import consultar_id_empleado, consultar

def pedir_login(max_intentos: int = 3):
    for intento in range(1, max_intentos + 1):
        usuario_aux = Usuario("test","test","test",[],False)

        correo = input(" Correo     : ").strip()
        clave = getpass(" Contraseña : ")

        if correo.lower() == os.getenv("ADMIN_SISTEMA_CORREO", "").lower():
            usuario_aux.nombre = "Admin. Sistema"
            usuario_aux.roles.append("admin_sistema")
            return usuario_aux

        usuario = usuario_aux.iniciar_sesion(correo, clave)

        if usuario:
            return usuario

        print(f" Intento {intento} de {max_intentos}")

    print(" Demasiados intentos fallidos.")
    return False

def menu_inicial(usuario: Usuario):
    """Devuelve (usuario, programa_activo)."""
    print("=====" * 6)
    print("\n Seleccione una opción:")

    opcion = str(input(
        "\n 1 : Iniciar sesión" +
        "\n 2 : Terminar programa" +
        "\n 3 : Registrar usuario" +
        "\n\n Opción : "
    ))

    if opcion == "1":
        usuario = pedir_login()
    elif opcion == "2":
        print(" Que le vaya bien.")
        return usuario, False
    elif opcion == "3":
        nombre = input(" Nombre     : ").strip()
        correo = input(" Correo     : ").strip()
        clave = getpass(" Contraseña : ")

        if nombre and correo and clave:
            Usuario(nombre, correo, clave)  # el constructor crea la tabla e inserta
        else:
            print(" Todos los campos son obligatorios.")
    else:
        print(" Opción no válida, intente nuevamente.")

    return usuario, True

def menu_usuario(usuario: Usuario):
    print(f"\n Bienvenido, {usuario.nombre}")

    es_rrhh = usuario.tiene_rol("admin_rrhh") or usuario.tiene_rol("admin_sistema")
    es_gerente = usuario.tiene_rol("es_gerente") or usuario.tiene_rol("admin_sistema")
    es_encargado = usuario.tiene_rol("es_encargado") or usuario.tiene_rol("admin_sistema")

    texto = "\n 1 : Cambiar contraseña"

    if es_rrhh:
        texto += "\n 2 : Gestionar departamentos\n 3 : Registrar empleado"
    if es_gerente or es_encargado:
        texto += "\n 4 : Gestionar empleados"
        if es_gerente :
            texto += "\n 5 : Gestionar proyectos"
    
    opcion = str(input(texto + "\n 0 : Cerrar sesión\n\n Opción : "))

    if opcion == "0":
        usuario.cerrar_sesion()
        return None
    elif opcion == "1":
        usuario.cambiar_contrasena(getpass(" Nueva contraseña : "))
    elif opcion == "2" and es_rrhh:
        menu_departamentos(usuario)
    elif opcion == "3" and es_rrhh:
        menu_registrar_empleado(usuario)
    elif opcion == "4" and (es_gerente or es_encargado):
        pass
    elif opcion == "5" and es_gerente:
        pass
    else:
        print(" Opción no válida, intente nuevamente.")

    return usuario

def elegir_departamento(admin: AdminRRHH):
    departamentos = admin.listar_departamentos()

    if not departamentos:
        print(" No hay departamentos registrados.")
        return None

    for d in departamentos:
        print(f"  {d[0]} : {d[1]} (ID Gerente: {d[2]})")

    id_elegido = pedir_entero(" ID del departamento : ")
    for d in departamentos:
        if d[0] == id_elegido:
            return d

def elegir_proyecto(proyectos):
    if not proyectos:
        print(" No hay departamentos registrados.")
        return None

    for p in proyectos:
        print(f"\nProyecto N°{p[0]} : {p[1]} (ID Encargado: {p[2]})")

    id_elegido = pedir_entero(" ID (N°) del departamento : ")

    return next((p for p in proyectos if p[0]== id_elegido), None)

def menu_departamentos(admin: Usuario):
    id_admin = consultar_id_empleado(admin.correo)
    datos_admin = consultar("select direccion, telefono, fecha_inicio_contrato, salario from empleados where id = :1", (id_admin,))
    
    admin = AdminRRHH(admin.nombre,
                       admin.correo,
                       admin.clave,
                       datos_admin[0][0],
                       datos_admin[0][1],
                       datos_admin[0][2],
                       datos_admin[0][3],
                       False)

    opcion = input("\n 1 : Listar\n 2 : Crear\n 3 : Editar\n 4 : Eliminar\n 5 : Volver\n\n Opción : ")

    try:
        if opcion == "1":
            for d in admin.listar_departamentos():
                print(f"  {d[0]} : {d[1]} (ID Gerente: {d[2]})")
        elif opcion == "2":
            nombre = input(" Nombre del departamento : ")
            gerente, valido = pedir_gerente()

            if valido:
                admin.crear_departamento(nombre, gerente)
        elif opcion in ("3", "4"):
            departamento = elegir_departamento(admin)

            if departamento is None:
                print(" Departamento no encontrado.")
            elif opcion == "3":
                nombre = input(" Nuevo nombre del departamento : ")
                gerente, valido = pedir_gerente()

                if valido:
                    id_depto = departamento[0]
                    departamento = Departamento(departamento[1],gerente)
                    admin.editar_departamento(departamento, nombre, gerente, id_depto)
            else:
                id_depto = departamento[0]
                admin.eliminar_departamento(id_depto)
        elif opcion != "5":
            print(" Opción no válida, intente nuevamente.")
    except ValueError as e:  # validaciones de Departamento
        print(f"[ERROR] {e}")

def pedir_gerente():
    correo = input(" Correo del gerente : ").strip()

    if not correo:
        return None, False

    id_gerente = consultar_id_empleado(correo)

    datos_usuario_gerente = consultar("select * from usuarios where correo= :1",(correo,))
    datos_empleado_gerente = consultar("select * from empleados where id= :1",(id_gerente,))
    gerente = Empleado(datos_usuario_gerente[0][1],
                       datos_usuario_gerente[0][2],
                       datos_usuario_gerente[0][3],
                       datos_empleado_gerente[0][1],
                       datos_empleado_gerente[0][2],
                       datos_empleado_gerente[0][3],
                       datos_empleado_gerente[0][4],
                       False)

    if gerente is None:
        print(" Usuario no encontrado.")
        return None, False

    return gerente, True

def menu_registrar_empleado(admin: Usuario):
    id_admin = consultar_id_empleado(admin.correo)
    datos_admin = consultar("select direccion, telefono, fecha_inicio_contrato, salario from empleados where id = :1", (id_admin,))
    
    admin = AdminRRHH(admin.nombre,
                        admin.correo,
                        admin.clave,
                        datos_admin[0][0],
                        datos_admin[0][1],
                        datos_admin[0][2],
                        datos_admin[0][3],
                        False)
    
    nombre = input(" Nombre : ").strip()
    correo = input(" Correo : ").strip()
    clave = getpass(" Clave inicial : ")
    direccion = input(" Dirección : ").strip()
    telefono = input(" Teléfono : ").strip()
    fecha = input(" Fecha inicio contrato (YYYY-MM-DD) : ").strip()
    salario = pedir_entero(" Salario : ")
    departamento = elegir_departamento(admin)

    if not all([nombre, correo, clave, direccion, telefono, fecha]) or salario is None or departamento is None:
        print(" Datos incompletos, no se registró el empleado.")
        return

    print(" " + admin.registrar_empleado(nombre, correo, clave, direccion, telefono, fecha,
                                         salario, departamento.id_departamento))

def menu_proyectos(gerente: Usuario):
    id_gerente = consultar_id_empleado(gerente.correo)
    deptos = consultar("select * from deptos where id_gerente = :1", (id_gerente,))
    datos_gerente = consultar("select direccion, telefono, fecha_inicio_contrato, salario from empleados where id = :1", (id_gerente,))
    
    gerente = Empleado(gerente.nombre,
                       gerente.correo,
                       gerente.clave,
                       datos_gerente[0][0],
                       datos_gerente[0][1],
                       datos_gerente[0][2],
                       datos_gerente[0][3], False)
    
    depto = Departamento(deptos[0][1], gerente)

    proyectos = consultar("select * from proyectos")
    
    opcion = input("\n 1 : Listar\n 2 : Crear\n 3 : Editar\n 4 : Eliminar\n 5 : Volver\n\n Opción : ")

    try:
        if opcion == "1":
            for p in proyectos:
                print(f"\nProyecto N°{p[0]} : {p[1]} (ID Encargado: {p[2]})")
        elif opcion == "2":
            nombre = input(" Nombre del proyecto : ")
            desc = input(" Breve descripción del proyecto : ")
            fecha_inicio = input(" Fecha de inicio planeada (DD-MM-AAAA) : ")
            encargado, valido = pedir_gerente()

            if valido:
                depto.crear_proyecto(nombre,desc, fecha_inicio, encargado)
        elif opcion in ("3", "4"):
            proyecto = elegir_proyecto(proyectos)

            if proyecto is None:
                print(" Proyecto no encontrado.")
            elif opcion == "3":
                nombre = input(" Nuevo nombre del proyecto : ")
                gerente, valido = pedir_gerente()

                if valido:
                    depto.editar_proyecto()
            else:
                depto.eliminar_proyecto(proyecto)
        elif opcion != "5":
            print(" Opción no válida, intente nuevamente.")
    except ValueError as e:  # validaciones de Departamento
        print(f"[ERROR] {e}")