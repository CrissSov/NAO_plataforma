# -*- coding: utf-8 -*-
from naoqi import ALProxy
ip = "localhost"
port = 60648


try:
    motion = ALProxy("ALMotion", ip, port)
    print("Conexión establecida con ALMotion")
except Exception as e:
    print("Error:", e)
