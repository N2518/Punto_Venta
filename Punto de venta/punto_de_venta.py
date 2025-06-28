import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from conexion_bd import obtener_sesion_desde_interfaz  
from modelo_bd import Venta, Pedido  

class PuntoDeVenta:
    """Interfaz de punto de venta con su diseño original, sin modificaciones recientes."""
    
    def __init__(self, root):
        """Inicializa la interfaz y establece conexión con la base de datos."""
        self.root = root
        self.root.title("Punto de Venta")
        self.root.geometry("800x600")  # Tamaño original restaurado

        # Conectar a la base de datos antes de cualquier consulta
        self.session = obtener_sesion_desde_interfaz()

        # Cargar el logo correctamente antes de asignarlo
        self.logo = self.cargar_logo()
        
        if self.logo:
            etiqueta_logo = tk.Label(root, image=self.logo)
            etiqueta_logo.image = self.logo  # Mantener referencia
            etiqueta_logo.pack(pady=10)

        tk.Label(root, text="📌 Punto de Venta", font=("Arial", 20, "bold")).pack(pady=10)

        # Sección de botones restaurada
        tk.Button(root, text="📋 Ver Pedidos", font=("Arial", 14), command=self.mostrar_pedidos).pack(pady=5)
        tk.Button(root, text="💰 Registrar Venta", font=("Arial", 14), command=self.registrar_venta).pack(pady=5)
        tk.Button(root, text="❌ Salir", font=("Arial", 14), command=root.quit).pack(pady=5)

    def cargar_logo(self):
        """Carga y ajusta la imagen del logo para la interfaz."""
        try:
            imagen = Image.open("logo_delicias.png")  
            imagen = imagen.resize((250, 120))  # Tamaño restaurado
            return ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            return None

    def mostrar_pedidos(self):
        """Consulta y muestra los pedidos desde la base de datos."""
        try:
            pedidos = self.session.query(Pedido).all()
            if pedidos:
                detalles = "\n".join([f"{p.id} - {p.nombre} - {p.producto} - {p.cantidad}" for p in pedidos])
                messagebox.showinfo("Pedidos Registrados", detalles)
            else:
                messagebox.showinfo("Pedidos", "No hay pedidos registrados.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al consultar pedidos: {e}")

    def registrar_venta(self):
        """Registra una nueva venta sin afectaciones recientes."""
        try:
            nueva_venta = Venta(producto="Ejemplo", cantidad=1, precio=10.0)
            self.session.add(nueva_venta)
            self.session.commit()
            messagebox.showinfo("Venta Registrada", "Venta registrada correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar la venta: {e}")

# Ejecutar la pantalla de punto de venta
if __name__ == "__main__":
    root = tk.Tk()
    app = PuntoDeVenta(root)
    root.mainloop()
