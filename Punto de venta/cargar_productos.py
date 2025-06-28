import tkinter as tk
from tkinter import messagebox  # Importar correctamente messagebox
from conexion_bd import obtener_sesion_desde_interfaz
from modelo_bd import Producto  # Importar la clase Producto desde modelo_bd.py
from PIL import Image, ImageTk  # Importar para manejar imágenes

# Obtener sesión con la BD seleccionada
session = obtener_sesion_desde_interfaz()

class CargarProductos:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Productos")
        self.root.geometry("800x600")  # Ajusta el tamaño de la ventana

        # Cargar imagen del logo con tamaño reducido
        try:
            imagen = Image.open("logo_delicias.png")  # Se cambió el nombre a "logo_delicias"
            imagen = imagen.resize((150, 150))  # Ajusta el tamaño para que no ocupe todo el espacio
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            tk.messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.logo = None

        # Crear un marco para colocar la imagen sin afectar otros elementos
        frame_logo = tk.Frame(root)
        frame_logo.pack(side="top", fill="x", padx=10, pady=10)

        if self.logo:
            etiqueta_logo = tk.Label(frame_logo, image=self.logo)
            etiqueta_logo.pack(anchor="center")

        tk.Label(root, text="Registro de Productos", font=("Arial", 14)).pack(pady=10)

        tk.Label(root, text="Código de Barras:", font=("Arial", 12)).pack()
        self.entry_codigo = tk.Entry(root)
        self.entry_codigo.pack()

        tk.Label(root, text="Nombre del Producto:", font=("Arial", 12)).pack()
        self.entry_nombre = tk.Entry(root)
        self.entry_nombre.pack()

        tk.Label(root, text="Precio:", font=("Arial", 12)).pack()
        self.entry_precio = tk.Entry(root)
        self.entry_precio.pack()

        tk.Button(root, text="Agregar Producto", command=self.agregar_producto).pack(pady=10)
        tk.Button(root, text="Actualizar Catálogo", command=self.actualizar_catalogo).pack(pady=10)
        tk.Button(root, text="Eliminar Producto Seleccionado", command=self.eliminar_producto).pack(pady=10)

        # Lista para mostrar los productos cargados
        self.lista_productos = tk.Listbox(root, width=50, height=10)
        self.lista_productos.pack(pady=10)

        self.cargar_catalogo()  # Mostrar los productos al iniciar

    def agregar_producto(self):
        """Guarda un nuevo producto en la BD."""
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        precio = self.entry_precio.get().strip()

        if codigo and nombre and precio:
            nuevo_producto = Producto(codigo=codigo, nombre=nombre, precio=float(precio))
            session.add(nuevo_producto)
            session.commit()

            messagebox.showinfo("Éxito", f"Producto '{nombre}' agregado.")
            self.entry_codigo.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_precio.delete(0, tk.END)

            self.cargar_catalogo()  # Actualizar la lista de productos
        else:
            messagebox.showerror("Error", "Todos los campos deben estar completos.")

    def cargar_catalogo(self):
        """Carga los productos existentes en la lista."""
        self.lista_productos.delete(0, tk.END)  # Limpiar la lista antes de actualizar
        productos = session.query(Producto).all()
        if productos:
            for producto in productos:
                self.lista_productos.insert(tk.END, f"{producto.codigo} - {producto.nombre} (${producto.precio})")

    def eliminar_producto(self):
        """Elimina el producto seleccionado de la BD."""
        seleccion = self.lista_productos.curselection()
        if not seleccion:
            messagebox.showerror("Error", "Selecciona un producto para eliminar.")
            return

        producto_seleccionado = self.lista_productos.get(seleccion[0])
        codigo_producto = producto_seleccionado.split(" - ")[0]  # Extraer el código

        # Buscar el producto en la BD
        producto = session.query(Producto).filter_by(codigo=codigo_producto).first()
        if producto:
            session.delete(producto)
            session.commit()
            messagebox.showinfo("Eliminado", f"Producto '{producto.nombre}' eliminado.")
            self.cargar_catalogo()  # Actualizar lista
        else:
            messagebox.showerror("Error", "No se encontró el producto en la base de datos.")

    def actualizar_catalogo(self):
        """Recarga la lista de productos desde la base de datos sin reiniciar la app."""
        self.cargar_catalogo()
        messagebox.showinfo("Actualización", "Catálogo actualizado con éxito.")

# Ejecutar la ventana de carga de productos
if __name__ == "__main__":
    root = tk.Tk()
    app = CargarProductos(root)
    root.mainloop()
