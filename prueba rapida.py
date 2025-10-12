import tkinter as tk
from tkinter import messagebox

def mostrar_login():
    login_exitoso = False

    def intentar_login():
        nonlocal login_exitoso
        usuario = entry_user.get()
        contraseña = entry_pass.get()
        if usuario == "admin" and contraseña == "admin":
            login_exitoso = True
            root.destroy()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    root = tk.Tk()
    root.title("Login - Delicias Caseras")
    root.geometry("400x300")

    tk.Label(root, text="Usuario:").pack(pady=5)
    entry_user = tk.Entry(root)
    entry_user.pack()

    tk.Label(root, text="Contraseña:").pack(pady=5)
    entry_pass = tk.Entry(root, show="*")
    entry_pass.pack()

    tk.Button(root, text="Iniciar sesión", command=intentar_login).pack(pady=10)

    root.mainloop()
    return login_exitoso

# 🧪 Lanzador
if __name__ == "__main__":
    resultado = mostrar_login()
    print("Login exitoso:", resultado)
