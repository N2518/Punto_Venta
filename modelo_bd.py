import pyodbc
from conexion_db import obtener_conexion_desde_interfaz  # Asegurate de tener esta función definida

def crear_tablas_si_faltan(conn):
    cursor = conn.cursor()

    def tabla_existe(nombre_tabla):
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_NAME = ?
        """, (nombre_tabla,))
        return cursor.fetchone()[0] == 1

    # Tabla productos
    if not tabla_existe("productos"):
        cursor.execute("""
            CREATE TABLE productos (
                id INT IDENTITY(1,1) PRIMARY KEY,
                codigo NVARCHAR(50) UNIQUE NOT NULL,
                nombre NVARCHAR(100) NOT NULL,
                precio FLOAT NOT NULL
            )
        """)

    # Tabla pedidos
    if not tabla_existe("pedidos"):
        cursor.execute("""
            CREATE TABLE pedidos (
                id INT IDENTITY(1,1) PRIMARY KEY,
                nombre_cliente NVARCHAR(100) NOT NULL,
                telefono_cliente NVARCHAR(20) NOT NULL,
                producto NVARCHAR(255) NOT NULL,
                cantidad INT NOT NULL,
                requisitos NVARCHAR(255),
                confirmado BIT DEFAULT 0,
                fecha DATETIME DEFAULT GETDATE()
            )
        """)

    # Tabla ventas
    if not tabla_existe("ventas"):
        cursor.execute("""
            CREATE TABLE ventas (
                id INT IDENTITY(1,1) PRIMARY KEY,
                fecha_hora DATETIME NOT NULL,
                productos NVARCHAR(255) NOT NULL,
                precio_sin_interes FLOAT NOT NULL,
                precio_con_interes FLOAT NOT NULL,
                metodo_pago NVARCHAR(5) NOT NULL,
                nombre_cliente NVARCHAR(100) NOT NULL
            )
        """)
        
    if not tabla_existe("usuarios"):
        cursor.execute("""
            CREATE TABLE usuarios (
                id INT IDENTITY(1,1) PRIMARY KEY,
                usuario NVARCHAR(50) UNIQUE NOT NULL,
                contraseña NVARCHAR(255) NOT NULL,
                rol NVARCHAR(20) DEFAULT 'vendedor',
                activo BIT DEFAULT 1
            )
        """)
            
    conn.commit()
    cursor.close()
    print("Tablas verificadas/creadas.")

# ✅ Ejecutar directamente si se corre este archivo
if __name__ == "__main__":
    conn = obtener_conexion_desde_interfaz()
    if conn:
        crear_tablas_si_faltan(conn)
    else:
        print("No se pudo establecer conexión con la base de datos.")
