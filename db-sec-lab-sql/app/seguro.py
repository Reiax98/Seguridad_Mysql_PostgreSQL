"""Aplicación SEGURA: consultas parametrizadas, validación de entrada,
usuario de aplicación con mínimo privilegio y TLS cuando el servidor lo exige."""
import os
import re
import sys

import psycopg2
import pymysql

PG_HOST = os.getenv("PG_HOST", "postgres")
MY_HOST = os.getenv("MY_HOST", "mysql")
PG_SSLMODE = os.getenv("PG_SSLMODE", "prefer")
# VALIDAR=0 desactiva la validación para comprobar que la parametrización protege por sí sola
VALIDAR = os.getenv("VALIDAR", "1") == "1"

pg = psycopg2.connect(host=PG_HOST, dbname="postgres",
                      user=os.getenv("PG_APP_USER", "appuser"),
                      password=os.getenv("PG_APP_PASS", "Fuerte#2025"),
                      sslmode=PG_SSLMODE)
my = pymysql.connect(host=MY_HOST, user=os.getenv("MY_APP_USER", "app"),
                     password=os.getenv("MY_APP_PASS", "Fuerte#2025"),
                     database="tienda", autocommit=True,
                     ssl={"ca": None} if os.getenv("MY_TLS", "0") == "1" else None)

PATRON_NOMBRE = re.compile(r"^[A-Za-z0-9_.-]{1,50}$")
PATRON_EMAIL = re.compile(r"^[^@\s']{1,60}@[^@\s']{1,40}$")


def buscar_usuario(nombre):
    if VALIDAR and not PATRON_NOMBRE.match(nombre):
        print("Entrada no válida: solo letras, números y . _ -")
        return
    cur = pg.cursor()
    cur.execute("SELECT id,nombre FROM usuarios WHERE nombre=%s", (nombre,))  # parametrizado
    print(cur.fetchall())


def registrar_usuario(nombre, email):
    if VALIDAR and not (PATRON_NOMBRE.match(nombre) and PATRON_EMAIL.match(email)):
        print("Entrada no válida")
        return
    cur = my.cursor()
    cur.execute("INSERT INTO usuarios (nombre,email,contrasena,rol) VALUES (%s,%s,%s,'cliente')",
                (nombre, email, "sin_definir"))
    cur.execute("SELECT id,nombre,email,rol FROM usuarios ORDER BY id")
    for fila in cur.fetchall():
        print(fila)


def estado_tls():
    cur = pg.cursor()
    cur.execute("SELECT ssl, version, cipher FROM pg_stat_ssl WHERE pid = pg_backend_pid()")
    print("PostgreSQL (ssl, versión, cifrado):", cur.fetchone())
    cur = my.cursor()
    cur.execute("SHOW SESSION STATUS LIKE 'Ssl_version'")
    print("MySQL:", cur.fetchone())


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else input("Acción (buscar/registrar/tls): ")
    if accion == "buscar":
        buscar_usuario(sys.argv[2] if len(sys.argv) > 2 else input("Nombre a buscar: "))
    elif accion == "registrar":
        nombre = sys.argv[2] if len(sys.argv) > 2 else input("Nombre: ")
        email = sys.argv[3] if len(sys.argv) > 3 else input("Email: ")
        registrar_usuario(nombre, email)
    elif accion == "tls":
        estado_tls()
