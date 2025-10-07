# -*- coding: utf-8 -*-
import os
import Tkinter as tk
import tkMessageBox
import json
import threading
import tkFont
from PIL import Image, ImageTk
import pygame
from InterfazPrueba import (agregar_ejercicio, remover_ejercicio, mostrar_rutina,
                      generar_rutina_default, ejecutar_sesion,
                      ejecutar_programa_imitacion, detener_programa_imitacion)

root = tk.Tk()
root.title("Rutina de Pausa Activa")
fuente_global = tkFont.Font(family="Arial", size=24, weight="bold")
root.option_add("*Font", fuente_global)  # <--- primero se define la fuente
root.configure(bg="#DFE4ED")
fondo_img = Image.open("src/fondo_inicio.jpg")
root.attributes("-fullscreen", True)


# === Lista donde se guarda la rutina seleccionada ===
rutina = []
historial_frames = []  # <-- Historial de navegación

# Cargar ejercicios desde JSON
with open("../actualizar robot/comportamientos.json", "r") as f:
    ejercicios = json.load(f)

# === Fondo de la ventana ===
try:
    fondo_img = Image.open("src/fondo_inicio.jpg")  # imagen grande
    fondo_img = fondo_img.resize((root.winfo_screenwidth(), root.winfo_screenheight()), Image.ANTIALIAS)
    fondo_foto = ImageTk.PhotoImage(fondo_img)
    label_fondo = tk.Label(root, image=fondo_foto)
    label_fondo.place(x=0, y=0, relwidth=1, relheight=1)  # ocupa toda la ventana
    label_fondo.image = fondo_foto
except Exception as e:
    print("Error cargando fondo:", e)


# --- Frame inicio ---
frame_inicio = tk.Frame(root, bg="#DFE4ED",bd=5, relief="ridge")
frame_inicio.place(relx=0.5, rely=0.5, anchor="center", width=1500, height=900)  # centrado


# Imagen decorativa arriba del título
try:
    imagen = Image.open("src/logo.png") 
except IOError:
    print("No se encontró la imagen")
    imagen = None
imagen = imagen.resize((150, 150), Image.ANTIALIAS)
foto = ImageTk.PhotoImage(imagen)
label_img = tk.Label(frame_inicio, image=foto, borderwidth=0, highlightthickness=0)
label_img.image = foto  # importante para mantener referencia
label_img.pack(pady=20)

# Título
tk.Label(frame_inicio, text="Robot NAO como instructor de pausas activas", font=("Arial", 28, "bold"), bg="#DFE4ED", fg="Black").pack(pady=10)
# Subtítulo / instrucción
tk.Label(frame_inicio, text="Ingresa tu nombre:", bg="#DFE4ED", fg="Black", font=("Arial", 20)).pack(pady=8)
# Botón continuar
nombre_var = tk.StringVar()
tk.Entry(frame_inicio, textvariable=nombre_var, width=30).pack(pady=30)
# --- Imagen debajo del botón ---
# --- Imagen debajo del botón dentro del frame_inicio ---
try:
    imagen2 = Image.open("src/usuario.png")  # cambia por tu ruta
    imagen2 = imagen2.resize((200, 200), Image.ANTIALIAS)
    foto2 = ImageTk.PhotoImage(imagen2)

    label_img2 = tk.Label(frame_inicio, image=foto2)
    label_img2.image = foto2  # mantiene referencia
    label_img2.pack(pady=20)
except IOError:
    print("No se encontró la segunda imagen")

# --- Frame rutina personalizada ---
frame_rutina = tk.Frame(root, bg="#DFE4ED")

titulo_label = tk.Label(frame_rutina, text="Configura tu rutina de hoy",
                        font=("Arial", 18, "bold"), bg="#f9f9f9")
titulo_label.pack(pady=25)

tk.Label(frame_rutina, text="Tiempo total de rutina (minutos):",
         font=("Arial", 16), bg="#f9f9f9").pack()
tiempo_total_var = tk.IntVar(value=5)
tk.Spinbox(frame_rutina, from_=1, to=120, textvariable=tiempo_total_var,
           font=("Arial", 10), width=5).pack(pady=10)

#==contenedor dividido en dos partes
contenedor_rutina = tk.Frame(frame_rutina, bg="#f9f9f9")
contenedor_rutina.pack(fill="both", expand=True, padx=15, pady=8)

# Frame izquierdo (lista ejercicios)
frame_izq_rutina = tk.Frame(contenedor_rutina, bg="#f9f9f9")
frame_izq_rutina.pack(side="left", fill="both", expand=True, padx=8, pady=8)

canvas = tk.Canvas(frame_izq_rutina, bg="#f9f9f9", highlightthickness=0)
scrollbar = tk.Scrollbar(frame_izq_rutina, orient="vertical", command=canvas.yview)
scrollable_frame = tk.Frame(canvas, bg="#f9f9f9")

scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# --- Lista de ejercicios ---
for ejercicio in ejercicios:
    frame = tk.Frame(scrollable_frame, bd=2, relief="groove", padx=6, pady=8, bg="#e6e6e6")
    frame.pack(fill="x", padx=6, pady=3)

    # nombre del ejercicio
    tk.Label(frame, text=ejercicio["nombre"], font=("Arial", 14, "bold"),
             bg="#e6e6e6").grid(row=0, column=0, sticky="w", padx=5, pady=2)

    # descripción más larga
    tk.Label(frame, text=ejercicio["descripcion"], width=30, anchor="w",
             bg="white", relief="solid", font=("Arial", 10), wraplength=300, justify="left").grid(row=0, column=1, padx=10, sticky="w")

    # spinbox y botón alineados en la misma fila
    spin = tk.Spinbox(frame, from_=1, to=20, width=4, font=("Arial", 10))
    spin.grid(row=1, column=0, sticky="w", padx=5, pady=4)

    tk.Button(frame, text="Agregar", bg="#2d89ef", fg="white",
              font=("Arial", 10, "bold"),
              command=lambda e=ejercicio, s=spin: agregar_ejercicio(e, int(s.get()), listbox, rutina)
              ).grid(row=1, column=1, sticky="e", padx=10, pady=4)

    frame.grid_columnconfigure(1, weight=1)  # hace que la columna derecha se expanda para alinear bien los botones

# --- Frame derecho (lista seleccionados) ---
frame_der_rutina = tk.Frame(contenedor_rutina, bd=2, relief="ridge", padx=8, pady=8, bg="#f0f0f0")
frame_der_rutina.pack(fill="both", expand=True, padx=8, pady=8)

tk.Label(frame_der_rutina, text="Rutina seleccionada:", font=("Arial", 16, "bold"),
         bg="#f0f0f0").pack(anchor="w")

listbox = tk.Listbox(frame_der_rutina, width=50, height=8, font=("Arial", 10))
listbox.pack(pady=5)

btns = tk.Frame(frame_der_rutina, bg="#f0f0f0")
btns.pack()

# Label temporizador (para rutina personalizada)
temporizador_label = tk.Label(frame_rutina, text="Tiempo restante: 00:00",
                              font=("Arial", 16, "bold"), bg="#f9f9f9", fg="black")
temporizador_label.pack(pady=8)

#---Frame para selecciona cancion
frame_cancion = tk.Frame(root, bg="#f9f9f9")
titulo_cancion = tk.Label(frame_cancion, text="Selecciona una canción:", font=("Arial", 24,"bold"), bg="#f9f9f9",fg="black")
titulo_cancion.pack(pady=40)
ruta_canciones = "sonidos/canciones.json"
#cargar canciones desde JSON
with open(ruta_canciones, "r") as f:
    canciones = json.load(f)
# Contenedor general dentro de frame_cancion
contenedor = tk.Frame(frame_cancion, bg="#f9f9f9")
contenedor.pack(fill="both", expand=True, padx=40, pady=20)

# Frame izquierdo (lista de canciones)
frame_izq = tk.Frame(contenedor, padx=40, pady=40, bg="#f9f9f9")
frame_izq.pack(side="left", fill="both", expand=True)

# Frame derecho (mostrar canción seleccionada)
frame_der = tk.Frame(contenedor, padx=40, pady=40, bg="lightgray")
frame_der.pack(side="right", fill="both", expand=True)

# Mostrar canciones con botón "Escoger"
for c in canciones:
    fila = tk.Frame(frame_izq)
    fila.pack(fill="x", pady=15)
    lbl = tk.Label(fila, text="{} - {}".format(c["titulo"], c["autor"]),
                   font=("Arial", 20), bg="#f9f9f9", anchor="w")
    lbl.pack(side="left")

    btn = tk.Button(fila, text="Escoger", font=("Arial", 16),
                    command=lambda c=c: escoger_cancion(c))
    btn.pack(side="right")


# Texto en el panel derecho (vacío al inicio)
seleccion_label = tk.Label(
    frame_der,
    text="No has escogido ninguna canción",
    font=("Arial", 18, "bold"),
    bg="lightgray",
    justify="center"
)
seleccion_label.pack(expand=True)

try:
    naoCancion = Image.open("src/selec_cancion.png")  # cambia por tu ruta
    naoCancion = naoCancion.resize((400, 400), Image.ANTIALIAS)
    foto2 = ImageTk.PhotoImage(naoCancion)

    label_img2 = tk.Label(frame_der, image=foto2)
    label_img2.image = foto2  # mantiene referencia
    label_img2.pack(pady=20)
except IOError:
    print("No se encontró la segunda imagen")


# --- ------------------------Frame seleccion -----------------------------

#---Frame para selecciona tipo de rutina
frame_seleccion = tk.Frame(root, bg="#f9f9f9")
titulo_seleccion = tk.Label(frame_seleccion, text="Elige un modo de rutina ", font=("Arial", 28,"bold"), bg="#f9f9f9",fg="black")
titulo_seleccion.pack(pady=40)
# Contenedor general dentro de frame_seleccion
contenedor_seleccion = tk.Frame(frame_seleccion, bg="#f9f9f9")
contenedor_seleccion.pack(fill="both", expand=True, padx=40, pady=20)

# Configurar el grid interno para que ambos subframes (izq, der) se expandan
contenedor_seleccion.grid_rowconfigure(0, weight=1)
contenedor_seleccion.grid_columnconfigure(0, weight=1)
contenedor_seleccion.grid_columnconfigure(1, weight=1)

# --- Frame izquierdo ---
frame_izq_seleccion = tk.Frame(contenedor_seleccion, bg="white", bd=2, relief="raised", padx=20, pady=20)
frame_izq_seleccion.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)

tk.Label(
    frame_izq_seleccion,
    text="Rutina Default",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=10)

# --- Texto intermedio ---
tk.Label(
    frame_izq_seleccion,
    text="Esta rutina contiene 1 breve coreografia de baile, 4 ejercicios predeterminados enfocada en brazos y la actividad de imitación donde NAO te copiará los movimientos." \
    "\n\nDuración: 10 minutos.",
    font=("Arial", 14),
    bg="white",
    fg="gray20",
    wraplength=250,     # ajusta el ancho del texto para que no se corte
    justify="left",    # centra el texto
    anchor="w",
    padx=5,
    pady=5
).pack(pady=(0, 15))  # espacio antes de la imagen

# Imagen izquierda 
try:
    img_default = Image.open("src/brazo.png")  # cambia por tu ruta
    img_default = img_default.resize((300, 300), Image.ANTIALIAS)
    foto2 = ImageTk.PhotoImage(img_default)

    label_img2 = tk.Label(frame_izq_seleccion, image=foto2)
    label_img2.image = foto2  # mantiene referencia
    label_img2.pack(pady=20)
except IOError:
    print("No se encontró la segunda imagen")

# --- Frame derecho ---
frame_der_seleccion = tk.Frame(contenedor_seleccion, bg="white", bd=2, relief="raised", padx=20, pady=20)
frame_der_seleccion.grid(row=0, column=1, sticky="nsew", padx=20, pady=10)

tk.Label(
    frame_der_seleccion,
    text="Configurar Rutina",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=10)

# --- Texto intermedio ---
tk.Label(
    frame_der_seleccion,
    text="En este modo, podrás configurar una rutina personalizada para NAO. Escoger que ejercicios deseas que realice, la cantidad de repeticiones y el tiempo total de la rutina." \
    "\n\nDuración: A tu elección.",
    font=("Arial", 14),
    bg="white",
    fg="gray20",
    wraplength=250,     # ajusta el ancho del texto para que no se corte
    justify="left",    # centra el texto
    anchor="w",
    padx=5,
    pady=5
).pack(pady=(0, 15))  # espacio antes de la imagen

# Imagen derecha (reemplaza "configurar.png" por tu imagen)
try:
    img_config = Image.open("src/tiempo_pantalla.png") 
    img_config = img_config.resize((300, 300), Image.ANTIALIAS)
    foto2 = ImageTk.PhotoImage(img_config)

    label_img2 = tk.Label(frame_der_seleccion, image=foto2)
    label_img2.image = foto2  # mantiene referencia
    label_img2.pack(pady=20)
except IOError:
    print("No se encontró la segunda imagen")


# --- Frame rutina default ---
frame_default = tk.Frame(root, bg="#f0f0f0")
titulo_default = tk.Label(frame_default, text="Rutina Predeterminada",
                          font=("Arial", 28, "bold"), fg="darkblue", bg="#FFFFFF")
titulo_default.pack(pady=20)

ejercicio_label = tk.Label(frame_default, text="Sigue las instrucciones del robot NAO por el tiempo indicado. Diviértete y muévete con él!",
                           font=("Arial", 20), fg="black", bg="#f0f0f0")
ejercicio_label.pack(pady=10)

temporizador_label_default = tk.Label(frame_default, text="Tiempo restante: 00:00",
                                      font=("Arial", 24, "bold"), fg="black", bg="#f0f0f0")
temporizador_label_default.pack(pady=20)
try:
    img_temp = Image.open("src/temporizador_default.png") 
    img_temp = img_temp.resize((600, 400), Image.ANTIALIAS)
    foto2 = ImageTk.PhotoImage(img_temp)

    label_img2 = tk.Label(frame_default, image=foto2)
    label_img2.image = foto2  # mantiene referencia
    label_img2.pack(pady=20)
except IOError:
    print("No se encontró la segunda imagen")


#tk.Button(frame_default, text="Detener", command=detener_programa_imitacion,
#          font=("Arial", 12, "bold"), bg="red", fg="white").pack(pady=40)


# === FUNCIONES ===
def mostrar_frame(frame):
    # Ocultar todos
    for f in [frame_inicio, frame_rutina, frame_cancion, frame_seleccion, frame_default]:
        f.pack_forget()

    # Guardar historial (excepto inicio para no duplicar)
    if historial_frames and historial_frames[-1] != frame:
        historial_frames.append(frame)
    elif not historial_frames:
        historial_frames.append(frame)

    # Mostrar
    frame.pack(fill="both", expand=True)

def volver():
    if len(historial_frames) > 1:
        historial_frames.pop()  # quitar actual
        anterior = historial_frames[-1]
        mostrar_frame(anterior)

def mostrar_rutina_frame():
    titulo_label.config(text="Hola, {}. Configura tu rutina personalizada:".format(nombre_var.get()))
    mostrar_frame(frame_rutina)

def actualizar_temporizador(segundos_restantes):
    if segundos_restantes >= 0:
        minutos = segundos_restantes // 60
        segundos = segundos_restantes % 60
        temporizador_label.config(text="Tiempo restante: {:02}:{:02}".format(minutos, segundos))
        root.after(1000, actualizar_temporizador, segundos_restantes - 1)
    else:
        temporizador_label.config(text="¡Tiempo terminado!")
        detener_programa_imitacion()

def actualizar_temporizador_default(segundos_restantes):
    if segundos_restantes >= 0:
        minutos = segundos_restantes // 60
        segundos = segundos_restantes % 60
        temporizador_label_default.config(
            text="Tiempo restante: {:02}:{:02}".format(minutos, segundos))
        root.after(1000, actualizar_temporizador_default, segundos_restantes - 1)
    else:
        temporizador_label_default.config(text="¡Tiempo terminado!")
        detener_programa_imitacion()

def iniciar_sesion():
    mostrar_frame(frame_rutina)
    tiempo_total = tiempo_total_var.get() * 60
    actualizar_temporizador(tiempo_total)
    hilo = threading.Thread(
        target=lambda: ejecutar_sesion(tiempo_total, rutina, nombre_var.get())
    )
    hilo.setDaemon(True)
    hilo.start()


def iniciar_sesion_default():
    mostrar_frame(frame_default)
    tiempo_total_default = 10 * 60
    actualizar_temporizador_default(tiempo_total_default)
    rutina_default = generar_rutina_default()
    hilo = threading.Thread(
        target=lambda: ejecutar_sesion(tiempo_total_default, rutina_default, nombre_var.get())
    )
    hilo.setDaemon(True)
    hilo.start()

def preguntar_confirmacion():
    respuesta = tkMessageBox.askyesno(
        "Al seleccionar esta opción, el robot NAO comenzará a moverse.\nPor favor, asegúrate de tener suficiente espacio libre alrededor del robot para evitar colisiones.\n\n",
        u"¿Deseas iniciar la rutina predeterminada?"  # usa u"" para admitir tildes y caracteres especiales
    )
    if respuesta:
        print("Rutina predeterminada iniciada")
        iniciar_sesion()
    else:
        print("Rutina cancelada")

def preguntar_confirmacion_default():
    respuesta = tkMessageBox.askyesno(
        "Al seleccionar esta opción, el robot NAO comenzará a moverse.",
        u"Por favor, asegúrate de tener suficiente espacio libre alrededor del robot para evitar colisiones.\n\n"
        u"¿Deseas iniciar la rutina predeterminada?"  # usa u"" para admitir tildes y caracteres especiales
    )
    if respuesta:
        print("Rutina predeterminada iniciada")
        iniciar_sesion_default()
    else:
        print("Rutina cancelada")

def escoger_cancion(cancion):
    mostrar_frame(frame_cancion)
    seleccion_label.config(
        text=u"Canción seleccionada:\n{} - {}".format(cancion["titulo"], cancion["autor"])
    )

    # Aquí guardamos la ruta del archivo elegido (para NAO)
    # Guardar ruta completa
    global cancion_elegida
    ruta_completa = os.path.abspath(cancion["archivo"])
    cancion_elegida = ruta_completa

    print("🎵 Canción guardada:", cancion_elegida)

def reproducir_cancion_local():
    if cancion_elegida:
        pygame.mixer.init()
        pygame.mixer.music.load(cancion_elegida)
        pygame.mixer.music.play()
        print("🎶 Reproduciendo:", cancion_elegida)
    else:
        print("⚠️ No hay canción seleccionada.")

def seleccionar_modo_rutina():
    mostrar_frame(frame_seleccion)


# === BOTONES DEL INICIO ===
tk.Button(frame_inicio, text="Continuar",
          command=lambda: mostrar_frame(frame_cancion)).pack(pady=20)

# ===BOTONES PARA AGREGAR CANCION ===
tk.Button(frame_cancion, text="Agregar Canción", command=seleccionar_modo_rutina,
          font=("Arial", 20, "bold"), bg="#2d89ef", fg="white").pack(pady=10)
tk.Button(frame_cancion, text="Atrás", command=volver,
          font=("Arial", 20), bg="gray", fg="white").pack(pady=5)

#== BOTONES PARA EJECUTAR SISTEMA ===
tk.Button(frame_izq_seleccion, text="Iniciar rutina predeterminada", command=preguntar_confirmacion_default,
          font=("Arial", 20, "bold"), bg="#2d89ef", fg="white").pack(pady=20)

tk.Button(frame_der_seleccion, text="Configurar mi rutina", command=mostrar_rutina_frame,
          font=("Arial", 20, "bold"), bg="#2d89ef", fg="white").pack(pady=20)
tk.Button(frame_seleccion, text="Atrás", command=volver,
          font=("Arial", 20), bg="gray", fg="white").pack(pady=5)

# === BOTONES DE RUTINA PERSONALIZADA ===
tk.Button(btns, text="Remover", command=lambda: remover_ejercicio(listbox, rutina),
          bg="red", fg="white").grid(row=0, column=0, padx=1)

tk.Button(btns, text="Ejecutar en Robot", command=preguntar_confirmacion,
          bg="blue", fg="white").grid(row=0, column=2, padx=5)

#tk.Button(btns, text="Iniciar Imitación", command=ejecutar_programa_imitacion,
 #         bg="green", fg="white").grid(row=0, column=3, padx=5)

tk.Button(frame_rutina, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

# === BOTÓN ATRÁS EN DEFAULT ===
tk.Button(frame_default, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

root.mainloop()
