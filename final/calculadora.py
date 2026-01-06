from PIL import Image
import numpy as np


# Cargar imágenes
def cargar_imagen(ruta):
    try:
        img = Image.open(ruta).convert("RGB")
        print(f"Imagen cargada: {ruta}, tamaño {img.size}")
        return img, img.size[0], img.size[1]
    except Exception as e:
        print(f" Error: no se pudo cargar la imagen {ruta}: {e}")
        return None
    
#Función para separar los canales de color en listas
def colores(imagen):
    red, green, blue = [], [], []
    pixels = imagen.load()
    ancho, alto = imagen.size
    for y in range(alto):
        for x in range(ancho):
            r, g, b = pixels[x, y]
            red.append(r)
            green.append(g)
            blue.append(b)
    return red, green, blue

#Convertir datos---np a listas
def convertir_datos(img_np):
    alto, ancho, _ = img_np.shape
    r,g,b=[],[],[]
    
    for y in range(alto):
        for x in range(ancho):
            rr,gg,bb=img_np[y,x]
            r.append(int(rr))
            g.append(int(gg))
            b.append(int(bb))
    return r,g,b,ancho,alto

#pil a np
def convertir_datos1(img_pil):
    return np.array(img_pil,dtype=np.uint8)


#Funcion que vulve lista a imagen
def normalizar_img(ancho, alto, r, g, b):
    img = Image.new("RGB", (ancho, alto))
    pixels = img.load()
    for y in range(alto):
        for x in range(ancho):
            idx = y * ancho + x
            #cada canal
            pixels[x, y] = (r[idx], g[idx], b[idx])
    return img

def normalizar_img_gris(ancho, alto, canal):
    img = Image.new("L", (ancho, alto)) 
    pixels = img.load() 
    for y in range(alto):
        for x in range(ancho):
            idx = y * ancho + x
            #un canal
            pixels[x, y] = int(canal[idx])
    return img

#crear funcion dinamica
def crear_funcion_dinamica(nombre_funcion: str, parametros: str, cuerpo_expresion: str):

    codigo_funcion = f"{nombre_funcion} = lambda {parametros}: {cuerpo_expresion}"
    print(f"Código generado: {codigo_funcion}\n")
    exec(codigo_funcion, globals())
    return globals()[nombre_funcion]

#aplicar fincion
def aplicar_funcion(r, g, b, ancho, alto,fr,fg,fb):
#creamos la funcion dinamica
    f_r = crear_funcion_dinamica("f_r","x",fr)
    f_g = crear_funcion_dinamica("f_g","x",fg)
    f_b = crear_funcion_dinamica("f_b","x",fb)
    for i in range(ancho * alto):

        # Clamp a [0,255]
        r[i] = max(0, min(255, int(f_r(r[i]))))
        g[i] = max(0, min(255, int(f_g(g[i]))))
        b[i] = max(0, min(255, int(f_b(b[i]))))
    return normalizar_img(ancho,alto,r,g,b)

#Suma Imagenes
def sumar_imagenes(r, g, b, ancho, alto,
                r2, g2, b2, ancho2, alto2,intensidad):
    #tam image mas grande
    max_ancho = max(ancho, ancho2)
    max_alto = max(alto, alto2)
    #nuevas listas
    n = max_ancho * max_alto
    r_nuevo = [0] * n
    g_nuevo = [0] * n
    b_nuevo = [0] * n

    for y in range(max_alto):
        for x in range(max_ancho):
            #convierte a lista
            i = y * max_ancho + x

            #Existe el pixel en imagen 1
            existe1 = x < ancho and y < alto
            #Existe el pixel en imagen 2
            existe2 = x < ancho2 and y < alto2
            #indices
            if existe1 and existe2:
                i1 = y * ancho + x
                i2 = y * ancho2 + x

                r_nuevo[i] = int(
                    r[i1] * intensidad + r2[i2] * (1 - intensidad)
                )
                g_nuevo[i] = int(
                    g[i1] * intensidad + g2[i2] * (1 - intensidad)
                )
                b_nuevo[i] = int(
                    b[i1] * intensidad + b2[i2] * (1 - intensidad)
                )

            elif existe1:
                i1 = y * ancho + x
                r_nuevo[i] = r[i1]
                g_nuevo[i] = g[i1]
                b_nuevo[i] = b[i1]

            elif existe2:
                i2 = y * ancho2 + x
                r_nuevo[i] = r2[i2]
                g_nuevo[i] = g2[i2]
                b_nuevo[i] = b2[i2]

    return normalizar_img(max_ancho, max_alto, r_nuevo, g_nuevo, b_nuevo)

def restar_imagenes(r, g, b, ancho, alto,
                    r2, g2, b2, ancho2, alto2):

    max_ancho = max(ancho, ancho2)
    max_alto = max(alto, alto2)
    n = max_ancho * max_alto
    #listas nuevas
    r_n, g_n, b_n = [0]*n, [0]*n, [0]*n

    for y in range(max_alto):
        for x in range(max_ancho):
            #lista plana
            i = y * max_ancho + x
            if x < ancho and y < alto and x < ancho2 and y < alto2:
                i1 = y * ancho + x
                i2 = y * ancho2 + x
                r_n[i] = abs(r[i1] - r2[i2])
                g_n[i] = abs(g[i1] - g2[i2])
                b_n[i] = abs(b[i1] - b2[i2])

    return normalizar_img(max_ancho, max_alto, r_n, g_n, b_n)



def operacion_rgb(r , g, b, ancho, alto):
    
    funcion_rgb = input("Dime la funcion con las variables: \n r para rojo\n g para verde\n b para azul: ")
    funcion_dinamica_rgb = crear_funcion_dinamica("f_rgb","r,g,b",funcion_rgb)
    n = ancho * alto
    nuevo = [0] * n
    for i in range (0,n):
        vr = funcion_dinamica_rgb(r[i],g[i],b[i])
        nuevo[i] = max(0, min(255, int(vr)))
    return normalizar_img_gris(ancho, alto, nuevo)


def kernel():
    n=int(input("Dime el tamaño del kernel (impar):"))
    matriz=[]
    for i in range(0,n):
        print(f"fila {i+1}")
        matriz.append([])
        for j in range(0,n):
            matriz[i].append(float(input(f"Elemento {j+1}: ")))

    print(matriz)
    return matriz

def convolucion(r, g, b, ancho, alto, kernel):
    k = len(kernel)
    assert k % 2 == 1, "El kernel debe ser impar"

    offset = k // 2
    n = ancho * alto

    r_out = [0] * n
    g_out = [0] * n
    b_out = [0] * n

    for y in range(alto):
        for x in range(ancho):
            suma_r = suma_g = suma_b = 0

            for ky in range(k):
                for kx in range(k):
                    px = x + kx - offset
                    py = y + ky - offset

                    if 0 <= px < ancho and 0 <= py < alto:
                        i = py * ancho + px
                        peso = kernel[ky][kx]

                        suma_r += r[i] * peso
                        suma_g += g[i] * peso
                        suma_b += b[i] * peso

            idx = y * ancho + x
            r_out[idx] = max(0, min(255, int(suma_r)))
            g_out[idx] = max(0, min(255, int(suma_g)))
            b_out[idx] = max(0, min(255, int(suma_b)))

    return normalizar_img(ancho, alto, r_out, g_out, b_out)


# ==========================
# HISTOGRAMAS RGB POR CANAL
# ==========================

def histograma_256(canal):
    """
    canal: lista de valores de un canal (R, G o B)
    regresa: lista de 256 posiciones (0–255)
    """
    hist = [0] * 256
    for v in canal:
        if v < 0:
            v = 0
        elif v > 255:
            v = 255
        hist[int(v)] += 1
    return hist


def histogramas_rgb(r, g, b):
    """
    r, g, b: listas de los canales
    regresa: histogramas de R, G y B
    """
    hr = histograma_256(r)
    hg = histograma_256(g)
    hb = histograma_256(b)
    return hr, hg, hb




