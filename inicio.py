import tkinter as tk
from tkinter import messagebox
import subprocess
from PIL import Image, ImageTk

class Inicio:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Punto de Venta")
        self.root.geometry("500x400")

        try:
            imagen = Image.open("logo_delicias.png")
            imagen = imagen.resize((300, 150))
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.logo = None

        frame_logo = tk.Frame(root)
        frame_logo.pack(side="top", fill="x", padx=10, pady=10)

        if self.logo:
            etiqueta_logo = tk.Label(frame_logo, image=self.logo)
            etiqueta_logo.image = self.logo
            etiqueta_logo.pack(anchor="center")

        tk.Label(root, text="Bienvenido al Sistema", font=("Arial", 16)).pack(pady=10)

        tk.Button(root, text="📦 Cargar Productos", font=("Arial", 12),
                  command=self.abrir_cargar_productos).pack(pady=10)
        tk.Button(root, text="📋 Iniciar Gestión de Pedidos", font=("Arial", 12),
                  command=self.abrir_gestion_pedidos).pack(pady=10)
        tk.Button(root, text="🛒 Iniciar Punto de Venta", font=("Arial", 12),
                  command=self.abrir_punto_de_venta).pack(pady=10)
        tk.Button(root, text="❌ Salir", font=("Arial", 12), command=root.quit).pack(pady=10)

    def abrir_cargar_productos(self):
        subprocess.Popen(["python", "cargar_productos.py"])
        self.root.quit()

    def abrir_gestion_pedidos(self):
        subprocess.Popen(["python", "gestionar_pedidos.py"])
        self.root.quit()

    def abrir_punto_de_venta(self):
        subprocess.Popen(["python", "punto_de_venta_1.py"])
        self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    app = Inicio(root)
    root.mainloop()
