import tkinter as tk
from tkinter import messagebox
from conexion_db import obtener_conexion_desde_interfaz
from PIL import Image, ImageTk

conn = obtener_conexion_desde_interfaz()

class CargarProductos:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Productos")
        self.root.geometry("800x650")

        try:
            imagen = Image.open("logo_delicias.png")
            imagen = imagen.resize((150, 150))
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.logo = None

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

        tk.Button(root, text="Agregar / Editar Producto", command=self.agregar_o_editar_producto).pack(pady=10)
        tk.Button(root, text="Eliminar Producto Seleccionado", command=self.eliminar_producto).pack(pady=10)

        # 🔍 Campo de búsqueda
        tk.Label(root, text="Buscar por nombre o código:", font=("Arial", 12)).pack(pady=5)
        self.entry_busqueda = tk.Entry(root)
        self.entry_busqueda.pack()
        self.entry_busqueda.bind("<KeyRelease>", self.buscar_producto)

        self.lista_productos = tk.Listbox(root, width=50, height=10)
        self.lista_productos.pack(pady=10)

        tk.Button(root, text="Actualizar Catálogo", command=self.actualizar_catalogo).pack(pady=10)

        self.productos_cache = []
        self.cargar_catalogo()

    def agregar_o_editar_producto(self):
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        precio = self.entry_precio.get().strip()

        if not (codigo and nombre and precio):
            messagebox.showerror("Error", "Todos los campos deben estar completos.")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM productos WHERE codigo = ?", (codigo,))
            existente = cursor.fetchone()

            if existente:
                cursor.execute("UPDATE productos SET nombre = ?, precio = ? WHERE codigo = ?", (nombre, float(precio), codigo))
                messagebox.showinfo("Actualizado", f"Producto '{nombre}' actualizado.")
            else:
                cursor.execute("INSERT INTO productos (codigo, nombre, precio) VALUES (?, ?, ?)", (codigo, nombre, float(precio)))
                messagebox.showinfo("Agregado", f"Producto '{nombre}' agregado.")

            conn.commit()
            self.entry_codigo.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_precio.delete(0, tk.END)
            self.cargar_catalogo()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el producto:\n{e}")

    def cargar_catalogo(self):
        self.lista_productos.delete(0, tk.END)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT codigo, nombre, precio FROM productos")
            self.productos_cache = cursor.fetchall()
            for p in self.productos_cache:
                self.lista_productos.insert(tk.END, f"{p.codigo} - {p.nombre} (${p.precio})")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el catálogo:\n{e}")

    def buscar_producto(self, event):
        filtro = self.entry_busqueda.get().strip().lower()
        self.lista_productos.delete(0, tk.END)
        for p in self.productos_cache:
            texto = f"{p.codigo} - {p.nombre} (${p.precio})"
            if filtro in p.codigo.lower() or filtro in p.nombre.lower():
                self.lista_productos.insert(tk.END, texto)

    def eliminar_producto(self):
        seleccion = self.lista_productos.curselection()
        if not seleccion:
            messagebox.showerror("Error", "Selecciona un producto para eliminar.")
            return

        producto_seleccionado = self.lista_productos.get(seleccion[0])
        codigo_producto = producto_seleccionado.split(" - ")[0]

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM productos WHERE codigo = ?", (codigo_producto,))
            conn.commit()
            messagebox.showinfo("Eliminado", f"Producto con código '{codigo_producto}' eliminado.")
            self.cargar_catalogo()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar el producto:\n{e}")

    def actualizar_catalogo(self):
        self.cargar_catalogo()
        messagebox.showinfo("Actualización", "Catálogo actualizado con éxito.")

if __name__ == "__main__":
    root = tk.Tk()
    app = CargarProductos(root)
    root.mainloop()
