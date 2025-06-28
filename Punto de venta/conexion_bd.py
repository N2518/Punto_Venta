from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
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

def obtener_sesion_desde_interfaz():
    """Configura la conexión según la base de datos seleccionada por el usuario."""
    seleccion = elegir_base_datos()
    
    if seleccion == "MySQL":
        engine = create_engine("mysql+mysqlconnector://usuario:contraseña@localhost/nombre_bd")
    elif seleccion == "SQL Server":
        engine = create_engine("mssql+pyodbc://usuario:contraseña@servidor/nombre_bd?driver=SQL+Server")

    Session = sessionmaker(bind=engine)
    return Session()
