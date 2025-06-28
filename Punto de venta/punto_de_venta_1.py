import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel
from datetime import datetime
from conexion_bd import obtener_sesion_desde_interfaz
from modelo_bd import Producto, Venta, Pedido
from PIL import Image, ImageTk
from sqlalchemy.orm import sessionmaker

# Obtener sesión con la BD seleccionada
session = obtener_sesion_desde_interfaz()

class PuntoDeVenta:
    def __init__(self, root, session):
        self.root = root
        self.session = session
        self.catalogo = {}

        self.root.title("Delicias Caseras - Punto de Venta")
        self.root.geometry("800x600")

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

    def cargar_catalogo(self):
        productos = session.query(Producto).all()
        self.catalogo = {prod.codigo: (prod.nombre, prod.precio) for prod in productos}
        messagebox.showinfo("Catálogo Actualizado", "Productos cargados correctamente.")

    def ver_pedidos(self):
        pedidos = session.query(Pedido).all()
        if pedidos:
            pedidos_str = "\n".join([f"{p.producto} x{p.cantidad} - {p.nombre_cliente} ({p.telefono_cliente}) Requisitos: {p.requisitos}" for p in pedidos])
            messagebox.showinfo("Pedidos Registrados", pedidos_str)
        else:
            messagebox.showinfo("Pedidos Vacíos", "No hay pedidos registrados.")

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
       pedido = session.query(Pedido).filter_by(nombre_cliente=nombre_cliente).first()

       if pedido:
          pedido.producto = simpledialog.askstring("Editar Pedido", f"Producto actual: {pedido.producto}. Ingrese el nuevo producto:", initialvalue=pedido.producto)
          pedido.cantidad = simpledialog.askinteger("Editar Pedido", f"Cantidad actual: {pedido.cantidad}. Ingrese la nueva cantidad:", initialvalue=pedido.cantidad)
          pedido.requisitos = simpledialog.askstring("Editar Pedido", f"Requisitos actuales: {pedido.requisitos}. Ingrese nuevos requisitos:", initialvalue=pedido.requisitos)

          session.commit()
          messagebox.showinfo("Edición Exitosa", "El pedido ha sido actualizado.")
       else:
         messagebox.showerror("Error", "Pedido no encontrado.")

    def eliminar_pedido(self):
        nombre_cliente = simpledialog.askstring("Eliminar Pedido", "Ingrese el nombre del cliente:")
        pedido = session.query(Pedido).filter_by(nombre_cliente=nombre_cliente).first()

    if pedido:
        session.delete(pedido)
        session.commit()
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
        """Muestra una ventana emergente para ingresar nombre, teléfono y método de pago."""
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

        nueva_venta = Venta(fecha_hora=datetime.now(), productos=", ".join(productos_vendidos), precio_sin_interes=precio_sin_interes, precio_con_interes=precio_con_interes, metodo_pago=metodo_pago, nombre_cliente=nombre_cliente)
        session.add(nueva_venta)
        session.commit()

        messagebox.showinfo("Venta Guardada", "La venta ha sido registrada.")
        self.lista_productos.delete(0, tk.END)

# Ejecutar la aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = PuntoDeVenta(root, session)
    root.mainloop()
