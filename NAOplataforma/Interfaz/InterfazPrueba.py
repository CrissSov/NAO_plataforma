# -*- coding: utf-8 -*-
import threading
import Tkinter as tk
import tkMessageBox
import json
import time
import subprocess
import random
import os
import signal
from naoqi import ALProxy

# === Configuración del robot ===
ROBOT_IP = "localhost"   # Cambia por la IP real del NAO
PORT = 60648             # Puerto de conexión

# === Cargar ejercicios desde JSON ===
with open("../actualizar robot/comportamientos.json", "r") as f:
    ejercicios = json.load(f)

# === Variables globales ===
rutina = []
basicos = [
    "saludar-909889/BienvenidaTerapia",     # 0 -> saludo
    "imitacion-f5ffbe/behavior_1",          # 1 -> imitación
    "despedida-afd07c/behavior_1"           # 2 -> despedida
]

proceso_imitacion = None
stop_event = None
motivador_thread = None

# === Frases motivadoras ===
frases = [
    "¡Tú puedes lograrlo!",
    "Muy bien, sigue así.",
    "¡Excelente trabajo!",
    "Vas genial.",
    "Vamos, un poco más",
    "Ánimo, que tú puedes",
    "Así se hace",
    "Recuerda mantener una buena postura"

]


# ---------------------------------------------------------------------------
# 🔹 Función de motivación (hilo)
# ---------------------------------------------------------------------------
def motivar(tts, stop_event, delay=100):
    """Hilo que dice frases motivadoras cada cierto tiempo."""
    if stop_event.wait(timeout=delay):
        return
    while not stop_event.is_set():
        try:
            frase = random.choice(frases)
            tts.say(frase)
        except Exception as e:
            print("Error tts.say en motivar:", e)
        if stop_event.wait(timeout=random.randint(15, 20)):
            break


# ---------------------------------------------------------------------------
# 🔹 Funciones de configuración de rutina
# ---------------------------------------------------------------------------
def agregar_ejercicio(ejercicio, repeticiones, listbox, rutina):
    for item in rutina:
        if item["id"] == ejercicio["id"].encode('utf-8'):
            tkMessageBox.showinfo("Info", "Este ejercicio ya está en la rutina.")
            return
    item = {
        "id": ejercicio["id"].encode('utf-8'),
        "nombre": ejercicio["nombre"].encode('utf-8'),
        "descripcion": ejercicio["descripcion"].encode('utf-8'),
        "repeticiones": repeticiones
    }
    rutina.append(item)
    listbox.insert(tk.END, "%s (x%d)" % (item["nombre"], repeticiones))
    print("Agregado:", item["nombre"], "x", repeticiones)


def remover_ejercicio(listbox, rutina):
    seleccionado = listbox.curselection()
    if seleccionado:
        idx = seleccionado[0]
        eliminado = rutina.pop(idx)
        listbox.delete(idx)
        print("Eliminado:", eliminado["nombre"])
    else:
        tkMessageBox.showinfo("Info", "Selecciona un ejercicio para remover.")


def mostrar_rutina(rutina):
    if not rutina:
        tkMessageBox.showinfo("Info", "No hay ejercicios en la rutina.")
        return
    resumen = "\n".join(["- %s x%d" % (r["nombre"], r["repeticiones"]) for r in rutina])
    tkMessageBox.showinfo("Rutina Final", resumen)
    print("\n=== Rutina Final ===\n" + resumen)


# ---------------------------------------------------------------------------
# 🔹 Ejecución del programa de imitación
# ---------------------------------------------------------------------------
def ejecutar_programa_imitacion():
    """Lanza Vision_comp.py (Python 3) y el behavior de imitación."""
    global proceso_imitacion
    python3_path = r"C:\Users\sover\anaconda3\envs\mi_entorno_310\python.exe"
    script_path = r"C:\Users\sover\Desktop\SeminarioII\vision_computacional_NAO\Vision_comp.py"

    try:
        print("Ejecutando Vision_comp.py...")
        proceso_imitacion = subprocess.Popen(
            [python3_path, script_path],
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP  # Importante en Windows
        )

        bm = ALProxy("ALBehaviorManager", ROBOT_IP, PORT)
        imitacion = basicos[1]

        # Correr behavior de imitación
        if bm.isBehaviorInstalled(imitacion):
            if bm.isBehaviorRunning(imitacion):
                bm.stopBehavior(imitacion)
            bm.runBehavior(imitacion)
            print("Behavior de imitación iniciado.")
        else:
            print("Behavior de imitación no está instalado.")

    except Exception as e:
        print("Error iniciando programa de imitación:", e)


# ---------------------------------------------------------------------------
# 🔹 Detener programa de imitación y ejecutar despedida
# ---------------------------------------------------------------------------
def detener_programa_imitacion():
    """
    Detiene correctamente el script de imitación y ejecuta la despedida del robot.
    Compatible con Python 2.7.
    """
    global proceso_imitacion

    def _hilo_finalizacion():
        global proceso_imitacion
        try:
            print("=== Iniciando secuencia de cierre ===")

            # 1. Detener el script de imitación si sigue corriendo
            if proceso_imitacion and proceso_imitacion.poll() is None:
                print("Terminando proceso de imitación...")
                proceso_imitacion.terminate()
                proceso_imitacion.wait()
                print("Proceso de imitación terminado.")
            else:
                print("No había proceso activo o ya estaba detenido.")

            proceso_imitacion = None

            # 2. Ejecutar la despedida del robot
            try:
                bm = ALProxy("ALBehaviorManager", ROBOT_IP, PORT)
                pm = ALProxy("ALRobotPosture", ROBOT_IP, PORT)
                tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)

                despedida = basicos[2]  # tercer behavior en tu lista
                

                if bm.isBehaviorInstalled(despedida):
                    if bm.isBehaviorRunning(despedida):
                        bm.stopBehavior(despedida)
                    bm.runBehavior(despedida)
                    print("Ejecutando despedida...")

                    # Esperar hasta que termine
                    while bm.isBehaviorRunning(despedida):
                        time.sleep(0.5)

                # Sentar al robot al final
                pm.goToPosture("Sit", 0.5)
                #tts.say("Sesión finalizada. ¡Hasta pronto!")
                print("=== Robot sentado y sesión finalizada ===")

            except Exception as e:
                print("Error ejecutando despedida:", e)

        except Exception as e:
            print("Error en finalizar sesión general:", e)

    # Ejecutar en hilo separado para no bloquear Tkinter
    hilo = threading.Thread(target=_hilo_finalizacion)
    hilo.setDaemon(True)
    hilo.start()

# ---------------------------------------------------------------------------
# 🔹 Ejecución de sesión completa
# ---------------------------------------------------------------------------
def ejecutar_sesion(tiempo_total, rutina, nombre=""):
    """Ejecuta saludo, rutina, imitación y despide al terminar el tiempo."""
    global stop_event, motivador_thread
    try:
        bm = ALProxy("ALBehaviorManager", ROBOT_IP, PORT)
        tts = ALProxy("ALTextToSpeech", ROBOT_IP, PORT)
        posture = ALProxy("ALRobotPosture", ROBOT_IP, PORT)

        def finalizar_por_tiempo():
            print("Tiempo total de sesión terminado. Deteniendo imitación...")
            detener_programa_imitacion()

        # Temporizador total
        hilo_timer = threading.Timer(tiempo_total, finalizar_por_tiempo)
        hilo_timer.start()

        # === Saludo ===
        if nombre:
            tts.say("Hola {}, bienvenido a tu sesión de pausa activa".format(nombre))
        else:
            tts.say("Hola, bienvenido a tu sesión de pausa activa")

        saludo = basicos[0]
        if bm.isBehaviorInstalled(saludo):
            if bm.isBehaviorRunning(saludo):
                bm.stopBehavior(saludo)
            bm.runBehavior(saludo)
            while bm.isBehaviorRunning(saludo):
                time.sleep(0.5)

        # === Ejercicios ===
        if rutina:
            stop_event = threading.Event()
            motivador_thread = threading.Thread(target=motivar, args=(tts, stop_event, 100))
            motivador_thread.start()

            for r in rutina:
                behavior_name = r["id"]
                repeticiones = r.get("repeticiones", 1)
                nombre = r.get("nombre", "ejercicio")

                if not bm.isBehaviorInstalled(behavior_name):
                    print("[!] No instalado:", behavior_name)
                    continue

                tts.say("Iniciamos el ejercicio {}".format(nombre))
                for i in range(repeticiones):
                    bm.runBehavior(behavior_name)
                    print("Repetición {}".format(i + 1))
                    time.sleep(0.5)

                posture.goToPosture("StandInit", 0.5)
                tts.say("Has terminado {}".format(nombre))
                time.sleep(1)
        else:
            tts.say("Hoy no haremos ejercicios. Vamos directo al juego de imitación.")

        # === Imitación ===
        ejecutar_programa_imitacion()

        # Esperar fin de tiempo o cierre manual
        hilo_timer.join()

    except Exception as e:
        tkMessageBox.showerror("Error", "No se pudo ejecutar la sesión:\n{}".format(e))
        detener_programa_imitacion()


# ---------------------------------------------------------------------------
# 🔹 Rutina por defecto
# ---------------------------------------------------------------------------
def generar_rutina_default():
    """
    Genera rutina default:
    - Primer ejercicio 1 vez
    - Los demás con repeticiones fijas
    """
    rutina_default = []
    repeticiones_default = 8

    for idx, ejercicio in enumerate(ejercicios):
        repeticiones = 1 if idx == 0 else repeticiones_default
        rutina_default.append({
            "id": ejercicio["id"].encode('utf-8'),
            "nombre": ejercicio["nombre"].encode('utf-8'),
            "descripcion": ejercicio["descripcion"].encode('utf-8'),
            "repeticiones": repeticiones
        })
    return rutina_default


def iniciar_sesion_configurada(nombre=""):
    """
    Botón: usa la rutina armada por el usuario
    """
    tiempo_total = 10 * 60
    hilo = threading.Thread(
        target=lambda: ejecutar_sesion(tiempo_total, rutina, nombre)
    )
    hilo.setDaemon(True)
    hilo.start()


def iniciar_sesion_default(nombre=""):
    """
    Botón: genera rutina default y la ejecuta
    """
    tiempo_total = 10 * 60
    rutina_default = generar_rutina_default()
    hilo = threading.Thread(
        target=lambda: ejecutar_sesion(tiempo_total, rutina_default, nombre)
    )
    hilo.setDaemon(True)
    hilo.start()

