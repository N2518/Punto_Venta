import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime
from conexion_bd import obtener_sesion_desde_interfaz
from modelo_bd import Pedido, Producto
from PIL import Image, ImageTk
from sqlalchemy.orm import sessionmaker
import subprocess
# Obtener sesión con la BD seleccionada
session = obtener_sesion_desde_interfaz()

class GestionarPedidos:
    def __init__(self, root, session):
        """Inicializa la interfaz de gestión de pedidos y presupuestos."""
        self.root = root
        self.session = session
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
        """Carga el catálogo de productos desde la base de datos."""
        productos = session.query(Producto).all()
        self.catalogo = {prod.codigo: (prod.nombre, prod.precio) for prod in productos}
        messagebox.showinfo("Catálogo Actualizado", "Productos cargados correctamente.")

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

        nuevo_pedido = Pedido(nombre_cliente=nombre_cliente, telefono_cliente=telefono_cliente, requisitos=requisitos, producto=", ".join(productos_pedido), cantidad=len(productos_pedido), confirmado=True)
        session.add(nuevo_pedido)
        session.commit()

        messagebox.showinfo("Pedido Confirmado", "El presupuesto ha sido registrado como pedido.")
        self.lista_pedidos.delete(0, tk.END)

    def abrir_punto_de_venta(self):
        """Abre la interfaz de punto de venta."""
        subprocess.Popen(["python", "punto_de_venta.py"])
        self.root.quit()  # Cierra la ventana de inicio

# Ejecutar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = GestionarPedidos(root, session)
    root.mainloop()
