import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from conexion_db import obtener_conexion_desde_interfaz

class PuntoDeVenta:
    """Interfaz de punto de venta con diseño original, usando pyodbc."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Punto de Venta")
        self.root.geometry("800x600")

        # Conexión a la base de datos
        self.conn = obtener_conexion_desde_interfaz()

        # Cargar logo
        self.logo = self.cargar_logo()
        if self.logo:
            etiqueta_logo = tk.Label(root, image=self.logo)
            etiqueta_logo.image = self.logo
            etiqueta_logo.pack(pady=10)

        tk.Label(root, text="📌 Punto de Venta", font=("Arial", 20, "bold")).pack(pady=10)

        tk.Button(root, text="📋 Ver Pedidos", font=("Arial", 14), command=self.mostrar_pedidos).pack(pady=5)
        tk.Button(root, text="💰 Registrar Venta", font=("Arial", 14), command=self.registrar_venta).pack(pady=5)
        tk.Button(root, text="❌ Salir", font=("Arial", 14), command=root.quit).pack(pady=5)

    def cargar_logo(self):
        try:
            imagen = Image.open("logo_delicias.png")
            imagen = imagen.resize((250, 120))
            return ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            return None

    def mostrar_pedidos(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, nombre_cliente, producto, cantidad FROM pedidos")
            pedidos = cursor.fetchall()
            if pedidos:
                detalles = "\n".join([
                    f"{p.id} - {p.nombre_cliente} - {p.producto} - {p.cantidad}"
                    for p in pedidos
                ])
                messagebox.showinfo("Pedidos Registrados", detalles)
            else:
                messagebox.showinfo("Pedidos", "No hay pedidos registrados.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al consultar pedidos: {e}")

    def registrar_venta(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO ventas (fecha_hora, productos, precio_sin_interes, precio_con_interes, metodo_pago, nombre_cliente)
                VALUES (GETDATE(), ?, ?, ?, ?, ?)
            """, (
                "Ejemplo",
                10.0,
                10.0,
                "E",
                "Cliente Genérico"
            ))
            self.conn.commit()
            messagebox.showinfo("Venta Registrada", "Venta registrada correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar la venta: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    conn = obtener_conexion_desde_interfaz()
    if conn:
        app = PuntoDeVenta(root, conn)
        root.mainloop()
    else:
        messagebox.showerror("Error", "No se pudo establecer conexión con la base de datos.")
