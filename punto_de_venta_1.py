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
          cursor.execute("""
              SELECT p.id, p.nombre_cliente, p.telefono_cliente, p.requisitos, dp.nombre_producto, dp.cantidad, dp.precio_unitario
              FROM pedidos p
              JOIN detalle_pedido dp ON p.id = dp.pedido_id
              WHERE p.estado = 'confirmado'
              ORDER BY p.fecha DESC
          """)
          pedidos = cursor.fetchall()
          if pedidos:
              pedidos_str = ""
              actual_id = None
              for p in pedidos:
                  if p.id != actual_id:
                      pedidos_str += f"\nPedido #{p.id} - {p.nombre_cliente or 'Sin nombre'} ({p.telefono_cliente or 'Sin teléfono'})\nRequisitos: {p.requisitos or 'Ninguno'}\n"
                      actual_id = p.id
                  pedidos_str += f"  - {p.nombre_producto} x{p.cantidad} @ ${p.precio_unitario:.2f}\n"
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
        pedido_id = simpledialog.askinteger("Eliminar Pedido", "Ingrese el ID del pedido:")
        if not pedido_id:
            return
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM detalle_pedido WHERE pedido_id = ?", (pedido_id,))
            cursor.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
            self.conn.commit()
            messagebox.showinfo("Eliminación Exitosa", f"Pedido #{pedido_id} eliminado.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar el pedido:\n{e}")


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

    def cobrar_pedido(self):
        pedido_id = simpledialog.askinteger("Cobrar Pedido", "Ingrese el ID del pedido a cobrar:")
        if not pedido_id:
            return
    
        metodo_pago = simpledialog.askstring("Método de Pago", "Ingrese método de pago (E, T, CC, DC):")
        if metodo_pago not in ["E", "T", "CC", "DC"]:
            messagebox.showerror("Error", "Método de pago inválido.")
            return
    
        intereses = {"CC": 1.35, "DC": 1.25, "E": 1.0, "T": 1.0}
    
        try:
            cursor = self.conn.cursor()
    
            # Obtener productos del pedido
            cursor.execute("""
                SELECT nombre_producto, cantidad, precio_unitario
                FROM detalle_pedido
                WHERE pedido_id = ?
            """, (pedido_id,))
            productos = cursor.fetchall()
            if not productos:
                messagebox.showerror("Error", "No se encontraron productos para este pedido.")
                return
    
            # Obtener datos del cliente
            cursor.execute("SELECT nombre_cliente, telefono_cliente FROM pedidos WHERE id = ?", (pedido_id,))
            pedido = cursor.fetchone()
            nombre_cliente = pedido.nombre_cliente or "Sin nombre"
            telefono_cliente = pedido.telefono_cliente or "Sin teléfono"
    
            # Calcular totales
            productos_str = []
            total_sin_interes = 0
            for p in productos:
                subtotal = p.cantidad * p.precio_unitario
                total_sin_interes += subtotal
                productos_str.append(f"{p.nombre_producto} x{p.cantidad} @ ${p.precio_unitario:.2f} = ${subtotal:.2f}")
    
            total_con_interes = total_sin_interes * intereses[metodo_pago]
    
            # Mostrar recibo
            recibo = f"🧾 Recibo - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            recibo += "\n".join(productos_str)
            recibo += f"\n----------------------\nTotal sin interés: ${total_sin_interes:.2f}\n"
            recibo += f"Total con interés ({metodo_pago}): ${total_con_interes:.2f}\n"
            recibo += f"Cliente: {nombre_cliente} - Teléfono: {telefono_cliente}\n"
            recibo += "Gracias por elegir Delicias Caseras 🍪 ¡Ñam ñam!"
    
            messagebox.showinfo("Recibo", recibo)
    
            # Guardar recibo como archivo
            try:
                with open(f"recibo_pedido_{pedido_id}.txt", "w", encoding="utf-8") as archivo:
                    archivo.write(recibo)
            except Exception as e:
                print(f"⚠️ No se pudo guardar el recibo: {e}")
    
            # Registrar venta
            cursor.execute("""
                INSERT INTO ventas (fecha_hora, productos, precio_sin_interes, precio_con_interes, metodo_pago, nombre_cliente)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(),
                ", ".join(productos_str),
                total_sin_interes,
                total_con_interes,
                metodo_pago,
                nombre_cliente
            ))
    
            # Eliminar pedido y sus productos
            cursor.execute("DELETE FROM detalle_pedido WHERE pedido_id = ?", (pedido_id,))
            cursor.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
            self.conn.commit()
    
            messagebox.showinfo("Venta Registrada", f"Pedido #{pedido_id} cobrado y eliminado correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo completar la operación:\n{e}")

        tk.Button(root, text="Cobrar y Eliminar Pedido", command=self.cobrar_pedido).pack(pady=5)

    def seleccionar_pedido_para_cobrar(self):
        ventana = Toplevel(self.root)
        ventana.title("Seleccionar Pedido para Cobrar")
        ventana.geometry("500x400")
    
        tk.Label(ventana, text="Pedidos Confirmados", font=("Arial", 14)).pack(pady=10)
    
        lista = tk.Listbox(ventana, width=60, height=15)
        lista.pack(pady=10)
    
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT p.id, p.nombre_cliente, p.telefono_cliente, COUNT(dp.id) AS productos
                FROM pedidos p
                JOIN detalle_pedido dp ON p.id = dp.pedido_id
                WHERE p.estado = 'confirmado'
                GROUP BY p.id, p.nombre_cliente, p.telefono_cliente
                ORDER BY p.fecha DESC
            """)
            pedidos = cursor.fetchall()
            if not pedidos:
                messagebox.showinfo("Sin pedidos", "No hay pedidos confirmados para cobrar.")
                ventana.destroy()
                return
    
            for p in pedidos:
                nombre = p.nombre_cliente or "Sin nombre"
                telefono = p.telefono_cliente or "Sin teléfono"
                lista.insert(tk.END, f"ID {p.id} - {nombre} ({telefono}) - {p.productos} productos")
    
            def cobrar_seleccionado():
                seleccion = lista.curselection()
                if not seleccion:
                    messagebox.showerror("Error", "Selecciona un pedido para cobrar.")
                    return
                texto = lista.get(seleccion[0])
                pedido_id = int(texto.split()[1])
                ventana.destroy()
                self.cobrar_pedido_por_id(pedido_id)
    
            tk.Button(ventana, text="Cobrar Pedido Seleccionado", command=cobrar_seleccionado).pack(pady=10)
    
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar los pedidos:\n{e}")
            ventana.destroy()

        tk.Button(root, text="Seleccionar Pedido para Cobrar", command=self.seleccionar_pedido_para_cobrar).pack(pady=5)
   
if __name__ == "__main__":
    root = tk.Tk()
    if conn:
        app = PuntoDeVenta(root, conn)
        root.mainloop()
    else:
        messagebox.showerror("Error", "No se pudo establecer conexión con la base de datos.")
