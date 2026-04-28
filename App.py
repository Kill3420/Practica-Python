import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import json
import shutil

class AppNotas(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Mis Notas Pro - Windows Edition")
        self.geometry("1100x850")

        # --- 1. CONFIGURACIÓN DE RUTAS ---
        self.base_path = os.path.dirname(os.path.abspath(__file__))
        self.folder_notas = os.path.join(self.base_path, "mis_notas")
        self.folder_adjuntos = os.path.join(self.base_path, "adjuntos_notas")
        self.db_path = os.path.join(self.base_path, "db_adjuntos.json")
        
        for f in [self.folder_notas, self.folder_adjuntos]:
            if not os.path.exists(f): os.makedirs(f)
        
        self.datos_adjuntos = self.cargar_db()

        # --- 2. LAYOUT PRINCIPAL ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- 3. BARRA LATERAL (SIDEBAR) ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="MENÚ", font=("Arial", 20, "bold")).pack(pady=20)
        ctk.CTkButton(self.sidebar, text="+ NUEVA NOTA", fg_color="#3498db", command=self.limpiar_gui).pack(pady=10, padx=20)
        
        self.scroll_notas = ctk.CTkScrollableFrame(self.sidebar, label_text="Notas Guardadas")
        self.scroll_notas.pack(pady=10, padx=10, fill="both", expand=True)

        # --- 4. ÁREA DE EDICIÓN ---
        self.main_view = ctk.CTkFrame(self, fg_color="transparent")
        self.main_view.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.entrada_titulo = ctk.CTkEntry(self.main_view, placeholder_text="Título de la nota...", height=45, font=("Arial", 22))
        self.entrada_titulo.pack(pady=10, padx=20, fill="x")

        # Contenedor para la imagen
        self.label_imagen = ctk.CTkLabel(self.main_view, text="") 
        self.label_imagen.pack(pady=5)

        self.txt_contenido = ctk.CTkTextbox(self.main_view, font=("Segoe UI", 15), corner_radius=10)
        self.txt_contenido.pack(pady=10, padx=20, fill="both", expand=True)

        # --- 5. PANEL DE BOTONES ---
        self.btns_frame = ctk.CTkFrame(self.main_view, fg_color="transparent")
        self.btns_frame.pack(pady=15)

        ctk.CTkButton(self.btns_frame, text="📎 Adjuntar Imagen", fg_color="#2ecc71", hover_color="#27ae60", 
                      command=self.adjuntar_archivo).grid(row=0, column=0, padx=10)
        
        ctk.CTkButton(self.btns_frame, text="💾 Guardar", 
                      command=self.guardar_nota).grid(row=0, column=1, padx=10)

        ctk.CTkButton(self.btns_frame, text="🗑️ Eliminar", fg_color="#e74c3c", hover_color="#c0392b", 
                      command=self.eliminar_nota).grid(row=0, column=2, padx=10)

        self.adjunto_actual = None
        self.mostrar_lista_notas()

    # --- LÓGICA DE DATOS ---
    def cargar_db(self):
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r") as f: return json.load(f)
            except: return {}
        return {}

    def mostrar_lista_notas(self):
        for w in self.scroll_notas.winfo_children(): w.destroy()
        archivos = [f for f in os.listdir(self.folder_notas) if f.endswith('.txt')]
        for arc in archivos:
            nombre_limpio = arc.replace(".txt", "")
            ctk.CTkButton(self.scroll_notas, text=nombre_limpio, fg_color="transparent", text_color=("black", "white"),
                          anchor="w", command=lambda a=arc: self.cargar_nota(a)).pack(fill="x", pady=2)

    def cargar_nota(self, archivo):
        self.limpiar_gui()
        ruta = os.path.join(self.folder_notas, archivo)
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                lineas = f.readlines()
                self.entrada_titulo.insert(0, archivo.replace(".txt", ""))
                # Cargamos el contenido saltando el encabezado (3 líneas)
                if len(lineas) >= 3:
                    self.txt_contenido.insert("1.0", "".join(lineas[3:]))
            
            if archivo in self.datos_adjuntos:
                self.mostrar_previsualizacion(self.datos_adjuntos[archivo])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer la nota: {e}")

    def mostrar_previsualizacion(self, ruta_img):
        try:
            ruta_full = os.path.abspath(ruta_img)
            img_original = Image.open(ruta_full)
            
            # Redimensionar dinámicamente
            ancho_org, alto_org = img_original.size
            ratio = ancho_org / alto_org
            nuevo_ancho = int(350 * ratio)
            
            img_ctk = ctk.CTkImage(light_image=img_original, dark_image=img_original, size=(nuevo_ancho, 350))
            
            self.label_imagen.configure(image=img_ctk, text="")
            self.label_imagen.image = img_ctk # Anclaje de memoria
            self.adjunto_actual = ruta_full
        except:
            self.label_imagen.configure(image=None, text="[Imagen no disponible]")

    def limpiar_gui(self):
        self.entrada_titulo.delete(0, 'end')
        self.txt_contenido.delete("1.0", 'end')
        self.label_imagen.configure(image=None, text="")
        self.label_imagen.image = None
        self.adjunto_actual = None

    def adjuntar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg *.bmp")])
        if ruta:
            nombre = os.path.basename(ruta)
            destino = os.path.join(self.folder_adjuntos, nombre)
            shutil.copy(ruta, destino)
            self.mostrar_previsualizacion(destino)

    def guardar_nota(self):
        titulo = self.entrada_titulo.get().strip() or "Nota_Sin_Nombre"
        nombre_archivo = f"{titulo}.txt"
        ruta = os.path.join(self.folder_notas, nombre_archivo)
        
        try:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(f"TITULO: {titulo}\n---\n\n" + self.txt_contenido.get("1.0", "end"))
            
            if self.adjunto_actual:
                self.datos_adjuntos[nombre_archivo] = self.adjunto_actual
                with open(self.db_path, "w") as f: json.dump(self.datos_adjuntos, f)

            messagebox.showinfo("Éxito", "¡Nota guardada correctamente!")
            self.mostrar_lista_notas()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar: {e}")

    def eliminar_nota(self):
        titulo = self.entrada_titulo.get().strip()
        nombre_archivo = f"{titulo}.txt"
        ruta_nota = os.path.join(self.folder_notas, nombre_archivo)

        if not titulo or not os.path.exists(ruta_nota):
            messagebox.showwarning("Aviso", "Selecciona una nota existente.")
            return

        if messagebox.askyesno("Confirmar", f"¿Eliminar '{titulo}' definitivamente?"):
            try:
                os.remove(ruta_nota)
                if nombre_archivo in self.datos_adjuntos:
                    # Opcional: Borrar también la imagen física
                    img_a_borrar = self.datos_adjuntos[nombre_archivo]
                    if os.path.exists(img_a_borrar): os.remove(img_a_borrar)
                    del self.datos_adjuntos[nombre_archivo]
                    with open(self.db_path, "w") as f: json.dump(self.datos_adjuntos, f)
                
                self.limpiar_gui()
                self.mostrar_lista_notas()
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar: {e}")

if __name__ == "__main__":
    app = AppNotas()
    app.mainloop()