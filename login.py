import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os
from punto_de_venta import PuntoDeVenta
from conexion_bd import obtener_conexion_desde_interfaz

# Conexión global
conn = obtener_conexion_desde_interfaz()

# Crear ventana
root = tk.Tk()
root.title("Login - Delicias Caseras")
root.geometry("800x600")

# Cargar logo
ruta_logo = os.path.join(os.path.dirname(__file__), "logo_delicias.png")
try:
    image = Image.open(ruta_logo)
    image = image.resize((200, 200))
    photo = ImageTk.PhotoImage(image)
    img_label = tk.Label(root, image=photo)
    img_label.image = photo
    img_label.pack(pady=20)
except Exception as e:
    messagebox.showerror("Error al cargar imagen", f"No se pudo cargar la imagen:\n{e}")

# Frame centrado
frame = tk.Frame(root)
frame.place(relx=0.5, rely=0.5, anchor="center")

# Widgets
tk.Label(frame, text="Usuario:").pack(pady=5)
entry_user = tk.Entry(frame, width=30)
entry_user.pack()

tk.Label(frame, text="Contraseña:").pack(pady=5)
entry_pass = tk.Entry(frame, show="*", width=30)
entry_pass.pack()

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
        messagebox.showerror("Error de conexión", f"No se pudo verificar el usuario:\n{e}")
        return False

def lanzar_punto_de_venta():
    nueva_ventana = tk.Tk()
    nueva_conexion = obtener_conexion_desde_interfaz()
    if nueva_conexion:
        app = PuntoDeVenta(nueva_ventana, nueva_conexion)
        nueva_ventana.mainloop()
    else:
        messagebox.showerror("Error", "No se pudo conectar a la base de datos.")

def login():
    usuario = entry_user.get()
    contraseña = entry_pass.get()

    if validar_credenciales(conn, usuario, contraseña):
        messagebox.showinfo("Login exitoso", f"¡Bienvenido, {usuario}!")
        root.destroy()
        lanzar_punto_de_venta()
    else:
        messagebox.showerror("Error", "Usuario o contraseña incorrectos")

tk.Button(frame, text="Iniciar sesión", command=login).pack(pady=15)

root.mainloop()
