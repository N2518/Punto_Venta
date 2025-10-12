import pyodbc
import tkinter as tk
from tkinter import simpledialog, messagebox

def elegir_base_datos():
    """Muestra una ventana emergente para seleccionar la base de datos."""
    opciones = {"Esta Compu": "MySQL", "Instituto": "SQL Server"}
    
    ventana = tk.Tk()
    ventana.withdraw()  # Ocultar ventana principal
    
    seleccion = simpledialog.askstring("Base de Datos", "Elige la base de datos ('Esta Compu' o 'Instituto'):", initialvalue="Esta Compu")
    
    if seleccion not in opciones:
        messagebox.showerror("Error", "Selección inválida. Se usará 'Esta Compu' por defecto.")
        return "MySQL"
    
    return opciones[seleccion]

def obtener_conexion_desde_interfaz():
    """Devuelve una conexión pyodbc según la base seleccionada."""
    seleccion = elegir_base_datos()
    
    if seleccion == "MySQL":
        conn_str = (
            "DRIVER={MySQL ODBC 8.0 Driver};"
            "SERVER=localhost;"
            "DATABASE=nombre_bd;"
            "UID=usuario;"
            "PWD=contraseña;"
        )
    elif seleccion == "SQL Server":
        conn_str = (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=localhost,1433;"
            "DATABASE=Delicias_Caseras;"
            "UID=homeUser;"
            "PWD=Admin;"
            "TrustServerCertificate=yes;"
        )
    
    try:
        conn = pyodbc.connect(conn_str)
        return conn
    except pyodbc.Error as e:
        messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos:\n{e}")
        return None
