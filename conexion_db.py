import pyodbc
import tkinter as tk
from tkinter import messagebox
import os

def elegir_base_datos():
    """Muestra una ventana con opciones para elegir la base de datos."""
    seleccion = {"valor": None}

    def confirmar():
        seleccion["valor"] = opcion.get()
        ventana.destroy()

    ventana = tk.Tk()
    ventana.title("Seleccionar Base de Datos")
    ventana.geometry("300x200")
    ventana.resizable(False, False)

    tk.Label(ventana, text="Elige la base de datos:", font=("Arial", 12)).pack(pady=10)

    opcion = tk.StringVar(value="SQL Server")
    tk.Radiobutton(ventana, text="SQL Server", variable=opcion, value="SQL Server").pack(anchor="w", padx=20)
    tk.Radiobutton(ventana, text="Esta Compu", variable=opcion, value="Esta Compu").pack(anchor="w", padx=20)

    tk.Button(ventana, text="Confirmar", command=confirmar).pack(pady=20)
    ventana.mainloop()

    return seleccion["valor"] or "SQL Server"

def obtener_conexion_desde_interfaz():
    """Devuelve una conexión pyodbc según la base seleccionada."""
    seleccion = elegir_base_datos()

    if seleccion == "MySQL":
        conn_str = (
            "DRIVER={MySQL ODBC 8.0 Driver};"
            "SERVER=localhost;"
            "DATABASE=Delicias_Caseras;"
            "UID=homeUser;"
            "PWD=Admin;"
        )
    elif seleccion in ["SQL Server", "Esta Compu"]:
        conn_str = (
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=localhost,1433;"
            "DATABASE=Delicias_Caseras;"
            "UID=homeUser;"
            "PWD=Admin;"
            "TrustServerCertificate=yes;"
        )
    else:
        messagebox.showerror("Error", f"Base de datos no reconocida: {seleccion}")
        return None

    try:
        conn = pyodbc.connect(conn_str)
        return conn
    except pyodbc.Error as e:
        messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos:\n{e}")
        return None
