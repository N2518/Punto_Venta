import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime
from conexion_db import obtener_conexion_desde_interfaz
from PIL import Image, ImageTk
import subprocess

# Obtener conexión con la BD seleccionada
conn = obtener_conexion_desde_interfaz()

class GestionarPedidos:
    def __init__(self, root, conn):
        """Inicializa la interfaz de gestión de pedidos y presupuestos."""
        self.root = root
        self.conn = conn
        self.catalogo = {}

        self.root.title("Gestión de Pedidos")
        self.root.geometry("600x500")

        # Cargar logo
        try:
            imagen = Image.open("logo_delicias.png")
            imagen = imagen.resize((150, 150))
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.logo = None

        # Mostrar logo
        frame_logo = tk.Frame(root)
        frame_logo.pack(side="top", fill="x", padx=10, pady=10)
        if self.logo:
            etiqueta_logo = tk.Label(frame_logo, image=self.logo)
            etiqueta_logo.pack(anchor="center")

        # Campos de entrada
        tk.Label(root, text="Escanea el código de barra o ingresa manualmente:", font=("Arial", 12)).pack(pady=5)
        self.entry_codigo = tk.Entry(root)
        self.entry_codigo.pack()
        self.entry_codigo.bind("<Return>", self.procesar_codigo)

        self.lista_pedidos = tk.Listbox(root, width=50, height=10)
        self.lista_pedidos.pack(pady=10)

        # Botones de acciones
        tk.Button(root, text="Actualizar Catálogo", command=self.cargar_catalogo).pack(pady=5)
        tk.Button(root, text="Eliminar Producto Seleccionado", command=self.eliminar_producto).pack(pady=5)
        tk.Button(root, text="Confirmar Presupuesto", command=self.confirmar_presupuesto).pack(pady=5)
        tk.Button(root, text="Cobrar", command=self.abrir_punto_de_venta).pack(pady=5)

        # Cargar catálogo de productos
        self.cargar_catalogo()

    def cargar_catalogo(self):
        """Carga el catálogo de productos desde la base de datos usando pyodbc."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT codigo, nombre, precio FROM productos")
            productos = cursor.fetchall()
            self.catalogo = {row.codigo: (row.nombre, row.precio) for row in productos}
            messagebox.showinfo("Catálogo Actualizado", "Productos cargados correctamente.")
        except Exception as e:
            messagebox.showerror("Error de BD", f"No se pudo cargar el catálogo:\n{e}")

    def procesar_codigo(self, event):
        """Agrega productos al pedido desde el escáner o manualmente."""
        codigo = self.entry_codigo.get().strip()
        if codigo in self.catalogo:
            nombre, precio = self.catalogo[codigo]
            self.lista_pedidos.insert(tk.END, f"{nombre}: ${precio}")
        else:
            messagebox.showerror("Error", "Código no encontrado.")
        self.entry_codigo.delete(0, tk.END)

    def eliminar_producto(self):
        """Elimina un producto de la lista de pedidos."""
        seleccion = self.lista_pedidos.curselection()
        if seleccion:
            self.lista_pedidos.delete(seleccion[0])
        else:
            messagebox.showerror("Error", "Selecciona un producto para eliminar.")

    def confirmar_presupuesto(self):
        """Registra el presupuesto como pedido confirmado en la base de datos."""
        nombre_cliente = simpledialog.askstring("Confirmar Presupuesto", "Ingrese el nombre del cliente:")
        telefono_cliente = simpledialog.askstring("Confirmar Presupuesto", "Ingrese el teléfono:")
        requisitos = simpledialog.askstring("Confirmar Presupuesto", "Ingrese requisitos especiales (opcional):")

        if not nombre_cliente or not telefono_cliente.isdigit() or len(telefono_cliente) < 8 or len(telefono_cliente) > 15:
            messagebox.showerror("Error", "Datos inválidos. Verifique nombre y teléfono.")
            return

        productos_pedido = [self.lista_pedidos.get(i) for i in range(self.lista_pedidos.size())]
        if not productos_pedido:
            messagebox.showerror("Error", "Debe agregar al menos un producto.")
            return

        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        producto_texto = ", ".join(productos_pedido)
        cantidad = len(productos_pedido)

        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "INSERT INTO pedidos (nombre_cliente, telefono_cliente, requisitos, producto, cantidad, confirmado, fecha) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (nombre_cliente, telefono_cliente, requisitos, producto_texto, cantidad, 1, fecha)
            )
            self.conn.commit()
            messagebox.showinfo("Pedido Confirmado", "El presupuesto ha sido registrado como pedido.")
            self.lista_pedidos.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error al guardar", f"No se pudo registrar el pedido:\n{e}")

    def abrir_punto_de_venta(self):
        """Abre la interfaz de punto de venta."""
        try:
            subprocess.Popen(["python", "punto_de_venta_1.py"])
            self.root.quit()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el punto de venta:\n{e}")

# Ejecutar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = GestionarPedidos(root, conn)
    root.mainloop()
