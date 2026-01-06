import customtkinter as ctk
import numpy as np
from PIL import Image, ImageTk
from tkinter import filedialog
import matplotlib.pyplot as plt

from calculadora import (
    aplicar_funcion,
    convertir_datos,
    convertir_datos1,
    convolucion,
    sumar_imagenes,
    restar_imagenes,
    histogramas_rgb,
)

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class ImageProcessorTemplate(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Visualización PDI")
        self.geometry("1300x750")

        # ===============================
        # IMÁGENES
        # ===============================
        self.original_image_np = None
        self.original_image2_np = None

        self.imagen_base_np = None      # Entrada seleccionada
        self.imagen_actual_np = None    # Resultado encadenado

        self.create_widgets()

    # ===============================
    # UTILIDADES
    # ===============================
    def convert_np_to_ctk(self, np_image, max_size=(420, 420)):
        img = Image.fromarray(np_image, mode="RGB")
        img.thumbnail(max_size)
        return ImageTk.PhotoImage(img)

    def update_image_display(self, np_array, label):
        if np_array is None:
            return
        img = self.convert_np_to_ctk(np_array)
        label.configure(image=img, text="")
        label.image = img

    # ===============================
    # CARGA DE IMÁGENES
    # ===============================
    def cargar_imagen1(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("Imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if not ruta:
            return

        img = Image.open(ruta).convert("RGB")
        self.original_image_np = np.asarray(img, dtype=np.uint8)

        self.imagen_base_np = self.original_image_np.copy()
        self.imagen_actual_np = self.original_image_np.copy()

        self.update_image_display(self.original_image_np, self.label_img1)
        self.update_image_display(self.imagen_actual_np, self.label_result)

    def cargar_imagen2(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("Imagen", "*.png *.jpg *.jpeg *.bmp")]
        )
        if not ruta:
            return

        img = Image.open(ruta).convert("RGB")
        self.original_image2_np = np.asarray(img, dtype=np.uint8)
        self.update_image_display(self.original_image2_np, self.label_img2)

    # ===============================
    # SELECCIÓN DE ENTRADA
    # ===============================
    def seleccionar_entrada(self, opcion):
        if opcion == "Imagen 1" and self.original_image_np is not None:
            self.imagen_base_np = self.original_image_np.copy()
        elif opcion == "Imagen 2" and self.original_image2_np is not None:
            self.imagen_base_np = self.original_image2_np.copy()
        else:
            return

        self.imagen_actual_np = self.imagen_base_np.copy()
        self.update_image_display(self.imagen_actual_np, self.label_result)

    def usar_resultado_como_entrada(self):
        if self.imagen_actual_np is None:
            return

        self.imagen_base_np = self.imagen_actual_np.copy()
        self.update_image_display(self.imagen_base_np, self.label_img1)

    # ===============================
    # CANALES
    # ===============================
    def aplicar_canales(self):
        if self.imagen_actual_np is None:
            return

        r, g, b, w, h = convertir_datos(self.imagen_actual_np)

        fr = self.entry_r.get().replace("R", "x")
        fg = self.entry_g.get().replace("G", "x")
        fb = self.entry_b.get().replace("B", "x")

        img = aplicar_funcion(r, g, b, w, h, fr, fg, fb)
        self.imagen_actual_np = convertir_datos1(img)
        self.update_image_display(self.imagen_actual_np, self.label_result)

    # ===============================
    # HISTOGRAMAS
    # ===============================
    def mostrar_histogramas_rgb(self):
        if self.imagen_actual_np is None:
            return

        r, g, b, w, h = convertir_datos(self.imagen_actual_np)
        hr, hg, hb = histogramas_rgb(r, g, b)

        x = list(range(256))
        plt.figure(figsize=(8, 5))
        plt.plot(x, hr, color="red", label="R")
        plt.plot(x, hg, color="green", label="G")
        plt.plot(x, hb, color="blue", label="B")
        plt.title("Histograma RGB - Imagen Actual")
        plt.xlabel("Intensidad")
        plt.ylabel("Frecuencia")
        plt.grid(True, alpha=0.4)
        plt.legend()
        plt.show()

    # ===============================
    # KERNEL
    # ===============================
    def crear_kernel(self):
        for w in self.kernel_frame.winfo_children():
            w.destroy()

        filas = int(self.kernel_filas.get())
        cols = int(self.kernel_columnas.get())

        self.kernel_entries = []
        for i in range(filas):
            fila = []
            for j in range(cols):
                e = ctk.CTkEntry(self.kernel_frame, width=45)
                e.grid(row=i, column=j, padx=2, pady=2)
                fila.append(e)
            self.kernel_entries.append(fila)

    def convertir_a_float(self, v):
        v = v.strip()
        if v == "":
            return 0.0
        if "/" in v:
            n, d = v.split("/")
            return float(n) / float(d)
        return float(v)

    def aplicar_convolucion(self):
        if self.imagen_actual_np is None:
            return

        r, g, b, w, h = convertir_datos(self.imagen_actual_np)
        kernel = [[self.convertir_a_float(e.get()) for e in fila]
                  for fila in self.kernel_entries]

        img = convolucion(r, g, b, w, h, kernel)
        self.imagen_actual_np = convertir_datos1(img)
        self.update_image_display(self.imagen_actual_np, self.label_result)

    # ===============================
    # OPERACIONES ENTRE IMÁGENES
    # ===============================
    def aplicar_suma_ponderada(self):
        if self.imagen_actual_np is None or self.original_image2_np is None:
            return

        intensidad = float(self.entry_intensidad.get())

        r, g, b, w, h = convertir_datos(self.imagen_actual_np)
        r2, g2, b2, w2, h2 = convertir_datos(self.original_image2_np)

        img = sumar_imagenes(r, g, b, w, h, r2, g2, b2, w2, h2, intensidad)
        self.imagen_actual_np = convertir_datos1(img)
        self.update_image_display(self.imagen_actual_np, self.label_result)

    def aplicar_resta(self):
        if self.imagen_actual_np is None or self.original_image2_np is None:
            return

        r, g, b, w, h = convertir_datos(self.imagen_actual_np)
        r2, g2, b2, w2, h2 = convertir_datos(self.original_image2_np)

        img = restar_imagenes(r, g, b, w, h, r2, g2, b2, w2, h2)
        self.imagen_actual_np = convertir_datos1(img)
        self.update_image_display(self.imagen_actual_np, self.label_result)

    # ===============================
    # INTERFAZ
    # ===============================
    def create_widgets(self):

        left = ctk.CTkFrame(self, width=300)
        left.pack(side="left", fill="y")

        ctk.CTkButton(left, text="Cargar Imagen 1",
                      command=self.cargar_imagen1).pack(pady=2)

        ctk.CTkButton(left, text="Cargar Imagen 2",
                      command=self.cargar_imagen2).pack(pady=2)

        self.selector_entrada = ctk.CTkComboBox(
            left,
            values=["Imagen 1", "Imagen 2"],
            command=self.seleccionar_entrada
        )
        self.selector_entrada.pack(pady=4)

        ctk.CTkButton(left, text="Usar resultado como entrada",
                      command=self.usar_resultado_como_entrada).pack(pady=4)

        ctk.CTkLabel(left, text="Canales").pack()
        self.entry_r = ctk.CTkEntry(left, placeholder_text="x*2")
        self.entry_g = ctk.CTkEntry(left, placeholder_text="x+20")
        self.entry_b = ctk.CTkEntry(left, placeholder_text="x/2")
        self.entry_r.pack()
        self.entry_g.pack()
        self.entry_b.pack()

        ctk.CTkButton(left, text="Aplicar canales",
                      command=self.aplicar_canales).pack(pady=2)

        ctk.CTkButton(left, text="Ver histograma",
                      command=self.mostrar_histogramas_rgb).pack(pady=2)

        ctk.CTkLabel(left, text="Kernel").pack()
        self.kernel_filas = ctk.CTkEntry(left, placeholder_text="Filas")
        self.kernel_columnas = ctk.CTkEntry(left, placeholder_text="Columnas")
        self.kernel_filas.pack()
        self.kernel_columnas.pack()

        ctk.CTkButton(left, text="Crear kernel",
                      command=self.crear_kernel).pack(pady=2)
        ctk.CTkButton(left, text="Aplicar convolución",
                      command=self.aplicar_convolucion).pack(pady=2)

        self.kernel_frame = ctk.CTkFrame(left)
        self.kernel_frame.pack()

        ctk.CTkLabel(left, text="Intensidad").pack()
        self.entry_intensidad = ctk.CTkEntry(left)
        self.entry_intensidad.insert(0, "0.5")
        self.entry_intensidad.pack()

        ctk.CTkButton(left, text="Suma ponderada",
                      command=self.aplicar_suma_ponderada).pack(pady=2)
        ctk.CTkButton(left, text="Resta",
                      command=self.aplicar_resta).pack(pady=2)

        right = ctk.CTkFrame(self)
        right.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        top = ctk.CTkFrame(right)
        top.pack(expand=True, fill="both")

        self.label_img1 = ctk.CTkLabel(top, text="Imagen 1")
        self.label_img1.pack(side="left", expand=True, padx=10)

        self.label_img2 = ctk.CTkLabel(top, text="Imagen 2")
        self.label_img2.pack(side="left", expand=True, padx=10)

        bottom = ctk.CTkFrame(right)
        bottom.pack(expand=True, fill="both")

        self.label_result = ctk.CTkLabel(bottom, text="Resultado")
        self.label_result.pack(expand=True)


if __name__ == "__main__":
    app = ImageProcessorTemplate()
    app.mainloop()
