import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel
from datetime import datetime
from conexion_db import obtener_conexion_desde_interfaz
from PIL import Image, ImageTk

conn = obtener_conexion_desde_interfaz()

class PuntoDeVenta:
    print("Conexión:", conn)

    def __init__(self, root, conn):
        print("Constructor ejecutado")
        self.root = root
        self.conn = conn
        self.catalogo = {}

        self.root.title("Delicias Caseras - Punto de Venta")
        self.root.geometry("800x600")

        try:
            imagen = Image.open("logo_delicias.png")
            imagen = imagen.resize((150, 150))
            self.logo = ImageTk.PhotoImage(imagen)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            messagebox.showerror("Error crítico", f"No se pudo iniciar la interfaz:\n{e}")
            self.logo = None

        frame_logo = tk.Frame(root)
        frame_logo.pack(side="top", fill="x", padx=10, pady=10)

        if self.logo:
            etiqueta_logo = tk.Label(frame_logo, image=self.logo)
            etiqueta_logo.pack(anchor="center")

        tk.Label(root, text="Escanea el código de barra:", font=("Arial", 12)).pack(pady=5)
        self.entry_codigo = tk.Entry(root)
        self.entry_codigo.pack()
        self.entry_codigo.bind("<Return>", self.procesar_codigo)

        self.lista_productos = tk.Listbox(root, width=50, height=10)
        self.lista_productos.pack(pady=10)

        tk.Button(root, text="Actualizar Catálogo", command=self.cargar_catalogo).pack(pady=5)
        tk.Button(root, text="Eliminar Producto Seleccionado", command=self.eliminar_producto).pack(pady=5)
        tk.Button(root, text="Registrar Venta", command=self.solicitar_datos_cliente).pack(pady=5)
        tk.Button(root, text="Ver Pedidos", command=self.ver_pedidos).pack(pady=5)
        tk.Button(root, text="Editar Pedido", command=self.editar_pedido).pack(pady=5)
        tk.Button(root, text="Eliminar Pedido", command=self.eliminar_pedido).pack(pady=5)

        self.cargar_catalogo()
        print("Interfaz cargada")

        
    def cargar_catalogo(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT codigo, nombre, precio FROM productos")
            productos = cursor.fetchall()
            self.catalogo = {row.codigo: (row.nombre, row.precio) for row in productos}
            messagebox.showinfo("Catálogo Actualizado", "Productos cargados correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el catálogo:\n{e}")

    def ver_pedidos(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT producto, cantidad, nombre_cliente, telefono_cliente, requisitos FROM pedidos")
            pedidos = cursor.fetchall()
            if pedidos:
                pedidos_str = "\n".join([
                    f"{p.producto} x{p.cantidad} - {p.nombre_cliente} ({p.telefono_cliente}) Requisitos: {p.requisitos}"
                    for p in pedidos
                ])
                messagebox.showinfo("Pedidos Registrados", pedidos_str)
            else:
                messagebox.showinfo("Pedidos Vacíos", "No hay pedidos registrados.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo obtener los pedidos:\n{e}")

    def procesar_codigo(self, event):
        codigo = self.entry_codigo.get().strip()
        if codigo in self.catalogo:
            nombre, precio = self.catalogo[codigo]
            self.lista_productos.insert(tk.END, f"{nombre}: ${precio}")
        else:
            messagebox.showerror("Error", "Código no encontrado.")
        self.entry_codigo.delete(0, tk.END)

    def editar_pedido(self):
        nombre_cliente = simpledialog.askstring("Filtrar Pedido", "Ingrese el nombre del cliente:")
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, producto, cantidad, requisitos FROM pedidos WHERE nombre_cliente = ?", (nombre_cliente,))
        pedido = cursor.fetchone()

        if pedido:
            nuevo_producto = simpledialog.askstring("Editar Pedido", f"Producto actual: {pedido.producto}", initialvalue=pedido.producto)
            nueva_cantidad = simpledialog.askinteger("Editar Pedido", f"Cantidad actual: {pedido.cantidad}", initialvalue=pedido.cantidad)
            nuevos_requisitos = simpledialog.askstring("Editar Pedido", f"Requisitos actuales: {pedido.requisitos}", initialvalue=pedido.requisitos)

            cursor.execute("""
                UPDATE pedidos 
                SET producto = ?, cantidad = ?, requisitos = ? 
                WHERE id = ?
            """, (nuevo_producto, nueva_cantidad, nuevos_requisitos, pedido.id))
            self.conn.commit()
            messagebox.showinfo("Edición Exitosa", "El pedido ha sido actualizado.")
        else:
            messagebox.showerror("Error", "Pedido no encontrado.")

    def eliminar_pedido(self):
        nombre_cliente = simpledialog.askstring("Eliminar Pedido", "Ingrese el nombre del cliente:")
        cursor = self.conn.cursor()
        cursor.execute("SELECT id FROM pedidos WHERE nombre_cliente = ?", (nombre_cliente,))
        pedido = cursor.fetchone()

        if pedido:
            cursor.execute("DELETE FROM pedidos WHERE id = ?", (pedido.id,))
            self.conn.commit()
            messagebox.showinfo("Eliminación Exitosa", "El pedido ha sido eliminado.")
        else:
            messagebox.showerror("Error", "Pedido no encontrado.")

    def eliminar_producto(self):
        seleccion = self.lista_productos.curselection()
        if seleccion:
            self.lista_productos.delete(seleccion[0])
        else:
            messagebox.showerror("Error", "Selecciona un producto para eliminar.")

    def solicitar_datos_cliente(self):
        ventana = Toplevel(self.root)
        ventana.title("Datos del Cliente")
        ventana.geometry("300x200")

        tk.Label(ventana, text="Nombre del Cliente").pack()
        entry_nombre = tk.Entry(ventana)
        entry_nombre.pack()

        tk.Label(ventana, text="Teléfono").pack()
        entry_telefono = tk.Entry(ventana)
        entry_telefono.pack()

        tk.Label(ventana, text="Método de Pago (E, T, CC, DC)").pack()
        entry_pago = tk.Entry(ventana)
        entry_pago.pack()

        def confirmar_datos():
            nombre_cliente = entry_nombre.get().strip()
            telefono_cliente = entry_telefono.get().strip()
            metodo_pago = entry_pago.get().strip()

            if not nombre_cliente or not telefono_cliente.isdigit() or len(telefono_cliente) < 8 or len(telefono_cliente) > 15 or metodo_pago not in ["E", "T", "CC", "DC"]:
                messagebox.showerror("Error", "Datos inválidos. Verifica nombre, teléfono y método de pago.")
                return

            self.generar_recibo(nombre_cliente, telefono_cliente, metodo_pago)
            ventana.destroy()

        tk.Button(ventana, text="Confirmar", command=confirmar_datos).pack(pady=10)

    def generar_recibo(self, nombre_cliente, telefono_cliente, metodo_pago):
        productos_vendidos = [self.lista_productos.get(i) for i in range(self.lista_productos.size())]
        precio_sin_interes = sum(float(p.split("$")[-1]) for p in productos_vendidos)

        intereses = {"CC": 1.35, "DC": 1.25, "E": 1.0, "T": 1.0}
        precio_con_interes = precio_sin_interes * intereses[metodo_pago]

        recibo = f"Recibo - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        recibo += "----------------------\n" + "\n".join(productos_vendidos)
        recibo += f"\n----------------------\nTotal sin interés: ${precio_sin_interes:.2f}\n"
        recibo += f"Total con interés ({metodo_pago}): ${precio_con_interes:.2f}\n"
        recibo += f"Cliente: {nombre_cliente} - Teléfono: {telefono_cliente}"

        messagebox.showinfo("Recibo", recibo)

        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO ventas (fecha_hora, productos, precio_sin_interes, precio_con_interes, metodo_pago, nombre_cliente)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                ", ".join(productos_vendidos),
                precio_sin_interes,
                precio_con_interes,
                metodo_pago,
                nombre_cliente
            ))
            self.conn.commit()
            messagebox.showinfo("Venta Guardada", "La venta ha sido registrada.")
            self.lista_productos.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar la venta:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    if conn:
        app = PuntoDeVenta(root, conn)
        root.mainloop()
    else:
        messagebox.showerror("Error", "No se pudo establecer conexión con la base de datos.")
