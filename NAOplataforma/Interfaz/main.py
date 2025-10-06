# -*- coding: utf-8 -*-
from tkinter import Image
import Tkinter as tk
import json
import threading
from Interfaz import (agregar_ejercicio, remover_ejercicio, mostrar_rutina,
                      generar_rutina_default, ejecutar_sesion,
                      ejecutar_programa_imitacion, detener_programa_imitacion)

root = tk.Tk()
root.title("Configurar Rutina de Pausa Activa")
root.configure(bg="#f9f9f9")
root.attributes("-fullscreen", True)

# === Lista donde se guarda la rutina seleccionada ===
rutina = []
historial_frames = []  # <-- Historial de navegación

# Cargar ejercicios desde JSON
with open("../actualizar robot/comportamientos.json", "r") as f:
    ejercicios = json.load(f)

# --- Frame inicio ---
frame_inicio = tk.Frame(root, bg="#f9f9f9")
frame_inicio.pack(fill="both", expand=True)

tk.Label(frame_inicio, text="Bienvenido", font=("Arial", 24, "bold"), bg="#f9f9f9").pack(pady=40)
tk.Label(frame_inicio, text="Ingresa tu nombre:", font=("Arial", 24), bg="#f9f9f9").pack()

nombre_var = tk.StringVar()
tk.Entry(frame_inicio, textvariable=nombre_var, font=("Arial", 20), width=30).pack(pady=30)

# --- Frame rutina personalizada ---
frame_rutina = tk.Frame(root, bg="#f9f9f9")

titulo_label = tk.Label(frame_rutina, text="Configura tu rutina de hoy",
                        font=("Arial", 24, "bold"), bg="#f9f9f9")
titulo_label.pack(pady=40)

tk.Label(frame_rutina, text="Tiempo total de rutina (minutos):",
         font=("Arial", 24), bg="#f9f9f9").pack()
tiempo_total_var = tk.IntVar(value=5)
tk.Spinbox(frame_rutina, from_=1, to=120, textvariable=tiempo_total_var,
           font=("Arial", 12), width=5).pack(pady=15)

# Lista ejercicios
for ejercicio in ejercicios:
    frame = tk.Frame(frame_rutina, bd=2, relief="groove", padx=10, pady=30, bg="#e6e6e6")
    frame.pack(fill="x", padx=10, pady=5)

    tk.Label(frame, text=ejercicio["nombre"], font=("Arial", 20, "bold"),
             bg="#e6e6e6").grid(row=0, column=0, sticky="w")
    tk.Label(frame, text=ejercicio["descripcion"], width=20, anchor="w",
             bg="white", relief="solid").grid(row=0, column=1, padx=15, sticky="w")

    spin = tk.Spinbox(frame, from_=1, to=20, width=5)
    spin.grid(row=1, column=0, sticky="w")

    tk.Button(frame, text="Agregar", bg="#2d89ef", fg="white",
              command=lambda e=ejercicio, s=spin: agregar_ejercicio(e, int(s.get()), listbox, rutina)
              ).grid(row=1, column=2, padx=10)

# Lista seleccionados
frame_lista = tk.Frame(frame_rutina, bd=2, relief="ridge", padx=10, pady=10, bg="#f0f0f0")
frame_lista.pack(fill="both", expand=True, padx=10, pady=10)

tk.Label(frame_lista, text="Rutina seleccionada:", font=("Arial", 24, "bold"),
         bg="#f0f0f0").pack(anchor="w")

listbox = tk.Listbox(frame_lista, width=50, height=8)
listbox.pack(pady=5)

btns = tk.Frame(frame_lista, bg="#f0f0f0")
btns.pack()

# Label temporizador (para rutina personalizada)
temporizador_label = tk.Label(frame_rutina, text="Tiempo restante: 00:00",
                              font=("Arial", 24, "bold"), bg="#f9f9f9", fg="black")
temporizador_label.pack(pady=10)

#---Frame para selecciona cancion
frame_cancion = tk.Frame(root, bg="#f9f9f9")
titulo_cancion = tk.Label(frame_cancion, text="Selecciona una canción:", font=("Arial", 24), bg="#f9f9f9",fg="black")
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
    font=("Arial", 22, "bold"),
    bg="lightgray",
    justify="center"
)
seleccion_label.pack(expand=True)

# --- ------------------------Frame seleccion -----------------------------
frame_seleccion = tk.Frame(root, bg="#f0f0f0")
frame_seleccion.pack(fill="both", expand=True)

# Título general
titulo_label = tk.Label(
    frame_seleccion,
    text="Selecciona uno de los 2 modos para la pausa activa",
    font=("Arial", 28, "bold"),
    bg="#f0f0f0"
)
titulo_label.pack(pady=40)

# --- Contenedor de los dos subframes ---
contenedor_frames = tk.Frame(frame_seleccion, bg="#f0f0f0")
contenedor_frames.pack(expand=True)

# Funciones de ejemplo para los botones
def rutina_default():
    print("Rutina default seleccionada")

def configurar_rutina():
    print("Configurar rutina seleccionada")

# --- Frame izquierdo ---
frame_izq_seleccion = tk.Frame(contenedor_frames, bg="white", bd=2, relief="raised", padx=20, pady=20)
frame_izq_seleccion.grid(row=0, column=0, padx=40, pady=20)

tk.Label(
    frame_izq_seleccion,
    text="Rutina Default",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=10)

# Imagen izquierda (reemplaza "default.png" por tu imagen)
try:
    img_default = Image.open("usuario.png")
    img_default = img_default.resize((180, 180))
    photo_default = Image.PhotoImage(img_default)
    tk.Label(frame_izq_seleccion, image=photo_default, bg="white").pack(pady=10)
except:
    tk.Label(frame_izq_seleccion, text="[Imagen no encontrada]", bg="white", fg="gray").pack(pady=10)


# --- Frame derecho ---
frame_der_seleccion = tk.Frame(contenedor_frames, bg="white", bd=2, relief="raised", padx=20, pady=20)
frame_der_seleccion.grid(row=0, column=1, padx=40, pady=20)

tk.Label(
    frame_der_seleccion,
    text="Configurar Rutina",
    font=("Arial", 18, "bold"),
    bg="white"
).pack(pady=10)

# Imagen derecha (reemplaza "configurar.png" por tu imagen)
try:
    img_config = Image.open("usuario.png")
    img_config = img_config.resize((180, 180))
    photo_config = Image.PhotoImage(img_config)
    tk.Label(frame_der_seleccion, image=photo_config, bg="white").pack(pady=10)
except:
    tk.Label(frame_der_seleccion, text="[Imagen no encontrada]", bg="white", fg="gray").pack(pady=10)



# --- Frame rutina default ---
frame_default = tk.Frame(root, bg="#f0f0f0")
titulo_default = tk.Label(frame_default, text="Rutina Predeterminada",
                          font=("Arial", 24, "bold"), fg="white", bg="#FFFFFF")
titulo_default.pack(pady=20)

ejercicio_label = tk.Label(frame_default, text="Preparando...",
                           font=("Arial", 24), fg="blue", bg="#f0f0f0")
ejercicio_label.pack(pady=10)

temporizador_label_default = tk.Label(frame_default, text="Tiempo restante: 00:00",
                                      font=("Arial", 24, "bold"), fg="black", bg="#f0f0f0")
temporizador_label_default.pack(pady=20)

tk.Button(frame_default, text="Detener", command=detener_programa_imitacion,
          font=("Arial", 12, "bold"), bg="red", fg="white").pack(pady=40)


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
        target=lambda: ejecutar_sesion(tiempo_total_var.get(), rutina, nombre_var.get())
    )
    hilo.setDaemon(True)
    hilo.start()

def escoger_cancion(cancion):
    mostrar_frame(frame_cancion)
    seleccion_label.config(
        text=u"Canción seleccionada:\n{} - {}".format(cancion["titulo"], cancion["autor"])
    )

    # Aquí guardamos la ruta del archivo elegido (para NAO)
    global cancion_elegida
    cancion_elegida = cancion["archivo"]


def iniciar_sesion_default():
    mostrar_frame(frame_default)
    tiempo_total_default = 10 * 60
    actualizar_temporizador_default(tiempo_total_default)
    rutina_default = generar_rutina_default()
    hilo = threading.Thread(
        target=lambda: ejecutar_sesion(10, rutina_default, nombre_var.get())
    )
    hilo.setDaemon(True)
    hilo.start()

def seleccionar_modo_rutina():
    mostrar_frame(frame_seleccion)


# === BOTONES DEL INICIO ===
tk.Button(frame_inicio, text="Continuar",
          command=lambda: mostrar_frame(frame_cancion)).pack(pady=20)

# ===BOTONES PARA AGREGAR CANCION ===
tk.Button(frame_cancion, text="Agregar Canción", command=seleccionar_modo_rutina,
          font=("Arial", 12, "bold"), bg="#2d89ef", fg="white").pack(pady=10)
tk.Button(frame_cancion, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

#== BOTONES PARA EJECUTAR SISTEMA ===
tk.Button(frame_izq_seleccion, text="Iniciar rutina predeterminada", command=iniciar_sesion_default,
          font=("Arial", 12, "bold"), bg="#2d89ef", fg="white").pack(pady=20)

tk.Button(frame_der_seleccion, text="Configurar mi rutina", command=mostrar_rutina_frame,
          font=("Arial", 12, "bold"), bg="#2d89ef", fg="white").pack(pady=20)
tk.Button(frame_seleccion, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

# === BOTONES DE RUTINA PERSONALIZADA ===
tk.Button(btns, text="Remover", command=lambda: remover_ejercicio(listbox, rutina),
          bg="red", fg="white").grid(row=0, column=0, padx=5)

tk.Button(btns, text="Mostrar", command=lambda: mostrar_rutina(rutina),
          bg="black", fg="white").grid(row=0, column=1, padx=5)

tk.Button(btns, text="Ejecutar en Robot", command=iniciar_sesion,
          bg="blue", fg="white").grid(row=0, column=2, padx=5)

tk.Button(btns, text="Iniciar Imitación", command=ejecutar_programa_imitacion,
          bg="green", fg="white").grid(row=0, column=3, padx=5)

tk.Button(frame_rutina, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

# === BOTÓN ATRÁS EN DEFAULT ===
tk.Button(frame_default, text="Atrás", command=volver,
          font=("Arial", 10), bg="gray", fg="white").pack(pady=5)

root.mainloop()
