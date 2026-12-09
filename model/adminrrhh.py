

from utils.metodos_bd import ejecutar_consulta
from utils.metodos_bd import consultar_id_empleado, consultar
from .empleado import Empleado
from .departamento import Departamento, update_datos_bd, validar_datos_departamento

class AdminRRHH(Empleado):

    def registrar_empleado(self, e_nombre: str, e_direccion: str, e_fono: int, e_correo: str, e_clave: str, e_fecha_inicio: str, e_salario: int):
        nuevo_empleado = Empleado(e_nombre,
                                  e_direccion,
                                  e_fono,
                                  e_correo,
                                  e_clave,
                                  e_fecha_inicio,
                                  e_salario)
        
        return f"Empleado {e_nombre} ({e_correo}) registrado. Contrato efectivo desde {e_fecha_inicio}"

    @staticmethod
    def generar_informe():
        datos_informe = []
        
        datos_empleados = consultar("""select e.id, u.nombre, u.correo, e.direccion, e.telefono, e.fecha_inicio_contrato, e.salario
                                            from empleados e
                                            join usuarios u on u.id = e.id_usuario""")

        for e in datos_empleados:
            datos_empleado = {"id_empleado": e[0],
                              "nombre_empleado": e[1],
                              "correo_empleado": e[2],
                              "dir_empleado": e[3],
                              "tel_empleado": e[4],
                              "fecha_inicio_empleado": e[5],
                              "salario_empleado": e[6]}
            id_empleado = datos_empleado["id_empleado"]

            datos_deptos = consultar("""select d.nombre, u.nombre, u.correo
                                            from empleados e
                                            join departamentos d on d.id_gerente = e.id
                                            join usuarios u on u.id = e.id_usuario
                                            where e.id = :1""", (id_empleado,))
            deptos_asociados = []
            for d in datos_deptos:
                datos_depto = {"nombre_depto": d[0],
                               "nombre_gerente": d[1],
                               "correo_gerente": d[2]}
                deptos_asociados.append(datos_depto)

            datos_horarios = consultar("""select p.nombre, sum(r.horas_trabajadas)
                                                    from empleados e
                                                    join proyectos_por_empleado pxe on pxe.id_empleado = e.id
                                                    join proyectos p on p.id = pxe.id_proyecto
                                                    join registros r on r.id_proyecto = p.id
                                                    where e.id = :1
                                                    group by p.nombre
                                                    """, (id_empleado,))
            horarios_general = []
            for h in datos_horarios:
                datos_horario = {"nombre_proyecto": h[0],
                                 "horas_trabajadas": h[1]}
                horarios_general.append(datos_horario)

            datos_unidos = [datos_empleado, deptos_asociados, horarios_general]
            datos_informe.append(datos_unidos)
        return datos_informe

    def listar_departamentos(self):
        return Departamento.listar()

    def crear_departamento(self, d_nombre: str, d_gerente: Empleado):
        nuevo_depto = Departamento(d_nombre, d_gerente)

    def editar_departamento(self, depto: Departamento, nuevo_nombre: str, nuevo_gerente: Empleado, id_depto: int):
        validar_datos_departamento(nuevo_nombre, nuevo_gerente)
        
        depto.nombre = nuevo_nombre
        depto.gerente = nuevo_gerente
        
        update_datos_bd(depto, id_depto)

    def eliminar_departamento(self, id_depto):
        ERR_REGISTROS_ASOCIADOS = {2292: "No se puede eliminar: tiene registros asociados"}  # ORA-02292
        
        return ejecutar_consulta(
            "delete from departamentos where id = :1", (id_depto,),
            "Departamento eliminado correctamente", "Departamento no se pudo eliminar",
            ERR_REGISTROS_ASOCIADOS)