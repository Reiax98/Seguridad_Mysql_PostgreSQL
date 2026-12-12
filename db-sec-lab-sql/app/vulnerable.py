"""Aplicación VULNERABLE (solo laboratorio): consultas construidas por concatenación."""
import os
import sys

import psycopg2
import pymysql

PG_HOST = os.getenv("PG_HOST", "localhost")
MY_HOST = os.getenv("MY_HOST", "127.0.0.1")

pg = psycopg2.connect(host=PG_HOST, dbname="postgres", user="postgres", password="postgres")
my = pymysql.connect(host=MY_HOST, user="root", password="", database="tienda", autocommit=True)


def buscar_usuario(nombre):
    """SELECT en PostgreSQL con f-string (inyectable)."""
    cur = pg.cursor()
    consulta = f"SELECT id,nombre FROM usuarios WHERE nombre='{nombre}';"  # SQLi
    print("[SQL]", consulta)
    cur.execute(consulta)
    print(cur.fetchall())


def registrar_usuario(nombre, email):
    """INSERT en MySQL con f-string (inyectable)."""
    cur = my.cursor()
    consulta = (f"INSERT INTO usuarios (nombre,email,contrasena,rol) "
                f"VALUES ('{nombre}','{email}','sin_definir','cliente');")  # SQLi
    print("[SQL]", consulta)
    cur.execute(consulta)
    cur.execute("SELECT id,nombre,email,rol FROM usuarios ORDER BY id")
    for fila in cur.fetchall():
        print(fila)


if __name__ == "__main__":
    # Uso: python vulnerable.py buscar "ana"   |   python vulnerable.py registrar "nombre" "email"
    # Sin argumentos se piden por teclado.
    accion = sys.argv[1] if len(sys.argv) > 1 else input("Acción (buscar/registrar): ")
    if accion == "buscar":
        buscar_usuario(sys.argv[2] if len(sys.argv) > 2 else input("Nombre a buscar: "))
    elif accion == "registrar":
        nombre = sys.argv[2] if len(sys.argv) > 2 else input("Nombre: ")
        email = sys.argv[3] if len(sys.argv) > 3 else input("Email: ")
        registrar_usuario(nombre, email)
