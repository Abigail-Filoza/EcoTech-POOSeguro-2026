import os
from getpass import getpass
from model.usuario import Usuario
from model.empleado import Empleado
from model.adminrrhh import AdminRRHH
from model.departamento import Departamento
from model.proyecto import Proyecto
from utils.metodos import pedir_entero, generar_informe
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
    es_gerente = usuario.tiene_rol("gerente_depto") or usuario.tiene_rol("admin_sistema")
    es_encargado = usuario.tiene_rol("encargado_proyecto") or usuario.tiene_rol("admin_sistema")

    texto = "\n c : Cambiar contraseña\n h : Registrar horas trabajadas"

    if es_rrhh:
        texto += "\n d : Gestionar departamentos\n r : Registrar empleado\n i : Generar informe"
    if es_encargado:
        texto += "\n e : Gestionar empleados"
    if es_gerente :
        texto += "\n p : Gestionar proyectos"
    
    opcion = str(input(texto + "\n x : Cerrar sesión\n\n Opción : "))

    if opcion == "x":
        usuario.cerrar_sesion()
        return None
    elif opcion == "c":
        usuario.cambiar_contrasena(getpass(" Nueva contraseña : "))
    elif opcion == "h":
        menu_horario(usuario)
    elif es_rrhh:
        if opcion == "d":
            menu_departamentos(usuario)
        elif opcion == "r":
            menu_registrar_empleado(usuario)
        elif opcion == "i":
            print("Formatos disponibles\n 1 : docx (word)\n 2 : xlsx (excel)\n 3 : txt (texto plano)\n 4 : volver")
            opcion = input("\n\n Opcion : ")
            if opcion == "1":
                generar_informe(usuario,"docx")
            elif opcion == "2":
                generar_informe(usuario,"excel")
            elif opcion == "3":
                generar_informe(usuario, "txt")
            elif opcion != "4":
                print(" Opción no válida, intente nuevamente.")

    elif opcion == "e" and es_encargado:
        menu_empleados(usuario)
    elif opcion == "p" and es_gerente:
        menu_proyectos(usuario)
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
        print(f"\nProyecto N°{p[0]} : {p[1]} (ID Encargado: {p[4]})")

    id_elegido = pedir_entero(" ID (N°) del departamento : ")
    for p in proyectos:
        if p[0] == id_elegido:
            return p[0]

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
            gerente, valido = pedir_gerente("gerente")

            if valido:
                admin.crear_departamento(nombre, gerente)
        elif opcion in ("3", "4"):
            departamento = elegir_departamento(admin)

            if departamento is None:
                print(" Departamento no encontrado.")
            elif opcion == "3":
                nombre = input(" Nuevo nombre del departamento : ")
                gerente, valido = pedir_gerente("gerente")

                if valido:
                    id_depto = departamento[0]
                    departamento = Departamento(departamento[1],gerente)
                    admin.editar_departamento(departamento, nombre, gerente, id_depto)
            elif opcion == "4":
                id_depto = departamento[0]
                admin.eliminar_departamento(id_depto)
        elif opcion != "5":
            print(" Opción no válida, intente nuevamente.")
    except ValueError as e:  # validaciones de Departamento
        print(f"[ERROR] {e}")

def pedir_gerente(posicion: str = "empleado"):
    correo = input(f" Correo del {posicion} : ").strip()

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
    deptos = consultar("select * from departamentos where id_gerente = :1", (id_gerente,))
    datos_gerente = consultar("select direccion, telefono, fecha_inicio_contrato, salario from empleados where id = :1", (id_gerente,))
    
    gerente = Empleado(gerente.nombre,
                       gerente.correo,
                       gerente.clave,
                       datos_gerente[0][0],
                       datos_gerente[0][1],
                       datos_gerente[0][2],
                       datos_gerente[0][3], False)
    
    depto = Departamento(deptos[0][1], gerente, False)

    proyectos = consultar("select * from proyectos")
    
    opcion = input("\n 1 : Listar\n 2 : Crear\n 3 : Editar\n 4 : Eliminar\n 5 : Asignar Empleado\n 6 : Reasignar Empleado\n 7 : Volver\n\n Opción : ")

    try:
        if opcion == "1":
            for p in proyectos:
                print(f"\nProyecto N°{p[0]} : {p[1]} (ID Encargado: {p[4]})")
        elif opcion == "2":
            nombre = input(" Nombre del proyecto : ")
            desc = input(" Breve descripción del proyecto : ")
            fecha_inicio = input(" Fecha de inicio planeada (DD-MES-AAAA) : ")
            encargado, valido = pedir_gerente("encargado")

            if valido:
                depto.crear_proyecto(nombre,desc, fecha_inicio, encargado)
        elif opcion in ("3", "4"):
            proyecto = elegir_proyecto(proyectos)

            if proyecto is None:
                print(" Proyecto no encontrado.")
            elif opcion == "3":
                nuevo_nombre = input(" Nuevo nombre del proyecto : ")
                nueva_desc = input(" Nueva descripción del proyecto : ")
                nuevo_encargado, valido = pedir_gerente("encargado")

                if valido:
                    depto.editar_proyecto(proyecto, nuevo_nombre, nueva_desc, nuevo_encargado)
            else:
                depto.eliminar_proyecto(proyecto)
        elif opcion in ("5", "6"):
            empleado, valido = pedir_gerente("empleado")
            if opcion == "5" and valido:
                depto.asignar_empleado(empleado)
            elif opcion == "6" and valido:
                departamentos = consultar("select * from departamentos")

                for d in departamentos:
                    print(f"\n Depto N°{d[0]}: {d[1]} ( ID gerente : {d[2]} )")
                
                intentos = 0
                seleccionando_depto = True
                while seleccionando_depto and intentos < 3:
                    id_depto = int(input("\n\n ID (N°) del depto : "))
                    if any(id_depto in d for d in departamentos):
                        seleccionando_depto = False
                    else:
                        intento += 1
                        print(f" Departamento no encontrado, intente de nuevo ( Intento {intento}/3 )") 

                if not seleccionando_depto:
                    nombre_depto = consultar("select nombre from departamentos where id = :1", id_depto)
                    nombre_depto = nombre_depto[0][0]

                    datos_gerencia = consultar("""select u.nombre, u.correo, u.clave, e.direccion, e.telefono, e.fecha_inicio_contrato, e.salario
                                    from departamentos d
                                    join empleados e on e.id = d.id_gerente
                                    join usuarios u on u.id = e.id_usuario
                                    where d.id = :1""")
                    
                    gerente_depto = Empleado(datos_gerencia[0][0], datos_gerencia[0][1], datos_gerencia[0][2], datos_gerencia[0][3], datos_gerencia[0][4], datos_gerencia[0][5], datos_gerencia[0][6], False)
                    depto_destino = Departamento(nombre_depto, gerente_depto, False)
                    depto.reasignar_empleado(empleado, depto_destino)
        elif opcion != "7":
            print(" Opción no válida, intente nuevamente.")
    except ValueError as e:  # validaciones de Departamento
        print(f"[ERROR] {e}")

def menu_empleados(encargado: Usuario):
    id_encargado = consultar_id_empleado(encargado.correo)
    datos_encargado = consultar("select * from empleados where id = :1", (id_encargado,))
    encargado = Empleado(encargado.nombre,
                           encargado.correo,
                           encargado.clave,
                           datos_encargado[0][0],
                           datos_encargado[0][1],
                           datos_encargado[0][2],
                           datos_encargado[0][3], False)
    
    opcion = input("\n a : Asignar\n r : Remover\n x : Volver\n\n Opción : ")
    
    try:
        if opcion == "a":
            proyectos = consultar("select * from proyectos where id_encargado = :1", (id_encargado,))

            for p in proyectos:
                print(f"\n Proyecto N°{p[0]} : {p[1]} ( ID encargado : {p[4]} )")

            seleccionando_proyecto = True
            intento = 0
            while seleccionando_proyecto and intento < 3:
                id_proyecto = int(input("\n\n ID (N°) del proyecto : "))
                if any(id_proyecto in p for p in proyectos):
                    seleccionando_proyecto = False
                else:
                    intento += 1
                    print(f" Proyecto no encontrado, intente de nuevo ( Intento {intento}/3 )")   

            if not seleccionando_proyecto:
                datos_proyecto = consultar("select nombre, descripcion, fecha_inicio from proyectos where id = :1", (id_proyecto,))
                proyecto = Proyecto(datos_proyecto[0][0], datos_proyecto[0][1], datos_proyecto[0][2], encargado, False)

                empleado, valido = pedir_gerente("empleado")

                if valido:
                    proyecto.asignar_empleado(empleado)
        elif opcion == "r":
            proyectos = consultar("select * from proyectos")
            for p in proyectos:
                print(f"\n Proyecto N°{p[0]} : {p[1]} ( Encargado : {p[4]} )")

            seleccionando_proyecto = True
            intento = 0
            while seleccionando_proyecto and intento < 3:
                id_proyecto = int(input("\n\n ID (N°) del proyecto : "))
                if any(id_proyecto in p for p in proyectos):
                    seleccionando_proyecto = False
                else:
                    intento += 1
                    print(f" Proyecto no encontrado, intente de nuevo ( Intento {intento}/3 )")   

            if not seleccionando_proyecto:
                proyecto = Proyecto(proyectos[0][1], proyectos[0][2], proyectos[0][3], encargado, False)

                empleados = consultar("""select e.id, u.nombre, u.correo from proyectos_por_empleado pxe
                                join empleados e on e.id = pxe.id_empleado
                                join usuarios u on u.id = e.id_usuario
                            where pxe.id_proyecto = :1""", (id_proyecto,))
                
                print(f"EMPLEADOS EN PROYECTO {proyecto.nombre}")
                for e in empleados:
                    print(f"\n Empleado N°{e[0]} : {e[1]} ( Correo : {e[2]} )")

                seleccionando_empleado = True
                intento = 0
                while seleccionando_empleado and intento < 3:
                    id_empleado = int(input("\n\n ID (N°) del empleado : "))
                    if any(id_empleado in e for e in empleados):
                        seleccionando_empleado = False
                    else:
                        intento += 1
                        print(f" Empleado no encontrado, intente de nuevo ( Intento {intento}/3 )")

                if not seleccionando_empleado:
                    proyecto.deasignar_empleado(id_empleado)
        elif opcion != "x":
            print(" Opción no válida, intente nuevamente.")
    except ValueError as e:  # validaciones de Departamento
        print(f"[ERROR] {e}")

def menu_horario(empleado: Usuario):
    id_empleado = consultar_id_empleado(encargado.correo)
    datos_empleado = consultar("select * from empleados where id = :1", (id_empleado,))
    empleado = Empleado(empleado.nombre,
                            empleado.correo,
                            empleado.clave,
                            datos_empleado[0][0],
                            datos_empleado[0][1],
                            datos_empleado[0][2],
                            datos_empleado[0][3], False)

    proyectos = consultar("""select p.id, p.nombre, p.descripcion, p.fecha_inicio, p.id_encargado
                    from proyectos_por_empleado pxe
                    join proyectos p on p.id = pxe.id_proyecto
                    where pxe.id_empleado = :1""", (id_empleado,))

    id_proyecto = elegir_proyecto(proyectos)
    datos_proyecto = consultar("select * from proyectos where id = :1", (id_proyecto,))
    datos_encargado = consultar("""select u.nombre, u.correo, u.clave, e.direccion, e.telefono, e.fecha_inicio_contrato, e.salario
                                    from empleados e
                                    join usuarios u on u.id = e.id_usuario
                                    where id = :1""", (datos_proyecto[0][4]))
    encargado = Empleado(datos_encargado[0][0],
                         datos_encargado[0][1],
                         datos_encargado[0][2],
                         datos_encargado[0][3],
                         datos_encargado[0][4],
                         datos_encargado[0][5],
                         datos_encargado[0][6],
                         False)
    proyecto = Proyecto(datos_proyecto[0][1], datos_proyecto[0][2], datos_proyecto[0][3], encargado, False)
    
    fecha = input(" Fecha en la que se realizó el trabajo (DD-MES-AAAA) : ")
    horas = float(input(" Cantidad de horas trabajadas : "))
    desc = input(" Breve descripcion del trabajo realizado : ")
    empleado.registrar_horas(fecha, horas, desc, proyecto)
