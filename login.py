import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
import pyodbc

# 🔌 Conexión a la base de datos
def obtener_conexion_desde_interfaz():
    try:
        conn = pyodbc.connect(
            "DRIVER={ODBC Driver 17 for SQL Server};"
            "SERVER=localhost;"
            "DATABASE=Delicias_Caseras;"
            "Trusted_Connection=yes;"
        )
        return conn
    except Exception as e:
        print("❌ Error de conexión:", e)
        messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos:\n{e}")
        return None

# 🔐 Validar credenciales
def validar_credenciales(conn, usuario, contraseña):
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) 
            FROM usuarios 
            WHERE usuario = ? AND contraseña = ? AND activo = 1
        """, (usuario, contraseña))
        resultado = cursor.fetchone()[0]
        cursor.close()
        return resultado == 1
    except Exception as e:
        print("❌ Error al validar credenciales:", e)
        messagebox.showerror("Error", f"No se pudo verificar el usuario:\n{e}")
        return False

# 🧾 Mostrar login como ventana principal
def mostrar_login():
    login_exitoso = False
    conn = obtener_conexion_desde_interfaz()
    if not conn:
        return False

    def intentar_login():
        nonlocal login_exitoso
        usuario = entry_user.get()
        contraseña = entry_pass.get()
        print(f"🔐 Intentando login con usuario: {usuario}")
        if validar_credenciales(conn, usuario, contraseña):
            login_exitoso = True
            root.destroy()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    root = tk.Tk()
    root.title("Login - Delicias Caseras")
    root.geometry("400x300")

    # 🖼️ Logo
    ruta_logo = os.path.join(os.path.dirname(__file__), "logo_delicias.png")
    try:
        imagen = Image.open(ruta_logo)
        imagen = imagen.resize((250, 120))
        logo = ImageTk.PhotoImage(imagen)
        etiqueta_logo = tk.Label(root, image=logo)
        etiqueta_logo.image = logo
        etiqueta_logo.pack(pady=10)
    except Exception as e:
        print("⚠️ Error al cargar imagen:", e)

    # 📋 Formulario
    frame = tk.Frame(root)
    frame.pack(pady=10)

    tk.Label(frame, text="Usuario:").pack(pady=5)
    entry_user = tk.Entry(frame, width=30)
    entry_user.pack()

    tk.Label(frame, text="Contraseña:").pack(pady=5)
    entry_pass = tk.Entry(frame, show="*", width=30)
    entry_pass.pack()

    tk.Button(frame, text="Iniciar sesión", command=intentar_login).pack(pady=15)

    root.mainloop()
    return login_exitoso
