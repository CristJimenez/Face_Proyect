import psycopg2
from datetime import datetime

HOST = "localhost"
PORT = "5432"
DATABASE = "postgres"
USER = "postgres"
PASSWORD = "root"

def conectar():
    return psycopg2.connect(
        host = HOST,
        port = PORT,
        database = DATABASE,
        user = USER,
        password = PASSWORD,
        client_encoding = 'UTF8'
    )

def desconectar(conn):
    if conn:
        conn.close()

def guardar_evento():
    conn = conectar()

    cur = conn.cursor()

    cur.execute("""
        INSERT INTO eventos_movimiento
        (camara, evento, fecha_hora)
        VALUES (%s,%s,%s)
    """, (
        "Recepcion",
        "Movimiento Humano",
        datetime.now()
    ))

    conn.commit()
    cur.close()
    conn.close()

def registrar_empleado(nombre, cargo, rostro_vector):
    conn = conectar()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO empleados (nombre, cargo, rostro_encoding)
        VALUES (%s, %s, %s)
    """, (nombre, cargo, rostro_vector))
    conn.commit()
    cur.close()
    desconectar(conn)