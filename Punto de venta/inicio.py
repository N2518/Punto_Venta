import tkinter as tk 
import subprocess
from PIL import Image, ImageTk  
from conexion_bd import obtener_sesion_desde_interfaz 
import os
import sys

class Inicio:
    def __init__(self, root):
        """Inicializa la pantalla de inicio sin establecer la conexión de inmediato."""
        self.root = root
        self.root.title("Sistema de Punto de Venta")
        self.root.geometry("800x600")  

        ruta_logo = os.path.join(os.path.dirname(__file__), "logo_delicias.png")
        # Cargar imagen con tamaño ajustado antes de cualquier otra acción
        try:
            imagen = Image.open(ruta_logo)  
            imagen = imagen.resize((300, 150))  
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            tk.messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.logo = None

        # Crear un marco para colocar la imagen sin afectar otros elementos
        frame_logo = tk.Frame(root)
        frame_logo.pack(side="top", fill="x", padx=10, pady=10)

        if self.logo:
            etiqueta_logo = tk.Label(frame_logo, image=self.logo)
            etiqueta_logo.image = self.logo  # Mantener referencia
            etiqueta_logo.pack(anchor="center")

        tk.Label(root, text="Bienvenido al Sistema", font=("Arial", 16)).pack(pady=10)

        tk.Button(root, text="📦 Cargar Productos", font=("Arial", 12),
                  command=self.abrir_cargar_productos).pack(pady=10)
     
        tk.Button(root, text="📋 Iniciar Gestión de Pedidos", font=("Arial", 12),
                  command=self.abrir_gestion_pedidos).pack(pady=10)

        tk.Button(root, text="🛒 Iniciar Punto de Venta", font=("Arial", 12),
                  command=self.abrir_punto_de_venta).pack(pady=10)
        
        tk.Button(root, text="🔐 Iniciar Login", font=("Arial", 12),
                  command=self.abrir_login).pack(pady=10)
    
        tk.Button(root, text="❌ Salir", font=("Arial", 12), command=root.quit).pack(pady=10)

    def abrir_cargar_productos(self):
        """Establece conexión y abre la interfaz de carga de productos."""
        session = obtener_sesion_desde_interfaz()
        subprocess.Popen([sys.executable, "cargar_productos.py"])
        self.root.quit()

    def abrir_gestion_pedidos(self):
        """Establece conexión y abre la interfaz de gestión de pedidos."""
        session = obtener_sesion_desde_interfaz()
        subprocess.Popen([sys.executable, "gestionar_pedidos.py"])
        self.root.quit()

    def abrir_punto_de_venta(self):
        """Establece conexión y abre la interfaz de punto de venta."""
        session = obtener_sesion_desde_interfaz()
        subprocess.Popen([sys.executable, "punto_de_venta.py"])
        self.root.quit()
    
    def abrir_login(self):
        ruta_login = os.path.join(os.path.dirname(__file__), "login.py")
        print("Ruta al login:", ruta_login)
    
        if os.path.exists(ruta_login):
            subprocess.Popen([sys.executable, ruta_login])
            self.root.quit()
        else:
            tk.messagebox.showerror("Archivo no encontrado", "⚠️ El archivo login.py no se encontró en la ruta especificada.")

# Ejecutar la pantalla de inicio
if __name__ == "__main__":
    root = tk.Tk()
    app = Inicio(root)
    root.mainloop()