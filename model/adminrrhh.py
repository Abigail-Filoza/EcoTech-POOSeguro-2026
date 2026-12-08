from utils.metodos_bd import ejecutar_consulta
from config.app_config import conectar_db, oracledb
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

    def generar_informe():
        pass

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