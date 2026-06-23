import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT_DIR)

import cv2
import face_recognition
import psycopg2
import numpy as np
from database.PostgresDB import conectar, desconectar, registrar_empleado

def registrar_empleado(nombre, cargo, ruta_foto):
    # 1. Cargar la imagen y extraer el vector del rostro (128 embeddings)
    imagen = face_recognition.load_image_file(ruta_foto)
    encodings = face_recognition.face_encodings(imagen)
    
    if len(encodings) == 0:
        print("No se detectó ningún rostro en la foto.")
        return
        
    rostro_vector = encodings[0].tolist() # Convertir a lista de Python

    # 2. Guardar en PostgreSQL
    registrar_empleado(nombre, cargo, rostro_vector)
    print(f"Empleado {nombre} registrado exitosamente con su firma biométrica.")

def buscar_rostro_en_bd(rostro_frame_encoding):
    conn = conectar()
    cur = conn.cursor()
    
    # Traer todos los empleados de la BD
    cur.execute("SELECT id, nombre, rostro_encoding FROM empleados")
    empleados = cur.fetchall()
    
    empleado_id_match = None
    mejor_distancia = 0.6 # Umbral de tolerancia (menor es más estricto)
    nombre_match = "Desconocido"

    for emp_id, nombre, rostro_encoding_db in empleados:
        # Convertir el encoding de la BD a un array de numpy
        db_vector = np.array(rostro_encoding_db)
        
        # Calcular la distancia euclidiana entre el rostro del frame y el de la BD
        distancia = face_recognition.face_distance([db_vector], rostro_frame_encoding)[0]
        
        if distancia < mejor_distancia:
            mejor_distancia = distancia
            empleado_id_match = emp_id
            nombre_match = nombre

    cur.close()
    desconectar(conn)
    
    # Retorna el ID si hubo coincidencia válida, el porcentaje de similitud y el nombre
    similitud = round((1 - mejor_distancia) * 100, 2)
    return empleado_id_match, nombre_match, similitud