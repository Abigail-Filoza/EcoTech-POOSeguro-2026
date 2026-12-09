import bcrypt, reportlab
from docx import Document
from openpyxl import Workbook

def pedir_entero(texto: str):
    try:
        return int(input(texto))
    except ValueError:
        print(" Debe ingresar un número entero.")
        return None

def generar_informe(admin, formato: str):
    from model.adminrrhh import AdminRRHH
    from utils.metodos_bd import consultar_id_empleado, consultar

    id_admin = consultar_id_empleado(admin.correo)
    datos_empleado = consultar("select * from empleados where id = :1", (id_admin,))
    admin = AdminRRHH(admin.nombre,
                            admin.correo,
                            admin.clave,
                            datos_empleado[0][0],
                            datos_empleado[0][1],
                            datos_empleado[0][2],
                            datos_empleado[0][3],
                            False)

    info = admin.generar_informe()
    if formato == "docx":
        doc = Document()
        doc.add_heading("INFORME EMPLEADOS ECOTECH")

        tabla = doc.add_table(1,3)

        secciones = ["Empleados", "Departamentos", "Trabajo Relizado"]
        for s, seccion in enumerate(secciones):
            tabla.rows[0].cells[s].text = seccion

        for e in info:
            fila = tabla.add_row().cells

            info_empleado = e[0]
            string_empleado = f"\n N°{info_empleado["id_empleado"]}: {info_empleado["nombre_empleado"]}\n Correo: {info_empleado["correo_empleado"]}\n Dirección: {info_empleado["dir_empleado"]}\n Télefono: {info_empleado["tel_empleado"]}\n Inicio Contrato: {info_empleado["fecha_inicio_empleado"]}\n Salario: {info_empleado["salario_empleado"]}"
            
            info_deptos = e[1]
            string_deptos = ""
            for d in info_deptos:
                string_deptos += f"\n {d["nombre_depto"]} (Gerente: {d["nombre_gerente"]} ({d["correo_gerente"]}))"

            info_registros = e[2]
            string_registros = ""
            for r in info_registros:
                string_registros += f"\n {r["nombre_proyecto"]}: {r["horas_trabajadas"]}hrs trabajadas"

            fila[0].text = string_empleado
            fila[1].text = string_deptos
            fila[2].text = string_registros

        doc.save("Informe_Empleados_Ecotech.docx")
    elif formato == "excel":
        libreta = Workbook()
        hoja = libreta.active

        hoja.title = "INFORME EMPLEADOS ECOTECH"

        secciones = ["ID Empleados", "Nombre Empleados", "Correo Empleados", "Direccion Empleado", "Telefono Empleados", "Inicio Contrato Empleados", "Salario Empleados", "Departamentos Respectivos\nA Empleados", "Trabajo Registrado\nPor Empleados"]
        hoja.append(secciones)

        for e in info:
            info_empleado = e[0]
            lista_fila = [str(info_empleado["id_empleado"]), str(info_empleado["nombre_empleado"]), str(info_empleado["correo_empleado"]), str(info_empleado["dir_empleado"]), str(info_empleado["tel_empleado"]), str(info_empleado["fecha_inicio_empleado"]), str(info_empleado["salario_empleado"])]
            
            info_deptos = e[1]
            string_deptos = ""
            for d in info_deptos:
                string_deptos += f"\n {d["nombre_depto"]} (Gerente: {d["nombre_gerente"]} ({d["correo_gerente"]}))"
            lista_fila.append(string_deptos)

            info_registros = e[2]
            string_registros = ""
            for r in info_registros:
                string_registros += f"\n {r["nombre_proyecto"]}: {r["horas_trabajadas"]}hrs trabajadas"
            lista_fila.append(string_registros)

            hoja.append(lista_fila)

        hoja.column_dimensions["A"].width = 10
        hoja.column_dimensions["B"].width = 14
        hoja.column_dimensions["C"].width = 17.5
        hoja.column_dimensions["D"].width = 17.5
        hoja.column_dimensions["E"].width = 15
        hoja.column_dimensions["F"].width = 19
        hoja.column_dimensions["G"].width = 13
        hoja.column_dimensions["H"].width = 32
        hoja.column_dimensions["I"].width = 20

        libreta.save("Informe_Empleados_Ecotech.xlsx")
    else:
        with open("Informe_Empleados_Ecotech.txt", "w", encoding="utf-8") as archivo:
            archivo.write("INFORME EMPLEADOS ECOTECH")

            iterador = 0
            for e in info:
                iterador += 1
                archivo.write(f"\n=========================\n")

                info_empleado = e[0]
                archivo.write(f"\n Empleado N°{info_empleado["id_empleado"]}: {info_empleado["nombre_empleado"]}\n Correo: {info_empleado["correo_empleado"]}\n Dirección: {info_empleado["dir_empleado"]}\n Télefono: {info_empleado["tel_empleado"]}\n Inicio Contrato: {info_empleado["fecha_inicio_empleado"]}\n Salario: {info_empleado["salario_empleado"]}")

                archivo.write("\nPertenece a:")
                info_deptos = e[1]
                for d in info_deptos:
                    archivo.write(f"\n {d["nombre_depto"]} (Gerente: {d["nombre_gerente"]} ({d["correo_gerente"]}))")
    
                archivo.write("\nTrabaja en:")
                info_registros = e[2]
                for r in info_registros:
                    archivo.write(f"\n {r["nombre_proyecto"]}: {r["horas_trabajadas"]}hrs trabajadas")
def hashear_clave(clave: str) -> str:
    clave_bytes = clave.encode('utf-8')
    return bcrypt.hashpw(clave_bytes, bcrypt.gensalt()).decode('utf-8')