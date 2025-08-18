import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import os

# Crear ventana
root = tk.Tk()
root.title("Login")
root.geometry("800x600")

# Ruta robusta a la imagen
ruta_logo = os.path.join(os.path.dirname(__file__), "logo_delicias.png")

# Cargar imagen con verificación
try:
    image = Image.open(ruta_logo)
    image = image.resize((200, 200))
    photo = ImageTk.PhotoImage(image)

    # Mostrar imagen
    img_label = tk.Label(root, image=photo)
    img_label.image = photo  # Evita que se borre por el recolector de basura
    img_label.pack(pady=20)

except Exception as e:
    messagebox.showerror("Error al cargar imagen", f"No se pudo cargar la imagen:\n{e}")

# Frame centrado
frame = tk.Frame(root)
frame.place(relx=0.5, rely=0.5, anchor="center")

# Widgets dentro del frame
tk.Label(frame, text="Usuario:").pack(pady=5)
entry_user = tk.Entry(frame, width=30)
entry_user.pack()

tk.Label(frame, text="Contraseña:").pack(pady=5)
entry_pass = tk.Entry(frame, show="*", width=30)
entry_pass.pack()

tk.Button(frame, text="Iniciar sesión" ).pack(pady=15)

root.mainloop()

